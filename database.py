import sqlite3
import os
import datetime

class Database:
    """Clase para manejar la base de datos SQLite del sistema de actividades."""
    
    def __init__(self, db_file="sistema_actividades.db"):
        """Inicializa la conexión a la base de datos.
        
        Args:
            db_file (str): Ruta del archivo de base de datos.
        """
        # Obtener la ruta absoluta para el archivo de base de datos
        self.db_path = db_file
        
        # Verificar si la base de datos existe, si no, crearla
        self.connection = sqlite3.connect(self.db_path)
        self.cursor = self.connection.cursor()
        
        # Crear las tablas si no existen
        self.create_tables()
    
    def create_tables(self):
        """Crea las tablas necesarias en la base de datos si no existen."""
        
        # Tabla de actividades
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha TEXT NOT NULL,
            descripcion TEXT,
            responsable TEXT,
            participantes_esperados INTEGER,
            fecha_creacion TEXT,
            activo INTEGER DEFAULT 1
        )
        ''')
        
        # Tabla de asistencias
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actividad_id INTEGER,
            nombre_residente TEXT NOT NULL,
            fecha_registro TEXT NOT NULL,
            asistio INTEGER DEFAULT 0,
            comentario TEXT,
            FOREIGN KEY (actividad_id) REFERENCES actividades(id)
        )
        ''')
        
        # Tabla de participantes (para manejar lista de participantes)
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS participantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            documento TEXT,
            telefono TEXT,
            email TEXT,
            activo INTEGER DEFAULT 1
        )
        ''')
        
        # Tabla para configuraciones del sistema
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuraciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clave TEXT UNIQUE,
            valor TEXT,
            descripcion TEXT
        )
        ''')
        
        self.connection.commit()
    
    def close(self):
        """Cierra la conexión a la base de datos."""
        if self.connection:
            self.connection.close()
    
    # ---- Métodos para manipular actividades ----
    
    def agregar_actividad(self, nombre, fecha, descripcion="", responsable="", participantes_esperados=0):
        """Agrega una nueva actividad a la base de datos.
        
        Args:
            nombre (str): Nombre de la actividad.
            fecha (str): Fecha de la actividad (formato YYYY-MM-DD).
            descripcion (str, opcional): Descripción de la actividad.
            responsable (str, opcional): Responsable de la actividad.
            participantes_esperados (int, opcional): Número esperado de participantes.
            
        Returns:
            int: ID de la actividad insertada.
        """
        fecha_creacion = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.cursor.execute('''
        INSERT INTO actividades (nombre, fecha, descripcion, responsable, participantes_esperados, fecha_creacion)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (nombre, fecha, descripcion, responsable, participantes_esperados, fecha_creacion))
        
        self.connection.commit()
        return self.cursor.lastrowid
    
    def obtener_actividades(self):
        """Obtiene todas las actividades activas.
        
        Returns:
            list: Lista de actividades.
        """
        self.cursor.execute('''
        SELECT id, nombre, fecha, descripcion, responsable, participantes_esperados
        FROM actividades
        WHERE activo = 1
        ORDER BY fecha DESC
        ''')
        
        return self.cursor.fetchall()
    
    def obtener_actividad(self, actividad_id):
        """Obtiene una actividad por su ID.
        
        Args:
            actividad_id (int): ID de la actividad.
            
        Returns:
            tuple: Datos de la actividad o None si no existe.
        """
        self.cursor.execute('''
        SELECT id, nombre, fecha, descripcion, responsable, participantes_esperados
        FROM actividades
        WHERE id = ? AND activo = 1
        ''', (actividad_id,))
        
        return self.cursor.fetchone()
    
    def actualizar_actividad(self, actividad_id, nombre, fecha, descripcion, responsable, participantes_esperados):
        """Actualiza una actividad existente.
        
        Args:
            actividad_id (int): ID de la actividad a actualizar.
            nombre (str): Nuevo nombre de la actividad.
            fecha (str): Nueva fecha de la actividad.
            descripcion (str): Nueva descripción de la actividad.
            responsable (str): Nuevo responsable de la actividad.
            participantes_esperados (int): Nuevo número esperado de participantes.
            
        Returns:
            bool: True si la actualización fue exitosa, False en caso contrario.
        """
        try:
            self.cursor.execute('''
            UPDATE actividades
            SET nombre = ?, fecha = ?, descripcion = ?, responsable = ?, participantes_esperados = ?
            WHERE id = ? AND activo = 1
            ''', (nombre, fecha, descripcion, responsable, participantes_esperados, actividad_id))
            
            self.connection.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error al actualizar actividad: {e}")
            return False
    
    def eliminar_actividad(self, actividad_id):
        """Marca una actividad como eliminada (no la borra físicamente).
        
        Args:
            actividad_id (int): ID de la actividad a eliminar.
            
        Returns:
            bool: True si la eliminación fue exitosa, False en caso contrario.
        """
        try:
            self.cursor.execute('''
            UPDATE actividades
            SET activo = 0
            WHERE id = ?
            ''', (actividad_id,))
            
            self.connection.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error al eliminar actividad: {e}")
            return False
    
    # ---- Métodos para manipular asistencias ----
    
    def registrar_asistencia(self, actividad_id, nombre_residente, asistio=1, comentario=""):
        """Registra la asistencia de un residente a una actividad.
        
        Args:
            actividad_id (int): ID de la actividad.
            nombre_residente (str): Nombre del residente.
            asistio (int, opcional): 1 si asistió, 0 si no.
            comentario (str, opcional): Comentario adicional.
            
        Returns:
            int: ID de la asistencia registrada.
        """
        fecha_registro = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Verificar si ya existe un registro para este residente y actividad
        self.cursor.execute('''
        SELECT id FROM asistencias
        WHERE actividad_id = ? AND nombre_residente = ?
        ''', (actividad_id, nombre_residente))
        
        existing = self.cursor.fetchone()
        
        if existing:
            # Actualizar el registro existente
            self.cursor.execute('''
            UPDATE asistencias
            SET asistio = ?, comentario = ?, fecha_registro = ?
            WHERE id = ?
            ''', (asistio, comentario, fecha_registro, existing[0]))
            
            self.connection.commit()
            return existing[0]
        else:
            # Crear un nuevo registro
            self.cursor.execute('''
            INSERT INTO asistencias (actividad_id, nombre_residente, fecha_registro, asistio, comentario)
            VALUES (?, ?, ?, ?, ?)
            ''', (actividad_id, nombre_residente, fecha_registro, asistio, comentario))
            
            self.connection.commit()
            return self.cursor.lastrowid
    
    def obtener_asistencias_por_actividad(self, actividad_id):
        """Obtiene todas las asistencias para una actividad.
        
        Args:
            actividad_id (int): ID de la actividad.
            
        Returns:
            list: Lista de asistencias.
        """
        self.cursor.execute('''
        SELECT id, nombre_residente, fecha_registro, asistio, comentario
        FROM asistencias
        WHERE actividad_id = ?
        ORDER BY nombre_residente
        ''', (actividad_id,))
        
        return self.cursor.fetchall()
    
    def obtener_resumen_asistencia(self, actividad_id):
        """Obtiene un resumen de asistencia para una actividad.
        
        Args:
            actividad_id (int): ID de la actividad.
            
        Returns:
            dict: Diccionario con el resumen de asistencia.
        """
        self.cursor.execute('''
        SELECT COUNT(*) as total, SUM(asistio) as asistieron
        FROM asistencias
        WHERE actividad_id = ?
        ''', (actividad_id,))
        
        resultado = self.cursor.fetchone()
        if resultado:
            total = resultado[0] or 0
            asistieron = resultado[1] or 0
            return {
                "total": total,
                "asistieron": asistieron,
                "no_asistieron": total - asistieron,
                "porcentaje_asistencia": (asistieron / total * 100) if total > 0 else 0
            }
        return {
            "total": 0,
            "asistieron": 0,
            "no_asistieron": 0,
            "porcentaje_asistencia": 0
        }
    
    # ---- Métodos para manipular participantes ----
    
    def agregar_participante(self, nombre, documento="", telefono="", email=""):
        """Agrega un nuevo participante a la base de datos.
        
        Args:
            nombre (str): Nombre del participante.
            documento (str, opcional): Número de documento del participante.
            telefono (str, opcional): Teléfono del participante.
            email (str, opcional): Correo electrónico del participante.
            
        Returns:
            int: ID del participante insertado.
        """
        self.cursor.execute('''
        INSERT INTO participantes (nombre, documento, telefono, email)
        VALUES (?, ?, ?, ?)
        ''', (nombre, documento, telefono, email))
        
        self.connection.commit()
        return self.cursor.lastrowid
    
    def obtener_participantes(self):
        """Obtiene todos los participantes activos.
        
        Returns:
            list: Lista de participantes.
        """
        self.cursor.execute('''
        SELECT id, nombre, documento, telefono, email
        FROM participantes
        WHERE activo = 1
        ORDER BY nombre
        ''')
        
        return self.cursor.fetchall()
    
    # ---- Métodos para backup y restauración ----
    
    def crear_backup(self, ruta_backup):
        """Crea una copia de seguridad de la base de datos.
        
        Args:
            ruta_backup (str): Ruta donde se guardará la copia de seguridad.
            
        Returns:
            bool: True si la copia fue exitosa, False en caso contrario.
        """
        try:
            # Asegurar que la conexión está al día
            self.connection.commit()
            
            # Crear una copia de la base de datos
            backup_conn = sqlite3.connect(ruta_backup)
            with backup_conn:
                self.connection.backup(backup_conn)
            backup_conn.close()
            return True
        except sqlite3.Error as e:
            print(f"Error al crear backup: {e}")
            return False


# Ejemplo de uso
if __name__ == "__main__":
    # Este código se ejecutará solo si se corre este archivo directamente
    db = Database()
    
    # Ejemplo: Agregar una actividad
    actividad_id = db.agregar_actividad(
        nombre="Taller de Pintura", 
        fecha="2025-07-01", 
        descripcion="Taller de pintura para residentes", 
        responsable="María López", 
        participantes_esperados=15
    )
    
    print(f"Actividad agregada con ID: {actividad_id}")
    
    # Ejemplo: Agregar participantes
    db.agregar_participante("Juan Pérez", "12345678", "555-1234", "juan@ejemplo.com")
    db.agregar_participante("Ana Gómez", "87654321", "555-5678", "ana@ejemplo.com")
    
    # Cerrar la conexión
    db.close()
