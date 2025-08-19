import tkinter as tk
from tkinter import ttk, messagebox

class RegistroAsistenciaFrame(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, bg=controller.color_fondo)
        self.controller = controller
        
        # Título de la sección
        titulo = tk.Label(
            self, 
            text="Registro de Asistencia",
            font=("Arial", 16, "bold"),
            bg=controller.color_fondo
        )
        titulo.pack(pady=20)
        
        # Seleccionar actividad
        seleccion_frame = tk.Frame(self, bg=controller.color_fondo)
        seleccion_frame.pack(pady=10, fill="x")
        
        tk.Label(
            seleccion_frame, 
            text="Seleccionar Actividad:",
            bg=controller.color_fondo
        ).pack(side="left", padx=20)
        
        # Combobox para seleccionar actividad
        self.actividad_cb = ttk.Combobox(
            seleccion_frame, 
            values=["Actividad 1", "Actividad 2", "Actividad 3"],  # Demo data
            width=40
        )
        self.actividad_cb.pack(side="left", padx=10)
        
        # Tabla de participantes
        tabla_frame = tk.Frame(self, bg=controller.color_fondo)
        tabla_frame.pack(pady=20, fill="both", expand=True, padx=20)
        
        # Crear tabla con Treeview
        self.tabla = ttk.Treeview(tabla_frame, columns=("nombre", "asistencia"), show="headings")
        self.tabla.heading("nombre", text="Nombre del Participante")
        self.tabla.heading("asistencia", text="¿Asistió?")
        self.tabla.column("nombre", width=300)
        self.tabla.column("asistencia", width=100)
        self.tabla.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tabla.yview)
        scrollbar.pack(side="right", fill="y")
        self.tabla.configure(yscrollcommand=scrollbar.set)
        
        # Datos de ejemplo
        for i in range(1, 11):
            self.tabla.insert("", "end", values=(f"Participante {i}", "No"))
        
        # Botones de acción
        botones_frame = tk.Frame(self, bg=controller.color_fondo)
        botones_frame.pack(pady=20)
        
        marcar_btn = tk.Button(
            botones_frame, 
            text="Marcar Asistencia",
            bg=controller.color_primario,
            fg="white",
            width=15,
            relief="flat",
            command=self.marcar_asistencia
        )
        marcar_btn.pack(side="left", padx=10)
        
        guardar_btn = tk.Button(
            botones_frame, 
            text="Guardar Cambios",
            bg=controller.color_secundario,
            fg="white",
            width=15,
            relief="flat",
            command=self.guardar_cambios
        )
        guardar_btn.pack(side="left", padx=10)
    
    def marcar_asistencia(self):
        # Marcar asistencia para el elemento seleccionado
        seleccionado = self.tabla.focus()
        if seleccionado:
            valores = self.tabla.item(seleccionado, "values")
            if valores[1] == "No":
                self.tabla.item(seleccionado, values=(valores[0], "Sí"))
            else:
                self.tabla.item(seleccionado, values=(valores[0], "No"))
    
    def guardar_cambios(self):
        # Lógica para guardar cambios
        messagebox.showinfo("Información", "Cambios guardados correctamente")


class ReportesFrame(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, bg=controller.color_fondo)
        self.controller = controller
        
        # Título de la sección
        titulo = tk.Label(
            self, 
            text="Reportes",
            font=("Arial", 16, "bold"),
            bg=controller.color_fondo
        )
        titulo.pack(pady=20)
        
        # Frame para opciones de reportes
        opciones_frame = tk.Frame(self, bg=controller.color_fondo)
        opciones_frame.pack(pady=20, fill="x")
        
        # Tipos de reportes
        opciones = [
            ("Asistencia por Actividad", self.reporte_asistencia_actividad),
            ("Participantes Frecuentes", self.reporte_participantes_frecuentes),
            ("Actividades por Mes", self.reporte_actividades_mes),
            ("Estadísticas Generales", self.reporte_estadisticas)
        ]
        
        for texto, comando in opciones:
            btn = tk.Button(
                opciones_frame, 
                text=texto,
                bg=controller.color_primario,
                fg="white",
                width=20,
                height=2,
                relief="flat",
                command=comando
            )
            btn.pack(side="left", padx=10)
        
        # Área para mostrar resultados
        self.resultados_frame = tk.Frame(self, bg="white", bd=1, relief="solid")
        self.resultados_frame.pack(pady=20, fill="both", expand=True, padx=20)
        
        self.resultados_label = tk.Label(
            self.resultados_frame, 
            text="Seleccione un tipo de reporte para visualizar los resultados",
            bg="white",
            pady=100
        )
        self.resultados_label.pack(expand=True)
        
        # Botones de exportación
        exportar_frame = tk.Frame(self, bg=controller.color_fondo)
        exportar_frame.pack(pady=20)
        
        exportar_btn = tk.Button(
            exportar_frame, 
            text="Exportar a Excel",
            bg=controller.color_secundario,
            fg="white",
            width=15,
            relief="flat",
            command=self.exportar_excel
        )
        exportar_btn.pack(side="left", padx=10)
        
        pdf_btn = tk.Button(
            exportar_frame, 
            text="Exportar a PDF",
            bg=controller.color_secundario,
            fg="white",
            width=15,
            relief="flat",
            command=self.exportar_pdf
        )
        pdf_btn.pack(side="left", padx=10)
    
    def reporte_asistencia_actividad(self):
        self.resultados_label.config(text="Mostrando reporte de asistencia por actividad")
    
    def reporte_participantes_frecuentes(self):
        self.resultados_label.config(text="Mostrando reporte de participantes frecuentes")
    
    def reporte_actividades_mes(self):
        self.resultados_label.config(text="Mostrando reporte de actividades por mes")
    
    def reporte_estadisticas(self):
        self.resultados_label.config(text="Mostrando estadísticas generales")
    
    def exportar_excel(self):
        messagebox.showinfo("Exportar", "Exportando a Excel...")
    
    def exportar_pdf(self):
        messagebox.showinfo("Exportar", "Exportando a PDF...")


