import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB

class DetalleRemodelacion(ttk.Frame):
    """Vista detallada de una remodelación con sus gastos asociados."""
    
    def __init__(self, parent, remodelacion_id, callback=None):
        super().__init__(parent, padding=20)
        self.parent = parent
        self.db = GestorDB()
        self.remodelacion_id = remodelacion_id
        self.callback = callback
        
        # Configurar el tamaño de la ventana
        parent.geometry("700x600")
        parent.resizable(True, True)
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Cargar datos y crear widgets
        self.cargar_datos()
        self.crear_widgets()
    
    def cargar_datos(self):
        """Carga los datos de la remodelación y sus gastos asociados"""
        try:
            # Consultar datos de la remodelación
            self.db.cursor.execute("SELECT * FROM remodelaciones WHERE id=?", (self.remodelacion_id,))
            self.remodelacion = self.db.cursor.fetchone()
            
            if not self.remodelacion:
                messagebox.showerror("Error", "No se encontró la remodelación especificada")
                self.parent.destroy()
                return
            
            # Consultar gastos asociados
            self.db.cursor.execute("""
                SELECT * FROM gastos_remodelacion 
                WHERE remodelacion_id=?
                ORDER BY fecha DESC
            """, (self.remodelacion_id,))
            
            self.gastos = self.db.cursor.fetchall()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
            self.parent.destroy()
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Título con el nombre de la remodelación
        ttk.Label(
            self, 
            text=self.remodelacion["titulo"], 
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        # Estado de la remodelación (con color)
        estado_frame = ttk.Frame(self)
        estado_frame.pack(fill="x", expand=False, pady=(0, 15))
        
        ttk.Label(
            estado_frame,
            text=f"Estado: ",
            font=("Segoe UI", 10)
        ).pack(side="left")
        
        estado_label = ttk.Label(
            estado_frame,
            text=self.remodelacion["estado"],
            font=("Segoe UI", 10, "bold")
        )
        estado_label.pack(side="left")
        
        # Color según estado
        if self.remodelacion["estado"] == "Planificado":
            estado_label.config(foreground="#0d6efd")  # Azul
        elif self.remodelacion["estado"] == "En proceso":
            estado_label.config(foreground="#fd7e14")  # Naranja
        elif self.remodelacion["estado"] == "Completado":
            estado_label.config(foreground="#198754")  # Verde
        elif self.remodelacion["estado"] == "Cancelado":
            estado_label.config(foreground="#dc3545")  # Rojo
        
        # Notebook para pestañas (Información general y Gastos)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, pady=(0, 15))
        
        # Pestaña: Información general
        self.tab_info = ttk.Frame(self.notebook, padding=15)
        self.notebook.add(self.tab_info, text="  Información General  ")
        
        # Pestaña: Gastos
        self.tab_gastos = ttk.Frame(self.notebook, padding=15)
        self.notebook.add(self.tab_gastos, text="  Gastos Asociados  ")
        
        # Llenar cada pestaña
        self.crear_tab_info()
        self.crear_tab_gastos()
        
        # Botones inferiores
        botones_frame = ttk.Frame(self)
        botones_frame.pack(fill="x", expand=False, pady=(15, 0))
        
        # Botón cerrar
        ttk.Button(
            botones_frame,
            text="Cerrar",
            style="secondary.TButton",
            command=self.parent.destroy
        ).pack(side="right", padx=5)
        
        # Botón editar
        ttk.Button(
            botones_frame,
            text="Editar",
            style="warning.TButton",
            command=self.editar
        ).pack(side="right", padx=5)
    
    def crear_tab_info(self):
        """Crea el contenido de la pestaña de información general"""
        # Grid para información básica
        info_grid = ttk.Frame(self.tab_info)
        info_grid.pack(fill="x", expand=False, pady=(0, 15))
        
        # Función para añadir campos a la grid
        def add_field(row, label, value, bold=False):
            ttk.Label(
                info_grid,
                text=f"{label}:",
                font=("Segoe UI", 10, "bold" if bold else ""),
                width=15,
                anchor="e"
            ).grid(row=row, column=0, sticky="e", padx=(0, 10), pady=5)
            
            valor_text = str(value) if value is not None else "No especificado"
            ttk.Label(
                info_grid,
                text=valor_text,
                font=("Segoe UI", 10)
            ).grid(row=row, column=1, sticky="w", padx=5, pady=5)
        
        # Campos principales
        add_field(0, "Área", self.remodelacion["area"], True)
        add_field(1, "Fecha inicio", self.remodelacion["fecha_inicio"])
        add_field(2, "Fecha fin", self.remodelacion["fecha_fin"] or "No finalizada")
        add_field(3, "Presupuesto", f"${self.remodelacion['presupuesto']:,.2f}" if self.remodelacion["presupuesto"] else "No especificado")
        add_field(4, "Responsable", self.remodelacion["responsable"] or "No asignado")
        
        # Descripción
        ttk.Label(
            self.tab_info,
            text="Descripción:",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(10, 5))
        
        desc_frame = ttk.Frame(self.tab_info)
        desc_frame.pack(fill="x", expand=False, pady=(0, 15))
        
        desc_text = tk.Text(desc_frame, height=6, width=50, wrap="word")
        desc_text.pack(side="left", fill="both", expand=True)
        desc_text.insert("1.0", self.remodelacion["descripcion"] or "Sin descripción disponible")
        desc_text.config(state="disabled")
        
        # Scrollbar para descripción
        desc_scroll = ttk.Scrollbar(desc_frame, orient="vertical", command=desc_text.yview)
        desc_scroll.pack(side="right", fill="y")
        desc_text.config(yscrollcommand=desc_scroll.set)
        
        # Notas
        ttk.Label(
            self.tab_info,
            text="Notas adicionales:",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(10, 5))
        
        notas_frame = ttk.Frame(self.tab_info)
        notas_frame.pack(fill="both", expand=True)
        
        notas_text = tk.Text(notas_frame, height=4, width=50, wrap="word")
        notas_text.pack(side="left", fill="both", expand=True)
        notas_text.insert("1.0", self.remodelacion["notas"] or "Sin notas adicionales")
        notas_text.config(state="disabled")
        
        # Scrollbar para notas
        notas_scroll = ttk.Scrollbar(notas_frame, orient="vertical", command=notas_text.yview)
        notas_scroll.pack(side="right", fill="y")
        notas_text.config(yscrollcommand=notas_scroll.set)
    
    def crear_tab_gastos(self):
        """Crea el contenido de la pestaña de gastos"""
        # Barra superior con título y botón
        top_frame = ttk.Frame(self.tab_gastos)
        top_frame.pack(fill="x", expand=False, pady=(0, 10))
        
        # Título
        ttk.Label(
            top_frame,
            text="Gastos asociados a esta remodelación",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left")
        
        # Botón nuevo gasto
        ttk.Button(
            top_frame,
            text="+ Nuevo Gasto",
            style="success.TButton",
            command=self.nuevo_gasto
        ).pack(side="right")
        
        # Tabla de gastos
        tabla_frame = ttk.Frame(self.tab_gastos)
        tabla_frame.pack(fill="both", expand=True)
        
        # Tabla
        columnas = ("id", "concepto", "monto", "fecha", "proveedor")
        
        self.tabla_gastos = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=8)
        self.tabla_gastos.heading("id", text="ID")
        self.tabla_gastos.heading("concepto", text="Concepto")
        self.tabla_gastos.heading("monto", text="Monto")
        self.tabla_gastos.heading("fecha", text="Fecha")
        self.tabla_gastos.heading("proveedor", text="Proveedor")
        
        self.tabla_gastos.column("id", width=50, anchor="center")
        self.tabla_gastos.column("concepto", width=200)
        self.tabla_gastos.column("monto", width=100, anchor="e")
        self.tabla_gastos.column("fecha", width=100, anchor="center")
        self.tabla_gastos.column("proveedor", width=150)
        
        self.tabla_gastos.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tabla_gastos.yview)
        scrollbar.pack(side="right", fill="y")
        self.tabla_gastos.configure(yscrollcommand=scrollbar.set)
        
        # Cargar datos en la tabla
        self.cargar_gastos()
        
        # Botones de acción
        acciones_frame = ttk.Frame(self.tab_gastos)
        acciones_frame.pack(fill="x", expand=False, pady=(10, 0))
        
        # Total de gastos
        total = self.calcular_total_gastos()
        
        ttk.Label(
            acciones_frame,
            text=f"Total gastos: ${total:,.2f}",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")
        
        # Botones
        ttk.Button(
            acciones_frame,
            text="Eliminar Gasto",
            style="danger.TButton",
            command=self.eliminar_gasto
        ).pack(side="right")
        
        ttk.Button(
            acciones_frame,
            text="Editar Gasto",
            style="warning.TButton",
            command=self.editar_gasto
        ).pack(side="right", padx=5)
    
    def cargar_gastos(self):
        """Carga los gastos en la tabla"""
        # Limpiar tabla
        for item in self.tabla_gastos.get_children():
            self.tabla_gastos.delete(item)
        
        # Cargar datos
        for gasto in self.gastos:
            # Formatear el monto como moneda
            monto = f"${gasto['monto']:,.2f}"
            
            self.tabla_gastos.insert("", "end", values=(
                gasto["id"],
                gasto["concepto"],
                monto,
                gasto["fecha"],
                gasto["proveedor"] or "No especificado"
            ))
    
    def calcular_total_gastos(self):
        """Calcula la suma total de los gastos"""
        total = sum(gasto["monto"] for gasto in self.gastos if gasto["monto"] is not None)
        return total
    
    def nuevo_gasto(self):
        """Abre el formulario para registrar un nuevo gasto"""
        # Implementar en una próxima fase
        messagebox.showinfo("Información", "Función de registro de gastos en desarrollo")
    
    def editar_gasto(self):
        """Edita el gasto seleccionado"""
        # Implementar en una próxima fase
        messagebox.showinfo("Información", "Función de edición de gastos en desarrollo")
    
    def eliminar_gasto(self):
        """Elimina el gasto seleccionado"""
        # Implementar en una próxima fase
        messagebox.showinfo("Información", "Función de eliminación de gastos en desarrollo")
    
    def editar(self):
        """Abre el formulario para editar la remodelación"""
        # Importamos aquí para evitar dependencias circulares
        from formulario_remodelacion import FormularioRemodelacion
        
        # Cerrar ventana actual
        self.parent.destroy()
        
        # Abrir formulario de edición en una nueva ventana
        editar_win = ttk.Toplevel(None)
        editar_win.title(f"Editar Remodelación")
        
        # Formulario
        FormularioRemodelacion(editar_win, self.remodelacion_id, self.callback)
        
        # Centrar ventana
        editar_win.update_idletasks()
        ancho = editar_win.winfo_width()
        alto = editar_win.winfo_height()
        x = (editar_win.winfo_screenwidth() // 2) - (ancho // 2)
        y = (editar_win.winfo_screenheight() // 2) - (alto // 2)
        editar_win.geometry(f'{ancho}x{alto}+{x}+{y}')
