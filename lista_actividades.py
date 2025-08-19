import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os
from PIL import Image, ImageTk
from datetime import datetime, date
from gestor_db import GestorDB
from header_widget import HeaderWidget
from formulario_actividad import FormularioActividad
from iconos_bootstrap import crear_boton_con_icono, ICONOS, boton_agregar, boton_editar

class ListaActividadesUI(ttk.Frame):
    """Componente para mostrar una lista de actividades en formato de tarjetas."""
    
    def __init__(self, parent):
        """
        Inicializa el componente.
        
        Args:
            parent: La ventana o frame padre.
        """
        super().__init__(parent)
        self.parent = parent
        self.db = GestorDB()
        
        # Variables para tracking
        self.actividades = []
        self.tarjetas = []
        self.frames_tarjetas = []
        
        # Vista activa (todas, próximas, pasadas)
        self.vista_actual = "todas"
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear los elementos de la interfaz
        self.crear_widgets()
        
        # Cargar datos inicialmente
        self.cargar_actividades()
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz."""
        # Encabezado personalizado
        self.header = HeaderWidget(
            self,
            "Lista de Actividades",
            "icons/activities.png",
            bg_color="#107C10"  # Verde para diferenciar
        )
        self.header.pack(fill="x", expand=False)
        
        # Frame principal con scroll
        self.main_frame = ttk.Frame(self, padding="10")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Barra de herramientas superior
        self.toolbar = ttk.Frame(self.main_frame)
        self.toolbar.pack(fill="x", pady=(0, 15))
        
        # Botones para navegación en lado izquierdo
        self.btn_frame = ttk.Frame(self.toolbar)
        self.btn_frame.pack(side="left")
        
        # Botón para agregar nueva actividad con icono
        self.btn_nueva = boton_agregar(
            self.toolbar,
            texto="Nueva Actividad",
            command=self.abrir_formulario_nueva,
            padding=(10, 6)
        )
        self.btn_nueva.pack(side="right")
        
        # Botón para recargar la lista con icono
        self.btn_recargar = crear_boton_con_icono(
            self.toolbar,
            "Actualizar Lista", 
            "refrescar",
            command=self.cargar_actividades,
            bootstyle="info",
            padding=(10, 6)
        )
        self.btn_recargar.pack(side="right", padx=(0, 10))
        
        # Sistema de tabs horizontal estilo Bootstrap
        self.tabs_frame = ttk.Frame(self.main_frame, style="TabBar.TFrame")
        self.tabs_frame.pack(fill="x", pady=(0, 5), anchor="w")
        
        # Línea separadora bajo los tabs (simula estilo Bootstrap)
        self.tab_separator = ttk.Separator(self.main_frame, orient="horizontal")
        self.tab_separator.pack(fill="x", pady=(0, 15))
        
        # Crear tabs con botones planos
        self.crear_tabs()
        
        # Contador de actividades
        self.lbl_contador = ttk.Label(
            self.toolbar,
            text="0 actividades encontradas",
            style="Info.TLabel"
        )
        self.lbl_contador.pack(side="left", padx=(0, 10))
        
        # Frame para el área de scroll
        self.scroll_frame = ttk.Frame(self.main_frame)
        self.scroll_frame.pack(fill="both", expand=True)
        
        # Canvas para scrolling
        self.canvas = tk.Canvas(self.scroll_frame)
        self.scrollbar = ttk.Scrollbar(self.scroll_frame, orient="vertical", command=self.canvas.yview)
        
        # Contenedor de tarjetas dentro del canvas
        self.contenedor_tarjetas = ttk.Frame(self.canvas, style="CardContainer.TFrame")
        
        # Configurar scrolling
        self.contenedor_tarjetas.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        # Crear ventana en el canvas que contiene el frame
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.contenedor_tarjetas,
            anchor="nw",
            width=self.scroll_frame.winfo_width() - 5
        )
        
        # Hacer que el canvas se ajuste horizontalmente al cambiar el tamaño
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        
        # Empaquetar canvas y scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Configurar scrollbar para el canvas
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Permitir scrolling con la rueda del ratón
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
    
    def on_canvas_resize(self, event):
        """Ajusta el ancho del contenedor cuando el canvas cambia de tamaño."""
        width = event.width - 5  # 5 píxeles de margen
        self.canvas.itemconfig(self.canvas_window, width=width)
    
    def on_mousewheel(self, event):
        """Permite desplazamiento con la rueda del ratón."""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def abrir_formulario_nueva(self):
        """Abre el formulario para crear una nueva actividad."""
        # Crear ventana de diálogo
        dialog = tk.Toplevel(self)
        dialog.title("Nueva Actividad")
        dialog.geometry("600x500")
        dialog.grab_set()  # Modal
        
        # Centrar ventana
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Crear formulario
        form = FormularioActividad(dialog)
        
        # Sobreescribir método guardar para cerrar diálogo
        original_guardar = form.guardar_actividad
        
        def guardar_y_cerrar():
            result = original_guardar()
            if result:  # Si guardó correctamente
                self.cargar_actividades()  # Refrescar lista
                dialog.destroy()
            
        form.guardar_actividad = guardar_y_cerrar
    
    def abrir_formulario_editar(self, actividad_id):
        """Abre el formulario para editar una actividad existente."""
        # Crear ventana de diálogo
        dialog = tk.Toplevel(self)
        dialog.title("Editar Actividad")
        dialog.geometry("600x500")
        dialog.grab_set()  # Modal
        
        # Centrar ventana
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Crear formulario con ID
        form = FormularioActividad(dialog, actividad_id)
        
        # Sobreescribir método guardar para cerrar diálogo
        original_guardar = form.guardar_actividad
        
        def guardar_y_cerrar():
            result = original_guardar()
            if result:  # Si guardó correctamente
                self.cargar_actividades()  # Refrescar lista
                dialog.destroy()
            
        form.guardar_actividad = guardar_y_cerrar
    
    def crear_tabs(self):
        """Crea el sistema de pestañas horizontales estilo Bootstrap."""
        # Estilos para tabs (botones planos)
        tabs = [
            {"id": "todas", "texto": "Todas las Actividades"},
            {"id": "proximas", "texto": "Próximas"},
            {"id": "pasadas", "texto": "Pasadas"}
        ]
        
        # Crear los botones de navegación tipo tabs
        self.tab_buttons = {}
        for i, tab in enumerate(tabs):
            btn = ttk.Button(
                self.tabs_frame,
                text=tab["texto"],
                style="Tab.TButton",  # Estilo especial para tabs
                command=lambda t=tab["id"]: self.cambiar_vista(t)
            )
            btn.pack(side="left", padx=(0 if i > 0 else 0, 10))
            self.tab_buttons[tab["id"]] = btn
        
        # Activar el tab inicial
        self.actualizar_tab_activo("todas")
    
    def cambiar_vista(self, vista):
        """Cambia entre las diferentes vistas de actividades."""
        # Guardar vista actual
        self.vista_actual = vista
        
        # Actualizar estilo de tabs
        self.actualizar_tab_activo(vista)
        
        # Cargar actividades según filtro
        self.cargar_actividades()
    
    def actualizar_tab_activo(self, vista_activa):
        """Actualiza los estilos visuales de los tabs según el tab activo."""
        # Resetear todos los tabs a estilo normal
        for tab_id, button in self.tab_buttons.items():
            if tab_id == vista_activa:
                button.configure(style="Tab.Active.TButton")
            else:
                button.configure(style="Tab.TButton")
    
    def cargar_actividades(self):
        """Carga las actividades desde la base de datos y crea las tarjetas."""
        # Limpiar las tarjetas existentes
        for frame in self.frames_tarjetas:
            frame.destroy()
            
        self.tarjetas = []
        self.frames_tarjetas = []
        
        # Obtener actividades según la vista seleccionada
        if self.vista_actual == "todas":
            self.actividades = self.db.obtener_todas_actividades()
        elif self.vista_actual == "proximas":
            # Filtrar actividades con fecha >= hoy
            todas = self.db.obtener_todas_actividades()
            hoy = date.today().strftime("%Y-%m-%d")
            self.actividades = [act for act in todas if act['fecha'] >= hoy]
        elif self.vista_actual == "pasadas":
            # Filtrar actividades con fecha < hoy
            todas = self.db.obtener_todas_actividades()
            hoy = date.today().strftime("%Y-%m-%d")
            self.actividades = [act for act in todas if act['fecha'] < hoy]
        
        # Si no hay actividades
        if not self.actividades:
            mensaje = ttk.Label(
                self.contenedor_tarjetas,
                text=f"No hay actividades {self.obtener_texto_vista()}",
                font=("Segoe UI", 12),
                padding=20
            )
            mensaje.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
            self.lbl_contador.config(text="0 actividades encontradas")
            return
            
        # Actualizar contador
        self.lbl_contador.config(text=f"{len(self.actividades)} actividades {self.obtener_texto_vista()}")
        
        # Crear tarjetas para cada actividad
        # Usaremos un layout en grid con 2 columnas
        self.contenedor_tarjetas.columnconfigure(0, weight=1)
        self.contenedor_tarjetas.columnconfigure(1, weight=1)
        
        # Posición inicial en grid
        row, col = 0, 0
        
        for actividad in self.actividades:
            # Crear tarjeta
            self.crear_tarjeta(actividad, row, col)
            
            # Calcular siguiente posición
            # Si era columna 0, pasa a columna 1
            # Si era columna 1, pasa a columna 0 y nueva fila
            if col == 0:
                col = 1
            else:
                col = 0
                row += 1
    
    def obtener_texto_vista(self):
        """Devuelve un texto descriptivo según la vista actual."""
        if self.vista_actual == "todas":
            return "registradas"
        elif self.vista_actual == "proximas":
            return "próximas"
        elif self.vista_actual == "pasadas":
            return "pasadas"
        return ""
    
    def crear_tarjeta(self, actividad, row, col):
        """Crea una tarjeta visual para una actividad."""
        # Frame principal de la tarjeta con efecto de elevación
        card_frame = ttk.Frame(
            self.contenedor_tarjetas,
            style="Card.TFrame",
            padding=0
        )
        card_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        # Añadir borde sutil usando un frame interno con padding
        inner_frame = ttk.Frame(
            card_frame,
            style="Card.Bordered.TFrame",
            padding=0
        )
        inner_frame.pack(fill="both", expand=True)
        
        # Panel del encabezado con el título
        header_frame = ttk.Frame(inner_frame)
        header_frame.pack(fill="x", expand=False, padx=15, pady=(15, 5))
        
        # Título de la tarjeta
        title_label = ttk.Label(
            header_frame,
            text=actividad['nombre'],
            style="Subtitle.TLabel",
            wraplength=300
        )
        title_label.pack(side="left", anchor="w")
        
        # Panel de contenido
        content_frame = ttk.Frame(inner_frame, padding=(15, 5, 15, 10))
        content_frame.pack(fill="both", expand=True)
        
        # Información de fecha
        fecha_frame = ttk.Frame(content_frame)
        fecha_frame.pack(fill="x", expand=False, pady=5)
        
        # Formato de fecha más legible
        try:
            fecha_obj = datetime.strptime(actividad['fecha'], "%Y-%m-%d")
            fecha_formateada = fecha_obj.strftime("%d de %B de %Y")
        except:
            fecha_formateada = actividad['fecha']
        
        ttk.Label(
            fecha_frame,
            text="Fecha:",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")
        
        ttk.Label(
            fecha_frame,
            text=fecha_formateada,
            padding=(5, 0, 0, 0)
        ).pack(side="left")
        
        # Descripción de la actividad (truncada)
        desc_frame = ttk.Frame(content_frame)
        desc_frame.pack(fill="both", expand=True, pady=5)
        
        ttk.Label(
            desc_frame,
            text="Descripción:",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")
        
        # Limitar descripción a 3 líneas
        descripcion = actividad['descripcion']
        if descripcion and len(descripcion) > 100:
            descripcion = descripcion[:100] + "..."
        
        desc_label = ttk.Label(
            desc_frame,
            text=descripcion if descripcion else "Sin descripción",
            wraplength=300,
            padding=(0, 5)
        )
        desc_label.pack(fill="both", expand=True, anchor="nw")
        
        # Panel de acciones en la parte inferior
        actions_frame = ttk.Frame(inner_frame)
        actions_frame.pack(fill="x", padx=15, pady=10)
        
        # ID de la actividad (informativo)
        id_label = ttk.Label(
            actions_frame,
            text=f"ID: {actividad['id']}",
            font=("Segoe UI", 9),
        )
        id_label.pack(side="left")
        
        # Botones de acción con iconos
        btn_editar = boton_editar(
            actions_frame,
            texto="Editar",
            command=lambda id=actividad['id']: self.abrir_formulario_editar(id)
        )
        btn_editar.pack(side="right", padx=(5, 0))
        
        btn_ver_asistencias = crear_boton_con_icono(
            actions_frame,
            "Ver Asistencias",
            "personas",
            command=None,  # Aquí irá la función para ver asistencias
            bootstyle="secondary"
        )
        btn_ver_asistencias.pack(side="right", padx=(0, 5))
        
        # Guardar referencia a la tarjeta
        self.frames_tarjetas.append(card_frame)
        self.tarjetas.append({
            'id': actividad['id'],
            'frame': card_frame,
            'inner_frame': inner_frame
        })
        
        # Añadir efecto de hover (cambio de color al pasar el ratón)
        def on_enter(e):
            inner_frame.configure(style="Card.Bordered.TFrame")
            
        def on_leave(e):
            inner_frame.configure(style="Card.Bordered.TFrame")
            
        inner_frame.bind("<Enter>", on_enter)
        inner_frame.bind("<Leave>", on_leave)

# Código de ejemplo para probar el componente
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Sistema de Actividades")
    root.geometry("1000x700")
    
    # Aplicar estilo ttk
    style = ttk.Style()
    style.theme_use("clam")  # Usar un tema base limpio
    
    # Configurar estilos para las tarjetas
    style.configure("Card.TFrame", 
                  relief="flat",
                  borderwidth=0,
                  padding=15)
                  
    style.configure("Card.Bordered.TFrame", 
                  relief="solid",
                  borderwidth=1,
                  padding=15)
                  
    style.configure("CardContainer.TFrame")
    
    # Crear componente
    lista = ListaActividadesUI(root)
    
    # Iniciar loop
    root.mainloop()
