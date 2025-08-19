import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB

class FormularioRemodelacion(ttk.Frame):
    """Formulario para crear o editar remodelaciones en la residencia."""
    
    def __init__(self, parent, remodelacion_id=None, callback=None):
        """
        Inicializa el formulario.
        
        Args:
            parent: Widget padre
            remodelacion_id: ID de la remodelación (None para nuevo registro)
            callback: Función a llamar después de guardar
        """
        super().__init__(parent, padding=20)
        self.parent = parent
        self.db = GestorDB()
        self.remodelacion_id = remodelacion_id
        self.callback = callback
        
        # Configurar el tamaño adecuado para la ventana
        parent.geometry("600x650")
        parent.resizable(True, True)
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Si estamos editando, cargar datos
        if self.remodelacion_id:
            self.cargar_datos()
    
    def crear_widgets(self):
        """Crea los elementos del formulario"""
        # Título según modo
        if self.remodelacion_id:
            titulo = "Editar Remodelación"
        else:
            titulo = "Nueva Remodelación"
            
        ttk.Label(
            self, 
            text=titulo, 
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", pady=(0, 20))
        
        # Frame para el formulario con scroll
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.form_frame = ttk.Frame(canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        canvas.create_window((0, 0), window=self.form_frame, anchor="nw")
        self.form_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        # Titulo
        self.crear_campo_texto("Título de la remodelación:", "titulo", 0)
        
        # Area
        self.crear_campo_texto("Área afectada:", "area", 1)
        
        # Fechas
        fecha_frame = ttk.Frame(self.form_frame)
        fecha_frame.pack(fill="x", expand=True, pady=10)
        
        # Fecha inicio
        ttk.Label(fecha_frame, text="Fecha de inicio:", width=20).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        self.fecha_inicio_var = tk.StringVar()
        self.fecha_inicio = DateEntry(
            fecha_frame,
            textvariable=self.fecha_inicio_var,
            date_pattern="yyyy-mm-dd",
            width=15,
            background="#0078D7",
            foreground="white",
            borderwidth=0
        )
        self.fecha_inicio.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Fecha fin (opcional)
        ttk.Label(fecha_frame, text="Fecha de finalización:", width=20).grid(row=0, column=2, sticky="w", padx=5, pady=5)
        
        self.fecha_fin_var = tk.StringVar()
        self.fecha_fin = DateEntry(
            fecha_frame,
            textvariable=self.fecha_fin_var,
            date_pattern="yyyy-mm-dd",
            width=15,
            background="#0078D7",
            foreground="white",
            borderwidth=0
        )
        self.fecha_fin.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Estado y presupuesto
        datos_frame = ttk.Frame(self.form_frame)
        datos_frame.pack(fill="x", expand=True, pady=10)
        
        # Estado
        ttk.Label(datos_frame, text="Estado:", width=20).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        self.estado_var = tk.StringVar(value="Planificado")
        estados = ["Planificado", "En proceso", "Completado", "Cancelado"]
        self.estado_combo = ttk.Combobox(
            datos_frame,
            textvariable=self.estado_var,
            values=estados,
            width=15,
            state="readonly"
        )
        self.estado_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Presupuesto
        ttk.Label(datos_frame, text="Presupuesto ($):", width=20).grid(row=0, column=2, sticky="w", padx=5, pady=5)
        
        self.presupuesto_var = tk.StringVar()
        vcmd = (self.register(self.validar_numero), '%P')
        self.presupuesto_entry = ttk.Entry(
            datos_frame,
            textvariable=self.presupuesto_var,
            width=15,
            validate="key",
            validatecommand=vcmd
        )
        self.presupuesto_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Responsable
        self.crear_campo_texto("Responsable:", "responsable", 4)
        
        # Descripción (área de texto más grande)
        ttk.Label(self.form_frame, text="Descripción:").pack(anchor="w", pady=(10, 5))
        
        desc_frame = ttk.Frame(self.form_frame)
        desc_frame.pack(fill="x", expand=True, pady=(0, 10))
        
        self.descripcion_text = tk.Text(desc_frame, height=6, width=50)
        self.descripcion_text.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para descripción
        desc_scroll = ttk.Scrollbar(desc_frame, orient="vertical", command=self.descripcion_text.yview)
        desc_scroll.pack(side="right", fill="y")
        self.descripcion_text.config(yscrollcommand=desc_scroll.set)
        
        # Notas (área de texto)
        ttk.Label(self.form_frame, text="Notas adicionales:").pack(anchor="w", pady=(10, 5))
        
        notas_frame = ttk.Frame(self.form_frame)
        notas_frame.pack(fill="x", expand=True, pady=(0, 15))
        
        self.notas_text = tk.Text(notas_frame, height=4, width=50)
        self.notas_text.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para notas
        notas_scroll = ttk.Scrollbar(notas_frame, orient="vertical", command=self.notas_text.yview)
        notas_scroll.pack(side="right", fill="y")
        self.notas_text.config(yscrollcommand=notas_scroll.set)
        
        # Botones (al final del formulario)
        botones_frame = ttk.Frame(self)
        botones_frame.pack(fill="x", expand=False, pady=(15, 0))
        
        # Botón cancelar
        ttk.Button(
            botones_frame,
            text="Cancelar",
            style="secondary.TButton",
            command=self.cancelar
        ).pack(side="right", padx=5)
        
        # Botón guardar
        ttk.Button(
            botones_frame,
            text="Guardar",
            style="primary.TButton",
            command=self.guardar
        ).pack(side="right", padx=5)
    
    def crear_campo_texto(self, etiqueta, nombre_var, indice):
        """Crea un campo de texto con su etiqueta"""
        ttk.Label(self.form_frame, text=etiqueta).pack(anchor="w", pady=(10, 5))
        
        setattr(self, f"{nombre_var}_var", tk.StringVar())
        entry = ttk.Entry(
            self.form_frame,
            textvariable=getattr(self, f"{nombre_var}_var"),
            width=50
        )
        entry.pack(fill="x", expand=True, pady=(0, 5))
        
        return entry
    
    def validar_numero(self, valor):
        """Valida que el valor sea un número decimal válido"""
        if not valor:
            return True
            
        try:
            # Permitir números con punto decimal
            if valor.count('.') <= 1:
                # Probar si se puede convertir a float
                if valor == '.':  # Permitir comenzar con punto
                    return True
                float(valor)
                return True
        except ValueError:
            pass
            
        return False
    
    def cargar_datos(self):
        """Carga los datos de la remodelación para edición"""
        try:
            # Consultar datos
            self.db.cursor.execute("SELECT * FROM remodelaciones WHERE id=?", (self.remodelacion_id,))
            remodelacion = self.db.cursor.fetchone()
            
            if not remodelacion:
                messagebox.showerror("Error", "No se encontró la remodelación especificada")
                self.parent.destroy()
                return
                
            # Cargar campos
            self.titulo_var.set(remodelacion["titulo"])
            self.area_var.set(remodelacion["area"])
            self.responsable_var.set(remodelacion["responsable"] or "")
            
            # Fechas
            if remodelacion["fecha_inicio"]:
                try:
                    fecha = datetime.datetime.strptime(remodelacion["fecha_inicio"], "%Y-%m-%d").date()
                    self.fecha_inicio.set_date(fecha)
                except ValueError:
                    # Si hay error, usar fecha actual
                    self.fecha_inicio.set_date(datetime.date.today())
            
            if remodelacion["fecha_fin"]:
                try:
                    fecha = datetime.datetime.strptime(remodelacion["fecha_fin"], "%Y-%m-%d").date()
                    self.fecha_fin.set_date(fecha)
                except ValueError:
                    pass
            
            # Estado
            self.estado_var.set(remodelacion["estado"])
            
            # Presupuesto
            if remodelacion["presupuesto"] is not None:
                self.presupuesto_var.set(str(remodelacion["presupuesto"]))
                
            # Descripción y notas
            self.descripcion_text.delete("1.0", tk.END)
            if remodelacion["descripcion"]:
                self.descripcion_text.insert("1.0", remodelacion["descripcion"])
                
            self.notas_text.delete("1.0", tk.END)
            if remodelacion["notas"]:
                self.notas_text.insert("1.0", remodelacion["notas"])
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
    
    def validar(self):
        """Valida que los campos obligatorios estén completos"""
        # Validar campos obligatorios
        if not self.titulo_var.get().strip():
            messagebox.showwarning("Validación", "El título de la remodelación es obligatorio")
            return False
            
        if not self.area_var.get().strip():
            messagebox.showwarning("Validación", "El área afectada es obligatoria")
            return False
            
        if not self.fecha_inicio_var.get():
            messagebox.showwarning("Validación", "La fecha de inicio es obligatoria")
            return False
            
        # Si el presupuesto tiene valor, validar que sea número válido
        if self.presupuesto_var.get().strip():
            try:
                float(self.presupuesto_var.get())
            except ValueError:
                messagebox.showwarning("Validación", "El presupuesto debe ser un número válido")
                return False
                
        return True
    
    def guardar(self):
        """Guarda los datos del formulario"""
        if not self.validar():
            return
            
        try:
            # Obtener valores
            titulo = self.titulo_var.get().strip()
            area = self.area_var.get().strip()
            fecha_inicio = self.fecha_inicio_var.get()
            fecha_fin = self.fecha_fin_var.get() if self.fecha_fin_var.get() else None
            estado = self.estado_var.get()
            
            # Presupuesto (puede ser None)
            presupuesto = None
            if self.presupuesto_var.get().strip():
                presupuesto = float(self.presupuesto_var.get())
                
            responsable = self.responsable_var.get().strip()
            descripcion = self.descripcion_text.get("1.0", tk.END).strip()
            notas = self.notas_text.get("1.0", tk.END).strip()
            
            if self.remodelacion_id:
                # Actualizar remodelación existente
                self.db.cursor.execute("""
                    UPDATE remodelaciones 
                    SET titulo=?, descripcion=?, area=?, fecha_inicio=?, fecha_fin=?, 
                        presupuesto=?, estado=?, responsable=?, notas=?
                    WHERE id=?
                """, (titulo, descripcion, area, fecha_inicio, fecha_fin, 
                      presupuesto, estado, responsable, notas, self.remodelacion_id))
                
                mensaje = "Remodelación actualizada correctamente"
                
            else:
                # Insertar nueva remodelación
                self.db.cursor.execute("""
                    INSERT INTO remodelaciones 
                    (titulo, descripcion, area, fecha_inicio, fecha_fin, presupuesto, estado, responsable, notas)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (titulo, descripcion, area, fecha_inicio, fecha_fin, 
                      presupuesto, estado, responsable, notas))
                
                mensaje = "Remodelación registrada correctamente"
                
            self.db.connection.commit()
            
            messagebox.showinfo("Éxito", mensaje)
            
            # Ejecutar callback si existe
            if self.callback:
                self.callback()
                
            # Cerrar ventana
            self.parent.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
    
    def cancelar(self):
        """Cierra el formulario sin guardar"""
        self.parent.destroy()
