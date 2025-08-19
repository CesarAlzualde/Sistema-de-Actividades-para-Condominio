"""
Script para empaquetar la aplicación como un ejecutable de Windows.
"""
import PyInstaller.__main__
import os

# Directorio base del proyecto
base_dir = os.path.abspath(os.path.dirname(__file__))

# Lista de archivos y recursos a incluir
extra_files = [
    # Base de datos
    ('sistema_actividades.db', '.'),
    
    # Archivos de íconos
    ('iconos/*.png', 'iconos'),
    
    # Cualquier otro archivo de recursos que necesite incluirse
]

# Opciones de PyInstaller
options = [
    'main.py',  # Script principal
    '--name=Sistema_Actividades',  # Nombre del ejecutable
    '--onefile',  # Crear un solo archivo ejecutable
    '--windowed',  # Aplicación de ventana (sin consola)
    '--icon=iconos/app_icon.png',  # Ícono de la aplicación (si existe)
    '--add-data=sistema_actividades.db;.',  # Base de datos
    '--add-data=iconos;iconos',  # Carpeta de íconos
    '--hidden-import=PIL._tkinter_finder',  # Imports ocultos necesarios
    '--hidden-import=babel.numbers',  # Para ttkbootstrap
    '--clean',  # Limpiar caché antes de construir
]

# Ejecutar PyInstaller
PyInstaller.__main__.run(options)

print("¡Empaquetado completado!")
print("El ejecutable se encuentra en la carpeta 'dist'.")
