import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import datetime
from gestor_db import GestorDB
from iconos_bootstrap import crear_boton_con_icono

class ControlAccesoUI(ttk.Frame):
    """Interfaz para gestionar el control de acceso de vehículos y personas."""
    
    def __init__(self, parent):
        super().__init__(parent, padding=15)
        self.parent = parent
        self.db = GestorDB()
        
        # Variables para filtrado
        self.filtro_fecha = tk.StringVar()
        self.filtro_fecha.set(datetime.date.today().strftime("%Y-%m-%d"))
        self.filtro_tipo = tk.StringVar(value="Todos")
        self.filtro_busqueda = tk.StringVar()
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Cargar datos iniciales
        self.cargar_registros()
    
    def crear_widgets(self):
        """Crea los elementos de la interfaz"""
        # Barra superior con título y botones
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", expand=False, pady=(0, 15))
        
        # Título
        ttk.Label(
            top_frame, 
            text="Control de Acceso", 
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")
        
        # Botón Registrar Entrada
        entrada_btn = crear_boton_con_icono(
            top_frame,
            "➕ Registrar Entrada",
            "success",
            self.registrar_entrada
        )
        entrada_btn.pack(side="right")
        
        # Panel de filtros
        filtros_frame = ttk.LabelFrame(self, text="Filtros y búsqueda", padding=10)
        filtros_frame.pack(fill="x", expand=False, padx=0, pady=(0, 15))
        
        # Grid para filtros
        filtros_grid = ttk.Frame(filtros_frame)
        filtros_grid.pack(fill="x", expand=True)
        
        # Filtro por fecha
        ttk.Label(filtros_grid, text="Fecha:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        # Creamos un frame para contener el selector de fecha
        fecha_frame = ttk.Frame(filtros_grid)
        fecha_frame.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Usamos un Entry simple en lugar de DateEntry
        fecha_entry = ttk.Entry(fecha_frame, textvariable=self.filtro_fecha, width=12)
        fecha_entry.pack(side="left", padx=(0, 5))
        
        # Botón para seleccionar fecha
        ttk.Button(
            fecha_frame, 
            text="📅", 
            style="secondary.TButton",
            width=2,
            command=self.mostrar_selector_fecha
        ).pack(side="left")
        
        # Establecemos la fecha actual como valor por defecto
        self.filtro_fecha.set(datetime.date.today().strftime("%Y-%m-%d"))
        
        # Filtro por tipo
        ttk.Label(filtros_grid, text="Tipo:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        
        tipos = ["Todos", "Persona", "Vehículo"]
        tipo_combo = ttk.Combobox(
            filtros_grid,
            textvariable=self.filtro_tipo,
            values=tipos,
            width=15,
            state="readonly"
        )
        tipo_combo.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Campo de búsqueda
        ttk.Label(filtros_grid, text="Buscar:").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        
        busqueda_entry = ttk.Entry(filtros_grid, textvariable=self.filtro_busqueda, width=20)
        busqueda_entry.grid(row=0, column=5, sticky="w", padx=5, pady=5)
        
        # Botones de búsqueda
        buscar_btn = ttk.Button(
            filtros_grid,
            text="Buscar",
            style="info.TButton",
            command=self.cargar_registros
        )
        buscar_btn.grid(row=0, column=6, sticky="w", padx=5, pady=5)
        
        limpiar_btn = ttk.Button(
            filtros_grid,
            text="Limpiar",
            style="secondary.TButton",
            command=self.limpiar_filtros
        )
        limpiar_btn.grid(row=0, column=7, sticky="w", padx=5, pady=5)
        
        # Panel de registros
        registros_frame = ttk.LabelFrame(self, text="Registros de acceso", padding=10)
        registros_frame.pack(fill="both", expand=True, padx=0, pady=(0, 15))
        
        # Notebook con pestañas
        self.notebook = ttk.Notebook(registros_frame)
        self.notebook.pack(fill="both", expand=True)
        
        # Pestaña: Entradas sin salida
        tab_activos = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_activos, text="  Activos  ")
        
        # Tabla entradas activas
        self.crear_tabla_registros(tab_activos, "activos")
        
        # Pestaña: Historial completo
        tab_historial = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_historial, text="  Historial  ")
        
        # Tabla historial
        self.crear_tabla_registros(tab_historial, "historial")
        
        # Botones de acción comunes
        acciones_frame = ttk.Frame(self)
        acciones_frame.pack(fill="x", expand=False, pady=5)
        
        # Botón registrar salida
        salida_btn = crear_boton_con_icono(
            acciones_frame,
            "Registrar Salida",
            "primary",
            self.registrar_salida
        )
        salida_btn.pack(side="left", padx=(0, 10))
        
        # Botón ver detalle
        ver_btn = crear_boton_con_icono(
            acciones_frame,
            "Ver Detalle",
            "info",
            self.ver_detalle
        )
        ver_btn.pack(side="left", padx=(0, 10))
        
        # Contador de registros
        self.info_registros = ttk.Label(acciones_frame, text="0 registros encontrados", font=("Segoe UI", 9))
        self.info_registros.pack(side="right", padx=5)
    
    def crear_tabla_registros(self, parent, tipo):
        """Crea una tabla de registros según el tipo"""
        tabla_frame = ttk.Frame(parent)
        tabla_frame.pack(fill="both", expand=True)
        
        # Definir columnas
        columnas = ("id", "nombre", "tipo", "fecha_entrada", "hora_entrada", "fecha_salida", "hora_salida", "placa", "autorizado_por")
        
        # Crear tabla
        tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=12)
        
        # Configurar encabezados
        tabla.heading("id", text="ID")
        tabla.heading("nombre", text="Nombre")
        tabla.heading("tipo", text="Tipo")
        tabla.heading("fecha_entrada", text="Fecha Entrada")
        tabla.heading("hora_entrada", text="Hora Entrada")
        tabla.heading("fecha_salida", text="Fecha Salida")
        tabla.heading("hora_salida", text="Hora Salida")
        tabla.heading("placa", text="Placa")
        tabla.heading("autorizado_por", text="Autorizado por")
        
        # Configurar columnas
        tabla.column("id", width=50, anchor="center")
        tabla.column("nombre", width=200)
        tabla.column("tipo", width=80, anchor="center")
        tabla.column("fecha_entrada", width=100, anchor="center")
        tabla.column("hora_entrada", width=80, anchor="center")
        tabla.column("fecha_salida", width=100, anchor="center")
        tabla.column("hora_salida", width=80, anchor="center")
        tabla.column("placa", width=100, anchor="center")
        tabla.column("autorizado_por", width=150)
        
        tabla.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
        scrollbar.pack(side="right", fill="y")
        tabla.configure(yscrollcommand=scrollbar.set)
        
        # Vincular doble clic
        tabla.bind("<Double-1>", lambda e: self.ver_detalle())
        
        # Guardar referencia
        setattr(self, f"tabla_{tipo}", tabla)
    
    def limpiar_filtros(self):
        """Limpia los filtros y recarga los registros"""
        self.filtro_fecha.set(datetime.date.today().strftime("%Y-%m-%d"))
        self.filtro_tipo.set("Todos")
        self.filtro_busqueda.set("")
        self.cargar_registros()
    
    def cargar_registros(self):
        """Carga los registros según los filtros seleccionados"""
        # Limpiar tablas
        for tabla_tipo in ["activos", "historial"]:
            tabla = getattr(self, f"tabla_{tabla_tipo}")
            for item in tabla.get_children():
                tabla.delete(item)
        
        try:
            # Construir consulta base
            query_base = """
                SELECT r.id, v.nombre, r.tipo_visitante, 
                       r.fecha_entrada, r.hora_entrada, 
                       r.fecha_salida, r.hora_salida,
                       r.vehiculo_placa, r.autorizado_por
                FROM registros_acceso r
                LEFT JOIN visitantes v ON r.visitante_id = v.id
            """
            
            # Condiciones comunes
            condiciones = []
            params = []
            
            # Filtro por fecha
            if self.filtro_fecha.get():
                condiciones.append("r.fecha_entrada = ?")
                params.append(self.filtro_fecha.get())
            
            # Filtro por tipo
            if self.filtro_tipo.get() != "Todos":
                condiciones.append("r.tipo_visitante = ?")
                params.append(self.filtro_tipo.get())
            
            # Filtro por búsqueda
            if self.filtro_busqueda.get().strip():
                busqueda = f"%{self.filtro_busqueda.get().strip()}%"
                condiciones.append("(v.nombre LIKE ? OR r.vehiculo_placa LIKE ? OR r.autorizado_por LIKE ?)")
                params.extend([busqueda, busqueda, busqueda])
            
            # Completar consulta
            if condiciones:
                query_base += " WHERE " + " AND ".join(condiciones)
            
            # Consulta para registros activos (sin salida)
            query_activos = query_base + " AND (r.fecha_salida IS NULL OR r.fecha_salida = '') ORDER BY r.fecha_entrada DESC, r.hora_entrada DESC"
            
            # Consulta para historial completo
            query_historial = query_base + " ORDER BY r.fecha_entrada DESC, r.hora_entrada DESC"
            
            # Ejecutar consultas y cargar datos
            # Activos
            self.db.cursor.execute(query_activos, params)
            registros_activos = self.db.cursor.fetchall()
            
            for registro in registros_activos:
                self.tabla_activos.insert("", "end", values=(
                    registro["id"],
                    registro["nombre"] or "No registrado",
                    registro["tipo_visitante"],
                    registro["fecha_entrada"],
                    registro["hora_entrada"],
                    registro["fecha_salida"] or "",
                    registro["hora_salida"] or "",
                    registro["vehiculo_placa"] or "N/A",
                    registro["autorizado_por"] or ""
                ))
                
                # Colorear según tipo
                ultimo_id = self.tabla_activos.get_children()[-1]
                if registro["tipo_visitante"] == "Vehículo":
                    self.tabla_activos.item(ultimo_id, tags=("vehiculo",))
                else:
                    self.tabla_activos.item(ultimo_id, tags=("persona",))
            
            # Historial
            self.db.cursor.execute(query_historial, params)
            registros_historial = self.db.cursor.fetchall()
            
            for registro in registros_historial:
                self.tabla_historial.insert("", "end", values=(
                    registro["id"],
                    registro["nombre"] or "No registrado",
                    registro["tipo_visitante"],
                    registro["fecha_entrada"],
                    registro["hora_entrada"],
                    registro["fecha_salida"] or "",
                    registro["hora_salida"] or "",
                    registro["vehiculo_placa"] or "N/A",
                    registro["autorizado_por"] or ""
                ))
                
                # Colorear según tipo y estado
                ultimo_id = self.tabla_historial.get_children()[-1]
                if registro["fecha_salida"]:  # Con salida
                    if registro["tipo_visitante"] == "Vehículo":
                        self.tabla_historial.item(ultimo_id, tags=("vehiculo_completo",))
                    else:
                        self.tabla_historial.item(ultimo_id, tags=("persona_completo",))
                else:  # Sin salida
                    if registro["tipo_visitante"] == "Vehículo":
                        self.tabla_historial.item(ultimo_id, tags=("vehiculo",))
                    else:
                        self.tabla_historial.item(ultimo_id, tags=("persona",))
            
            # Configurar estilos de las etiquetas
            for tabla in [self.tabla_activos, self.tabla_historial]:
                tabla.tag_configure("vehiculo", background="#fff3cd")  # Amarillo para vehículos
                tabla.tag_configure("persona", background="#cfe2ff")   # Azul para personas
                tabla.tag_configure("vehiculo_completo", background="#d2d1c9")  # Gris para salidas completadas
                tabla.tag_configure("persona_completo", background="#d2d1c9")   # Gris para salidas completadas
            
            # Actualizar contador
            tab_index = self.notebook.index(self.notebook.select())
            if tab_index == 0:  # Activos
                self.info_registros.config(text=f"{len(registros_activos)} registros activos")
            else:  # Historial
                self.info_registros.config(text=f"{len(registros_historial)} registros en total")
            
            # Vincular cambio de pestaña para actualizar contador
            self.notebook.bind("<<NotebookTabChanged>>", self.actualizar_contador)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar registros: {str(e)}")
    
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
            self.filtro_fecha.set(fecha.strftime("%Y-%m-%d"))
            ventana.destroy()
            # Recargar datos con la nueva fecha
            self.cargar_registros()
        except ValueError:
            messagebox.showerror("Error", "Fecha inválida. Por favor revise los valores.")
    
    def aplicar_fecha_hoy(self, ventana):
        """Establece la fecha actual"""
        fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
        self.filtro_fecha.set(fecha_hoy)
        ventana.destroy()
        # Recargar datos con la fecha actual
        self.cargar_registros()
    
    def actualizar_contador(self, event=None):
        """Actualiza el contador según la pestaña activa"""
        tab_index = self.notebook.index(self.notebook.select())
        if tab_index == 0:  # Activos
            registros = len(self.tabla_activos.get_children())
            self.info_registros.config(text=f"{registros} registros activos")
        else:  # Historial
            registros = len(self.tabla_historial.get_children())
            self.info_registros.config(text=f"{registros} registros en total")
    
    def registrar_entrada(self):
        """Abre el formulario para registrar una nueva entrada"""
        from registro_entrada import RegistroEntrada
        
        # Crear ventana de diálogo
        dialogo = ttk.Toplevel(self)
        dialogo.title("Registrar Entrada")
        dialogo.grab_set()  # Modal
        
        # Añadir formulario
        form = RegistroEntrada(dialogo, self.actualizar_despues_de_guardar)
        
        # Centrar ventana
        self.centrar_ventana(dialogo)
    
    def registrar_salida(self):
        """Registra la salida de un visitante o vehículo seleccionado"""
        # Obtener pestaña activa
        tab_index = self.notebook.index(self.notebook.select())
        if tab_index == 0:  # Activos
            tabla = self.tabla_activos
        else:  # Historial
            tabla = self.tabla_historial
        
        # Verificar selección
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showinfo("Información", "Por favor seleccione un registro para registrar su salida")
            return
        
        # Obtener datos del registro seleccionado
        item_id = seleccion[0]
        registro_id = tabla.item(item_id, "values")[0]
        registro_nombre = tabla.item(item_id, "values")[1]
        tiene_salida = tabla.item(item_id, "values")[5]  # Fecha de salida
        
        # Verificar si ya tiene salida registrada
        if tiene_salida:
            messagebox.showinfo("Información", "Este registro ya tiene salida registrada")
            return
        
        # Confirmar registro de salida
        if not messagebox.askyesno("Confirmar Salida", 
                                  f"¿Desea registrar la salida de {registro_nombre}?"):
            return
        
        # Registrar salida con fecha y hora actual
        fecha_actual = datetime.date.today().strftime("%Y-%m-%d")
        hora_actual = datetime.datetime.now().strftime("%H:%M:%S")
        
        try:
            # Actualizar registro
            self.db.cursor.execute("""
                UPDATE registros_acceso 
                SET fecha_salida=?, hora_salida=?
                WHERE id=?
            """, (fecha_actual, hora_actual, registro_id))
            
            self.db.connection.commit()
            
            # Mostrar mensaje
            messagebox.showinfo("Éxito", f"Salida registrada correctamente para {registro_nombre}")
            
            # Recargar datos
            self.cargar_registros()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar salida: {str(e)}")
    
    def ver_detalle(self):
        """Muestra los detalles del registro seleccionado"""
        # Implementación básica
        # Obtener pestaña activa
        tab_index = self.notebook.index(self.notebook.select())
        if tab_index == 0:  # Activos
            tabla = self.tabla_activos
        else:  # Historial
            tabla = self.tabla_historial
        
        # Verificar selección
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showinfo("Información", "Por favor seleccione un registro para ver detalles")
            return
        
        # Obtener datos del registro seleccionado
        item_id = seleccion[0]
        registro_id = tabla.item(item_id, "values")[0]
        
        messagebox.showinfo("Detalle", f"Detalle del registro {registro_id}\n\nFuncionalidad en desarrollo...")
    
    def actualizar_despues_de_guardar(self):
        """Callback para actualizar después de guardar"""
        self.cargar_registros()
    
    def centrar_ventana(self, ventana):
        """Centra una ventana en la pantalla"""
        ventana.update_idletasks()
        ancho = ventana.winfo_width()
        alto = ventana.winfo_height()
        x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (ventana.winfo_screenheight() // 2) - (alto // 2)
        ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
