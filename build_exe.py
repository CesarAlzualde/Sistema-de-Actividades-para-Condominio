import os
import subprocess
import shutil
import sys
from PIL import Image
import io
import base64

# Directorio actual
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

def crear_icono():
    """Crea un icono simple para la aplicación si no existe"""
    icono_path = os.path.join(CURRENT_DIR, "icono.ico")
    
    if os.path.exists(icono_path):
        print("El icono ya existe, se usará el existente.")
        return
    
    try:
        # Intentaremos crear un icono básico con PIL
        from PIL import Image, ImageDraw
        
        # Crear una imagen 256x256 con fondo azul
        img = Image.new('RGB', (256, 256), color = (0, 120, 212))
        draw = ImageDraw.Draw(img)
        
        # Dibujar un círculo blanco
        draw.ellipse((48, 48, 208, 208), fill=(255, 255, 255))
        
        # Dibujar las letras "SA" en azul en el centro
        draw.rectangle((88, 88, 168, 168), fill=(0, 120, 212))
        
        # Guardar como .ico
        img.save(icono_path, format="ICO")
        print(f"Icono creado en {icono_path}")
    except Exception as e:
        print(f"No se pudo crear el icono automáticamente: {e}")
        print("Por favor, cree manualmente un archivo 'icono.ico'")

def instalar_pyinstaller():
    """Verifica si PyInstaller está instalado y lo instala si no lo está"""
    try:
        import PyInstaller
        print("PyInstaller ya está instalado.")
        return True
    except ImportError:
        print("PyInstaller no está instalado. Instalando...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("PyInstaller instalado correctamente.")
            return True
        except Exception as e:
            print(f"Error al instalar PyInstaller: {e}")
            return False

def crear_spec_file():
    """Crea un archivo .spec personalizado para PyInstaller"""
    spec_path = os.path.join(CURRENT_DIR, "Sistema_Actividades.spec")
    
    if os.path.exists(spec_path):
        print("El archivo .spec ya existe, se utilizará el existente.")
        return
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Detectamos archivos de base de datos
db_files = []
for file in os.listdir('.'):
    if file.endswith('.db') or file.endswith('.sqlite') or file.endswith('.sqlite3'):
        db_files.append((file, '.'))

# Lista de archivos adicionales para incluir
added_files = [
    # Incluir todos los archivos de base de datos encontrados
    *db_files,
    # Iconos y otros recursos
    ('icono.ico', '.'),
    # Agregar otras carpetas o archivos según sea necesario
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=['babel.numbers', 'tkcalendar', 'PIL._tkinter_finder'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Sistema Actividades',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icono.ico',
)
'''
    
    with open(spec_path, 'w') as f:
        f.write(spec_content)
    
    print(f"Archivo .spec creado en {spec_path}")

def crear_helper_module():
    """Crea un módulo auxiliar para manejar rutas en el ejecutable"""
    helper_path = os.path.join(CURRENT_DIR, "app_helper.py")
    
    if os.path.exists(helper_path):
        print("El módulo helper ya existe, se utilizará el existente.")
        return
        
    helper_content = '''import os
import sys

def get_resource_path(relative_path):
    """Obtiene la ruta absoluta al recurso, funciona tanto para desarrollo como para PyInstaller"""
    try:
        # PyInstaller crea una carpeta temporal y almacena la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)
'''
    
    with open(helper_path, 'w') as f:
        f.write(helper_content)
    
    print(f"Módulo helper creado en {helper_path}")

def modificar_gestor_db():
    """Modifica el GestorDB para que use la ruta correcta en el ejecutable"""
    gestor_db_path = os.path.join(CURRENT_DIR, "gestor_db.py")
    
    if not os.path.exists(gestor_db_path):
        print("No se encontró el archivo gestor_db.py")
        return

    # Leer el contenido actual
    with open(gestor_db_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Verificar si ya tiene la importación de app_helper
    if "from app_helper import get_resource_path" in content:
        print("El GestorDB ya está modificado para usar app_helper.")
        return
    
    # Añadir la importación al principio del archivo
    if "import os" in content:
        content = content.replace(
            "import os", 
            "import os\nfrom app_helper import get_resource_path"
        )
    else:
        # Si no hay import os, añadirlo después de los otros imports
        import_end = content.find("class GestorDB")
        content = content[:import_end] + "\nfrom app_helper import get_resource_path\n\n" + content[import_end:]
    
    # Modificar el constructor para usar get_resource_path
    if "self.db_path = nombre_db" in content:
        content = content.replace(
            "self.db_path = nombre_db", 
            "self.db_path = get_resource_path(nombre_db)"
        )
    
    # Guardar el archivo modificado
    with open(gestor_db_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Se ha modificado gestor_db.py para trabajar correctamente en el ejecutable.")

def generar_ejecutable():
    """Genera el ejecutable con PyInstaller"""
    # Limpiar carpetas anteriores si existen
    for folder in ['build', 'dist']:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    
    spec_file = os.path.join(CURRENT_DIR, "Sistema_Actividades.spec")
    if not os.path.exists(spec_file):
        print("No se encontró el archivo .spec")
        return False
    
    try:
        # Ejecutar PyInstaller
        print("Generando ejecutable con PyInstaller, por favor espere...")
        subprocess.check_call([sys.executable, "-m", "PyInstaller", spec_file])
        print("\n¡Ejecutable generado con éxito! Lo encontrarás en la carpeta 'dist'.")
        return True
    except Exception as e:
        print(f"Error al generar el ejecutable: {e}")
        return False

def main():
    print("=== Construcción de Ejecutable para Sistema de Actividades ===")
    
    # Comprobar si PyInstaller está instalado
    if not instalar_pyinstaller():
        print("No se puede continuar sin PyInstaller instalado.")
        return
    
    # Crear el icono para la aplicación
    crear_icono()
    
    # Crear el módulo helper
    crear_helper_module()
    
    # Modificar el gestor de DB
    modificar_gestor_db()
    
    # Crear el archivo .spec
    crear_spec_file()
    
    # Preguntar si desea continuar
    respuesta = input("\n¿Desea continuar y generar el ejecutable ahora? (s/n): ")
    if respuesta.lower() not in ['s', 'si', 'sí', 'y', 'yes']:
        print("Proceso cancelado. Puede ejecutar este script más tarde para generar el ejecutable.")
        return
    
    # Generar el ejecutable
    if generar_ejecutable():
        print("\n=== Instrucciones ===")
        print("1. Ve a la carpeta 'dist'")
        print("2. Allí encontrarás 'Sistema Actividades.exe'")
        print("3. Puedes mover este archivo a cualquier ubicación y ejecutarlo")
        print("4. Recuerda incluir su base de datos si es necesario")
        print("\n¡Gracias por usar Sistema de Actividades!")

if __name__ == "__main__":
    main()
