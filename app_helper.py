import os
import sys

def get_resource_path(relative_path):
    """
    Obtiene la ruta absoluta al recurso, funciona tanto para desarrollo como para PyInstaller.
    
    Cuando la aplicación se ejecuta como .exe (PyInstaller), los recursos están en sys._MEIPASS.
    Cuando se ejecuta en desarrollo, los recursos están en el directorio actual.
    
    Args:
        relative_path (str): Ruta relativa al archivo o recurso
        
    Returns:
        str: Ruta absoluta al recurso
    """
    try:
        # PyInstaller crea una carpeta temporal y almacena la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)
