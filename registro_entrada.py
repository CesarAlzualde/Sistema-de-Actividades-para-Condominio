import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB

class RegistroEntrada(ttk.Frame):
    """Formulario para registrar entradas de visitantes y vehículos."""
    
    def __init__(self, parent, callback=None):
        super().__init__(parent, padding=20)
        self.parent = parent
        self.callback = callback
        self.db = GestorDB()
        
        # Configurar ventana
        self.parent.title("Registrar Entrada")
        self.parent.geometry("500x550")
        self.parent.resizable(True, True)
        
        # Variables del formulario
        self.tipo_var = tk.StringVar(value="Persona")
        self.nombre_var = tk.StringVar()
        self.placa_var = tk.StringVar()
        self.motivo_var = tk.StringVar()
        self.autorizado_por_var = tk.StringVar()
        self.comentario_var = tk.StringVar()
        self.visitante_id_var = tk.IntVar(value=0)
        
        # Crear widgets
        self.crear_widgets()
        
        # Actualizar campos según tipo
        self.actualizar_campos_tipo()
        
        # Configurar frame
        self.pack(fill="both", expand=True)
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Título
        ttk.Label(
            self, 
            text="Registro de Entrada", 
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", pady=(0, 20))
        
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, pady=10)
        
        # Tipo de registro (Persona/Vehículo)
        ttk.Label(
            main_frame,
            text="Tipo:",
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(5, 0))
        
        tipo_frame = ttk.Frame(main_frame)
        tipo_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Radiobutton(
            tipo_frame,
            text="Persona",
            variable=self.tipo_var,
            value="Persona",
            command=self.actualizar_campos_tipo
        ).pack(side="left", padx=(0, 15))
        
        ttk.Radiobutton(
            tipo_frame,
            text="Vehículo",
            variable=self.tipo_var,
            value="Vehículo",
            command=self.actualizar_campos_tipo
        ).pack(side="left")
        
        # Separador
        ttk.Separator(main_frame).pack(fill="x", pady=10)
        
        # Grid para campos
        campos_frame = ttk.Frame(main_frame)
        campos_frame.pack(fill="x", expand=False)
        
        # Campos comunes
        row = 0
        
        # Nombre/Identificación del visitante
        ttk.Label(
            campos_frame,
            text="Nombre:",
            width=15,
            anchor="e"
        ).grid(row=row, column=0, sticky="e", padx=(0, 5), pady=5)
        
        nombre_entry = ttk.Entry(
            campos_frame,
            textvariable=self.nombre_var,
            width=30
        )
        nombre_entry.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        row += 1
        
        # Botón para buscar visitante existente
        ttk.Button(
            campos_frame,
            text="Buscar Visitante",
            style="info.TButton",
            width=15,
            command=self.buscar_visitante
        ).grid(row=row, column=1, sticky="w", padx=5, pady=5)
        row += 1
        
        # Campo de placa (solo para vehículos)
        self.placa_label = ttk.Label(
            campos_frame,
            text="Placa:",
            width=15,
            anchor="e"
        )
        self.placa_label.grid(row=row, column=0, sticky="e", padx=(0, 5), pady=5)
        
        self.placa_entry = ttk.Entry(
            campos_frame,
            textvariable=self.placa_var,
            width=15
        )
        self.placa_entry.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        row += 1
        
        # Motivo de la visita
        ttk.Label(
            campos_frame,
            text="Motivo:",
            width=15,
            anchor="e"
        ).grid(row=row, column=0, sticky="e", padx=(0, 5), pady=5)
        
        motivo_combo = ttk.Combobox(
            campos_frame,
            textvariable=self.motivo_var,
            values=["Visita social", "Entrega/Paquete", "Servicio", "Trabajo", "Otro"],
            width=20
        )
        motivo_combo.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        row += 1
        
        # Autorizado por
        ttk.Label(
            campos_frame,
            text="Autorizado por:",
            width=15,
            anchor="e"
        ).grid(row=row, column=0, sticky="e", padx=(0, 5), pady=5)
        
        ttk.Entry(
            campos_frame,
            textvariable=self.autorizado_por_var,
            width=30
        ).grid(row=row, column=1, sticky="w", padx=5, pady=5)
        row += 1
        
        # Comentarios
        ttk.Label(
            campos_frame,
            text="Comentarios:",
            width=15,
            anchor="e"
        ).grid(row=row, column=0, sticky="ne", padx=(0, 5), pady=5)
        
        comentario_text = tk.Text(
            campos_frame,
            height=4,
            width=30,
            wrap="word"
        )
        comentario_text.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        
        # Vincular variable con widget Text
        def actualizar_var_comentario(event=None):
            self.comentario_var.set(comentario_text.get("1.0", "end-1c"))
        
        comentario_text.bind("<KeyRelease>", actualizar_var_comentario)
        row += 1
        
        # Botones de acción
        botones_frame = ttk.Frame(self)
        botones_frame.pack(fill="x", pady=(20, 0))
        
        # Botón guardar
        ttk.Button(
            botones_frame,
            text="Registrar Entrada",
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
    
    def actualizar_campos_tipo(self):
        """Actualiza los campos visibles según el tipo seleccionado"""
        if self.tipo_var.get() == "Vehículo":
            self.placa_label.grid()
            self.placa_entry.grid()
        else:
            self.placa_label.grid_remove()
            self.placa_entry.grid_remove()
    
    def buscar_visitante(self):
        """Abre un diálogo para buscar visitantes existentes"""
        messagebox.showinfo("Información", "Función de búsqueda en desarrollo")
        # Aquí se implementaría un diálogo de búsqueda
        # Por ahora, solo mostramos un mensaje informativo
    
    def validar(self):
        """Valida los campos del formulario"""
        if not self.nombre_var.get().strip():
            messagebox.showwarning("Advertencia", "Debe ingresar un nombre para el visitante")
            return False
        
        if self.tipo_var.get() == "Vehículo" and not self.placa_var.get().strip():
            messagebox.showwarning("Advertencia", "Debe ingresar la placa del vehículo")
            return False
        
        if not self.autorizado_por_var.get().strip():
            messagebox.showwarning("Advertencia", "Debe ingresar quién autoriza la entrada")
            return False
        
        return True
    
    def guardar(self):
        """Guarda el registro de entrada en la base de datos"""
        if not self.validar():
            return
        
        try:
            # Fecha y hora actual
            fecha_actual = datetime.date.today().strftime("%Y-%m-%d")
            hora_actual = datetime.datetime.now().strftime("%H:%M:%S")
            
            # Si tenemos un ID de visitante, lo usamos; si no, creamos uno nuevo
            visitante_id = self.visitante_id_var.get()
            
            if visitante_id == 0:
                # Insertar nuevo visitante
                self.db.cursor.execute("""
                    INSERT INTO visitantes (nombre, tipo)
                    VALUES (?, ?)
                """, (self.nombre_var.get(), self.tipo_var.get()))
                
                visitante_id = self.db.cursor.lastrowid
            
            # Insertar registro de acceso
            self.db.cursor.execute("""
                INSERT INTO registros_acceso (
                    visitante_id, tipo_visitante, fecha_entrada, 
                    hora_entrada, vehiculo_placa, motivo, 
                    autorizado_por, comentarios
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                visitante_id, 
                self.tipo_var.get(),
                fecha_actual, 
                hora_actual,
                self.placa_var.get() if self.tipo_var.get() == "Vehículo" else None,
                self.motivo_var.get(),
                self.autorizado_por_var.get(),
                self.comentario_var.get()
            ))
            
            # Guardar cambios
            self.db.connection.commit()
            
            # Mensaje de éxito
            messagebox.showinfo("Éxito", "Entrada registrada correctamente")
            
            # Llamar al callback si existe
            if self.callback:
                self.callback()
            
            # Cerrar ventana
            self.parent.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
