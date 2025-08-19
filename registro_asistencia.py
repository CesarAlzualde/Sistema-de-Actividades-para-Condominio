import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB
from header_widget import HeaderWidget
from iconos_bootstrap import crear_boton_con_icono, boton_guardar, boton_cancelar

class RegistroAsistenciaUI(ttk.Frame):
    """Interfaz para registrar la asistencia de residentes a actividades."""
    
    def __init__(self, parent):
        """
        Inicializa la interfaz de registro de asistencia.
        
        Args:
            parent: La ventana padre.
        """
        super().__init__(parent, padding=15)
        self.parent = parent
        self.db = GestorDB()
        
        # Variables
        self.actividades = []
        self.actividad_seleccionada = tk.StringVar()
        self.nombre_residente = tk.StringVar()
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Cargar actividades disponibles
        self.cargar_actividades()
    
    # Ya no necesitamos center_window porque ahora somos un Frame dentro de la ventana principal
    
    def crear_widgets(self):
        """Crea los widgets de la interfaz."""
        # Encabezado personalizado
        header = HeaderWidget(
            self,
            "Registro de Asistencia",
            "icons/attendance.png",
            bg_color="#E81123"  # Rojo acento
        )
        header.pack(fill="x", expand=False)
        
        # Frame principal ya no necesita el título
        main_frame = ttk.Frame(self, padding="20 20 20 10")
        main_frame.pack(fill="both", expand=True)
        
        # Crear un contenedor principal con grid
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill="both", expand=True)
        
        # Configurar columnas para mejor distribución
        content_frame.columnconfigure(0, weight=1) # Primera columna crece
        
        # Sección: Seleccionar actividad con estilo Card
        select_frame = ttk.LabelFrame(content_frame, text="Seleccionar actividad", padding=10)
        select_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        select_inner = ttk.Frame(select_frame)
        select_inner.pack(fill="x", expand=True)
        
        # Combobox para seleccionar actividad
        ttk.Label(select_inner, text="Actividad:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=10)
        
        self.actividad_combo = ttk.Combobox(
            select_inner, 
            textvariable=self.actividad_seleccionada,
            state="readonly",
            width=45
        )
        self.actividad_combo.grid(row=0, column=1, sticky="ew", pady=10)
        self.actividad_combo.bind("<<ComboboxSelected>>", self.actividad_seleccionada_evento)
        
        # Sección: Información de la actividad con estilo Card
        info_frame = ttk.LabelFrame(content_frame, text="Información de la actividad", padding=10)
        info_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Campos de información con mejor presentación
        info_inner = ttk.Frame(info_frame)
        info_inner.pack(fill="x", expand=True)
        
        # Etiquetas para mostrar fecha y descripción
        self.info_fecha = ttk.Label(info_inner, text="Fecha: No seleccionada")
        self.info_fecha.pack(anchor="w", pady=5)
        
        self.info_descripcion = ttk.Label(info_inner, text="Descripción: No disponible", wraplength=600, justify="left")
        self.info_descripcion.pack(anchor="w", pady=5)
        
        # Sección: Registrar asistencia con estilo Card
        asistencia_frame = ttk.LabelFrame(content_frame, text="Registrar asistencia", padding=10)
        asistencia_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Contenedor interno para formulario de registro
        form_frame = ttk.Frame(asistencia_frame)
        form_frame.pack(fill="x", expand=True)
        
        # Campo: Nombre del residente
        ttk.Label(form_frame, text="Nombre del residente:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=10)
        
        nombre_entry = ttk.Entry(form_frame, textvariable=self.nombre_residente, width=35)
        nombre_entry.grid(row=0, column=1, sticky="w", pady=10)
        
        # Contenedor para botones
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky="e", pady=10)
        
        # Botón registrar con estilo ttk
        registrar_btn = ttk.Button(
            btn_frame,
            text="Registrar Asistencia",
            style="Primary.TButton",
            command=self.registrar_asistencia
        )
        registrar_btn.pack(side="right")
        
        # Sección: Asistencias registradas con estilo Card
        lista_frame = ttk.LabelFrame(content_frame, text="Asistencias registradas", padding=10)
        lista_frame.pack(fill="both", expand=True, padx=0, pady=10)
        
        # Tabla de asistencias con mejores encabezados
        columnas = ("nombre", "fecha")
        
        self.tabla = ttk.Treeview(lista_frame, columns=columnas, show="headings", height=6)
        self.tabla.heading("nombre", text="Nombre del Residente")
        self.tabla.heading("fecha", text="Fecha de Registro")
        self.tabla.column("nombre", width=300)
        self.tabla.column("fecha", width=150)
        self.tabla.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tabla.yview)
        scrollbar.pack(side="right", fill="y")
        self.tabla.configure(yscrollcommand=scrollbar.set)
        
        # Botones inferiores
        botones_frame = ttk.Frame(main_frame)
        botones_frame.pack(fill="x", pady=10)
        
        # Crear botones con estilo Bootstrap
        guardar_btn = boton_guardar(
            botones_frame,
            texto="Guardar",
            command=self.registrar_asistencia
        )
        guardar_btn.pack(side="right", padx=5)
        
        cerrar_btn = boton_cancelar(
            botones_frame,
            texto="Cerrar",
            command=self.destroy
        )
        cerrar_btn.pack(side="right", padx=5)
    
    def cargar_actividades(self):
        """Carga las actividades disponibles desde la base de datos."""
        try:
            self.actividades = self.db.consultar_actividades()
            
            # Crear lista para el combobox: "ID - Nombre (Fecha)"
            opciones = []
            opciones_map = {}
            
            for actividad in self.actividades:
                texto = f"{actividad['id']} - {actividad['nombre']} ({actividad['fecha']})"
                opciones.append(texto)
                opciones_map[texto] = actividad['id']
            
            self.actividad_combo['values'] = opciones
            self.opciones_map = opciones_map
            
            if opciones:
                self.actividad_combo.current(0)
                self.actividad_seleccionada_evento(None)
            else:
                messagebox.showinfo("Información", "No hay actividades registradas en la base de datos.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar actividades: {str(e)}")
    
    def actividad_seleccionada_evento(self, event):
        """Maneja el evento de selección de actividad."""
        seleccion = self.actividad_seleccionada.get()
        if seleccion and seleccion in self.opciones_map:
            actividad_id = self.opciones_map[seleccion]
            actividad = self.db.consultar_actividad(actividad_id)
            
            if actividad:
                # Actualizar información
                self.info_fecha.config(text=f"Fecha: {actividad['fecha']}")
                self.info_descripcion.config(text=f"Descripción: {actividad['descripcion']}")
                
                # Cargar asistencias para esta actividad
                self.cargar_asistencias(actividad_id)
    
    def cargar_asistencias(self, actividad_id):
        """Carga las asistencias registradas para la actividad seleccionada."""
        try:
            # Limpiar tabla
            for item in self.tabla.get_children():
                self.tabla.delete(item)
            
            # Cargar asistencias
            asistencias = self.db.consultar_asistencias(actividad_id)
            
            for asistencia in asistencias:
                self.tabla.insert("", "end", values=(
                    asistencia['nombre_residente'],
                    asistencia['fecha_registro']
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar asistencias: {str(e)}")
    
    def validar_formulario(self):
        """Valida que los campos obligatorios estén completos."""
        seleccion = self.actividad_seleccionada.get()
        nombre = self.nombre_residente.get().strip()
        
        if not seleccion or seleccion not in self.opciones_map:
            messagebox.showerror("Error", "Debe seleccionar una actividad")
            return False
        
        if not nombre:
            messagebox.showerror("Error", "El nombre del residente es obligatorio")
            return False
        
        return True
    
    def registrar_asistencia(self):
        """Registra la asistencia en la base de datos."""
        if not self.validar_formulario():
            return
        
        try:
            seleccion = self.actividad_seleccionada.get()
            actividad_id = self.opciones_map[seleccion]
            nombre = self.nombre_residente.get().strip()
            
            # Registrar asistencia
            asistencia_id = self.db.insertar_asistencia(actividad_id, nombre)
            
            if asistencia_id:
                messagebox.showinfo("Éxito", "Asistencia registrada correctamente")
                
                # Limpiar campo nombre
                self.nombre_residente.set("")
                
                # Recargar asistencias
                self.cargar_asistencias(actividad_id)
            else:
                messagebox.showerror("Error", "No se pudo registrar la asistencia")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar asistencia: {str(e)}")


# Código de ejemplo para probar la interfaz
if __name__ == "__main__":
    # Crear ventana principal
    root = tk.Tk()
    root.title("Sistema de Actividades")
    root.geometry("300x200")
    
    # Función para abrir la interfaz
    def abrir_registro_asistencia():
        RegistroAsistenciaUI(root)
    
    # Botón para abrir la interfaz
    tk.Button(root, text="Registrar Asistencia", command=abrir_registro_asistencia).pack(pady=50)
    
    # Iniciar loop
    root.mainloop()
