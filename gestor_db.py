import sqlite3
import datetime
import os
from app_helper import get_resource_path

class GestorDB:
    """Clase para gestionar operaciones CRUD en la base de datos SQLite."""
    
    def __init__(self, db_file="sistema_actividades.db"):
        """Inicializa la conexión a la base de datos."""
        self.db_file = db_file  # Guardar el nombre del archivo como atributo
        # Usar get_resource_path para obtener la ruta correcta en ejecutable y desarrollo
        db_path = get_resource_path(db_file)
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row  # Para acceder a columnas por nombre
        self.cursor = self.connection.cursor()
        self.inicializar_db()
    
    def inicializar_db(self):
        """Crea las tablas si no existen."""
        # Tabla de actividades
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha TEXT NOT NULL,
            descripcion TEXT
        )
        ''')
        
        # Tabla de asistencias
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actividad_id INTEGER,
            nombre_residente TEXT NOT NULL,
            fecha_registro TEXT NOT NULL,
            FOREIGN KEY (actividad_id) REFERENCES actividades(id)
        )
        ''')
        
        self.connection.commit()
    
    def cerrar(self):
        """Cierra la conexión a la base de datos."""
        if self.connection:
            self.connection.close()
    
    # ----- OPERACIONES CRUD PARA ACTIVIDADES -----
    
    def insertar_actividad(self, nombre, fecha, descripcion="", responsable="", participantes_esperados=None, fecha_creacion=None):
        """Inserta una nueva actividad en la base de datos."""
        # Si no se proporciona fecha_creacion, usar la actual
        if fecha_creacion is None:
            fecha_creacion = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.cursor.execute('''
        INSERT INTO actividades (
            nombre, fecha, descripcion, responsable, 
            participantes_esperados, fecha_creacion, activo
        )
        VALUES (?, ?, ?, ?, ?, ?, 1)
        ''', (nombre, fecha, descripcion, responsable, participantes_esperados, fecha_creacion))
        
        self.connection.commit()
        return self.cursor.lastrowid
    
    def consultar_actividades(self):
        """Consulta todas las actividades."""
        self.cursor.execute('SELECT * FROM actividades')
        return self.cursor.fetchall()
        
    def obtener_todas_actividades(self):
        """Alias para consultar_actividades para mantener compatibilidad."""
        return self.consultar_actividades()
    
    def consultar_actividad(self, actividad_id):
        """Consulta una actividad por su ID."""
        self.cursor.execute('SELECT * FROM actividades WHERE id = ?', (actividad_id,))
        return self.cursor.fetchone()
    
    def actualizar_actividad(self, actividad_id, nombre, fecha, descripcion, responsable="", participantes_esperados=None):
        """Actualiza una actividad existente."""
        self.cursor.execute('''
        UPDATE actividades
        SET nombre = ?, fecha = ?, descripcion = ?, 
            responsable = ?, participantes_esperados = ?
        WHERE id = ?
        ''', (nombre, fecha, descripcion, responsable, participantes_esperados, actividad_id))
        
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def eliminar_actividad(self, actividad_id):
        """Elimina una actividad por su ID."""
        self.cursor.execute('DELETE FROM actividades WHERE id = ?', (actividad_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    # ----- OPERACIONES CRUD PARA ASISTENCIAS -----
    
    def insertar_asistencia(self, actividad_id, nombre_residente):
        """Registra una nueva asistencia."""
        fecha_registro = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.cursor.execute('''
        INSERT INTO asistencias (actividad_id, nombre_residente, fecha_registro)
        VALUES (?, ?, ?)
        ''', (actividad_id, nombre_residente, fecha_registro))
        
        self.connection.commit()
        return self.cursor.lastrowid
    
    def consultar_asistencias(self, actividad_id=None):
        """Consulta asistencias, opcionalmente filtradas por actividad."""
        if actividad_id:
            self.cursor.execute('''
            SELECT a.*, act.nombre as actividad_nombre
            FROM asistencias a
            JOIN actividades act ON a.actividad_id = act.id
            WHERE a.actividad_id = ?
            ''', (actividad_id,))
        else:
            self.cursor.execute('''
            SELECT a.*, act.nombre as actividad_nombre
            FROM asistencias a
            JOIN actividades act ON a.actividad_id = act.id
            ''')
        
        return self.cursor.fetchall()
    
    def consultar_asistencia(self, asistencia_id):
        """Consulta una asistencia por su ID."""
        self.cursor.execute('''
        SELECT a.*, act.nombre as actividad_nombre
        FROM asistencias a
        JOIN actividades act ON a.actividad_id = act.id
        WHERE a.id = ?
        ''', (asistencia_id,))
        
        return self.cursor.fetchone()
    
    def actualizar_asistencia(self, asistencia_id, actividad_id, nombre_residente):
        """Actualiza una asistencia existente."""
        self.cursor.execute('''
        UPDATE asistencias
        SET actividad_id = ?, nombre_residente = ?
        WHERE id = ?
        ''', (actividad_id, nombre_residente, asistencia_id))
        
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def eliminar_asistencia(self, asistencia_id):
        """Elimina una asistencia por su ID."""
        self.cursor.execute('DELETE FROM asistencias WHERE id = ?', (asistencia_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0


# Código de ejemplo para probar la clase
if __name__ == "__main__":
    # Crear una instancia de la base de datos
    db = GestorDB()
    
    # Insertar algunas actividades de prueba
    actividad1_id = db.insertar_actividad(
        nombre="Taller de Manualidades", 
        fecha="2025-07-01",
        descripcion="Taller para crear artesanías")
        
    actividad2_id = db.insertar_actividad(
        nombre="Clase de Cocina", 
        fecha="2025-07-05",
        descripcion="Aprenderemos a preparar pasteles")
    
    print(f"Actividades creadas con IDs: {actividad1_id}, {actividad2_id}")
    
    # Consultar todas las actividades
    actividades = db.consultar_actividades()
    print("\nLista de actividades:")
    for actividad in actividades:
        print(f"ID: {actividad['id']}, Nombre: {actividad['nombre']}, Fecha: {actividad['fecha']}")
    
    # Insertar algunas asistencias
    asistencia1_id = db.insertar_asistencia(actividad1_id, "Juan Pérez")
    asistencia2_id = db.insertar_asistencia(actividad1_id, "María García")
    asistencia3_id = db.insertar_asistencia(actividad2_id, "Carlos López")
    
    print(f"\nAsistencias registradas con IDs: {asistencia1_id}, {asistencia2_id}, {asistencia3_id}")
    
    # Consultar asistencias para la actividad 1
    asistencias = db.consultar_asistencias(actividad1_id)
    print(f"\nAsistencias para la actividad {actividad1_id}:")
    for asistencia in asistencias:
        print(f"ID: {asistencia['id']}, Residente: {asistencia['nombre_residente']}, " \
              f"Fecha: {asistencia['fecha_registro']}, Actividad: {asistencia['actividad_nombre']}")
    
    # Actualizar una actividad
    db.actualizar_actividad(
        actividad1_id,
        nombre="Taller de Manualidades Avanzadas",
        fecha="2025-07-02",
        descripcion="Taller para crear artesanías avanzadas"
    )
    
    # Verificar la actualización
    actividad_actualizada = db.consultar_actividad(actividad1_id)
    print(f"\nActividad actualizada: {actividad_actualizada['nombre']} " \
          f"({actividad_actualizada['fecha']})")
    
    # Eliminar una asistencia
    db.eliminar_asistencia(asistencia3_id)
    print(f"\nSe eliminó la asistencia con ID {asistencia3_id}")
    
    # Consultar todas las asistencias restantes
    todas_asistencias = db.consultar_asistencias()
    print("\nAsistencias restantes:")
    for asistencia in todas_asistencias:
        print(f"ID: {asistencia['id']}, Residente: {asistencia['nombre_residente']}, " \
              f"Actividad: {asistencia['actividad_nombre']}")
    
    # Cerrar la conexión
    db.cerrar()
    print("\nOperaciones CRUD completadas con éxito.")
