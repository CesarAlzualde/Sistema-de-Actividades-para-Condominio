# Sistema de Actividades

Una aplicación de escritorio desarrollada en Python con Tkinter para gestionar actividades y asistencias.

## Características

- **Registro de Actividades**: Permite crear y registrar nuevas actividades con detalles como nombre, fecha, descripción y responsable.
- **Registro de Asistencia**: Facilita el registro de asistencia de participantes para cada actividad.
- **Reportes**: Genera diferentes tipos de reportes sobre las actividades y la asistencia.
- **Configuración**: Permite personalizar la aplicación y gestionar los datos.

## Requisitos

- Python 3.6 o superior
- Tkinter (normalmente viene incluido con la instalación de Python)

## Instalación

1. Clone o descargue este repositorio
2. Navegue a la carpeta del proyecto
3. Ejecute la aplicación con el comando:

```
python main.py
```

## Estructura del Proyecto

- `main.py`: Archivo principal que contiene la aplicación principal y la clase `RegistroActividadesFrame`
- `frames.py`: Contiene los diferentes frames (pantallas) de la aplicación:
  - `RegistroAsistenciaFrame`: Para registrar la asistencia a las actividades
  - `ReportesFrame`: Para generar y visualizar los reportes
  - `ConfiguracionFrame`: Para configurar la aplicación

## Uso

1. Inicie la aplicación
2. Utilice los botones de navegación en la parte superior izquierda para cambiar entre las diferentes secciones
3. Siga las instrucciones en pantalla para cada funcionalidad

## Notas

Esta es una versión inicial que contiene la estructura básica. Futuras versiones incluirán:
- Base de datos para almacenamiento persistente
- Más opciones de reportes y exportación
- Funcionalidades adicionales de gestión de participantes
