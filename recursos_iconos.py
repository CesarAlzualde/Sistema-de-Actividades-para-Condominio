import tkinter as tk
from tkinter import ttk
import os
import base64
from io import BytesIO
from PIL import Image, ImageTk

# Iconos en formato base64 para no depender de archivos externos
# Todos son iconos simples, modernos y en formato PNG de 24x24 píxeles

ICONO_AGREGAR = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABmJLR0QA/wD/AP+gvaeTAAAA7UlEQVRIie2UMQrCQBBFX9QTeCILe0s7QcHWA1h4AS9gYSt4BJvYeQTPYKFYCKKNRfIthphsstlkA1b+ZpjZ/W9mdllYuggDYAa8gC2QHLivgQVQaNswDszDFuiaMPoFV2DsUlxU4OIKVFiUZVl5b9u2y0Tt2f6KxeGGW+AhxjE/iFTltRpcgAGwMi9SoKsuhVX7DBwV7z6GLfBUfKkGG2CkeC5dcqvBTnH6R/9zkAOl4qF0yXVhV4qnbkTiwmrTJjb+D7z5D4KJTXx1LQrp8NCLv1S8AdJQgS7Xu9DoYmxiBqyBu/GdhhRfKI84kLkDOAIAAAAASUVORK5CYII=
"""

ICONO_EDITAR = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABmJLR0QA/wD/AP+gvaeTAAAA9ElEQVRIie3UMUpDQRSF4S8RLCRNmjRpLFIFq4CltThLcA3uIGDrItyBS7BO5QJSCIKkSZPGMo3FneKR5L03vBCw8DSDc+bPnTsz3Ot/qtGt+AZLfJW1OURD4gxT7LDN6oSJVyTOscEuxKvjKU4wD7gHdDNCDfVDQh8LccefZf3ebYf6JsF/bV/gAtd4wltm9RW2uMRT5hx4yew/x1uoN2yG3NVXuMdQnP9QfzjHV1jjrUkwwmeFYI3RMcEGkyZBC/d4qZDMsMBzNjvFDe5wnQlOcI1bXFVMPrB/IvpHkun2e/7G3t/bFku+aPGGQQpa/x8IsllsvoEBVwAAAABJRU5ErkJggg==
"""

ICONO_REFRESCAR = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABmJLR0QA/wD/AP+gvaeTAAAA3klEQVRIie3UPUpDQRTF8Z9oESx8NjZpBCsrW8FVaOEWBMEduA4LSzs3YC9YWFhaWPgKVlaKoCIWN8VgmGTyMhYDDgyXO+f8Z+69M9xrWLWbaG/xlvWfcVpHvIWjsP6Mi7rEj/H+A/Ea50WJY/xiXiA+xaIutEzd4sdC3Fd9EwNcGmAkbuIk+TvGIdjBDl7C/hK7VeJPYYOfCvEW3io+2hg3Eagfcv6YA82KAvbEz/miqnDD7jKZySAZn+CqTqJtXIektyrE15PWZNJcHQSbJ+NbHNa9onsNq/4Ao1YvbVLvJSMAAAAASUVORK5CYII=
"""

ICONO_PERSONAS = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABmJLR0QA/wD/AP+gvaeTAAACfUlEQVRIidWVTUhUURSAv/dm1LJFRS0ibJEmKNpE9EMLjTDaSLVQqk27Nm2jRdQiolatWrSKok1BmxJpE9GPJLXRFkVF1CIICqJpUZhm5t6zh8w8Z+aN48IDD+7ce8537rn3vPfgf5NpNtnZGWcjyGmQ7UAPSAtkDPQNcAjogUxXdlx/kk0vzWy0s70jHgO5jtJguVdBI7gzleWVe3kBuro0Oqti96HuAPHCsAH5glIF3EzQ8P7IDuN5a+MLyLa3x1rwzAMNK4VRIqCMimO/U394JwBm1Xp1OiYlcGEOPnx1+DILjqK61SG5W62uGy/cFEh7RxwUl88LHw/B0QG4OQpe/l8Lnc3w4AzUFgIJo0IHQJOob3wnGu/AuTEIkpz3BB6/hrP3YeT7mo+yosJV0cZYvHcKyaqUGac/walBWIgMljSFlA9f4OlbyXlPZSPkQKAPwCW1UPJkCmp+OyLAk3EqSvyVYtRGJjRtAFBjlcRssfeVw84O2FgHr2YgdvB+Fmam4cw+2L4RBj9KznsAaK0CkxiRIKUyjVvgymFoiksyeToiGa+qFa4ehdY1uXBLFVBuChzGrV4wsgzRFPu74UDfytDkrmPD8HAEGiJqUyWU2VDVFw1o8ul97/KXA2A9XDwEextXOijxnVcpeT7kiPLDf2YTOvqvBjxdhaYbTbYxlkCqqwA0F6EMMIdhYoWDDDDLqfr68z3wcE3eOuf0AZNyCzjjtXnVJoxkTRZ8Acx8QeUBwE4gDhkH7uWIzHJ/N0ynjdYatb4fCWDHDuO5pdbo/XT+WFt3qXZLgGwtAn8H9Dkw5DykO9tqJkulBTk1vo3G5uwFNKPsAlpBa4AJlHHQlyDPQQarXNVfT+3+izFwssUAAAAASUVORK5CYII=
"""

