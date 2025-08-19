import sqlite3
import os
from gestor_db import GestorDB

def actualizar_base_datos(db_path="sistema_actividades.db"):
    """
    Actualiza la estructura de la base de datos para soportar las nuevas funcionalidades:
    - Gestión de remodelaciones
    - Control de acceso de vehículos y personas
    
    Args:
        db_path: Ruta al archivo de base de datos SQLite
    """
    print(f"Actualizando base de datos: {db_path}")
    
    # Usar el gestor de base de datos existente
    db = GestorDB(db_path)
    
    # 1. Crear tabla de remodelaciones
    db.cursor.execute('''
    CREATE TABLE IF NOT EXISTS remodelaciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        descripcion TEXT,
        area TEXT NOT NULL,
        fecha_inicio TEXT NOT NULL,
        fecha_fin TEXT,
        presupuesto REAL,
        estado TEXT NOT NULL,
        responsable TEXT,
        notas TEXT
    )
    ''')
    
    # 2. Crear tabla de gastos de remodelación
    db.cursor.execute('''
    CREATE TABLE IF NOT EXISTS gastos_remodelacion (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        remodelacion_id INTEGER,
        concepto TEXT NOT NULL,
        monto REAL NOT NULL,
        fecha TEXT NOT NULL,
        proveedor TEXT,
        factura_referencia TEXT,
        FOREIGN KEY (remodelacion_id) REFERENCES remodelaciones(id)
    )
    ''')
    
    # 3. Crear tabla de visitantes
    db.cursor.execute('''
    CREATE TABLE IF NOT EXISTS visitantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        documento_identidad TEXT,
        telefono TEXT,
        motivo_visita TEXT,
        residente_visitado TEXT,
        notas TEXT
    )
    ''')
    
    # 4. Crear tabla de registro de acceso (entradas y salidas)
    db.cursor.execute('''
    CREATE TABLE IF NOT EXISTS registros_acceso (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        visitante_id INTEGER,
        tipo_visitante TEXT NOT NULL,
        fecha_entrada TEXT NOT NULL,
        hora_entrada TEXT NOT NULL,
        fecha_salida TEXT,
        hora_salida TEXT,
        vehiculo_placa TEXT,
        tipo_vehiculo TEXT,
        autorizado_por TEXT,
        observaciones TEXT,
        FOREIGN KEY (visitante_id) REFERENCES visitantes(id)
    )
    ''')
    
    # Commit para guardar cambios
    db.connection.commit()
    
    # Verificar que las tablas fueron creadas
    tablas = []
    db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    for tabla in db.cursor.fetchall():
        tablas.append(tabla['name'])
    
    print("Tablas en la base de datos:")
    for tabla in tablas:
        print(f"- {tabla}")
    
    print("\nActualización de base de datos completada.")
    db.cerrar()

if __name__ == "__main__":
    actualizar_base_datos()
