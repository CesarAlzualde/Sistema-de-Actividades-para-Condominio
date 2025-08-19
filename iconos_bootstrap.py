"""
Módulo para proporcionar iconos basados en símbolos Unicode para aplicaciones ttkbootstrap.
Este enfoque elimina la dependencia de archivos externos de imagen.
"""

import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# Diccionario con símbolos Unicode que representan iconos comunes
ICONOS = {
    'agregar': '\u2795',       # ➕ Símbolo de suma
    'editar': '\u270E',        # ✎ Lápiz
    'refrescar': '\u21BB',     # ↻ Flecha circular
    'personas': '\u1F465',     # 👥 Personas
    'usuario': '\u1F464',      # 👤 Usuario
    'cancelar': '\u2716',      # ✖ Cruz
    'guardar': '\u1F4BE',      # 💾 Guardar
    'buscar': '\u1F50D',       # 🔍 Lupa
    'configuracion': '\u2699', # ⚙ Engranaje
    'eliminar': '\u1F5D1',     # 🗑 Papelera
    'calendario': '\u1F4C5',   # 📅 Calendario
    'menu': '\u2630',          # ☰ Menú hamburguesa
    'cerrar': '\u2715',        # ✕ Cruz (X)
    'exito': '\u2714',         # ✔ Check
    'error': '\u26A0',         # ⚠ Advertencia
    'info': '\u2139'           # ℹ Información
}

# Clases alternativas para íconos comunes
class Icono(ttk.Label):
    """Clase base para crear iconos basados en símbolos Unicode."""
    
    def __init__(self, parent, icono, bootstyle=None, **kwargs):
        """
        Crea un icono basado en un símbolo Unicode.
        
        Args:
            parent: Widget padre
            icono: Nombre del icono o símbolo Unicode directo
            bootstyle: Estilo Bootstrap (primary, success, etc.)
        """
        # Si se proporciona el nombre del icono, intentar obtenerlo del diccionario
        if icono in ICONOS:
            icono_texto = ICONOS[icono]
        else:
            icono_texto = icono
            
        # Configurar tamaño de fuente predeterminado si no se especifica
        if 'font' not in kwargs:
            kwargs['font'] = ('Segoe UI', 14)
            
        # Inicializar Label con el símbolo Unicode
        super().__init__(parent, text=icono_texto, bootstyle=bootstyle, **kwargs)

def crear_boton_con_icono(parent, texto, icono, command=None, bootstyle=None, 
                           compuesto=tk.LEFT, padding=(10, 6), **kwargs):
    """
    Crea un botón con texto e icono Unicode.
    
    Args:
        parent: Widget padre
        texto: Texto del botón
        icono: Nombre del icono o símbolo Unicode directo
        comando: Función de callback
        bootstyle: Estilo Bootstrap (primary, success, etc.)
        compuesto: Posición del icono relativa al texto (LEFT, RIGHT, TOP, BOTTOM)
        padding: Padding interno del botón
        
    Returns:
        Objeto Button creado
    """
    # Obtener el símbolo Unicode para el icono
    if icono in ICONOS:
        icono_texto = ICONOS[icono]
    else:
        icono_texto = icono
    
    # Añadir espacio entre icono y texto según la posición
    if compuesto == tk.LEFT:
        texto_completo = f"{icono_texto} {texto}"
    elif compuesto == tk.RIGHT:
        texto_completo = f"{texto} {icono_texto}"
    else:
        texto_completo = texto  # Para TOP y BOTTOM no funcionará bien con Unicode
        
    # Crear botón con el texto combinado
    return ttk.Button(
        parent,
        text=texto_completo,
        command=command,
        bootstyle=bootstyle,
        padding=padding,
        **kwargs
    )

# Funciones de conveniencia para crear botones comunes
def boton_agregar(parent, texto="Agregar", **kwargs):
    return crear_boton_con_icono(parent, texto, "agregar", bootstyle="success", **kwargs)

def boton_editar(parent, texto="Editar", **kwargs):
    return crear_boton_con_icono(parent, texto, "editar", bootstyle="info", **kwargs)

def boton_eliminar(parent, texto="Eliminar", **kwargs):
    return crear_boton_con_icono(parent, texto, "eliminar", bootstyle="danger", **kwargs)

def boton_guardar(parent, texto="Guardar", **kwargs):
    return crear_boton_con_icono(parent, texto, "guardar", bootstyle="primary", **kwargs)

def boton_cancelar(parent, texto="Cancelar", **kwargs):
    return crear_boton_con_icono(parent, texto, "cancelar", bootstyle="secondary", **kwargs)

# Ejemplo de uso
if __name__ == "__main__":
    app = ttk.Window("Iconos Bootstrap", themename="cosmo")
    app.geometry("400x300")
    
    frame = ttk.Frame(app, padding=20)
    frame.pack(fill="both", expand=True)
    
    # Ejemplos de botones con iconos
    boton_agregar(frame).pack(pady=5, fill="x")
    boton_editar(frame).pack(pady=5, fill="x")
    boton_eliminar(frame).pack(pady=5, fill="x")
    boton_guardar(frame).pack(pady=5, fill="x")
    boton_cancelar(frame).pack(pady=5, fill="x")
    
    # Ejemplo de iconos sueltos
    ttk.Label(frame, text="Ejemplos de iconos:").pack(pady=10)
    
    icono_frame = ttk.Frame(frame)
    icono_frame.pack(fill="x")
    
    for i, (nombre, simbolo) in enumerate(ICONOS.items()):
        if i >= 8: break  # Mostrar solo algunos iconos
        icon = Icono(icono_frame, nombre, bootstyle="primary")
        icon.grid(row=0, column=i, padx=5)
        ttk.Label(icono_frame, text=nombre).grid(row=1, column=i, padx=5)
    
    app.mainloop()
