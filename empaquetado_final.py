"""
Script final para empaquetar el Sistema de Actividades
"""
import os
import subprocess
import sys

def main():
    print("=== Empaquetado Final: Sistema de Actividades ===\n")
    
    # Comando simple y directo de PyInstaller
    comando = [
        "pyinstaller",
        "--name=Sistema_Actividades",
        "--onefile",
        "--windowed",
        "--icon=icono.ico",
        "--add-data=sistema_actividades.db;.",
        "--hidden-import=PIL._tkinter_finder",
        "--clean",
        "main.py"
    ]
    
    # Si existe la carpeta icons, añadirla
    if os.path.exists("icons"):
        comando.insert(-1, "--add-data=icons;icons")
    
    print("Ejecutando PyInstaller con la configuración optimizada...")
    try:
        resultado = subprocess.run(comando, capture_output=True, text=True)
        
        # Verificar si se generó correctamente
        if os.path.exists(os.path.join("dist", "Sistema_Actividades.exe")):
            print("\n✅ ¡Ejecutable generado con éxito!")
            print(f"   Ubicación: {os.path.abspath(os.path.join('dist', 'Sistema_Actividades.exe'))}")
        else:
            print("\n❌ Error al generar el ejecutable:")
            print(resultado.stderr)
    except Exception as e:
        print(f"\n❌ Error durante la ejecución: {e}")
    
    input("\nPresione Enter para salir...")

if __name__ == "__main__":
    main()
