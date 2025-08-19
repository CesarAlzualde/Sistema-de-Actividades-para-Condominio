#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para generar datos de prueba para el Sistema de Actividades y Asistencias.
Inserta 5 actividades y 10 registros de asistencia aleatorios en la base de datos.
"""

import sqlite3
import datetime
import random
import os
from gestor_db import GestorDB

def generar_datos_prueba():
    """
    Genera datos de prueba para el sistema: 
    - 5 actividades
    - 10 registros de asistencia
    """
    print("Iniciando generación de datos de prueba...")
    
    # Crear instancia del gestor de base de datos
    db = GestorDB()
    
    # Lista de nombres de actividades de ejemplo
    actividades = [
        {
            "nombre": "Taller de Pintura",
            "fecha": (datetime.date.today() + datetime.timedelta(days=2)).strftime("%Y-%m-%d"),
            "descripcion": "Taller práctico de técnicas básicas de pintura acrílica para principiantes."
        },
        {
            "nombre": "Charla Informativa",
            "fecha": (datetime.date.today() + datetime.timedelta(days=5)).strftime("%Y-%m-%d"),
            "descripcion": "Charla sobre temas de interés general y anuncios importantes."
        },
        {
            "nombre": "Actividad Deportiva",
            "fecha": (datetime.date.today() + datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
            "descripcion": "Actividades físicas y juegos de equipo en el patio central."
        },
        {
            "nombre": "Sesión de Cine",
            "fecha": (datetime.date.today() + datetime.timedelta(days=-1)).strftime("%Y-%m-%d"),
            "descripcion": "Proyección de una película clásica con palomitas incluidas."
        },
        {
            "nombre": "Celebración Mensual",
            "fecha": (datetime.date.today()).strftime("%Y-%m-%d"),
            "descripcion": "Celebración mensual de cumpleaños y reconocimientos."
        },
    ]
    
    # Lista de nombres de residentes de ejemplo
    residentes = [
        "Juan Pérez",
        "María González",
        "Carlos Rodríguez",
        "Ana Martínez", 
        "Pedro Sánchez",
        "Laura Fernández",
        "Miguel López",
        "Carmen Díaz",
        "Roberto Gómez",
        "Sofía Torres"
    ]
    
    # Insertar actividades
    actividades_ids = []
    print("\n--- Insertando actividades ---")
    for actividad in actividades:
        try:
            actividad_id = db.insertar_actividad(
                actividad["nombre"], 
                actividad["fecha"], 
                actividad["descripcion"]
            )
            actividades_ids.append(actividad_id)
            print(f"✅ Actividad creada: {actividad['nombre']} (ID: {actividad_id})")
        except Exception as e:
            print(f"❌ Error al insertar actividad {actividad['nombre']}: {str(e)}")
    
    # Insertar asistencias (10 registros distribuidos entre las actividades)
    print("\n--- Insertando asistencias ---")
    for _ in range(10):
        # Seleccionar actividad al azar
        actividad_id = random.choice(actividades_ids)
        # Seleccionar residente al azar
        residente = random.choice(residentes)
        
        # Generar fecha de registro (entre hoy y 5 días antes)
        dias_atras = random.randint(0, 5)
        fecha_registro = (datetime.datetime.now() - datetime.timedelta(days=dias_atras)).strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            asistencia_id = db.insertar_asistencia(actividad_id, residente)
            
            # Obtener nombre de la actividad
            actividad = db.consultar_actividad(actividad_id)
            nombre_actividad = actividad["nombre"] if actividad else f"ID: {actividad_id}"
            
            print(f"✅ Asistencia registrada: {residente} a {nombre_actividad} (ID: {asistencia_id})")
        except Exception as e:
            print(f"❌ Error al insertar asistencia: {str(e)}")
    
    print("\n--- Resumen ---")
    print(f"Se han insertado {len(actividades_ids)} actividades")
    
    # Verificar el total de asistencias insertadas
    try:
        total_asistencias = 0
        for actividad_id in actividades_ids:
            asistencias = db.consultar_asistencias(actividad_id)
            total_asistencias += len(asistencias)
        print(f"Se han insertado {total_asistencias} registros de asistencia")
    except Exception as e:
        print(f"Error al contar asistencias: {str(e)}")
    
    print("\nDatos de prueba generados correctamente.")


if __name__ == "__main__":
    # Preguntar confirmación
    print("¡ATENCIÓN! Este script insertará datos de prueba en la base de datos.")
    print("Si ya existen datos, los nuevos registros se añadirán sin eliminar los anteriores.")
    confirmacion = input("¿Desea continuar? (s/n): ").lower()
    
    if confirmacion == "s":
        generar_datos_prueba()
    else:
        print("Operación cancelada.")
