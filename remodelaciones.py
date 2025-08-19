import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkcalendar import DateEntry
import datetime
from gestor_db import GestorDB
from iconos_bootstrap import crear_boton_con_icono

class RemodelacionesUI(ttk.Frame):
    """Interfaz para gestionar las remodelaciones en la residencia."""
    
    def __init__(self, parent):
        super().__init__(parent, padding=15)
        self.parent = parent
        self.db = GestorDB()
        
        # Variables para filtrado y estado
        self.filtro_estado = tk.StringVar(value="Todos")
        self.filtro_area = tk.StringVar(value="")
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Cargar datos iniciales
        self.cargar_remodelaciones()
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Barra superior con título y botones
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", expand=False, pady=(0, 15))
        
        # Título
        ttk.Label(
            top_frame, 
            text="Administración de Remodelaciones", 
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")
        
        # Botón Nueva Remodelación
        nuevo_btn = crear_boton_con_icono(
            top_frame,
            "➕ Nueva Remodelación",
            "success",
            lambda: self.abrir_formulario()
        )
        nuevo_btn.pack(side="right")
        
        # Panel de filtros
        filtros_frame = ttk.LabelFrame(self, text="Filtros de búsqueda", padding=10)
        filtros_frame.pack(fill="x", expand=False, padx=0, pady=(0, 15))
        
        # Grid para filtros
        filtros_grid = ttk.Frame(filtros_frame)
        filtros_grid.pack(fill="x", expand=True)
        
        # Filtro por estado
        ttk.Label(filtros_grid, text="Estado:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        estados = ["Todos", "Planificado", "En proceso", "Completado", "Cancelado"]
        estado_combo = ttk.Combobox(filtros_grid, textvariable=self.filtro_estado, values=estados, width=15, state="readonly")
        estado_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        estado_combo.bind("<<ComboboxSelected>>", lambda e: self.cargar_remodelaciones())
        
        # Filtro por área
        ttk.Label(filtros_grid, text="Área:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        area_entry = ttk.Entry(filtros_grid, textvariable=self.filtro_area, width=20)
        area_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Botón buscar
        buscar_btn = ttk.Button(
            filtros_grid, 
            text="Buscar", 
            style="info.TButton",
            command=self.cargar_remodelaciones
        )
        buscar_btn.grid(row=0, column=4, sticky="w", padx=15, pady=5)
        
        # Botón limpiar filtros
        limpiar_btn = ttk.Button(
            filtros_grid, 
            text="Limpiar", 
            style="secondary.TButton",
            command=self.limpiar_filtros
        )
        limpiar_btn.grid(row=0, column=5, sticky="w", padx=5, pady=5)
        
        # Lista de remodelaciones
        lista_frame = ttk.LabelFrame(self, text="Remodelaciones registradas", padding=10)
        lista_frame.pack(fill="both", expand=True, padx=0, pady=(0, 15))
        
        # Tabla de remodelaciones
        columnas = ("id", "titulo", "area", "fecha_inicio", "estado", "presupuesto", "responsable")
        
        self.tabla = ttk.Treeview(lista_frame, columns=columnas, show="headings", height=12)
        self.tabla.heading("id", text="ID")
        self.tabla.heading("titulo", text="Título")
        self.tabla.heading("area", text="Área")
        self.tabla.heading("fecha_inicio", text="Fecha Inicio")
        self.tabla.heading("estado", text="Estado")
        self.tabla.heading("presupuesto", text="Presupuesto")
        self.tabla.heading("responsable", text="Responsable")
        
        self.tabla.column("id", width=50, anchor="center")
        self.tabla.column("titulo", width=250)
        self.tabla.column("area", width=150)
        self.tabla.column("fecha_inicio", width=100, anchor="center")
        self.tabla.column("estado", width=100, anchor="center")
        self.tabla.column("presupuesto", width=100, anchor="e")
        self.tabla.column("responsable", width=150)
        
        self.tabla.pack(fill="both", expand=True, side="left")
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tabla.yview)
        scrollbar.pack(side="right", fill="y")
        self.tabla.configure(yscrollcommand=scrollbar.set)
        
        # Vincular doble clic para ver detalles
        self.tabla.bind("<Double-1>", self.ver_detalle)
        
        # Frame para botones de acción
        acciones_frame = ttk.Frame(self)
        acciones_frame.pack(fill="x", expand=False, pady=5)
        
        # Botones de acción
        ver_btn = crear_boton_con_icono(
            acciones_frame,
            "Ver Detalle",
            "info",
            self.ver_detalle_seleccionado
        )
        ver_btn.pack(side="left", padx=(0, 10))
        
        editar_btn = crear_boton_con_icono(
            acciones_frame,
            "Editar",
            "warning",
            self.editar_remodelacion
        )
        editar_btn.pack(side="left", padx=(0, 10))
        
        cambiar_estado_btn = crear_boton_con_icono(
            acciones_frame,
            "Cambiar Estado",
            "secondary",
            self.cambiar_estado
        )
        cambiar_estado_btn.pack(side="left", padx=(0, 10))
        
        eliminar_btn = crear_boton_con_icono(
            acciones_frame,
            "Eliminar",
            "danger",
            self.eliminar_remodelacion
        )
        eliminar_btn.pack(side="left")
        
        # Indicador de registros
        self.info_registros = ttk.Label(self, text="0 remodelaciones encontradas", font=("Segoe UI", 9))
        self.info_registros.pack(side="left", pady=10)
    
    def limpiar_filtros(self):
        """Limpia todos los filtros y recarga la tabla"""
        self.filtro_estado.set("Todos")
        self.filtro_area.set("")
        self.cargar_remodelaciones()
    
    def cargar_remodelaciones(self):
        """Carga las remodelaciones según los filtros seleccionados"""
        # Limpiar tabla actual
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        try:
            # Construir consulta SQL según filtros
            query = "SELECT * FROM remodelaciones"
            params = []
            
            # Aplicar filtros
            condiciones = []
            
            # Filtro de estado
            if self.filtro_estado.get() != "Todos":
                condiciones.append("estado = ?")
                params.append(self.filtro_estado.get())
            
            # Filtro de área
            if self.filtro_area.get().strip():
                condiciones.append("area LIKE ?")
                params.append(f"%{self.filtro_area.get().strip()}%")
            
            # Añadir condiciones a la consulta
            if condiciones:
                query += " WHERE " + " AND ".join(condiciones)
            
            # Ordenar por fecha descendente
            query += " ORDER BY fecha_inicio DESC"
            
            # Ejecutar consulta
            self.db.cursor.execute(query, params)
            remodelaciones = self.db.cursor.fetchall()
            
            # Mostrar resultados en la tabla
            for item in remodelaciones:
                # Formatear el presupuesto como moneda
                presupuesto = f"${item['presupuesto']:,.2f}" if item['presupuesto'] else "N/A"
                
                self.tabla.insert("", "end", values=(
                    item["id"],
                    item["titulo"],
                    item["area"],
                    item["fecha_inicio"],
                    item["estado"],
                    presupuesto,
                    item["responsable"] or "No asignado"
                ))
                
            # Ajustar colores según estado
            for item_id in self.tabla.get_children():
                estado = self.tabla.item(item_id, "values")[4]
                if estado == "En proceso":
                    self.tabla.item(item_id, tags=("en_proceso",))
                elif estado == "Completado":
                    self.tabla.item(item_id, tags=("completado",))
                elif estado == "Cancelado":
                    self.tabla.item(item_id, tags=("cancelado",))
                elif estado == "Planificado":
                    self.tabla.item(item_id, tags=("planificado",))
            
            # Configurar colores de tags
            self.tabla.tag_configure("en_proceso", background="#fff3cd")   # Amarillo claro
            self.tabla.tag_configure("completado", background="#d1e7dd")   # Verde claro
            self.tabla.tag_configure("cancelado", background="#f8d7da")    # Rojo claro
            self.tabla.tag_configure("planificado", background="#cfe2ff")  # Azul claro
            
            # Actualizar contador de registros
            self.info_registros.config(text=f"{len(remodelaciones)} remodelaciones encontradas")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar remodelaciones: {str(e)}")
    
    def abrir_formulario(self, remodelacion_id=None):
        """Abre el formulario para crear o editar una remodelación"""
        from formulario_remodelacion import FormularioRemodelacion
        
        # Crear ventana de diálogo
        dialogo = ttk.Toplevel(self)
        dialogo.title("Nueva Remodelación" if remodelacion_id is None else "Editar Remodelación")
        dialogo.grab_set()  # Modal
        
        # Añadir formulario
        form = FormularioRemodelacion(dialogo, remodelacion_id, self.actualizar_despues_de_guardar)
        
        # Centrar ventana
        dialogo.update_idletasks()
        ancho = dialogo.winfo_width()
        alto = dialogo.winfo_height()
        x = (dialogo.winfo_screenwidth() // 2) - (ancho // 2)
        y = (dialogo.winfo_screenheight() // 2) - (alto // 2)
        dialogo.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def ver_detalle(self, event):
        """Muestra los detalles de la remodelación seleccionada (desde doble clic)"""
        if not self.tabla.selection():
            return
            
        item_id = self.tabla.selection()[0]
        remodelacion_id = self.tabla.item(item_id, "values")[0]
        self.mostrar_detalle(remodelacion_id)
    
    def ver_detalle_seleccionado(self):
        """Muestra los detalles de la remodelación seleccionada (desde botón)"""
        if not self.tabla.selection():
            messagebox.showinfo("Información", "Por favor seleccione una remodelación para ver sus detalles")
            return
            
        item_id = self.tabla.selection()[0]
        remodelacion_id = self.tabla.item(item_id, "values")[0]
        self.mostrar_detalle(remodelacion_id)
    
    def mostrar_detalle(self, remodelacion_id):
        """Muestra una ventana con los detalles completos de la remodelación"""
        from detalle_remodelacion import DetalleRemodelacion
        
        # Crear ventana de diálogo
        dialogo = ttk.Toplevel(self)
        dialogo.title(f"Detalle de Remodelación #{remodelacion_id}")
        dialogo.grab_set()  # Modal
        
        # Añadir vista detallada
        detalle = DetalleRemodelacion(dialogo, remodelacion_id, self.cargar_remodelaciones)
        
        # Centrar ventana
        dialogo.update_idletasks()
        ancho = dialogo.winfo_width()
        alto = dialogo.winfo_height()
        x = (dialogo.winfo_screenwidth() // 2) - (ancho // 2)
        y = (dialogo.winfo_screenheight() // 2) - (alto // 2)
        dialogo.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def editar_remodelacion(self):
        """Abre el formulario para editar la remodelación seleccionada"""
        if not self.tabla.selection():
            messagebox.showinfo("Información", "Por favor seleccione una remodelación para editar")
            return
            
        item_id = self.tabla.selection()[0]
        remodelacion_id = self.tabla.item(item_id, "values")[0]
        self.abrir_formulario(remodelacion_id)
    
    def cambiar_estado(self):
        """Muestra un diálogo para cambiar el estado de la remodelación seleccionada"""
        if not self.tabla.selection():
            messagebox.showinfo("Información", "Por favor seleccione una remodelación para cambiar su estado")
            return
            
        item_id = self.tabla.selection()[0]
        remodelacion_id = self.tabla.item(item_id, "values")[0]
        
        # Obtener estado actual
        self.db.cursor.execute("SELECT estado FROM remodelaciones WHERE id=?", (remodelacion_id,))
        resultado = self.db.cursor.fetchone()
        if not resultado:
            messagebox.showerror("Error", "No se encontró la remodelación seleccionada")
            return
        
        estado_actual = resultado["estado"]
        
        # Crear ventana de diálogo para cambiar estado
        dialogo = ttk.Toplevel(self)
        dialogo.title("Cambiar Estado de Remodelación")
        dialogo.geometry("400x200")
        dialogo.resizable(False, False)
        dialogo.grab_set()  # Modal
        
        # Contenido
        frame = ttk.Frame(dialogo, padding=20)
        frame.pack(fill="both", expand=True)
        
        # Etiqueta
        ttk.Label(
            frame, 
            text="Seleccione el nuevo estado:",
            font=("Segoe UI", 11)
        ).pack(pady=(0, 15))
        
        # Variable para nuevo estado
        nuevo_estado = tk.StringVar(value=estado_actual)
        
        # Combobox de estados
        estados = ["Planificado", "En proceso", "Completado", "Cancelado"]
        combo = ttk.Combobox(
            frame, 
            textvariable=nuevo_estado,
            values=estados,
            state="readonly",
            width=20
        )
        combo.pack(pady=(0, 20))
        
        # Función para guardar cambio
        def guardar_cambio():
            if nuevo_estado.get() == estado_actual:
                dialogo.destroy()
                return
                
            try:
                # Actualizar estado
                self.db.cursor.execute(
                    "UPDATE remodelaciones SET estado=? WHERE id=?",
                    (nuevo_estado.get(), remodelacion_id)
                )
                self.db.connection.commit()
                
                # Si se completó, preguntar por la fecha de fin
                if nuevo_estado.get() == "Completado":
                    # Actualizar la fecha de fin si no estaba establecida
                    self.db.cursor.execute(
                        "UPDATE remodelaciones SET fecha_fin=? WHERE id=? AND (fecha_fin IS NULL OR fecha_fin = '')",
                        (datetime.datetime.now().strftime("%Y-%m-%d"), remodelacion_id)
                    )
                    self.db.connection.commit()
                
                # Cerrar diálogo y recargar
                dialogo.destroy()
                self.cargar_remodelaciones()
                
                messagebox.showinfo("Éxito", f"Estado actualizado a: {nuevo_estado.get()}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar estado: {str(e)}")
        
        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", expand=True, pady=(10, 0))
        
        ttk.Button(
            btn_frame,
            text="Cancelar",
            style="secondary.TButton",
            command=dialogo.destroy
        ).pack(side="right", padx=5)
        
        ttk.Button(
            btn_frame,
            text="Guardar",
            style="primary.TButton",
            command=guardar_cambio
        ).pack(side="right", padx=5)
        
        # Centrar ventana
        dialogo.update_idletasks()
        ancho = dialogo.winfo_width()
        alto = dialogo.winfo_height()
        x = (dialogo.winfo_screenwidth() // 2) - (ancho // 2)
        y = (dialogo.winfo_screenheight() // 2) - (alto // 2)
        dialogo.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def eliminar_remodelacion(self):
        """Elimina la remodelación seleccionada tras confirmación"""
        if not self.tabla.selection():
            messagebox.showinfo("Información", "Por favor seleccione una remodelación para eliminar")
            return
            
        item_id = self.tabla.selection()[0]
        remodelacion_id = self.tabla.item(item_id, "values")[0]
        titulo = self.tabla.item(item_id, "values")[1]
        
        # Confirmar eliminación
        respuesta = messagebox.askokcancel(
            "Confirmar Eliminación",
            f"¿Está seguro que desea eliminar la remodelación: \"{titulo}\"?\n\n"
            "Esta acción eliminará también todos los gastos asociados y no se puede deshacer.",
            icon="warning"
        )
        
        if respuesta:
            try:
                # Primero eliminar los gastos asociados
                self.db.cursor.execute("DELETE FROM gastos_remodelacion WHERE remodelacion_id=?", (remodelacion_id,))
                
                # Luego eliminar la remodelación
                self.db.cursor.execute("DELETE FROM remodelaciones WHERE id=?", (remodelacion_id,))
                
                # Commit
                self.db.connection.commit()
                
                # Recargar tabla
                self.cargar_remodelaciones()
                
                messagebox.showinfo("Éxito", "Remodelación eliminada correctamente")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar remodelación: {str(e)}")
    
    def actualizar_despues_de_guardar(self):
        """Callback para actualizar la tabla después de guardar cambios"""
        self.cargar_remodelaciones()