class ConfiguracionFrame(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, bg=controller.color_fondo)
        self.controller = controller
        
        # Título de la sección
        titulo = tk.Label(
            self, 
            text="Configuración",
            font=("Arial", 16, "bold"),
            bg=controller.color_fondo
        )
        titulo.pack(pady=20)
        
        # Panel de pestañas
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Pestaña de datos
        tab_datos = tk.Frame(notebook, bg=controller.color_fondo)
        notebook.add(tab_datos, text="Datos")
        
        # Contenido de la pestaña de datos
        respaldo_frame = tk.LabelFrame(tab_datos, text="Respaldo de datos", bg=controller.color_fondo)
        respaldo_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Button(
            respaldo_frame,
            text="Crear copia de seguridad",
            bg=controller.color_primario,
            fg="white",
            width=20,
            relief="flat",
            command=lambda: messagebox.showinfo("Respaldo", "Creando copia de seguridad...")
        ).pack(pady=10)
        
        tk.Button(
            respaldo_frame,
            text="Restaurar datos",
            bg=controller.color_acento,
            fg="white",
            width=20,
            relief="flat",
            command=lambda: messagebox.showinfo("Restaurar", "Restaurando datos...")
        ).pack(pady=10)
        
        # Pestaña de apariencia
        tab_apariencia = tk.Frame(notebook, bg=controller.color_fondo)
        notebook.add(tab_apariencia, text="Apariencia")
        
        # Contenido de la pestaña de apariencia
        temas_frame = tk.LabelFrame(tab_apariencia, text="Temas", bg=controller.color_fondo)
        temas_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        temas = ["Claro", "Oscuro", "Azul", "Verde"]
        tema_var = tk.StringVar(value=temas[0])
        
        for tema in temas:
            tk.Radiobutton(
                temas_frame, 
                text=tema, 
                variable=tema_var, 
                value=tema,
                bg=controller.color_fondo
            ).pack(anchor="w", pady=5)
        
        aplicar_btn = tk.Button(
            temas_frame,
            text="Aplicar",
            bg=controller.color_primario,
            fg="white",
            width=10,
            relief="flat",
            command=lambda: messagebox.showinfo("Tema", f"Aplicando tema {tema_var.get()}")
        )
        aplicar_btn.pack(pady=10)
        
        # Pestaña de usuario
        tab_usuario = tk.Frame(notebook, bg=controller.color_fondo)
        notebook.add(tab_usuario, text="Usuario")
        
        # Contenido de la pestaña de usuario
        usuario_frame = tk.LabelFrame(tab_usuario, text="Información de Usuario", bg=controller.color_fondo)
        usuario_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        campos = [
            ("Nombre:", ""),
            ("Correo:", ""),
            ("Contraseña:", "")
        ]
        
        for i, (label_texto, valor) in enumerate(campos):
            tk.Label(usuario_frame, text=label_texto, bg=controller.color_fondo).grid(row=i, column=0, sticky="w", pady=10, padx=10)
            entry = tk.Entry(usuario_frame, width=30)
            entry.insert(0, valor)
            entry.grid(row=i, column=1, sticky="we", pady=10, padx=10)
        
        guardar_btn = tk.Button(
            usuario_frame,
            text="Guardar Cambios",
            bg=controller.color_primario,
            fg="white",
            width=15,
            relief="flat",
            command=lambda: messagebox.showinfo("Usuario", "Guardando información de usuario...")
        )
        guardar_btn.grid(row=len(campos), column=1, sticky="e", pady=20, padx=10)
