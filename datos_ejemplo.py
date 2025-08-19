"""
Script para insertar datos de ejemplo en la base de datos
para probar los módulos de Remodelaciones y Control de Acceso.
"""

import sqlite3
import datetime
import os
import random

def get_resource_path(relative_path):
    """Obtiene la ruta absoluta a un recurso, compatible con PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def insertar_datos_prueba():
    """Inserta datos de ejemplo en la base de datos"""
    
    db_path = get_resource_path("sistema_actividades.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Conectado a la base de datos:", db_path)
    
    # 1. Datos para REMODELACIONES
    remodelaciones = [
        (
            "Remodelación de cocina", 
            "Cambio de gabinetes y encimera de granito", 
            "Cocina",  # área
            "2025-04-15",  # fecha_inicio 
            "2025-07-15",  # fecha_fin
            8500.00,  # presupuesto
            "En progreso",  # estado
            "María Rodríguez",  # responsable
            "Proyecto aprobado por administración"  # notas
        ),
        (
            "Renovación de baño principal", 
            "Cambio completo de azulejos e instalaciones sanitarias", 
            "Baño",
            "2025-05-01", 
            "2025-06-15", 
            4200.00, 
            "En progreso",
            "Jorge Méndez",
            "Plomero contratado: Servicios Hidráulicos SA"
        ),
        (
            "Ampliación de terraza", 
            "Extensión de 15m² con pérgola de madera", 
            "Terraza",
            "2025-07-01", 
            "2025-08-30", 
            12000.00, 
            "Planificación",
            "Carlos Jiménez",
            "Pendiente aprobación de planos"
        ),
    ]
    
    # Insertar remodelaciones
    cursor.executemany("""
        INSERT INTO remodelaciones (
            titulo, descripcion, area, fecha_inicio, 
            fecha_fin, presupuesto, estado, 
            responsable, notas
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, remodelaciones)
    
    print(f"✅ {len(remodelaciones)} remodelaciones insertadas")
    
    # Obtener los IDs generados para las remodelaciones
    cursor.execute("SELECT id FROM remodelaciones ORDER BY id")
    remodelacion_ids = [row[0] for row in cursor.fetchall()]
    
    # 2. Datos para GASTOS DE REMODELACIÓN
    gastos = []
    conceptos = [
        "Materiales de construcción", "Mano de obra", "Plomería", 
        "Electricidad", "Pintura", "Mobiliario", "Diseño", 
        "Permisos municipales", "Transporte de materiales"
    ]
    
    proveedores = [
        "Construmarket", "Home Center", "Sodimac", 
        "Equipos González", "Ferretería El Martillo", 
        "Pinturas Color Plus", "Maderas San José"
    ]
    
    # Generar gastos para cada remodelación
    for remodelacion_id in remodelacion_ids:
        # Generar entre 3 y 6 gastos por remodelación
        num_gastos = random.randint(3, 6)
        
        for _ in range(num_gastos):
            concepto = random.choice(conceptos)
            monto = round(random.uniform(100, 2500), 2)
            
            # Fecha entre enero y junio 2025
            mes = random.randint(1, 6)
            dia = random.randint(1, 28)
            fecha = f"2025-{mes:02d}-{dia:02d}"
            
            proveedor = random.choice(proveedores)
            factura = f"F-{random.randint(10000, 99999)}"
            
            gastos.append((
                remodelacion_id, concepto, monto, fecha,
                proveedor, factura
            ))
    
    # Insertar gastos
    cursor.executemany("""
        INSERT INTO gastos_remodelacion (
            remodelacion_id, concepto, monto, fecha,
            proveedor, factura_referencia
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, gastos)
    
    print(f"✅ {len(gastos)} gastos de remodelación insertados")
    
    # 3. Datos para VISITANTES
    visitantes = [
        ("Juan Carlos Pérez", "12345678", "+1234567890", "Visita social", "Residente Torre A", "Amigo del propietario"),
        ("María Fernanda López", "87654321", "+5698765432", "Familiar", "Apto 505", "Hermana del propietario"),
        ("Roberto Sánchez", "45678912", "+7894561230", "Servicio técnico", "Torre B", "Electricista - Empresa Electro Services"),
        ("Jorge Gutiérrez", "ABC123", "+1472583690", "Entrega paquetería", "Varios", "Conductor Amazon"),
        ("Carlos Mendoza", "XYZ789", "+3216549870", "Transporte", "Visita a recepción", "Taxi Uber"),
    ]
    
    # Insertar visitantes
    cursor.executemany("""
        INSERT INTO visitantes (
            nombre, documento_identidad, telefono, 
            motivo_visita, residente_visitado, notas
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, visitantes)
    
    print(f"✅ {len(visitantes)} visitantes insertados")
    
    # Obtener los IDs generados para los visitantes
    cursor.execute("SELECT id, nombre FROM visitantes ORDER BY id")
    visitante_info = [(row[0], row[1]) for row in cursor.fetchall()]
    
    # 4. Datos para REGISTROS DE ACCESO
    registros = []
    autorizado_por = ["Carlos Torres", "Ana María Ruiz", "Luis Morales", "Residente 201"]
    tipos_vehiculos = ["Sedan", "SUV", "Pickup", "Motocicleta", "Furgoneta"]
    
    # La mitad de las entradas tendrán salidas, la otra mitad serán 'activas'
    for idx, (visitante_id, nombre) in enumerate(visitante_info):
        # Determinar si es vehículo o persona por el nombre
        es_vehiculo = "ABC" in nombre or "XYZ" in nombre  # Patrones de placas de ejemplo
        tipo_visitante = "vehiculo" if es_vehiculo else "persona"
        
        # Fecha y hora de entrada (últimos 7 días)
        dias_atras = random.randint(0, 7)
        horas_entrada = random.randint(8, 20)
        minutos_entrada = random.randint(0, 59)
        
        # Calcular fecha de entrada
        fecha_base = datetime.datetime.now() - datetime.timedelta(days=dias_atras)
        fecha_entrada = fecha_base.replace(
            hour=horas_entrada, 
            minute=minutos_entrada, 
            second=0, 
            microsecond=0
        )
        
        # Separar fecha y hora para el formato requerido
        fecha_entrada_str = fecha_entrada.strftime("%Y-%m-%d")
        hora_entrada_str = fecha_entrada.strftime("%H:%M:%S")
        
        # Para la mitad de los registros, añadir una salida
        fecha_salida_str = None
        hora_salida_str = None
        if idx < len(visitante_info) // 2:  # Solo la mitad tienen salida
            # La salida ocurre entre 30 min y 5 horas después de la entrada
            minutos_salida = random.randint(30, 300)
            fecha_salida = fecha_entrada + datetime.timedelta(minutes=minutos_salida)
            fecha_salida_str = fecha_salida.strftime("%Y-%m-%d")
            hora_salida_str = fecha_salida.strftime("%H:%M:%S")
        
        # Info de vehículo
        vehiculo_placa = "ABC123" if "ABC" in nombre else "XYZ789" if "XYZ" in nombre else None
        tipo_vehiculo = random.choice(tipos_vehiculos) if es_vehiculo else None
        
        # Detalles del registro
        observaciones = "Sin novedad" if idx % 3 != 0 else "Autorizado por administración"
        
        registros.append((
            visitante_id,
            tipo_visitante,
            fecha_entrada_str,
            hora_entrada_str,
            fecha_salida_str,
            hora_salida_str,
            vehiculo_placa,
            tipo_vehiculo,
            random.choice(autorizado_por),
            observaciones
        ))
        
        # Añadir algunos registros adicionales para visitantes frecuentes
        if idx % 2 == 0:  # Para la mitad de los visitantes, añadir una segunda visita
            # Visita un día antes
            fecha_entrada2 = fecha_base - datetime.timedelta(days=2)
            fecha_entrada2 = fecha_entrada2.replace(
                hour=random.randint(8, 20),
                minute=random.randint(0, 59)
            )
            fecha_entrada2_str = fecha_entrada2.strftime("%Y-%m-%d")
            hora_entrada2_str = fecha_entrada2.strftime("%H:%M:%S")
            
            # Esta visita siempre tiene salida
            minutos_salida = random.randint(30, 300)
            fecha_salida2 = fecha_entrada2 + datetime.timedelta(minutes=minutos_salida)
            fecha_salida2_str = fecha_salida2.strftime("%Y-%m-%d")
            hora_salida2_str = fecha_salida2.strftime("%H:%M:%S")
            
            registros.append((
                visitante_id,
                tipo_visitante,
                fecha_entrada2_str,
                hora_entrada2_str,
                fecha_salida2_str,
                hora_salida2_str,
                vehiculo_placa,
                tipo_vehiculo,
                random.choice(autorizado_por),
                "Visita recurrente"
            ))
    
    # Insertar registros
    cursor.executemany("""
        INSERT INTO registros_acceso (
            visitante_id, tipo_visitante, fecha_entrada, hora_entrada,
            fecha_salida, hora_salida, vehiculo_placa, tipo_vehiculo,
            autorizado_por, observaciones
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, registros)
    
    print(f"✅ {len(registros)} registros de acceso insertados")
    
    # Commit y cerrar
    conn.commit()
    conn.close()
    print("\n¡Datos de ejemplo insertados correctamente!")

if __name__ == "__main__":
    insertar_datos_prueba()