ICONO_CANCELAR = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABmJLR0QA/wD/AP+gvaeTAAAAxElEQVRIie2TQQrCMBBF3xQP4c6FO8GFW+9/CA/hQlDciDcQKV2UQkXc+V0IpR2TtBHcOBCSzPzJTMhAREQE0AGugDpWeAO4Ax3bzQA5UAVOvQLmTUBvIXl4A33b/XtfCdjBvbki7TtbB4WTfAJMnN+nQGnSgyZw5w6wAEbO3kfJHyffbDssNhv8rInXIr0SuXiySCi5wE5y30MuvuRBr+QbOiV3G1GOZVnCjZ+Ff/gHLfE3SUK+9SYbH1JwpJNnERER8QHAQJZ9JghGGQAAAABJRU5ErkJggg==
"""

# Diccionario para almacenar los PhotoImage cargados
_ICONOS_CACHE = {}

def obtener_icono(nombre, tamano=(24, 24)):
    """
    Obtiene un icono a partir de su nombre
    
    Args:
        nombre: Nombre del icono (ej: 'agregar', 'editar', etc)
        tamano: Tuple con tamaño deseado
        
    Returns:
        PhotoImage con el icono cargado
    """
    global _ICONOS_CACHE
    
    # Clave única para este icono en caché
    cache_key = f"{nombre}_{tamano[0]}x{tamano[1]}"
    
    # Si ya está en caché, devolver la versión cacheada
    if cache_key in _ICONOS_CACHE:
        return _ICONOS_CACHE[cache_key]
    
    # Obtener el icono correcto según el nombre
    icono_base64 = ""
    if nombre.lower() == "agregar" or nombre.lower() == "add":
        icono_base64 = ICONO_AGREGAR
    elif nombre.lower() == "editar" or nombre.lower() == "edit":
        icono_base64 = ICONO_EDITAR
    elif nombre.lower() == "refrescar" or nombre.lower() == "refresh":
        icono_base64 = ICONO_REFRESCAR
    elif nombre.lower() == "personas" or nombre.lower() == "people":
        icono_base64 = ICONO_PERSONAS
    elif nombre.lower() == "cancelar" or nombre.lower() == "cancel":
        icono_base64 = ICONO_CANCELAR
    else:
        return None
    
    try:
        # Decodificar el icono desde base64 (limpiar espacios en blanco y saltos de línea)
        icono_base64 = icono_base64.strip()
        # Eliminar saltos de línea y espacios internos
        icono_base64 = ''.join(icono_base64.split())
        
        # Decodificar y cargar la imagen
        icono_data = base64.b64decode(icono_base64)
        icono_image = Image.open(BytesIO(icono_data))
        
        # Redimensionar si es necesario
        if tamano != (24, 24):
            icono_image = icono_image.resize(tamano, Image.LANCZOS)
        
        # Convertir a PhotoImage
        photo_image = ImageTk.PhotoImage(icono_image)
        
        # Guardar en caché
        _ICONOS_CACHE[cache_key] = photo_image
        
        return photo_image
        
    except Exception as e:
        print(f"Error al cargar icono {nombre}: {str(e)}")
        return None

def crear_boton_con_icono(parent, texto, nombre_icono, comando=None, estilo="TButton", 
                        tamano_icono=(16, 16), padding=(8, 5), compound=tk.LEFT):
    """
    Crea un botón con texto e icono
    
    Args:
        parent: Widget padre
        texto: Texto del botón
        nombre_icono: Nombre del icono (ej: 'agregar', 'editar', etc)
        comando: Función de callback
        estilo: Estilo ttk del botón (por ejemplo, Primary.TButton)
        tamano_icono: Tamaño del icono
        padding: Padding interno del botón
        compound: Posición del icono relativa al texto (LEFT, RIGHT, TOP, BOTTOM)
        
    Returns:
        Objeto Button creado
    """
    # Cargar icono
    icono = obtener_icono(nombre_icono, tamano_icono)
    
    # Crear botón
    # Detectar si estamos usando ttkbootstrap o ttk estándar
    import sys
    using_bootstrap = 'ttkbootstrap' in sys.modules
    
    if using_bootstrap:
        boton = ttk.Button(
            parent,
            text=texto,
            image=icono,
            compound=compound,
            bootstyle=estilo,
            command=comando
        )
    else:
        boton = ttk.Button(
            parent,
            text=texto,
            image=icono,
            compound=compound,
            style=estilo,
            command=comando
        )
    
    return boton
