import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB

class FormularioGasto(ttk.Frame):
    """Formulario para crear o editar un gasto de remodelación."""
    
    def __init__(self, parent, remodelacion_id, gasto_id=None, callback=None):
        super().__init__(parent, padding=20)
        self.parent = parent
        self.remodelacion_id = remodelacion_id
        self.gasto_id = gasto_id
        self.callback = callback
        self.db = GestorDB()
        
        # Configurar ventana
        self.parent.title("Registrar Gasto" if not gasto_id else "Editar Gasto")
        self.parent.geometry("500x500")
        self.parent.resizable(True, True)
        
        # Variables del formulario
        self.concepto_var = tk.StringVar()
        self.monto_var = tk.DoubleVar()
        self.fecha_var = tk.StringVar(value=datetime.date.today().strftime("%Y-%m-%d"))
        self.proveedor_var = tk.StringVar()
        self.factura_var = tk.StringVar()
        self.descripcion_var = tk.StringVar()
        
        # Cargar datos si es edición
        if self.gasto_id:
            self.cargar_datos()
        
        # Crear widgets
        self.crear_widgets()
        
        # Configurar frame
        self.pack(fill="both", expand=True)
    
    def cargar_datos(self):
        """Carga los datos del gasto si estamos en modo edición"""
        try:
            self.db.cursor.execute("""
                SELECT * FROM gastos_remodelacion WHERE id=?
            """, (self.gasto_id,))
            
            gasto = self.db.cursor.fetchone()
            
            if not gasto:
                messagebox.showerror("Error", "No se encontró el gasto especificado")
                self.parent.destroy()
                return
            
            # Cargar datos en las variables
            self.concepto_var.set(gasto["concepto"])
            self.monto_var.set(gasto["monto"])
            self.fecha_var.set(gasto["fecha"])
            self.proveedor_var.set(gasto["proveedor"] or "")
            self.factura_var.set(gasto["factura_referencia"] or "")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
            self.parent.destroy()
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Título
        ttk.Label(
            self, 
            text="Registro de Gasto de Remodelación", 
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", pady=(0, 20))
        
        # Grid para campos
        campos_frame = ttk.Frame(self)
        campos_frame.pack(fill="x", expand=False, pady=10)
        
        # Función para crear campos
        def add_field(row, label, widget, required=False):
            # Etiqueta
            label_text = f"{label}:" + (" *" if required else "")
            ttk.Label(
                campos_frame,
                text=label_text,
                width=15,
                anchor="e"
            ).grid(row=row, column=0, sticky="e", padx=(0, 10), pady=8)
            
            # Widget
            widget.grid(row=row, column=1, sticky="w", padx=5, pady=8)
        
        # Concepto (requerido)
        concepto_entry = ttk.Entry(campos_frame, textvariable=self.concepto_var, width=30)
        add_field(0, "Concepto", concepto_entry, True)
        
        # Monto (requerido)
        monto_entry = ttk.Entry(campos_frame, textvariable=self.monto_var, width=15)
        add_field(1, "Monto", monto_entry, True)
        
        # Fecha (requerida) - Usamos un Entry con botón para mostrar selector
        fecha_frame = ttk.Frame(campos_frame)
        fecha_entry = ttk.Entry(fecha_frame, textvariable=self.fecha_var, width=12)
        fecha_entry.pack(side="left", padx=(0, 5))
        
        fecha_btn = ttk.Button(
            fecha_frame,
            text="📅",
            style="secondary.TButton",
            width=2,
            command=self.mostrar_selector_fecha
        )
        fecha_btn.pack(side="left")
        add_field(2, "Fecha", fecha_frame, True)
        
        # Proveedor
        proveedor_entry = ttk.Entry(campos_frame, textvariable=self.proveedor_var, width=30)
        add_field(3, "Proveedor", proveedor_entry)
        
        # Número de factura
        factura_entry = ttk.Entry(campos_frame, textvariable=self.factura_var, width=20)
        add_field(4, "Factura", factura_entry)
        
        # Espacio adicional para mejor distribución de los campos
        ttk.Label(
            campos_frame,
            text="",
            width=15
        ).grid(row=5, column=0, sticky="w", padx=(0, 10), pady=8)
        
        # Etiqueta de campos requeridos
        ttk.Label(
            self,
            text="* Campos requeridos",
            font=("Segoe UI", 9, "italic")
        ).pack(anchor="w", pady=(10, 0))
        
        # Botones de acción
        botones_frame = ttk.Frame(self)
        botones_frame.pack(fill="x", pady=(20, 0))
        
        # Botón guardar
        ttk.Button(
            botones_frame,
            text="Guardar",
            style="success.TButton",
            command=self.guardar
        ).pack(side="right", padx=5)
        
        # Botón cancelar
        ttk.Button(
            botones_frame,
            text="Cancelar",
            style="secondary.TButton",
            command=self.parent.destroy
        ).pack(side="right", padx=5)
    
    def validar(self):
        """Valida los campos del formulario"""
        if not self.concepto_var.get().strip():
            messagebox.showwarning("Advertencia", "Debe ingresar un concepto para el gasto")
            return False
        
        try:
            monto = float(self.monto_var.get())
            if monto <= 0:
                messagebox.showwarning("Advertencia", "El monto debe ser mayor que cero")
                return False
        except:
            messagebox.showwarning("Advertencia", "El monto debe ser un valor numérico válido")
            return False
        
        if not self.fecha_var.get():
            messagebox.showwarning("Advertencia", "Debe seleccionar una fecha")
            return False
        
        return True
    
    def guardar(self):
        """Guarda el gasto en la base de datos"""
        if not self.validar():
            return
        
        try:
            # Preparar datos
            datos = (
                self.concepto_var.get(),
                self.monto_var.get(),
                self.fecha_var.get(),
                self.proveedor_var.get() or None,
                self.factura_var.get() or None,  # Esto se guardará como factura_referencia
                self.remodelacion_id
            )
            
            if self.gasto_id:  # Editar existente
                datos = datos + (self.gasto_id,)
                self.db.cursor.execute("""
                    UPDATE gastos_remodelacion 
                    SET concepto=?, monto=?, fecha=?, 
                        proveedor=?, factura_referencia=?,
                        remodelacion_id=?
                    WHERE id=?
                """, datos)
            else:  # Crear nuevo
                self.db.cursor.execute("""
                    INSERT INTO gastos_remodelacion 
                    (concepto, monto, fecha, proveedor, factura_referencia, remodelacion_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, datos)
            
            # Guardar cambios
            self.db.connection.commit()
            
            # Mensaje de éxito
            messagebox.showinfo(
                "Éxito", 
                "Gasto registrado correctamente" if not self.gasto_id else "Gasto actualizado correctamente"
            )
            
            # Llamar al callback si existe
            if self.callback:
                self.callback()
            
            # Cerrar ventana
            self.parent.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
    
    def mostrar_selector_fecha(self):
        """Muestra un diálogo para seleccionar fecha"""
        # Crear ventana top level
        top = ttk.Toplevel(self)
        top.title("Seleccionar Fecha")
        top.geometry("300x250")
        top.resizable(False, False)
        top.transient(self)  # Hace que la ventana sea modal
        top.grab_set()  # Bloquea eventos en otras ventanas
        
        # Frame principal
        frame = ttk.Frame(top, padding=15)
        frame.pack(fill="both", expand=True)
        
        # Variables para la fecha
        dia_var = tk.StringVar(value=datetime.date.today().day)
        mes_var = tk.StringVar(value=datetime.date.today().month)
        anio_var = tk.StringVar(value=datetime.date.today().year)
        
        # Título
        ttk.Label(
            frame, 
            text="Seleccione la fecha", 
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(0, 15))
        
        # Frame para los selectores
        date_frame = ttk.Frame(frame)
        date_frame.pack(fill="x", pady=10)
        
        # Día
        ttk.Label(date_frame, text="Día:").grid(row=0, column=0, padx=5, pady=5)
        dias = [str(i) for i in range(1, 32)]
        dia_combo = ttk.Combobox(
            date_frame,
            textvariable=dia_var,
            values=dias,
            width=5,
            state="readonly"
        )
        dia_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Mes
        ttk.Label(date_frame, text="Mes:").grid(row=0, column=2, padx=5, pady=5)
        meses = [str(i) for i in range(1, 13)]
        mes_combo = ttk.Combobox(
            date_frame,
            textvariable=mes_var,
            values=meses,
            width=5,
            state="readonly"
        )
        mes_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Año
        ttk.Label(date_frame, text="Año:").grid(row=0, column=4, padx=5, pady=5)
        anio_actual = datetime.date.today().year
        anios = [str(i) for i in range(anio_actual - 5, anio_actual + 6)]
        anio_combo = ttk.Combobox(
            date_frame,
            textvariable=anio_var,
            values=anios,
            width=6,
            state="readonly"
        )
        anio_combo.grid(row=0, column=5, padx=5, pady=5)
        
        # Botones
        botones_frame = ttk.Frame(frame)
        botones_frame.pack(fill="x", pady=(20, 0))
        
        # Botón aceptar
        ttk.Button(
            botones_frame,
            text="Aceptar",
            style="success.TButton",
            command=lambda: self.aplicar_fecha(dia_var.get(), mes_var.get(), anio_var.get(), top)
        ).pack(side="right", padx=5)
        
        # Botón cancelar
        ttk.Button(
            botones_frame,
            text="Cancelar",
            style="secondary.TButton",
            command=top.destroy
        ).pack(side="right", padx=5)
        
        # Botón para fecha actual
        ttk.Button(
            botones_frame,
            text="Hoy",
            style="info.TButton",
            command=lambda: self.aplicar_fecha_hoy(top)
        ).pack(side="left", padx=5)
        
        # Centrar ventana
        self.centrar_ventana(top)
    
    def aplicar_fecha(self, dia, mes, anio, ventana):
        """Aplica la fecha seleccionada"""
        try:
            # Validar la fecha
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
