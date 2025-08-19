import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import datetime
from gestor_db import GestorDB
from header_widget import HeaderWidget

class ReporteAsistenciaUI(tk.Frame):
    """Interfaz para mostrar reportes de asistencia por actividad."""
    
    def __init__(self, parent):
        """
        Inicializa la interfaz de reportes de asistencia.
        
        Args:
            parent: La ventana padre.
        """
        super().__init__(parent, bg="#ecf0f1", padx=15, pady=15)
        self.parent = parent
        self.db = GestorDB()
        
        # Variables
        self.actividades = {}
        self.opciones_map = {}
        self.actividad_seleccionada = tk.StringVar()
        self.filtro_fecha_inicio = tk.StringVar()
        self.filtro_fecha_fin = tk.StringVar()
        self.actividad_actual = None
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
        
        # Cargar actividades disponibles
        self.cargar_actividades()
    
    def crear_widgets(self):
        """Crea los widgets de la interfaz utilizando grid y ttk.Notebook para subpestañas."""
        # Configurar grid del frame principal
        self.grid_columnconfigure(0, weight=1)  # Columna principal expandible
        self.grid_rowconfigure(1, weight=1)     # Fila contenido expandible
        
        # Encabezado personalizado en la primera fila
        header = HeaderWidget(
            self,
            "Reportes de Asistencia",
            "icons/reports.png",
            bg_color="#107C10"  # Verde
        )
        header.grid(row=0, column=0, sticky="ew")
        
        # Frame principal con padding uniforme
        main_frame = ttk.Frame(self, padding=15)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        # Configurar grid del contenido principal
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # =================== SECCIÓN DE FILTROS ===================
        filtros_frame = ttk.LabelFrame(main_frame, text="Filtros de búsqueda", padding=10)
        filtros_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Configurar grid del frame de filtros
        filtros_frame.grid_columnconfigure(1, weight=1)
        
        # Filtro: Actividad
        ttk.Label(filtros_frame, text="Actividad:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=10)
        
        self.actividad_combo = ttk.Combobox(
            filtros_frame, 
            textvariable=self.actividad_seleccionada,
            state="readonly",
            width=45
        )
        self.actividad_combo.grid(row=0, column=1, sticky="ew", pady=10)
        self.actividad_combo.bind("<<ComboboxSelected>>", self.cargar_reporte)
        
        # Botón generar reporte
        generar_btn = ttk.Button(
            filtros_frame,
            text="Generar Reporte",
            style="Primary.TButton",
            command=self.cargar_reporte
        )
        generar_btn.grid(row=0, column=2, padx=(10, 0), pady=10)
        
        # =================== SISTEMA DE SUBPESTAÑAS ===================
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky="nsew")
        
        # =================== PESTAÑA: LISTADO DE ASISTENCIAS ===================
        tab_listado = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_listado, text=" Listado de Asistencias ")
        
        # Configurar grid de la pestaña
        tab_listado.grid_columnconfigure(0, weight=1)
        tab_listado.grid_rowconfigure(1, weight=1)
        
        # Estadísticas de asistencia
        stats_frame = ttk.Frame(tab_listado)
        stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        self.resumen_total = ttk.Label(stats_frame, text="Total de asistencias: 0")
        self.resumen_total.pack(side="left")
        
        # Frame para la tabla y scrollbar
        table_frame = ttk.Frame(tab_listado)
        table_frame.grid(row=1, column=0, sticky="nsew")
        
        # Configurar grid para la tabla
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)
        
        # Tabla con estilo mejorado
        columnas = ("nombre", "fecha", "hora")
        
        self.tabla = ttk.Treeview(table_frame, columns=columnas, show="headings")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        
        # Configurar columnas con mejor proporción
        self.tabla.heading("nombre", text="Nombre del Residente")
        self.tabla.column("nombre", width=300, minwidth=150)
        
        self.tabla.heading("fecha", text="Fecha de Registro")
        self.tabla.column("fecha", width=150, minwidth=100)
        
        self.tabla.heading("hora", text="Hora de Registro")
        self.tabla.column("hora", width=100, minwidth=80)
        
        # Scrollbar vertical
        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tabla.yview)
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        self.tabla.configure(yscrollcommand=scrollbar_y.set)
        
        # =================== PESTAÑA: INFORMACIÓN DE LA ACTIVIDAD ===================
        tab_info = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_info, text=" Detalles de la Actividad ")
        
        # Configurar grid de la pestaña de info
        tab_info.grid_columnconfigure(0, weight=1)
        tab_info.grid_rowconfigure(2, weight=1)  # La descripción puede expandirse
        
        # Título de la actividad
        self.info_nombre = ttk.Label(
            tab_info, 
            text="No hay actividad seleccionada", 
            font=("Segoe UI", 14, "bold"),
            wraplength=600
        )
        self.info_nombre.grid(row=0, column=0, sticky="w", pady=(0, 15))
        
        # Fecha de la actividad
        self.info_fecha = ttk.Label(tab_info, text="Fecha: No disponible")
        self.info_fecha.grid(row=1, column=0, sticky="w", pady=(0, 10))
        
        # Cuadro de descripción con borde
        descripcion_frame = ttk.LabelFrame(tab_info, text="Descripción", padding=10)
        descripcion_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        
        # La descripción se muestra en un widget de solo lectura para mejor formato
        self.info_descripcion = tk.Text(
            descripcion_frame, 
            wrap="word", 
            height=10,
            width=60,
            font=("Segoe UI", 10),
            borderwidth=0,
            bg="#F5F5F5",
            state="disabled"
        )
        self.info_descripcion.pack(fill="both", expand=True)
        
        # =================== PESTAÑA: ESTADÍSTICAS ===================
        tab_stats = ttk.Frame(self.notebook, padding=10) 
        self.notebook.add(tab_stats, text=" Estadísticas ")
        
        # Configurar grid de la pestaña de estadísticas
        tab_stats.grid_columnconfigure(0, weight=1)
        
        # Título de la sección
        ttk.Label(
            tab_stats, 
            text="Resumen Estadístico", 
            font=("Segoe UI", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 15))
        
        # Frame para estadísticas
        stats_detail_frame = ttk.Frame(tab_stats)
        stats_detail_frame.grid(row=1, column=0, sticky="ew")
        
        # Configurar grid de estadísticas
        stats_detail_frame.grid_columnconfigure(1, weight=1)
        
        # Contador de asistencias
        ttk.Label(stats_detail_frame, text="Total de asistencias:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        
        self.stats_total = ttk.Label(
            stats_detail_frame, 
            text="0", 
            font=("Segoe UI", 10, "bold"))
        self.stats_total.grid(row=0, column=1, sticky="w", pady=5)
        
        # Última asistencia
        ttk.Label(stats_detail_frame, text="Última asistencia:").grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        
        self.stats_ultima = ttk.Label(stats_detail_frame, text="No disponible")
        self.stats_ultima.grid(row=1, column=1, sticky="w", pady=5)
        
        # Primera asistencia
        ttk.Label(stats_detail_frame, text="Primera asistencia:").grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=5)
        
        self.stats_primera = ttk.Label(stats_detail_frame, text="No disponible")
        self.stats_primera.grid(row=2, column=1, sticky="w", pady=5)
        
        # =================== BOTONES DE ACCIÓN ===================
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, sticky="e", pady=(10, 0))
        
        # Botón para exportar a CSV
        exportar_btn = ttk.Button(
            btn_frame,
            text="Exportar a CSV",
            style="Success.TButton",
            command=self.exportar_csv
        )
        exportar_btn.grid(row=0, column=0, padx=(0, 5))
        
        # Botón para imprimir
        imprimir_btn = ttk.Button(
            btn_frame,
            text="Imprimir",
            style="Accent.TButton",
            command=self.imprimir_reporte
        )
        imprimir_btn.grid(row=0, column=1)
    
    def cargar_actividades(self):
        """Carga las actividades disponibles desde la base de datos."""
        try:
            # Consultar actividades disponibles
            self.db.cursor.execute("""
                SELECT id, nombre, fecha, descripcion 
                FROM actividades 
                ORDER BY fecha DESC
            """)
            
            actividades = self.db.cursor.fetchall()
            
            if actividades:
                # Limpiar combobox
                self.actividad_combo['values'] = []
                
                # Guardar actividades y añadir opciones al combobox
                self.actividades = {}
                opciones = []
                self.opciones_map = {}
                
                for actividad in actividades:
                    # Guardar actividad por ID
                    self.actividades[actividad['id']] = {
                        'nombre': actividad['nombre'],
                        'fecha': actividad['fecha'],
                        'descripcion': actividad['descripcion'] or 'Sin descripción disponible'
                    }
                    
                    # Añadir opción al combobox formato: "ID - Nombre (Fecha)"
                    opcion = f"{actividad['id']} - {actividad['nombre']} ({actividad['fecha']})"
                    opciones.append(opcion)
                    self.opciones_map[opcion] = actividad['id']
                
                self.actividad_combo['values'] = opciones
                
                # Seleccionar primera actividad
                if opciones:
                    self.actividad_combo.current(0)
                    self.cargar_reporte()
            else:
                messagebox.showinfo("Información", "No hay actividades registradas en la base de datos.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar actividades: {str(e)}")
    
    def cargar_reporte(self, event=None):
        """Carga el reporte de asistencia para la actividad seleccionada."""
        try:
            # Limpiar tabla
            for item in self.tabla.get_children():
                self.tabla.delete(item)
            
            seleccion = self.actividad_seleccionada.get()
            if not seleccion or seleccion not in self.opciones_map:
                return
            
            # Obtener ID de actividad
            actividad_id = self.opciones_map[seleccion]
            self.actividad_actual = actividad_id
            
            # Obtener detalles de la actividad
            datos_actividad = self.actividades.get(actividad_id, {})
            
            # Actualizar información en la pestaña de detalles
            nombre_actividad = datos_actividad.get('nombre', 'No disponible')
            fecha_actividad = datos_actividad.get('fecha', 'No disponible')
            descripcion = datos_actividad.get('descripcion', 'Sin descripción disponible')
            
            self.info_nombre.config(text=nombre_actividad)
            self.info_fecha.config(text=f"Fecha: {fecha_actividad}")
            
            # Actualizar descripción (widget de texto)
            self.info_descripcion.config(state="normal")
            self.info_descripcion.delete(1.0, tk.END)
            self.info_descripcion.insert(tk.END, descripcion)
            self.info_descripcion.config(state="disabled")
            
            # Consultar asistentes
            self.db.cursor.execute("""
                SELECT nombre_residente as nombre, 
                       substr(fecha_registro, 1, 10) as fecha, 
                       substr(fecha_registro, 12) as hora
                FROM asistencias
                WHERE actividad_id = ?
                ORDER BY fecha_registro DESC
            """, (actividad_id,))
            
            asistencias = self.db.cursor.fetchall()
            
            # Cargar datos en la tabla
            for asistencia in asistencias:
                self.tabla.insert(
                    "", 
                    tk.END, 
                    values=(asistencia['nombre'], asistencia['fecha'], asistencia['hora'])
                )
            
            # Actualizar estadísticas
            total_asistencias = len(asistencias)
            self.resumen_total.config(text=f"Total de asistencias: {total_asistencias}")
            self.stats_total.config(text=str(total_asistencias))
            
            if asistencias:
                ultima = asistencias[0]  # La primera es la más reciente por el ORDER BY DESC
                primera = asistencias[-1] if total_asistencias > 1 else ultima
                
                self.stats_ultima.config(text=f"{ultima['fecha']} a las {ultima['hora']}")
                self.stats_primera.config(text=f"{primera['fecha']} a las {primera['hora']}")
            else:
                self.stats_ultima.config(text="No disponible")
                self.stats_primera.config(text="No disponible")
            
            # Cambiar a la pestaña de listado automáticamente
            self.notebook.select(0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar el reporte: {str(e)}")
    
    def exportar_csv(self):
        """Exporta el reporte de asistencia a un archivo CSV."""
        try:
            if not self.actividad_actual:
                messagebox.showerror("Error", "No hay actividad seleccionada para exportar.")
                return
            
            # Obtener datos de la actividad y asistencias
            datos_actividad = self.actividades.get(self.actividad_actual, {})
            nombre_actividad = datos_actividad.get('nombre', 'actividad')
            fecha_actividad = datos_actividad.get('fecha', '')
            
            # Generar nombre de archivo por defecto
            nombre_archivo = f"Reporte_{nombre_actividad}_{fecha_actividad}.csv"
            nombre_archivo = nombre_archivo.replace(" ", "_").replace("/", "-")
            
            # Diálogo para guardar archivo
            ruta_archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Archivos CSV", "*.csv")],
                initialfile=nombre_archivo
            )
            
            if not ruta_archivo:
                return  # Usuario canceló
            
            # Consultar datos actualizados
            self.db.cursor.execute("""
                SELECT r.nombre, a.fecha, a.hora
                FROM asistencias a
                JOIN residentes r ON a.residente_id = r.id
                WHERE a.actividad_id = ?
                ORDER BY a.fecha DESC, a.hora DESC
            """, (self.actividad_actual,))
            
            asistencias = self.db.cursor.fetchall()
            
            # Escribir archivo CSV
            with open(ruta_archivo, 'w', newline='', encoding='utf-8') as archivo_csv:
                writer = csv.writer(archivo_csv)
                
                # Encabezado con información de la actividad
                writer.writerow(["Reporte de Asistencia"])
                writer.writerow(["Actividad:", nombre_actividad])
                writer.writerow(["Fecha:", fecha_actividad])
                writer.writerow(["Total de Asistencias:", len(asistencias)])
                writer.writerow([""])  # Línea en blanco
                
                # Encabezados de columnas
                writer.writerow(["Nombre del Residente", "Fecha", "Hora"])
                
                # Datos de asistencias
                for asistencia in asistencias:
                    writer.writerow([
                        asistencia['nombre'],
                        asistencia['fecha'],
                        asistencia['hora']
                    ])
            
            messagebox.showinfo(
                "Exportación Exitosa", 
                f"El reporte se ha exportado correctamente a:\n{ruta_archivo}"
            )
            
            # Abrir el archivo automáticamente
            try:
                os.startfile(ruta_archivo)
            except:
                pass  # Si no se puede abrir automáticamente, no hacer nada
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar el reporte: {str(e)}")
    
    def imprimir_reporte(self):
        """Prepara e imprime el reporte de asistencia."""
        try:
            if not self.actividad_actual:
                messagebox.showerror("Error", "No hay actividad seleccionada para imprimir.")
                return
            
            # Esta función podría implementarse para generar un PDF y enviarlo a impresión
            # Por ahora mostramos un mensaje
            messagebox.showinfo(
                "Impresión", 
                "La funcionalidad de impresión está en desarrollo. Por favor, exporte a CSV y use la opción de imprimir de su aplicación preferida."
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error al preparar la impresión: {str(e)}")
