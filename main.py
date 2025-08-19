import tkinter as tk
from tkinter import messagebox, filedialog
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os
import sqlite3
import sys
from datetime import datetime, date
from PIL import Image, ImageTk

# Importar módulos propios
from header_widget import HeaderWidget
from gestor_db import GestorDB
from database import Database
from formulario_actividad import FormularioActividad
from lista_actividades import ListaActividadesUI
from registro_asistencia import RegistroAsistenciaUI
from reporte_asistencia import ReporteAsistenciaUI
from configuracion import ConfiguracionUI

# Importar módulos nuevos
from remodelaciones import RemodelacionesUI
from control_acceso import ControlAccesoUI

class SistemaActividades(ttk.Window):
    def __init__(self):
        super().__init__(themename="cosmo")
        self.title("Sistema de Gestión de Actividades y Asistencias")
        self.geometry("1024x768")
        self.resizable(True, True)
        self.minsize(800, 600)
        
        # Cargar y configurar icono de la aplicación
        self.cargar_icono()
        
        # Inicializar base de datos
        self.db = GestorDB()
        
        # Configurar el estilo
        self.configurar_estilo()
        
        # Configurar el contenedor principal
        self.container = ttk.Frame(self, padding="15 15 15 15")
        self.container.pack(side="top", fill="both", expand=True)
        
        # Crear el sistema de pestañas
        self.crear_pestanas()
        
        # Crear barra de estado
        self.crear_barra_estado()
        
        # Configurar evento al cerrar
        self.protocol("WM_DELETE_WINDOW", self.on_cerrar)
        
        # Centrar ventana
        self.center_window()
    
    def configurar_estilo(self):
        """Configura el estilo de la aplicación con ttkbootstrap"""
        # Definir paletas de colores para temas claro y oscuro
        self.paleta = {
            "claro": {
                "fondo": "#FFFFFF",
                "texto_principal": "#333333",
                "fondo_activo": "#F0F0F0",
                "seleccion": "#0078D7",
                "seleccion_fondo": "#E5F1FB",
                "seleccion_texto": "#FFFFFF",
                "borde": "#CCCCCC",
                "boton": "#EDEDED",
                "boton_hover": "#E5E5E5",
                "card_bg": "#FFFFFF",
                "primary": "#0d6efd",
                "success": "#198754",
                "info": "#0dcaf0",
                "danger": "#dc3545",
                "warning": "#ffc107",
                "secondary": "#6c757d",
                "hover": "#7DB6F5"  # Color para hover en elementos
            },
            "oscuro": {
                "fondo": "#1E1E1E",
                "texto_principal": "#FFFFFF",
                "fondo_activo": "#2D2D2D",
                "seleccion": "#0078D7",
                "seleccion_fondo": "#264F78",
                "seleccion_texto": "#FFFFFF",
                "borde": "#555555",
                "boton": "#333333",
                "boton_hover": "#444444", 
                "card_bg": "#252525",
                "primary": "#0d6efd",
                "success": "#198754",
                "info": "#0dcaf0",
                "danger": "#dc3545",
                "warning": "#ffc107",
                "secondary": "#6c757d",
                "hover": "#7DB6F5"  # Color para hover en elementos
            }
        }
        
        # Configurar tema inicial (claro por defecto)
        self.tema_claro = True
        self.tema_actual = "claro"
        
        # Definir fuentes personalizadas
        self.fuente_titulo = ("Segoe UI", 12, "bold")
        self.fuente_subtitulo = ("Segoe UI", 11)
        self.fuente_normal = ("Segoe UI", 10)
        self.fuente_pequeña = ("Segoe UI", 9)
        
        # En ttkbootstrap, el estilo ya está disponible a través de self.style
        # Solo necesitamos configuraciones específicas adicionales
        
        # Configurar estilos específicos de nuestra aplicación
        self.style.configure('TLabel', font=self.fuente_normal)
        self.style.configure('TButton', font=self.fuente_normal)
        self.style.configure('TEntry', font=self.fuente_normal)
        self.style.configure('TCombobox', font=self.fuente_normal)
        self.style.configure('Treeview', font=self.fuente_normal)
        self.style.configure('Treeview.Heading', font=self.fuente_subtitulo)
        self.style.configure('TNotebook.Tab', font=self.fuente_normal, padding=[10, 5])
        
        # Aplicar configuraciones específicas para nuestra paleta
        self.aplicar_paleta_colores(self.tema_actual)
        
    def aplicar_paleta_colores(self, tema):
        """Aplica la paleta de colores según el tema seleccionado"""
        paleta = self.paleta[tema]
        # Guardar los colores actuales en atributos de la instancia
        self.color_primario = paleta["primary"]
        self.color_secundario = paleta["secondary"]
        self.color_fondo = paleta["fondo"]
        self.color_acento = paleta["info"]
        self.color_exito = paleta["success"]
        self.color_texto = paleta["texto_principal"]
        self.color_fondo_widget = paleta["card_bg"]
        self.color_borde = paleta["borde"]
        self.color_hover = paleta["hover"]
        
    def aplicar_tema(self):
        """Aplica el tema actual (claro u oscuro) a la interfaz"""
        tema = "claro" if self.tema_claro else "oscuro"
        paleta = self.paleta[tema]
        self.aplicar_paleta_colores(tema)
        
        # En ttkbootstrap el tema se configura principalmente al crear la ventana
        # pero podemos ajustar algunos aspectos específicos
        
        # Colores base de la ventana (necesita configuración especial para componentes nativos)
        bg_color = paleta["fondo"]
        fg_color = paleta["texto"]
        
        # Configurar colores base para widgets nativos
        self.configure(background=bg_color)
        
        # Aplicar estilos base a los componentes ttk
        self.style.configure("TFrame", background=bg_color)
        self.style.configure("TLabel", background=bg_color, foreground=fg_color)
        
        # Configurar estilos de botones estilo Bootstrap
        
        # Estilo base para todos los botones
        self.style.configure("TButton", 
                          font=("Segoe UI", 10),
                          padding=(10, 6),      # Padding horizontal y vertical como Bootstrap
                          relief="flat",
                          borderwidth=0)
        
        # Estados de los botones (hover, pressed, etc)
        self.style.map("TButton",
                     foreground=[("active", fg_color), ("disabled", "#999999")],
                     background=[("active", paleta["hover"]), ("disabled", "#E5E5E5")])
        
        # Botón primario (azul Bootstrap)
        primary_color = "#0d6efd"      # Azul primario Bootstrap
        primary_hover = "#0b5ed7"     # Azul hover Bootstrap
        primary_active = "#0a58ca"    # Azul active Bootstrap
        self.style.configure("Primary.TButton", 
                          foreground="white",
                          background=primary_color,
                          font=("Segoe UI Semibold", 10),
                          padding=(10, 6))
        self.style.map("Primary.TButton",
                     foreground=[("active", "white"), ("disabled", "#CCCCCC")],
                     background=[("active", primary_hover), 
                                ("pressed", primary_active), 
                                ("disabled", "#6c757d")])
        
        # Botón de éxito (verde Bootstrap)
        success_color = "#198754"      # Verde Bootstrap
        success_hover = "#157347"     # Verde hover Bootstrap
        success_active = "#146c43"    # Verde active Bootstrap
        self.style.configure("Success.TButton", 
                          foreground="white",
                          background=success_color,
                          font=("Segoe UI", 10),
                          padding=(10, 6))
        self.style.map("Success.TButton",
                     foreground=[("active", "white"), ("disabled", "#CCCCCC")],
                     background=[("active", success_hover), 
                                ("pressed", success_active), 
                                ("disabled", "#75b798")])
                          
        # Botón de acento (Bootstrap info)
        accent_color = "#0dcaf0"       # Info Bootstrap
        accent_hover = "#31d2f2"      # Info hover Bootstrap
        accent_active = "#25cff2"     # Info active Bootstrap
        self.style.configure("Accent.TButton", 
                          foreground="#000000",  # Texto negro para mejor contraste
                          background=accent_color,
                          font=("Segoe UI", 10),
                          padding=(10, 6))
        self.style.map("Accent.TButton",
                     foreground=[("active", "#000000")],
                     background=[("active", accent_hover), 
                                ("pressed", accent_active)])
                                
        # Botón de peligro (Bootstrap danger)
        danger_color = "#dc3545"       # Rojo Bootstrap
        danger_hover = "#bb2d3b"      # Rojo hover Bootstrap
        danger_active = "#b02a37"     # Rojo active Bootstrap
        self.style.configure("Danger.TButton", 
                          foreground="white",
                          background=danger_color,
                          font=("Segoe UI", 10),
                          padding=(10, 6))
        self.style.map("Danger.TButton",
                     foreground=[("active", "white")],
                     background=[("active", danger_hover), 
                                ("pressed", danger_active)])
                                
        # Botón secundario (Bootstrap secondary)
        secondary_color = "#6c757d"    # Gris Bootstrap
        secondary_hover = "#5c636a"   # Gris hover Bootstrap
        secondary_active = "#565e64"  # Gris active Bootstrap
        self.style.configure("Secondary.TButton", 
                          foreground="white",
                          background=secondary_color,
                          font=("Segoe UI", 10),
                          padding=(10, 6))
        self.style.map("Secondary.TButton",
                     foreground=[("active", "white")],
                     background=[("active", secondary_hover), 
                                ("pressed", secondary_active)])
                            
        # Botón outline (contorno Bootstrap)
        self.style.configure("Outline.Primary.TButton", 
                          foreground=primary_color,
                          background="white",
                          font=("Segoe UI", 10),
                          padding=(10, 6))
        self.style.map("Outline.Primary.TButton",
                     foreground=[("active", "white")],
                     background=[("active", primary_color)])
                            
        # Botón de tema (más pequeño para la barra de estado)
        self.style.configure("Theme.TButton", 
                          font=("Segoe UI", 9),
                          padding=(6, 3))
                            
        # Etiquetas con estilo personalizado
        self.style.configure("Title.TLabel", 
                          font=("Segoe UI Semibold", 16),
                          background=bg_color,
                          foreground=fg_color)
                            
        self.style.configure("Subtitle.TLabel", 
                          font=("Segoe UI Semibold", 12),
                          background=bg_color,
                          foreground=fg_color)
        
        self.style.configure("Info.TLabel", 
                          font=("Segoe UI", 10),
                          padding=4,
                          background=bg_color,
                          foreground=fg_color)
                          
        # Marcos con bordes suaves y padding uniforme (estilo tarjetas Bootstrap)
        # Note: Tkinter no soporta box-shadow CSS directamente, así que simulamos con borderwidth y relief
        self.style.configure("Card.TFrame", 
                          relief="flat",  # Borde suave
                          borderwidth=0,
                          padding=15,     # Padding interno como Bootstrap (1rem ≈ 15px)
                          background=paleta["fondo_widget"])
        
        # Estilo para el contenedor de tarjetas
        self.style.configure("CardContainer.TFrame", 
                          background=paleta["fondo"])
        
        # Variante de Card con borde fino
        self.style.configure("Card.Bordered.TFrame", 
                          relief="solid",
                          borderwidth=1,
                          padding=15,
                          background=paleta["fondo_widget"])
                          
        # Widgets de entrada con mejor padding
        self.style.configure("TEntry", 
                          padding=8,
                          font=("Segoe UI", 10),
                          fieldbackground=paleta["fondo_widget"],
                          foreground=fg_color)
                          
        self.style.configure("TCombobox", 
                          padding=4,
                          font=("Segoe UI", 10))
        self.style.map("TCombobox", 
                     fieldbackground=[("readonly", paleta["fondo_widget"])],
                     foreground=[("readonly", fg_color)])
                          
        # Treeview (tablas) con mejor espaciado
        self.style.configure("Treeview",
                          font=("Segoe UI", 10),
                          rowheight=25,
                          background=paleta["fondo_widget"],
                          fieldbackground=paleta["fondo_widget"],
                          foreground=fg_color)
                          
        self.style.configure("Treeview.Heading", 
                          font=("Segoe UI Semibold", 10),
                          background=paleta["secundario"],
                          foreground="white")
                          
        # Notebook (pestañas estilo Bootstrap)
        self.style.configure("TNotebook", 
                          background=bg_color, 
                          borderwidth=0,
                          tabmargins=[2, 5, 2, 0])
        
        # Estilo base para tabs (como Bootstrap nav-tabs)
        self.style.configure("TNotebook.Tab", 
                          background=bg_color, 
                          padding=[15, 8],  # padding horizontal y vertical Bootstrap
                          font=("Segoe UI", 10),
                          borderwidth=0)
        
        # Estado para Notebook tabs (efecto Bootstrap)
        if self.tema_claro:
            # Tema claro
            self.style.map("TNotebook.Tab", 
                       background=[("selected", "white"), ("active", "#f8f9fa")],
                       foreground=[("selected", primary_color), ("!selected", "#495057")],
                       bordercolor=[("selected", "#dee2e6")],
                       lightcolor=[("selected", "white")],
                       relief=[("selected", "groove")])
            
            # Línea inferior estilo Bootstrap
            self.style.configure("TNotebook", background="#dee2e6")
        else:
            # Tema oscuro
            self.style.map("TNotebook.Tab", 
                       background=[("selected", paleta["fondo_widget"]), ("active", paleta["hover"])],
                       foreground=[("selected", "#ffffff"), ("!selected", "#adb5bd")],
                       relief=[("selected", "groove")])
            
            # Línea inferior estilo Bootstrap (versión oscura)
            self.style.configure("TNotebook", background="#495057")
        
        # Estilo para botones tipo Tab (pestañas horizontales planas estilo Bootstrap)
        # Barra de tabs
        self.style.configure("TabBar.TFrame", 
                          background=bg_color)
        
        # Tab normal (no seleccionada)
        self.style.configure("Tab.TButton", 
                          font=("Segoe UI", 11),
                          background=bg_color,
                          foreground="#6c757d",  # Gris secundario Bootstrap
                          borderwidth=0,
                          relief="flat",
                          padding=(15, 10))
                          
        self.style.map("Tab.TButton",
                     background=[("active", bg_color)],
                     foreground=[("active", "#0d6efd")])
        
        # Tab activa (seleccionada)
        self.style.configure("Tab.Active.TButton", 
                          font=("Segoe UI SemiBold", 11),
                          background=bg_color,
                          foreground=primary_color,
                          borderwidth=0,
                          padding=(15, 10))
                     
        # Actualizar otros widgets nativos
        for widget in self.winfo_children():
            self._actualizar_widgets_recursivamente(widget, bg_color, fg_color)
    
    def crear_pestanas(self):
        """Crea el sistema de pestañas de la aplicación"""
        # Crear notebook para las pestañas
        self.notebook = ttk.Notebook(self.container)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Agregar evento para liberar recursos al cambiar pestañas
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Crear las pestañas
        self.pestanas = {}
        self.componentes = {}
        
        # Pestaña: Registrar Actividades
        tab_actividades = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_actividades, text="  Actividades  ")
        self.pestanas["actividades"] = tab_actividades
        
        # Pestaña: Registrar Asistencias
        tab_asistencias = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_asistencias, text="  Asistencias  ")
        self.pestanas["asistencias"] = tab_asistencias
        
        # Pestaña: Reportes
        tab_reportes = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_reportes, text="  Reportes  ")
        self.pestanas["reportes"] = tab_reportes
        
        # Pestaña: Remodelaciones
        tab_remodelaciones = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_remodelaciones, text="  Remodelaciones  ")
        self.pestanas["remodelaciones"] = tab_remodelaciones
        
        # Pestaña: Control de Acceso
        tab_control_acceso = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_control_acceso, text="  Control de Acceso  ")
        self.pestanas["control_acceso"] = tab_control_acceso
        
        # Pestaña: Configuración
        tab_configuracion = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(tab_configuracion, text="  Configuración  ")
        self.pestanas["configuracion"] = tab_configuracion
        
        # Inicializar contenido de las pestañas
        self.inicializar_componentes()
    
    def inicializar_componentes(self):
        """Inicializa los componentes de la interfaz en cada pestaña"""
        # Componente de Lista de Actividades con diseño de tarjetas
        self.lista_actividades = ListaActividadesUI(
            self.pestanas["actividades"]
        )
        
        # Componente para Registrar Asistencias
        self.registro_asistencia = RegistroAsistenciaUI(
            self.pestanas["asistencias"]
        )
        
        # Componente para Reportes
        self.reporte_asistencia = ReporteAsistenciaUI(
            self.pestanas["reportes"]
        )
        
        # Componente para Remodelaciones
        self.remodelaciones = RemodelacionesUI(
            self.pestanas["remodelaciones"]
        )
        
        # Componente para Control de Acceso
        self.control_acceso = ControlAccesoUI(
            self.pestanas["control_acceso"]
        )
        
        # Componente para Configuración
        self.configuracion = ConfiguracionUI(
            self.pestanas["configuracion"]
        )
    
    def cargar_icono(self):
        """Carga y establece el icono de la aplicación"""
        try:
            # Ruta al icono principal
            icon_path = "icons/logo.png"
            
            if os.path.exists(icon_path):
                # Cargar y redimensionar el icono para la ventana
                icon_img = Image.open(icon_path)
                icon_photo = ImageTk.PhotoImage(icon_img)
                
                # Establecer el icono de la aplicación
                self.iconphoto(True, icon_photo)
                
                # Guardar referencia para evitar que se elimine por el recolector de basura
                self.icon_photo = icon_photo
                
        except Exception as e:
            print(f"Error al cargar el icono: {str(e)}")
    
    def _actualizar_widgets_recursivamente(self, widget, bg_color, fg_color):
        """Actualiza todos los widgets nativos recursivamente con los colores del tema"""
        # Actualizar widgets nativos que no siguen ttk.Style
        widget_class = widget.winfo_class()
        
        if widget_class in ('Frame', 'Label', 'Button', 'Checkbutton', 'Entry', 'Text', 'Canvas'):
            # Solo configurar si es widget nativo (tk) y no un ttk
            if not str(widget).startswith('.!ttk'):
                try:
                    if widget_class != 'Canvas':  # Los canvas podrían tener su propio color de fondo
                        widget.configure(bg=bg_color)
                    if widget_class in ('Label', 'Button', 'Checkbutton', 'Entry', 'Text'):
                        widget.configure(fg=fg_color)
                    if widget_class == 'Entry' or widget_class == 'Text':
                        if self.tema_claro:
                            widget.configure(insertbackground=self.color_texto)  # Color del cursor
                        else:
                            widget.configure(insertbackground='white')  # Color del cursor en modo oscuro
                except tk.TclError:
                    pass  # Algunos widgets pueden no tener todas las propiedades
        
        # Recursivamente actualizar hijos
        try:
            for child in widget.winfo_children():
                self._actualizar_widgets_recursivamente(child, bg_color, fg_color)
        except AttributeError:
            pass  # Algunos widgets no tienen hijos

    def cambiar_tema(self):
        """Cambia entre el tema claro y oscuro"""
        self.tema_claro = not self.tema_claro
        tema_texto = "claro" if self.tema_claro else "oscuro"
        
        # Cambiar texto del botón de tema
        self.tema_btn.config(text=f"Tema {tema_texto.capitalize()}")
        
        # Aplicar el tema
        self.aplicar_tema()
        
        # Actualizar barra de estado
        self.estado_texto.config(text=f"Tema {tema_texto} aplicado")
        
    def crear_barra_estado(self):
        """Crea la barra de estado en la parte inferior de la ventana"""
        self.barra_estado = ttk.Frame(self, relief="sunken", padding=5)
        self.barra_estado.pack(side="bottom", fill="x")
        
        # Información de la base de datos
        db_info = ttk.Label(self.barra_estado, 
                          text=f"Base de datos: {os.path.basename(self.db.db_file)}",
                          font=("Segoe UI", 9))
        db_info.pack(side="left")
        
        # Botón de cambio de tema
        self.tema_btn = ttk.Button(
            self.barra_estado, 
            text="Tema Oscuro", 
            style="Theme.TButton",
            width=12,
            command=self.cambiar_tema
        )
        self.tema_btn.pack(side="right", padx=5)
        
        # Versión de la aplicación
        version_info = ttk.Label(self.barra_estado, 
                               text="Sistema de Actividades v1.0", 
                               font=("Segoe UI", 9))
        version_info.pack(side="right")
        
        # Separador vertical antes del botón de tema
        ttk.Separator(self.barra_estado, orient=tk.VERTICAL).pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=2)
        
        # Texto de estado
        self.estado_texto = ttk.Label(
            self.barra_estado, 
            text="Sistema listo", 
            anchor=tk.W,
            font=self.fuente_pequeña
        )
        self.estado_texto.pack(side=tk.LEFT, padx=5)
        
        # Separador
        ttk.Separator(self.barra_estado, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=2)
        
        # Información de base de datos
        db_path = os.path.abspath(self.db.db_file)
        self.db_info = ttk.Label(
            self.barra_estado, 
            text=f"DB: {os.path.basename(db_path)}", 
            anchor=tk.E,
            font=self.fuente_pequeña
        )
        self.db_info.pack(side=tk.RIGHT, padx=5)
    
    def on_cambio_db(self, nueva_db_path):
        """Callback cuando cambia la ruta de la base de datos"""
        # Actualizar información en la barra de estado
        db_path = os.path.abspath(nueva_db_path)
        self.db_info.config(text=f"DB: {os.path.basename(db_path)}")
        
        # Actualizar instancias que usan la base de datos
        self.db = GestorDB(nueva_db_path)
        
        # Recrear los componentes para que usen la nueva base de datos
        # Primero destruimos las pestañas actuales
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
            
        # Recreamos las pestañas y los componentes
        self.crear_pestanas()
        
        self.estado_texto.config(text="Base de datos actualizada")
        messagebox.showinfo("Base de Datos", "La conexión a la base de datos ha sido actualizada correctamente.\n\nPor favor reinicie cualquier operación que estuviera realizando.")
        
    
    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def on_tab_changed(self, event):
        """Maneja el cambio entre pestañas para optimizar recursos"""
        try:
            # Obtener la pestaña actualmente seleccionada
            tab_id = self.notebook.select()
            if not tab_id:
                return
                
            # Actualizar estado
            tab_name = self.notebook.tab(tab_id, "text").strip()
            self.estado_texto.config(text=f"Pestaña: {tab_name}")
            
            # Forzar actualización de la interfaz
            self.update()
        except Exception as e:
            print(f"Error al cambiar de pestaña: {e}")
    
    def on_cerrar(self):
        """Acciones a realizar antes de cerrar la aplicación"""
        try:
            # Limpiar referencias para evitar errores de memoria
            for nombre, componente in getattr(self, 'componentes', {}).items():
                if hasattr(componente, 'destruir'):
                    try:
                        componente.destruir()
                    except:
                        pass
            
            # Cerrar la base de datos
            if hasattr(self, 'db'):
                self.db.cerrar()
            
            # Destruir la ventana principal
            self.destroy()
        except Exception as e:
            print(f"Error al cerrar la aplicación: {e}")
            self.destroy()  # Forzar cierre

# Inicializar la aplicación cuando se ejecuta este script
if __name__ == "__main__":
    app = SistemaActividades()
    
    # Mostrar un mensaje indicando que la aplicación está lista
    app.estado_texto.config(text="Aplicación inicializada correctamente")
    
    # Iniciar el bucle principal de eventos
    app.mainloop()
