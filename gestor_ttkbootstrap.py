import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.scrolled import ScrolledFrame
import datetime
from PIL import Image, ImageTk
import io
import base64

class GestorActividades(ttk.Window):
    """Aplicación para gestionar actividades del Conjunto Residencial Mirador del Este"""
    
    def __init__(self):
        super().__init__(themename="cosmo")
        
        # Configuración básica de la ventana
        self.title("Gestor de Actividades - Mirador del Este")
        self.geometry("1000x700")
        self.iconphoto(False, ImageTk.PhotoImage(Image.new("RGB", (1, 1), color="#0d6efd")))
        
        # Datos de muestra
        self.actividades = [
            {
                "id": 1,
                "nombre": "Reunión de Consejo",
                "fecha": datetime.datetime(2025, 7, 5, 18, 0),
                "descripcion": "Reunión ordinaria del consejo para discutir el presupuesto anual y las nuevas propuestas de mejora del conjunto.",
                "estado": "proxima"
            },
            {
                "id": 2,
                "nombre": "Mantenimiento de Áreas Verdes",
                "fecha": datetime.datetime(2025, 7, 12, 9, 0),
                "descripcion": "Jornada de mantenimiento y limpieza de jardines y áreas comunes.",
                "estado": "proxima"
            },
            {
                "id": 3,
                "nombre": "Asamblea General",
                "fecha": datetime.datetime(2025, 6, 15, 19, 0),
                "descripcion": "Asamblea general ordinaria de copropietarios para presentación de informes y elección de nuevo consejo.",
                "estado": "pasada"
            },
            {
                "id": 4,
                "nombre": "Actividad Recreativa",
                "fecha": datetime.datetime(2025, 6, 25, 16, 0),
                "descripcion": "Actividad recreativa para niños en áreas comunes con juegos inflables y refrigerios.",
                "estado": "pasada"
            },
            {
                "id": 5,
                "nombre": "Mantenimiento Eléctrico",
                "fecha": datetime.datetime(2025, 7, 18, 10, 0),
                "descripcion": "Mantenimiento preventivo del sistema eléctrico de las áreas comunes.",
                "estado": "proxima"
            }
        ]
        
        # Crear componentes de la interfaz
        self.crear_componentes()
    
    def crear_componentes(self):
        """Crea todos los componentes de la interfaz"""
        # Configuración del layout principal
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        # Cabecera
        self.crear_cabecera()
        
        # Barra de estado (crear primero para que status_label exista)
        self.crear_barra_estado()
        
        # Notebook (pestañas)
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Crear pestañas
        self.crear_tab_actividades()
        self.crear_tab_asistencias()
        self.crear_tab_reportes()
    
    def crear_cabecera(self):
        """Crea la cabecera de la aplicación"""
        header_frame = ttk.Frame(self, bootstyle="primary")
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header_frame.columnconfigure(1, weight=1)
        
        # Logo o ícono
        logo_label = ttk.Label(
            header_frame, 
            text="ME",
            font=("Segoe UI", 18, "bold"),
            bootstyle="inverse-primary",
            width=3
        )
        logo_label.grid(row=0, column=0, padx=10, pady=10)
        
        # Título
        titulo = ttk.Label(
            header_frame, 
            text="Gestor de Actividades | Conjunto Residencial Mirador del Este",
            font=("Segoe UI", 16),
            bootstyle="inverse-primary"
        )
        titulo.grid(row=0, column=1, padx=10, pady=10, sticky="w")
    
    def crear_tab_actividades(self):
        """Crea la pestaña de actividades"""
        tab_actividades = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_actividades, text=" Actividades ")
        
        tab_actividades.columnconfigure(0, weight=1)
        tab_actividades.rowconfigure(1, weight=1)
        
        # Toolbar de actividades
        toolbar = ttk.Frame(tab_actividades)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        toolbar.columnconfigure(0, weight=1)
        
        # Filtros (botones de tipo tab)
        btn_frame = ttk.Frame(toolbar)
        btn_frame.grid(row=0, column=0, sticky="w")
        
        self.btn_todas = ttk.Button(
            btn_frame, 
            text="Todas",
            bootstyle="primary-outline",
            command=lambda: self.cambiar_filtro("todas")
        )
        self.btn_todas.pack(side="left", padx=(0, 5))
        
        self.btn_proximas = ttk.Button(
            btn_frame, 
            text="Próximas",
            bootstyle="primary-outline",
            command=lambda: self.cambiar_filtro("proximas")
        )
        self.btn_proximas.pack(side="left", padx=5)
        
        self.btn_pasadas = ttk.Button(
            btn_frame, 
            text="Pasadas",
            bootstyle="primary-outline",
            command=lambda: self.cambiar_filtro("pasadas")
        )
        self.btn_pasadas.pack(side="left", padx=5)
        
        # Botón para agregar nuevas actividades
        btn_nueva = ttk.Button(
            toolbar, 
            text="Nueva Actividad", 
            bootstyle="success",
            command=self.nueva_actividad
        )
        btn_nueva.grid(row=0, column=1, sticky="e")
        
        # Área de tarjetas con scroll
        self.area_tarjetas = ScrolledFrame(tab_actividades, autohide=True)
        self.area_tarjetas.grid(row=1, column=0, sticky="nsew")
        
        # Cargar actividades iniciales
        self.filtro_actual = "todas"
        self.btn_todas.configure(bootstyle="primary")  # Activar botón por defecto
        self.cargar_actividades()
    
    def crear_tab_asistencias(self):
        """Crea la pestaña de registro de asistencias"""
        tab_asistencias = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_asistencias, text=" Registro de Asistencias ")
        
        tab_asistencias.columnconfigure(0, weight=1)
        tab_asistencias.rowconfigure(1, weight=1)
        
        # Encabezado
        ttk.Label(
            tab_asistencias, 
            text="Registro de Asistencias",
            font=("Segoe UI", 16)
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Contenido de ejemplo para la pestaña
        contenido_frame = ttk.Frame(tab_asistencias, bootstyle="default")
        contenido_frame.grid(row=1, column=0, sticky="nsew")
        
        ttk.Label(
            contenido_frame, 
            text="Esta sección permite registrar y gestionar la asistencia de los residentes a las actividades.",
            wraplength=800
        ).pack(padx=20, pady=20)
    
    def crear_tab_reportes(self):
        """Crea la pestaña de reportes"""
        tab_reportes = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_reportes, text=" Reportes ")
        
        tab_reportes.columnconfigure(0, weight=1)
        tab_reportes.rowconfigure(1, weight=1)
        
        # Encabezado
        ttk.Label(
            tab_reportes, 
            text="Reportes y Estadísticas",
            font=("Segoe UI", 16)
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Contenido de ejemplo para la pestaña
        contenido_frame = ttk.Frame(tab_reportes, bootstyle="default")
        contenido_frame.grid(row=1, column=0, sticky="nsew")
        
        ttk.Label(
            contenido_frame, 
            text="Esta sección permite generar reportes de asistencia y estadísticas por actividad.",
            wraplength=800
        ).pack(padx=20, pady=20)
    
    def crear_barra_estado(self):
        """Crea la barra de estado en la parte inferior"""
        status_frame = ttk.Frame(self, bootstyle="secondary")
        status_frame.grid(row=2, column=0, sticky="ew")
        status_frame.columnconfigure(0, weight=1)
        
        # Status actual
        self.status_label = ttk.Label(
            status_frame,
            text=f"Total actividades: {len(self.actividades)} | Fecha: {datetime.date.today().strftime('%d/%m/%Y')}",
            bootstyle="inverse-secondary",
            padding=5
        )
        self.status_label.grid(row=0, column=0, sticky="w")
    
    def cambiar_filtro(self, filtro):
        """Cambia el filtro de actividades actual"""
        self.filtro_actual = filtro
        
        # Actualizar estado visual de los botones
        self.btn_todas.configure(bootstyle="primary-outline")
        self.btn_proximas.configure(bootstyle="primary-outline")
        self.btn_pasadas.configure(bootstyle="primary-outline")
        
        if filtro == "todas":
            self.btn_todas.configure(bootstyle="primary")
        elif filtro == "proximas":
            self.btn_proximas.configure(bootstyle="primary")
        elif filtro == "pasadas":
            self.btn_pasadas.configure(bootstyle="primary")
        
        # Recargar actividades
        self.cargar_actividades()
    
    def cargar_actividades(self):
        """Carga las actividades según el filtro seleccionado"""
        # Limpiar las tarjetas existentes
        for widget in self.area_tarjetas.winfo_children():
            widget.destroy()
        
        # Filtrar actividades
        actividades_filtradas = []
        if self.filtro_actual == "todas":
            actividades_filtradas = self.actividades
        elif self.filtro_actual == "proximas":
            actividades_filtradas = [a for a in self.actividades if a["estado"] == "proxima"]
        elif self.filtro_actual == "pasadas":
            actividades_filtradas = [a for a in self.actividades if a["estado"] == "pasada"]
        
        # Crear tarjetas para las actividades filtradas
        for actividad in actividades_filtradas:
            self.crear_tarjeta_actividad(actividad)
        
        # Actualizar contador en barra de estado
        self.status_label.configure(
            text=f"Actividades mostradas: {len(actividades_filtradas)} de {len(self.actividades)} | "
                f"Fecha: {datetime.date.today().strftime('%d/%m/%Y')}"
        )
    
    def crear_tarjeta_actividad(self, actividad):
        """Crea una tarjeta visual para la actividad"""
        # Contenedor de tarjeta con estilo de elevación
        card_frame = ttk.Frame(self.area_tarjetas, bootstyle="default")
        card_frame.pack(fill="x", padx=5, pady=5, ipadx=5, ipady=5)
        
        # Color de borde dependiendo del estado
        if actividad["estado"] == "proxima":
            card_frame.configure(bootstyle="primary-borderless")
        else:
            card_frame.configure(bootstyle="secondary-borderless")
        
        # Contenido de la tarjeta
        content_frame = ttk.Frame(card_frame)
        content_frame.pack(fill="x", padx=10, pady=10)
        content_frame.columnconfigure(1, weight=1)
        
        # Título y fecha
        header_frame = ttk.Frame(content_frame)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        header_frame.columnconfigure(0, weight=1)
        
        nombre_label = ttk.Label(
            header_frame, 
            text=actividad["nombre"],
            font=("Segoe UI", 14, "bold")
        )
        nombre_label.grid(row=0, column=0, sticky="w")
        
        # Etiqueta de fecha formateada
        fecha_str = actividad["fecha"].strftime("%d/%m/%Y %H:%M")
        fecha_label = ttk.Label(
            header_frame, 
            text=fecha_str,
            bootstyle="secondary"
        )
        fecha_label.grid(row=0, column=1, sticky="e")
        
        # Descripción
        desc_frame = ttk.Frame(content_frame)
        desc_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        
        desc_text = ttk.Text(
            desc_frame,
            height=3,
            width=70,
            font=("Segoe UI", 10),
            wrap="word"
        )
        desc_text.insert("1.0", actividad["descripcion"])
        desc_text.configure(state="disabled")
        desc_text.pack(fill="both")
        
        # Acciones
        actions_frame = ttk.Frame(content_frame)
        actions_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        actions_frame.columnconfigure(0, weight=1)
        
        # ID como etiqueta pequeña
        id_label = ttk.Label(
            actions_frame,
            text=f"ID: {actividad['id']}",
            bootstyle="secondary",
            font=("Segoe UI", 8)
        )
        id_label.grid(row=0, column=0, sticky="w")
        
        # Botones de acción
        btn_asistencia = ttk.Button(
            actions_frame,
            text="Asistencia",
            bootstyle="success",
            command=lambda: self.registrar_asistencia(actividad['id'])
        )
        btn_asistencia.grid(row=0, column=1, padx=(0, 5))
        
        btn_editar = ttk.Button(
            actions_frame,
            text="Editar",
            bootstyle="info",
            command=lambda: self.editar_actividad(actividad['id'])
        )
        btn_editar.grid(row=0, column=2, padx=5)
    
    def nueva_actividad(self):
        """Abre formulario para crear nueva actividad"""
        print("Abrir formulario de nueva actividad")
        # Aquí iría el código para abrir el formulario modal
    
    def editar_actividad(self, id_actividad):
        """Abre formulario para editar actividad"""
        print(f"Editar actividad con ID: {id_actividad}")
        # Aquí iría el código para abrir el formulario modal de edición
    
    def registrar_asistencia(self, id_actividad):
        """Abre modal para registrar asistencia"""
        print(f"Registrar asistencia para actividad con ID: {id_actividad}")
        # Aquí iría el código para mostrar el modal de registro de asistencia

if __name__ == "__main__":
    app = GestorActividades()
    app.mainloop()
