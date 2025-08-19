import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import platform
from PIL import Image, ImageTk, ImageDraw
import time
from iconos_bootstrap import crear_boton_con_icono, ICONOS, boton_guardar, boton_cancelar

class ModalAsistencia(tk.Toplevel):
    """Ventana modal moderna para registrar asistencia de residentes del Conjunto Residencial Mirador del Este"""
    
    def __init__(self, parent, titulo="Registrar Asistencia", callback=None):
        """
        Inicializa la ventana modal moderna.
        
        Args:
            parent: Ventana padre
            titulo: Título de la ventana
            callback: Función a ejecutar al confirmar
        """
        super().__init__(parent)
        self.parent = parent
        self.callback = callback
        
        # Configurar la ventana como modal
        self.transient(parent)
        self.grab_set()
        
        # Configurar geometría
        ancho, alto = 450, 350
        self.geometry(f"{ancho}x{alto}")
        
        # Centrar la ventana
        self.centrar_ventana()
        
        # Configurar apariencia
        self.configure(bg="white")
        self.title("")  # Sin título en decoración de ventana
        
        # Quitar bordes de ventana en Windows
        if platform.system() == "Windows":
            self.overrideredirect(True)  # Quita bordes de ventana
        else:
            # En otros sistemas, mantener bordes pero sin título
            self.title("")
        
        # Crear los widgets
        self.crear_widgets(titulo)
        
        # Hacer que la ventana responda al escape y cierre
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.bind("<Escape>", lambda e: self.cerrar())
        
        # Permitir mover la ventana al arrastrar la barra de título
        self.barra_titulo.bind("<ButtonPress-1>", self.iniciar_movimiento)
        self.barra_titulo.bind("<ButtonRelease-1>", self.detener_movimiento)
        self.barra_titulo.bind("<B1-Motion>", self.mover_ventana)
        
        # Animación de entrada
        self.attributes('-alpha', 0.0)
        self.fade_in()
    
    def fade_in(self, alpha=0.0):
        """Anima la entrada de la ventana con fade in"""
        if alpha < 1.0:
            alpha += 0.1
            self.attributes('-alpha', alpha)
            self.after(20, lambda: self.fade_in(alpha))
    
    def iniciar_movimiento(self, event):
        """Inicia el movimiento de la ventana"""
        self.x = event.x
        self.y = event.y
    
    def mover_ventana(self, event):
        """Mueve la ventana según el arrastre del mouse"""
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.winfo_x() + deltax
        y = self.winfo_y() + deltay
        self.geometry(f"+{x}+{y}")
    
    def detener_movimiento(self, event):
        """Detiene el movimiento de la ventana"""
        self.x = None
        self.y = None
    
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        ancho = self.winfo_width()
        alto = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f'+{x}+{y}')
    
    def crear_widgets(self, titulo):
        """Crea los widgets de la interfaz"""
        # Frame principal con padding para simular bordes redondeados
        self.main_frame = ttk.Frame(self, style="Modal.TFrame")
        self.main_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Barra de título
        self.barra_titulo = ttk.Frame(self.main_frame, style="ModalTitle.TFrame")
        self.barra_titulo.pack(fill="x", padx=0, pady=0)
        
        # Título
        ttk.Label(
            self.barra_titulo, 
            text=titulo, 
            style="ModalTitle.TLabel",
            font=("Segoe UI", 14, "bold")
        ).pack(side="left", padx=15, pady=12)
        
        # Botón de cerrar con icono
        self.btn_cerrar = crear_boton_con_icono(
            self.barra_titulo,
            "",
            "cancelar",
            comando=self.cerrar,
            estilo="Modal.Close.TButton",
            tamano_icono=(14, 14)
        )
        self.btn_cerrar.pack(side="right", padx=(0, 5))
        
        # Contenido
        self.content = ttk.Frame(self.main_frame, style="ModalBody.TFrame", padding=(30, 20))
        self.content.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Información
        ttk.Label(
            self.content, 
            text="Ingrese el número de apartamento o identificador del residente:",
            style="ModalInfo.TLabel",
            font=("Segoe UI", 11)
        ).pack(fill="x", pady=(0, 15), anchor="w")
        
        # Campo de entrada
        self.entrada_frame = ttk.Frame(self.content, style="ModalBody.TFrame")
        self.entrada_frame.pack(fill="x", pady=10)
        
        self.entrada = ttk.Entry(
            self.entrada_frame,
            font=("Segoe UI", 12),
            width=30
        )
        self.entrada.pack(fill="x", ipady=5)
        self.entrada.focus_set()  # Foco automático al campo
        
        # Frame para botones (alineado abajo)
        self.botones_frame = ttk.Frame(self.content, style="ModalBody.TFrame")
        self.botones_frame.pack(fill="x", pady=(20, 0), side="bottom")
        
        # Botón para confirmar con icono
        self.btn_confirmar = crear_boton_con_icono(
            self.botones_frame,
            "Registrar Asistencia",
            "agregar",
            comando=self.confirmar,
            estilo="Success.TButton",
            tamano_icono=(16, 16)
        )
        self.btn_confirmar.pack(side="right", padx=(10, 0))
        
        # Botón para cancelar con icono
        self.btn_cancelar = crear_boton_con_icono(
            self.botones_frame,
            "Cancelar",
            "cancelar",
            comando=self.cerrar,
            estilo="Secondary.TButton",
            tamano_icono=(16, 16)
        )
        self.btn_cancelar.pack(side="right")
        
        # Habilitar entrada con Enter
        self.entrada.bind("<Return>", lambda e: self.confirmar())
    
    def confirmar(self):
        """Confirma la acción"""
        codigo = self.entrada.get().strip()
        # Si hay un callback, enviar el código
        if self.callback and codigo:
            self.callback(codigo)
        
        # Cerrar la ventana
        self.cerrar()
    
    def cerrar(self):
        """Cierra la ventana modal"""
        # Devolver el foco al padre
        self.parent.focus_set()
        self.destroy()

