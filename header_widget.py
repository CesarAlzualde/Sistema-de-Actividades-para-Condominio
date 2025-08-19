import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class HeaderWidget(ttk.Frame):
    """Componente de encabezado reutilizable con icono, título y color personalizado"""
    
    def __init__(self, parent, title, icon_path, bg_color="#0078D7"):
        """
        Inicializa el encabezado.
        
        Args:
            parent: Widget padre
            title: Texto del título
            icon_path: Ruta al archivo de icono
            bg_color: Color de fondo en formato hexadecimal
        """
        super().__init__(parent, style="Header.TFrame")
        
        # Variables de instancia
        self.parent = parent
        self.title = title
        self.icon_path = icon_path
        self.bg_color = bg_color
        
        # Crear un estilo específico para este encabezado
        self.style = ttk.Style()
        self.style.configure("Header.TFrame", background=bg_color)
        self.style.configure("Header.TLabel", background=bg_color, foreground="white")
        
        # Cargar y redimensionar icono
        self._load_icon()
        
        # Crear componentes internos
        self._create_widgets()
    
    def _load_icon(self):
        """Carga y redimensiona el icono"""
        try:
            # Cargar imagen
            original_image = Image.open(self.icon_path)
            
            # Redimensionar manteniendo la proporción
            icon_size = 48  # Tamaño deseado
            original_image = original_image.resize((icon_size, icon_size), Image.LANCZOS)
            
            # Convertir a formato Tkinter
            self.icon = ImageTk.PhotoImage(original_image)
        except Exception as e:
            print(f"Error al cargar icono {self.icon_path}: {e}")
            self.icon = None
    
    def _create_widgets(self):
        """Crea los widgets del encabezado"""
        # Frame principal con color de fondo personalizado
        self.configure(padding=(15, 10), style="Header.TFrame")
        
        # Contenedor para organizar elementos horizontalmente
        content_frame = ttk.Frame(self, style="Header.TFrame")
        content_frame.pack(fill="x", expand=True)
        
        # Mostrar icono (si está disponible)
        if self.icon:
            icon_label = ttk.Label(content_frame, image=self.icon, style="Header.TLabel")
            icon_label.pack(side="left", padx=(0, 10))
        
        # Contenedor para título y subtítulo (si es necesario)
        text_frame = ttk.Frame(content_frame, style="Header.TFrame")
        text_frame.pack(side="left", fill="both", expand=True)
        
        # Título en fuente grande
        title_label = ttk.Label(
            text_frame, 
            text=self.title,
            font=("Segoe UI", 18, "bold"),
            style="Header.TLabel"
        )
        title_label.pack(anchor="w")
        
        # Línea divisoria debajo del encabezado
        separator = ttk.Separator(self, orient="horizontal")
        separator.pack(fill="x", pady=(10, 0))

# Código de ejemplo para probar la clase
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("600x200")
    
    # Probar el encabezado
    header = HeaderWidget(
        root, 
        "Registro de Actividades", 
        "icons/activities.png",
        bg_color="#0078D7"
    )
    header.pack(fill="x", expand=False)
    
    root.mainloop()
