import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os
import sys

# Diccionario para mantener referencias a las imágenes
# (evita que el recolector de basura las elimine)
_CACHED_IMAGES = {}

def cargar_icono(ruta, tamano=(16, 16), color=None):
    """
    Carga un icono desde la ruta especificada y lo redimensiona
    
    Args:
        ruta: Ruta al archivo de icono (PNG o SVG)
        tamano: Tuple con tamaño deseado (ancho, alto)
        color: Color para recolorear iconos monocromáticos (None para mantener color original)
        
    Returns:
        Objeto PhotoImage listo para usar en widgets
    """
    global _CACHED_IMAGES
    
    # Clave única para este icono en la caché
    cache_key = f"{ruta}_{tamano[0]}x{tamano[1]}_{color}"
    
    # Si ya está en caché, devolver la versión cacheada
    if cache_key in _CACHED_IMAGES:
        return _CACHED_IMAGES[cache_key]
    
    try:
        # Comprobar si existe el archivo
        if not os.path.exists(ruta):
            print(f"Error: No se encuentra el icono en {ruta}")
            return None
        
        # Cargar y redimensionar icono con PIL
        imagen = Image.open(ruta)
        imagen = imagen.resize(tamano, Image.LANCZOS)
        
        # Recolorear si se especificó un color
        if color is not None:
            # Solo para iconos monocromáticos
            if imagen.mode == 'RGBA':
                # Crear una capa de color
                capa_color = Image.new('RGBA', imagen.size, color=color)
                
                # Usar canal alfa original para aplicar color
                r, g, b, a = imagen.split()
                imagen = Image.merge('RGBA', (capa_color.split()[0], 
                                             capa_color.split()[1], 
                                             capa_color.split()[2], 
                                             a))
        
        # Convertir a PhotoImage
        photo_image = ImageTk.PhotoImage(imagen)
        
        # Guardar en caché para evitar que se elimine
        _CACHED_IMAGES[cache_key] = photo_image
        
        return photo_image
        
    except Exception as e:
        print(f"Error al cargar icono {ruta}: {str(e)}")
        return None

def crear_boton_con_icono(parent, texto, icono_ruta, comando=None, estilo="TButton", 
                         tamano_icono=(16, 16), padding=(8, 5), color_icono=None, compound=tk.LEFT):
    """
    Crea un botón con texto e icono
    
    Args:
        parent: Widget padre
        texto: Texto del botón
        icono_ruta: Ruta al archivo de icono
        comando: Función de callback
        estilo: Estilo ttk del botón (por ejemplo, Primary.TButton)
        tamano_icono: Tamaño del icono
        padding: Padding interno del botón
        color_icono: Color para el icono (None para mantener original)
        compound: Posición del icono relativa al texto (LEFT, RIGHT, TOP, BOTTOM)
        
    Returns:
        Objeto Button creado
    """
    # Cargar icono
    icono = cargar_icono(icono_ruta, tamano_icono, color_icono)
    
    # Crear botón
    boton = ttk.Button(
        parent,
        text=texto,
        image=icono,
        compound=compound,
        style=estilo,
        command=comando
    )
    
    return boton
