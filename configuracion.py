import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sqlite3
import shutil
import json
import datetime
from header_widget import HeaderWidget

class ConfiguracionUI(tk.Frame):
    """Panel de configuración para la aplicación."""
    
    def __init__(self, parent):
        """
        Inicializa el panel de configuración.
        
        Args:
            parent: La ventana padre.
        """
        super().__init__(parent, bg="#ecf0f1", padx=15, pady=15)
        self.parent = parent
        
        # Configuración por defecto
        self.config = {
            "db_path": "sistema_actividades.db",
            "backup_folder": "./backups"
        }
        
        # Cargar configuración existente si existe
        self.cargar_configuracion()
        
        # Configurar el frame
        self.pack(fill="both", expand=True)
        
        # Crear widgets
        self.crear_widgets()
    
    def crear_widgets(self):
        """Crea los widgets del panel de configuración."""
        # Encabezado personalizado
        header = HeaderWidget(
            self,
            "Configuración del Sistema",
            "icons/config.png",
            bg_color="#333333"  # Gris oscuro
        )
        header.pack(fill="x", expand=False)
        
        # Frame principal con mejor estructura
        main_frame = ttk.Frame(self, padding="20 20 20 10")
        main_frame.pack(fill="both", expand=True)
        
        # Contenedor principal
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill="both", expand=True)
        
        # Panel de configuración de base de datos con estilo card
        db_frame = ttk.LabelFrame(content_frame, text="Configuración de Base de Datos", padding=10)
        db_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Contenedor interno con grid
        db_inner = ttk.Frame(db_frame)
        db_inner.pack(fill="x", expand=True)
        db_inner.columnconfigure(1, weight=1)  # Para que los campos se expandan
        
        # Ruta actual de la BD con estilo mejorado
        ttk.Label(db_inner, text="Ruta actual:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=10)
        
        self.ruta_actual = ttk.Label(
            db_inner, 
            text=self.config['db_path'], 
            foreground="#0078D7",
            wraplength=450, 
            justify="left"
        )
        self.ruta_actual.grid(row=0, column=1, columnspan=2, sticky="w", pady=10)
        
        # Campo para nueva ruta
        ttk.Label(db_inner, text="Nueva ruta:").grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=10)
        
        # Frame para la entrada y el botón de examinar
        entrada_frame = ttk.Frame(db_inner)
        entrada_frame.grid(row=1, column=1, sticky="ew", pady=10)
        entrada_frame.columnconfigure(0, weight=1)  # Para que la entrada se expanda
        
        self.nueva_ruta_entry = ttk.Entry(entrada_frame, width=40)
        self.nueva_ruta_entry.grid(row=0, column=0, sticky="ew")
        
        examinar_btn = ttk.Button(
            entrada_frame, 
            text="Examinar", 
            style="Primary.TButton",
            command=self.seleccionar_ruta
        )
        examinar_btn.grid(row=0, column=1, padx=(5, 0))
        
        # Separador antes de botón aplicar
        ttk.Separator(db_inner, orient="horizontal").grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=10)
        
        # Frame para botones de acción
        btn_db_frame = ttk.Frame(db_inner)
        btn_db_frame.grid(row=3, column=0, columnspan=2, sticky="e", pady=5)
        
        # Botón aplicar cambio
        cambiar_ruta_btn = ttk.Button(
            btn_db_frame, 
            text="Aplicar Cambio", 
            style="Success.TButton",
            command=self.cambiar_ruta_bd
        )
        cambiar_ruta_btn.pack(side="right")
        
        # Panel de respaldo y restauración
        respaldo_frame = ttk.LabelFrame(content_frame, text="Respaldo y Restauración", padding=10)
        respaldo_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Container para botones de respaldo
        respaldo_inner = ttk.Frame(respaldo_frame)
        respaldo_inner.pack(fill="x", expand=True, padx=5, pady=5)
        
        # Información sobre respaldos
        info_label = ttk.Label(
            respaldo_inner,
            text="Los respaldos se guardarán en la carpeta 'backups' y tendrán la fecha y hora actual.",
            wraplength=500, 
            justify="left"
        )
        info_label.pack(anchor="w", pady=10)
        
        # Frame para los botones de respaldo
        backup_btn_frame = ttk.Frame(respaldo_inner)
        backup_btn_frame.pack(fill="x", expand=True, pady=5)
        
        # Botón realizar respaldo
        respaldo_btn = ttk.Button(
            backup_btn_frame, 
            text="Realizar Respaldo", 
            style="Primary.TButton",
            command=self.hacer_respaldo
        )
        respaldo_btn.pack(side="left", padx=5)
        
        # Botón restaurar desde respaldo
        restaurar_btn = ttk.Button(
            backup_btn_frame, 
            text="Restaurar desde Respaldo", 
            style="Accent.TButton",
            command=self.restaurar_respaldo
        )
        restaurar_btn.pack(side="left", padx=5)
        
        # Sección: Restaurar desde respaldo
        restore_frame = ttk.LabelFrame(content_frame, text="Restaurar desde Respaldo", padding=10)
        restore_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Contenedor interno para restauración
        restore_inner = ttk.Frame(restore_frame)
        restore_inner.pack(fill="x", expand=True, padx=5, pady=5)
        
        # Lista de respaldos disponibles
        ttk.Label(restore_inner, text="Seleccione un respaldo para restaurar:").pack(anchor="w", pady=(5, 10))
        
        # Crear un frame para la lista y la scrollbar
        list_frame = ttk.Frame(restore_inner)
        list_frame.pack(fill="x", expand=True, pady=5)
        
        # Lista de respaldos con estilo mejorado
        self.lista_respaldos = tk.Listbox(
            list_frame, 
            width=60, 
            height=6,
            font=("Segoe UI", 9),
            borderwidth=1,
            relief="solid"
        )
        self.lista_respaldos.pack(side="left", fill="both", expand=True)
        
        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.lista_respaldos.yview)
        scrollbar.pack(side="right", fill="y")
        self.lista_respaldos.configure(yscrollcommand=scrollbar.set)
        
        # Frame para botones de acción
        btn_restore_frame = ttk.Frame(restore_inner)
        btn_restore_frame.pack(fill="x", expand=False, pady=10, anchor="e")
        
        # Botón para restaurar el respaldo seleccionado
        restaurar_btn = ttk.Button(
            btn_restore_frame,
            text="Restaurar Seleccionado",
            style="Warning.TButton",
            command=self.restaurar_respaldo
        )
        restaurar_btn.pack(side="right", padx=5)
        
        # Botón para refrescar la lista
        refrescar_btn = ttk.Button(
            btn_restore_frame,
            text="Refrescar Lista",
            style="Primary.TButton",
            command=self.cargar_respaldos
        )
        refrescar_btn.pack(side="right", padx=5)
        
        # Panel para configuración de carpeta de respaldos
        backup_folder_frame = ttk.LabelFrame(content_frame, text="Carpeta de Respaldos", padding=10)
        backup_folder_frame.pack(fill="x", expand=False, padx=0, pady=10)
        
        # Contenedor interno con grid
        bf_inner = ttk.Frame(backup_folder_frame)
        bf_inner.pack(fill="x", expand=True)
        bf_inner.columnconfigure(1, weight=1)  # Para que los campos se expandan
        
        # Ruta actual de la carpeta de respaldos
        ttk.Label(bf_inner, text="Carpeta actual:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=10)
            
        self.ruta_backup = ttk.Label(
            bf_inner, 
            text=self.config['backup_folder'], 
            foreground="#0078D7",
            wraplength=450, 
            justify="left"
        )
        self.ruta_backup.grid(row=0, column=1, sticky="w", pady=10)
        
        # Botón para cambiar carpeta
        cambiar_carpeta_btn = ttk.Button(
            bf_inner,
            text="Cambiar Carpeta",
            style="Primary.TButton",
            command=self.cambiar_carpeta_backup
        )
        cambiar_carpeta_btn.grid(row=0, column=2, padx=5, pady=10)
        
        # Separador antes de botones inferiores
        ttk.Separator(content_frame, orient="horizontal").pack(fill="x", pady=(10, 5))
        
        # Botones inferiores
        botones_frame = ttk.Frame(content_frame)
        botones_frame.pack(fill="x", expand=False, pady=5, anchor="e")
        
        # Botón cerrar con estilo ttk
        cerrar_btn = ttk.Button(
            botones_frame,
            text="Cerrar",
            style="Accent.TButton",
            command=self.destroy
        )
        cerrar_btn.pack(side="right", padx=5)
        
        # Botón guardar configuración
        guardar_btn = ttk.Button(
            botones_frame,
            text="Guardar Configuración",
            style="Success.TButton",
            command=self.guardar_configuracion
        )
        guardar_btn.pack(side="right", padx=5)
        
        # Inicializar la carpeta de respaldos si no existe
        if not os.path.exists(self.config['backup_folder']):
            try:
                os.makedirs(self.config['backup_folder'])
            except Exception:
                pass
                
        # Actualizar lista de respaldos al inicio
        self.cargar_respaldos()
    
    def cargar_configuracion(self):
        """Carga la configuración desde el archivo JSON."""
        try:
            if os.path.exists("config.json"):
                with open("config.json", "r") as f:
                    self.config = json.load(f)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar configuración: {str(e)}")
    
    def guardar_configuracion(self):
        """Guarda la configuración en el archivo JSON."""
        try:
            with open("config.json", "w") as f:
                json.dump(self.config, f, indent=4)
            
            messagebox.showinfo("Configuración", "Configuración guardada correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar configuración: {str(e)}")
    
    def cambiar_ruta_bd(self):
        """Permite al usuario cambiar la ruta de la base de datos."""
        ruta_actual = self.config['db_path']
        nueva_ruta = self.nueva_ruta_entry.get()
        
        if not nueva_ruta:
            messagebox.showerror("Error", "Debe especificar una ruta para la base de datos")
            return
        
        # Confirmar si quiere mover la base de datos existente
        if os.path.exists(ruta_actual):
            if messagebox.askyesno("Confirmación", "¿Desea copiar la base de datos actual a la nueva ubicación?"):
                try:
                    # Crear directorios si no existen
                    os.makedirs(os.path.dirname(nueva_ruta), exist_ok=True)
                    shutil.copy2(ruta_actual, nueva_ruta)
                    messagebox.showinfo("Información", f"Base de datos copiada a {nueva_ruta}")
                except Exception as e:
                    messagebox.showerror("Error", f"Error al copiar la base de datos: {str(e)}")
                    return
        
        # Actualizar configuración
        self.config['db_path'] = nueva_ruta
        self.ruta_actual.config(text=nueva_ruta)
    
    def seleccionar_ruta(self):
        """Permite al usuario seleccionar una nueva ruta para la base de datos."""
        ruta = filedialog.asksaveasfilename(
            title="Seleccionar ubicación para la base de datos",
            filetypes=[("Archivos SQLite", "*.db"), ("Todos los archivos", "*.*")],
            defaultextension=".db"
        )
        
        if ruta:
            self.nueva_ruta_entry.delete(0, tk.END)
            self.nueva_ruta_entry.insert(0, ruta)
    
    def cambiar_carpeta_backup(self):
        """Permite al usuario cambiar la carpeta de respaldo."""
        carpeta = filedialog.askdirectory(
            title="Seleccionar carpeta para respaldos"
        )
        
        if not carpeta:
            return  # Usuario canceló
        
        # Actualizar configuración
        self.config['backup_folder'] = carpeta
        self.ruta_backup.config(text=carpeta)
        
        # Crear la carpeta si no existe
        if not os.path.exists(carpeta):
            try:
                os.makedirs(carpeta)
            except Exception as e:
                messagebox.showerror("Error", f"Error al crear carpeta de respaldo: {str(e)}")
    
    def hacer_respaldo(self):
        """Realiza un respaldo de la base de datos actual."""
        try:
            # Verificar que exista la carpeta de backups
            backup_folder = self.config['backup_folder']
            if not os.path.exists(backup_folder):
                os.makedirs(backup_folder)
                
            # Generar nombre del archivo de respaldo
            fecha_hora = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_folder, f"backup_{fecha_hora}.db")
            
            # Realizar la copia
            shutil.copy2(self.config['db_path'], backup_file)
            
            # Actualizar la lista de backups
            self.cargar_respaldos()
            
            messagebox.showinfo("Éxito", f"Respaldo creado correctamente en:\n{backup_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear el respaldo: {str(e)}")
    
    def cargar_respaldos(self):
        """Actualiza la lista de respaldos disponibles."""
        # Limpiar lista actual
        self.lista_respaldos.delete(0, tk.END)
        
        carpeta_backup = self.config['backup_folder']
        
        # Verificar si existe la carpeta de respaldos
        if not os.path.exists(carpeta_backup):
            return
            
        try:
            # Obtener lista de archivos de respaldo
            archivos = [f for f in os.listdir(carpeta_backup) if f.startswith("backup_") and f.endswith(".db")]
            
            # Ordenar por fecha (más reciente primero)
            archivos.sort(reverse=True)
            
            # Agregar a la lista
            for archivo in archivos:
                self.lista_respaldos.insert(tk.END, archivo)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al listar respaldos: {str(e)}")
    
    def restaurar_respaldo(self):
        """Restaura la base de datos desde un respaldo seleccionado."""
        # Verificar si hay alguna selección
        seleccion = self.lista_respaldos.curselection()
        
        if not seleccion:
            messagebox.showerror("Error", "Debe seleccionar un respaldo para restaurar")
            return
            
        # Obtener el nombre del archivo seleccionado
        archivo_backup = self.lista_respaldos.get(seleccion[0])
        ruta_backup = os.path.join(self.config['backup_folder'], archivo_backup)
        
        # Confirmar la restauración
        confirmar = messagebox.askyesno(
            "Confirmar Restauración", 
            f"¿Está seguro de restaurar desde el respaldo:\n{archivo_backup}?\n\nEsto sobrescribirá los datos actuales."
        )
        
        if not confirmar:
            return
            
        ruta_db = self.config['db_path']
        
        try:
            # Hacer respaldo de la base actual antes de restaurar
            fecha_hora = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(self.config['backup_folder'], f"pre_restauracion_{fecha_hora}.db")
            
            if os.path.exists(ruta_db):
                shutil.copy2(ruta_db, backup_file)
                messagebox.showinfo("Información", f"Se ha creado un respaldo previo a la restauración en:\n{backup_file}")
            
            # Restaurar desde el respaldo
            shutil.copy2(ruta_backup, ruta_db)
            
            messagebox.showinfo("Éxito", "Base de datos restaurada correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al restaurar: {str(e)}")


# Código de ejemplo para probar el panel de configuración
if __name__ == "__main__":
    # Crear ventana principal
    root = tk.Tk()
    root.title("Sistema de Actividades")
    root.geometry("300x200")
    
    # Función para abrir el panel de configuración
    def abrir_configuracion():
        ConfiguracionUI(root)
    
    # Botón para abrir el panel
    tk.Button(root, text="Abrir Configuración", command=abrir_configuracion).pack(pady=50)
    
    # Iniciar loop
    root.mainloop()
