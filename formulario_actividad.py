import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime

from gestor_db import GestorDB
from header_widget import HeaderWidget
from iconos_bootstrap import crear_boton_con_icono, boton_guardar, boton_cancelar

class FormularioActividad(ttk.Frame):
    """Formulario para crear o editar una actividad."""
    
    def __init__(self, parent, actividad_id=None):
        """
        Inicializa el formulario.
        
        Args:
            parent: La ventana padre.
            actividad_id: ID de la actividad a editar. Si es None, se crea una nueva actividad.
        """
        super().__init__(parent, padding=15)
        self.parent = parent
        self.actividad_id = actividad_id
        self.db = GestorDB()
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Si es edición, cargar datos
        if self.actividad_id:
            self.cargar_datos_actividad()
    
    # Ya no necesitamos center_window porque ahora somos un Frame dentro de la ventana principal
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Encabezado personalizado
        header = HeaderWidget(
            self,
            "Gestión de Actividades",
            "icons/activities.png",
            bg_color="#0078D7"
        )
        header.pack(fill="x", expand=False)
        
        # Frame principal
        main_frame = ttk.Frame(self, padding="20 20 20 10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título no necesario porque ya tenemos el encabezado
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill="both", expand=True, padx=5, pady=10)
        
        # Crear un frame para el formulario con separación adecuada
        form_frame = ttk.Frame(content_frame, style="Card.TFrame")
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Crear un grid con spacing adecuado
        form_frame.columnconfigure(1, weight=1)  # La columna de campos crece
        
        # Campo: Nombre de la actividad
        ttk.Label(form_frame, text="Nombre de la actividad:").grid(
            row=0, column=0, sticky="w", pady=10, padx=(0, 10))
        
        self.nombre_var = tk.StringVar()
        nombre_entry = ttk.Entry(form_frame, textvariable=self.nombre_var, width=40)
        nombre_entry.grid(row=0, column=1, sticky="ew", pady=10)
        nombre_entry.focus_set()  # El primer campo recibe el foco al abrir
        
        # Campo: Fecha
        ttk.Label(form_frame, text="Fecha:").grid(
            row=1, column=0, sticky="w", pady=10, padx=(0, 10))
        
        # Frame para fecha con selector personalizado
        fecha_frame = ttk.Frame(form_frame)
        fecha_frame.grid(row=1, column=1, sticky="w", pady=10)
        
        self.fecha_var = tk.StringVar(value=datetime.date.today().strftime("%Y-%m-%d"))
        fecha_entry = ttk.Entry(fecha_frame, textvariable=self.fecha_var, width=12, state="readonly")
        fecha_entry.pack(side="left", padx=(0, 5))
        
        fecha_btn = ttk.Button(
            fecha_frame,
            text="📅",
            style="secondary.TButton",
            width=2,
            command=self.mostrar_selector_fecha
        )
        fecha_btn.pack(side="left")
        
        # Campo: Descripción
        ttk.Label(form_frame, text="Descripción:").grid(
            row=2, column=0, sticky="nw", pady=10, padx=(0, 10))
        
        # Frame para el texto con barra de desplazamiento
        desc_frame = ttk.Frame(form_frame)
        desc_frame.grid(row=2, column=1, sticky="ew", pady=10)
        
        self.descripcion_text = tk.Text(desc_frame, width=38, height=5, font=("Segoe UI", 10))
        self.descripcion_text.pack(side="left", fill="both", expand=True)
        
        # Barra de desplazamiento para el campo de descripción
        scrollbar = ttk.Scrollbar(desc_frame, command=self.descripcion_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.descripcion_text.config(yscrollcommand=scrollbar.set)
        
        # Campo: Responsable
        ttk.Label(form_frame, text="Responsable:").grid(
            row=3, column=0, sticky="w", pady=10, padx=(0, 10))
        
        self.responsable_var = tk.StringVar()
        responsable_entry = ttk.Entry(form_frame, textvariable=self.responsable_var, width=40)
        responsable_entry.grid(row=3, column=1, sticky="ew", pady=10)
        
        # Campo: Participantes esperados
        ttk.Label(form_frame, text="Participantes esperados:").grid(
            row=4, column=0, sticky="w", pady=10, padx=(0, 10))
        
        self.participantes_var = tk.StringVar()
        vcmd = (self.register(self.validar_entero), '%P')
        participantes_entry = ttk.Entry(form_frame, textvariable=self.participantes_var, width=10,
                                       validate="key", validatecommand=vcmd)
        participantes_entry.grid(row=4, column=1, sticky="w", pady=10)
        
        # Separador antes de los botones
        ttk.Separator(form_frame, orient="horizontal").grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=15)
        
        # Botones en parte inferior
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, sticky="e", pady=5)
        
        # Botón Cancelar con estilo ttk
        cancelar_btn = ttk.Button(
            btn_frame,
            text="Cancelar",
            style="Accent.TButton",
            command=self.cancelar
        )
        cancelar_btn.pack(side="right", padx=5)
        
        # Botón Guardar con estilo ttk
        guardar_btn = ttk.Button(
            btn_frame,
            text="Guardar",
            style="Primary.TButton",
            command=self.guardar_actividad
        )
        guardar_btn.pack(side="right", padx=5)
    
    def cargar_datos_actividad(self):
        """Carga los datos de la actividad si está en modo edición."""
        actividad = self.db.consultar_actividad(self.actividad_id)
        if actividad:
            self.nombre_var.set(actividad['nombre'])
            # Cargar fecha
            if actividad.get('fecha'):
                self.fecha_var.set(actividad['fecha'])
            
            self.descripcion_text.delete(1.0, tk.END)
            self.descripcion_text.insert(1.0, actividad['descripcion'] or "")
            
            # Cargar los campos nuevos
            self.responsable_var.set(actividad.get('responsable', "") or "")
            
            # Cargar participantes esperados si existe
            if actividad.get('participantes_esperados') is not None:
                self.participantes_var.set(str(actividad['participantes_esperados']))
            else:
                self.participantes_var.set("")
    
    def validar_formulario(self):
        """Valida que los campos obligatorios estén completos."""
        nombre = self.nombre_var.get().strip()
        
        if not nombre:
            messagebox.showerror("Error", "El nombre de la actividad es obligatorio")
            return False
        
        return True
    
    def validar_entero(self, value):
        """Valida que el texto ingresado sea un entero positivo o vacío"""
        if value == "":
            return True
        try:
            val = int(value)
            return val >= 0
        except ValueError:
            return False
            
    def cancelar(self):
        """Cierra el formulario sin guardar."""
        # Limpiar campos o cerrar ventana
        if hasattr(self.parent, 'destroy'):
            self.parent.destroy()
        else:  # Limpiar campos
            self.nombre_var.set("")
            self.fecha_var.set("")
            self.descripcion_text.delete("1.0", tk.END)
            self.responsable_var.set("")
            self.participantes_var.set("")
        messagebox.showinfo("Información", "Formulario limpiado")
    
    def guardar_actividad(self):
        """Guarda la información de la actividad en la base de datos."""
        try:
            # Obtener valores del formulario
            nombre = self.nombre_var.get().strip()
            fecha = self.fecha_var.get() if hasattr(self, 'fecha_var') else ""
            descripcion = self.descripcion_text.get("1.0", tk.END).strip()
            responsable = self.responsable_var.get().strip()
            
            # Convertir participantes a entero si hay valor
            participantes = None
            if self.participantes_var.get().strip():
                try:
                    participantes = int(self.participantes_var.get().strip())
                except ValueError:
                    pass
                    
            # Fecha de creación (solo para nuevos registros)
            fecha_creacion = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Validar datos
            if not nombre:
                messagebox.showerror("Error", "El nombre de la actividad es obligatorio")
                return
                
            if not fecha:
                messagebox.showerror("Error", "La fecha es obligatoria")
                return
            
            # Si estamos editando, actualizar registro existente
            if self.actividad_id:
                self.db.actualizar_actividad(
                    self.actividad_id, nombre, fecha, descripcion, 
                    responsable, participantes)
                messagebox.showinfo("Éxito", "Actividad actualizada correctamente")
            else:
                # Si es nuevo, insertar nuevo registro
                actividad_id = self.db.insertar_actividad(
                    nombre, fecha, descripcion, responsable, 
                    participantes, fecha_creacion)
                if actividad_id:
                    messagebox.showinfo("Éxito", "Actividad guardada correctamente")
                else:
                    messagebox.showerror("Error", "No se pudo guardar la actividad")
            
            # Limpiar formulario tras guardar exitosamente
            self.cancelar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar la actividad: {str(e)}")

    def mostrar_selector_fecha(self):
        """Muestra un diálogo para seleccionar fecha"""
        top = ttk.Toplevel(self)
        top.title("Seleccionar Fecha")
        top.geometry("300x250")
        top.resizable(False, False)
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top, padding=15)
        frame.pack(fill="both", expand=True)
        
        try:
            fecha_actual = datetime.datetime.strptime(self.fecha_var.get(), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            fecha_actual = datetime.date.today()

        dia_var = tk.StringVar(value=str(fecha_actual.day))
        mes_var = tk.StringVar(value=str(fecha_actual.month))
        anio_var = tk.StringVar(value=str(fecha_actual.year))
        
        ttk.Label(frame, text="Seleccione la fecha", font=("Segoe UI", 12, "bold")).pack(pady=(0, 15))
        
        date_frame = ttk.Frame(frame)
        date_frame.pack(fill="x", pady=10)
        
        # Día
        ttk.Label(date_frame, text="Día:").grid(row=0, column=0, padx=5, pady=5)
        dias = [str(i) for i in range(1, 32)]
        dia_combo = ttk.Combobox(date_frame, textvariable=dia_var, values=dias, width=5, state="readonly")
        dia_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Mes
        ttk.Label(date_frame, text="Mes:").grid(row=0, column=2, padx=5, pady=5)
        meses = [str(i) for i in range(1, 13)]
        mes_combo = ttk.Combobox(date_frame, textvariable=mes_var, values=meses, width=5, state="readonly")
        mes_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Año
        ttk.Label(date_frame, text="Año:").grid(row=0, column=4, padx=5, pady=5)
        anio_actual_val = datetime.date.today().year
        anios = [str(i) for i in range(anio_actual_val - 10, anio_actual_val + 11)]
        anio_combo = ttk.Combobox(date_frame, textvariable=anio_var, values=anios, width=6, state="readonly")
        anio_combo.grid(row=0, column=5, padx=5, pady=5)
        
        botones_frame = ttk.Frame(frame)
        botones_frame.pack(fill="x", pady=(20, 0))
        
        ttk.Button(botones_frame, text="Aceptar", style="success.TButton", command=lambda: self.aplicar_fecha(dia_var.get(), mes_var.get(), anio_var.get(), top)).pack(side="right", padx=5)
        ttk.Button(botones_frame, text="Cancelar", style="secondary.TButton", command=top.destroy).pack(side="right", padx=5)
        ttk.Button(botones_frame, text="Hoy", style="info.TButton", command=lambda: self.aplicar_fecha_hoy(top)).pack(side="left", padx=5)
        
        self.centrar_ventana(top)
    
    def aplicar_fecha(self, dia, mes, anio, ventana):
        """Aplica la fecha seleccionada"""
        try:
            fecha = datetime.date(int(anio), int(mes), int(dia))
            self.fecha_var.set(fecha.strftime("%Y-%m-%d"))
            ventana.destroy()
        except ValueError:
            messagebox.showerror("Error", "Fecha inválida. Por favor revise los valores.")
    
    def aplicar_fecha_hoy(self, ventana):
        """Establece la fecha actual"""
        fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
        self.fecha_var.set(fecha_hoy)
        ventana.destroy()
    
    def centrar_ventana(self, ventana):
        """Centra una ventana en la pantalla"""
        ventana.update_idletasks()
        ancho = ventana.winfo_width()
        alto = ventana.winfo_height()
        x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (ventana.winfo_screenheight() // 2) - (alto // 2)
        ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
            
    def limpiar_campos(self):
        """Limpia los campos del formulario."""
        self.nombre_var.set("")
        self.fecha_entry.set_date(datetime.datetime.now().date())
        self.descripcion_text.delete(1.0, tk.END)
        self.actividad_id = None


# Código de ejemplo para probar el formulario
if __name__ == "__main__":
    # Crear ventana principal
    root = tk.Tk()
    root.title("Sistema de Actividades")
    root.geometry("300x200")
    
    # Función para abrir el formulario
    def abrir_formulario():
        FormularioActividad(root)
    
    # Botón para abrir el formulario
    tk.Button(root, text="Nueva Actividad", command=abrir_formulario).pack(pady=50)
    
    # Iniciar loop
    root.mainloop()
