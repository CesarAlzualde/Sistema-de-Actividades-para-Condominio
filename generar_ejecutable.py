"""
Script simplificado para generar un ejecutable del Sistema de Actividades.
"""
import os
import sys
import subprocess
import shutil

def main():
    print("=== Generando Ejecutable del Sistema de Actividades ===")
    
    # Verificar que exista la base de datos
    if not os.path.exists("sistema_actividades.db"):
        print("Error: No se encontró el archivo sistema_actividades.db")
        return
    
    # Verificar que exista el icono
    if not os.path.exists("icono.ico"):
        print("Error: No se encontró el archivo icono.ico")
        return
    
    # Crear directorio temporal para copiar archivos necesarios
    temp_dir = "_temp_build"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    
    # Copiar base de datos al directorio temporal
    shutil.copy("sistema_actividades.db", os.path.join(temp_dir, "sistema_actividades.db"))
    
    # Copiar icono al directorio temporal
    shutil.copy("icono.ico", os.path.join(temp_dir, "icono.ico"))
    
    # Contenido del archivo spec
    spec_content = """# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('_temp_build/sistema_actividades.db', '.'), ('icons', 'icons')],
    hiddenimports=['PIL._tkinter_finder'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Sistema_Actividades',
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
    icon='_temp_build/icono.ico',
    version='file_version_info.txt',
)
"""
    
    # Escribir archivo spec
    with open("sistema_ejecutable.spec", "w") as f:
        f.write(spec_content)
    
    # Crear archivo de información de versión
    version_info = """
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u''),
        StringStruct(u'FileDescription', u'Sistema de Actividades'),
        StringStruct(u'FileVersion', u'1.0.0'),
        StringStruct(u'InternalName', u'Sistema_Actividades'),
        StringStruct(u'LegalCopyright', u''),
        StringStruct(u'OriginalFilename', u'Sistema_Actividades.exe'),
        StringStruct(u'ProductName', u'Sistema de Actividades'),
        StringStruct(u'ProductVersion', u'1.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    with open("file_version_info.txt", "w") as f:
        f.write(version_info)
    
    # Ejecutar PyInstaller
    print("Ejecutando PyInstaller...")
    result = subprocess.run(["pyinstaller", "sistema_ejecutable.spec"], 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.PIPE,
                        text=True)
    
    # Mostrar resultado
    if result.returncode == 0:
        print("\n¡Ejecutable generado con éxito!")
        print("El archivo ejecutable se encuentra en la carpeta 'dist'")
    else:
        print("\nError al generar el ejecutable:")
        print(result.stderr)
    
    # Limpiar archivos temporales
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    
    # Mantener la ventana abierta hasta que el usuario presione una tecla
    input("\nPresione Enter para salir...")

if __name__ == "__main__":
    main()