# Configurar estilos para la ventana modal
def configurar_estilos_modal(style, tema_claro=True):
    """
    Configura los estilos para la ventana modal
    
    Args:
        style: Objeto ttk.Style
        tema_claro: Si es tema claro u oscuro
    """
    if tema_claro:
        # Colores para tema claro
        fondo_modal = "white"
        texto_modal = "#212529"
        barra_titulo_bg = "#f8f9fa"
        borde_color = "#dee2e6"
    else:
        # Colores para tema oscuro
        fondo_modal = "#343a40"
        texto_modal = "#f8f9fa"
        barra_titulo_bg = "#212529"
        borde_color = "#495057"
    
    # Estilo del frame principal de la modal
    style.configure("Modal.TFrame", 
                  background=fondo_modal)
    
    # Estilo de la barra de título
    style.configure("ModalTitle.TFrame", 
                  background=barra_titulo_bg)
    
    # Estilo para el título
    style.configure("ModalTitle.TLabel", 
                  background=barra_titulo_bg,
                  foreground=texto_modal)
    
    # Estilo para el cuerpo del modal
    style.configure("ModalBody.TFrame", 
                  background=fondo_modal)
    
    # Estilo para textos informativos
    style.configure("ModalInfo.TLabel", 
                  background=fondo_modal,
                  foreground=texto_modal)
    
    # Botón de cerrar
    style.configure("Close.TButton", 
                  font=("Segoe UI", 16),
                  background=barra_titulo_bg,
                  foreground=texto_modal,
                  borderwidth=0,
                  padding=0)
    style.map("Close.TButton",
            background=[("active", barra_titulo_bg)],
            foreground=[("active", "#dc3545")])  # Rojo al hover

# Código de ejemplo para probar la ventana modal
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Sistema de Gestión - Mirador del Este")
    root.geometry("800x600")
    
    style = ttk.Style()
    style.theme_use("clam")  # Tema base limpio
    
    # Configurar estilos de botones de Bootstrap para la demo
    success_color = "#28a745"  # Verde Bootstrap
    success_hover = "#218838"  # Verde hover Bootstrap
    success_active = "#1e7e34" # Verde active Bootstrap
    
    style.configure("Success.TButton", 
                  foreground="white",
                  background=success_color,
                  padding=(10, 6),
                  font=("Segoe UI", 10))
    style.map("Success.TButton",
            foreground=[("active", "white")],
            background=[("active", success_hover), 
                        ("pressed", success_active)])
    
    secondary_color = "#6c757d"
    secondary_hover = "#5a6268"
    secondary_active = "#545b62"
    style.configure("Secondary.TButton", 
                  foreground="white",
                  background=secondary_color,
                  padding=(10, 6),
                  font=("Segoe UI", 10))
    style.map("Secondary.TButton",
            foreground=[("active", "white")],
            background=[("active", secondary_hover), 
                        ("pressed", secondary_active)])
    
    # Configurar estilos de la modal
    configurar_estilos_modal(style, tema_claro=True)
    
    # Función para abrir la modal
    def abrir_modal():
        def callback(codigo):
            print(f"Asistencia registrada para apartamento/residente: {codigo}")
        
        modal = ModalAsistencia(root, "Registrar Asistencia - Actividad", callback=callback)
        root.wait_window(modal)
    
    # Botón para abrir la modal
    btn = ttk.Button(
        root,
        text="Abrir Modal de Asistencia",
        command=abrir_modal
    )
    btn.pack(padx=20, pady=20)
    
    root.mainloop()
