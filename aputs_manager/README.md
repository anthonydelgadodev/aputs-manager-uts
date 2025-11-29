# APUTS Manager - Sistema de Gestión de APUTS UTS

## Descripción
Sistema completo de gestión de APUTS (Actividades de Proyección Social) para estudiantes de la Universidad Tecnológica de Santander (UTS). Desarrollado en Python con interfaz gráfica Tkinter.

## Características Principales

### Funcionalidades Core
1. **Autenticación Completa**
   - Login y registro de usuarios
   - Encriptación de contraseñas con SHA-256
   - Sistema de roles (Estudiante/Administrador)
   - Cambio de contraseña

2. **Gestión de APUTS**
   - CRUD completo de APUTS
   - Registro con fecha, lugar, cantidad y observaciones
   - Filtros por semestre y tipo de lugar
   - Edición y eliminación de registros

3. **Gestión de Lugares**
   - CRUD completo de lugares (solo administradores)
   - Inscripción/desinscripción de estudiantes
   - Búsqueda y filtrado avanzado
   - Control de capacidad máxima

4. **Estadísticas Avanzadas**
   - Total de APUTS acumulados
   - Cálculo de APUTS faltantes para meta (96 por defecto)
   - Progreso porcentual
   - APUTS por semana, mes y semestre
   - Gráficos de barras por semestre

5. **Perfil de Usuario**
   - Información personal completa
   - Cambio de meta de APUTS
   - Cambio de contraseña seguro
   - Configuración de notificaciones

### Funcionalidades Extra (10+)

6. **Reportes PDF**
   - Exportación de estadísticas a PDF
   - Exportación de listado de APUTS a PDF
   - Formato profesional con ReportLab

7. **Exportación CSV**
   - Exportar datos de APUTS a CSV
   - Compatible con Excel y Google Sheets

8. **Gráficos de Progreso**
   - Barra de progreso visual
   - Gráfico de barras por semestre
   - Representación visual en canvas

9. **Sistema de Notificaciones**
   - Notificaciones automáticas de progreso
   - Alertas al alcanzar 50%, 75% y 100%
   - Marcar como leídas
   - Diferentes tipos (éxito, advertencia, info)

10. **Historial de Actividades**
    - Registro automático de todas las acciones
    - Filtros por tipo de acción
    - Búsqueda en historial
    - Límite de 200 registros recientes

11. **Sistema de Roles**
    - Rol Estudiante: acceso a sus propios datos
    - Rol Administrador: gestión completa de lugares
    - Usuario admin por defecto (correo: admin@uts.edu, password: admin123)

12. **Backup y Restauración**
    - Crear copias de seguridad de la base de datos
    - Restaurar desde backup
    - Protección de datos

13. **Tema Claro/Oscuro**
    - Paleta de colores clara (por defecto)
    - Paleta de colores oscura
    - Cambio dinámico de tema

14. **Buscador de Lugares**
    - Búsqueda por texto en nombre y descripción
    - Filtrado por tipo de lugar
    - Resultados en tiempo real

15. **Filtros de APUTS**
    - Filtrar por semestre
    - Filtrar por tipo de lugar
    - Combinación de múltiples filtros

16. **Dashboard Interactivo**
    - Tarjetas estadísticas con colores
    - Acciones rápidas
    - Actividad reciente
    - Información del usuario

## Requisitos del Sistema

### Requisitos Mínimos
- Python 3.7 o superior
- Sistema Operativo: Windows, macOS o Linux
- 100 MB de espacio en disco
- 2 GB de RAM

### Dependencias
```
tkinter (incluido en Python)
sqlite3 (incluido en Python)
reportlab==4.0.7 (opcional, para reportes PDF)
```

## Instalación

### 1. Clonar o descargar el proyecto
```bash
cd aputs_manager
```

### 2. Instalar dependencias (opcional, para reportes PDF)
```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación
```bash
python main.py
```

## Uso

### Primera Vez
1. Al iniciar la aplicación, se creará automáticamente la base de datos
2. Se crea un usuario administrador por defecto:
   - Correo: `admin@uts.edu`
   - Contraseña: `admin123`
3. También puedes registrar un nuevo usuario estudiante

### Estudiantes
- Registrar APUTS completados
- Inscribirse en lugares disponibles
- Ver estadísticas personales
- Exportar reportes
- Configurar perfil

### Administradores
- Todas las funcionalidades de estudiantes
- Crear, editar y eliminar lugares
- Gestionar capacidades y tipos de lugares

## Arquitectura del Proyecto

```
aputs_manager/
├── main.py                    # Punto de entrada de la aplicación
├── requirements.txt           # Dependencias del proyecto
├── README.md                  # Documentación
│
├── database/
│   └── database.py           # Gestión de SQLite y esquema
│
├── models/
│   ├── usuario.py            # Modelo de Usuario
│   ├── lugar.py              # Modelo de Lugar
│   └── aput.py               # Modelo de APUT
│
├── controllers/
│   ├── auth_controller.py    # Controlador de autenticación
│   ├── aput_controller.py    # Controlador de APUTS
│   └── lugar_controller.py   # Controlador de lugares
│
├── views/
│   ├── auth_view.py          # Vista de login/registro
│   ├── dashboard_view.py     # Vista principal
│   ├── aputs_view.py         # Vista CRUD de APUTS
│   ├── lugares_view.py       # Vista de lugares
│   ├── estadisticas_view.py  # Vista de estadísticas
│   ├── perfil_view.py        # Vista de perfil
│   ├── historial_view.py     # Vista de historial
│   └── notificaciones_view.py # Vista de notificaciones
│
├── utils/
│   └── theme.py              # Gestión de temas
│
└── reports/
    └── report_generator.py   # Generación de reportes PDF/CSV
```

## Base de Datos

### Tablas
- **usuarios**: Información de usuarios y credenciales
- **lugares**: Lugares disponibles para APUTS
- **aputs**: Registros de APUTS por usuario
- **inscripciones**: Relación usuario-lugar
- **historial**: Log de acciones del usuario
- **notificaciones**: Notificaciones del sistema
- **configuracion**: Preferencias del usuario

## Tecnologías Utilizadas

- **Python 3.x**: Lenguaje principal
- **Tkinter**: Interfaz gráfica
- **SQLite**: Base de datos
- **ReportLab**: Generación de PDFs
- **CSV**: Exportación de datos
- **Hashlib**: Encriptación de contraseñas

## Características de Seguridad

- Contraseñas encriptadas con SHA-256
- Validación de datos en todos los formularios
- Protección contra SQL Injection
- Sistema de roles y permisos
- Sesiones seguras
- Backups de base de datos

## Soporte y Contacto

Para reportar bugs o solicitar nuevas funcionalidades, contacta al equipo de desarrollo.

## Licencia

Este proyecto es de código abierto para uso educativo en la UTS.

## Créditos

Desarrollado para la Universidad Tecnológica de Santander (UTS)
Sistema de gestión de APUTS - 2024

---

**Nota**: Para obtener reportes PDF, asegúrate de instalar ReportLab con `pip install reportlab`. El sistema funcionará sin esta dependencia, pero las exportaciones PDF no estarán disponibles.
