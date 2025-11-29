Base de datos:

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    correo TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    codigo_estudiante TEXT UNIQUE,
    rol TEXT DEFAULT 'estudiante',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    aputs_meta INTEGER DEFAULT 96
);

CREATE TABLE IF NOT EXISTS lugares (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    aputs_otorgados INTEGER NOT NULL,
    tipo TEXT,
    ubicacion TEXT,
    capacidad_maxima INTEGER,
    activo INTEGER DEFAULT 1,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aputs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    lugar_id INTEGER NOT NULL,
    cantidad INTEGER NOT NULL,
    fecha DATE NOT NULL,
    semestre TEXT,
    observaciones TEXT,
    estado TEXT DEFAULT 'completado',
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE,
    FOREIGN KEY (lugar_id) REFERENCES lugares (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS inscripciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    lugar_id INTEGER NOT NULL,
    fecha_inscripcion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo INTEGER DEFAULT 1,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE,
    FOREIGN KEY (lugar_id) REFERENCES lugares (id) ON DELETE CASCADE,
    UNIQUE(usuario_id, lugar_id)
);

CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    accion TEXT NOT NULL,
    detalle TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notificaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    mensaje TEXT NOT NULL,
    tipo TEXT DEFAULT 'info',
    leida INTEGER DEFAULT 0,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS configuracion (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER UNIQUE NOT NULL,
    tema TEXT DEFAULT 'light',
    notificaciones_activas INTEGER DEFAULT 1,
    idioma TEXT DEFAULT 'es',
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
);


10 Funcionalidades:

1. Autenticación (Login/Registro)
   - Archivos: controllers/auth_controller.py, views/auth_view.py
   - Comportamiento: autenticación por correo + password (SHA-256), registro con validaciones (correo único, código estudiante único), creación de configuración básica.

2. CRUD de APUTS
   - Archivos: controllers/aput_controller.py, views/aputs_view.py
   - Comportamiento: registro de APUTS por usuario, edición, eliminación, filtros por semestre y tipo de lugar.

3. CRUD de Lugares
   - Archivos: controllers/lugar_controller.py, views/lugares_view.py
   - Comportamiento: por admin; crear/editar/desactivar; control de capacidad y búsqueda por texto y tipo.

4. Inscripciones en Lugares
   - Archivos: controllers/lugar_controller.py, views/lugares_view.py
   - Comportamiento: inscribir/desinscribir estudiantes, validación de capacidad y registro en historial.

5. Estadísticas y progreso
   - Archivos: controllers/aput_controller.py, views/estadisticas_view.py
   - Comportamiento: cálculo del total de APUTS, meta por usuario, faltantes, porcentaje progreso, métricas por semana/mes/semestre.

6. Notificaciones automáticas
   - Archivos: controllers/aput_controller.py, views/notificaciones_view.py
   - Comportamiento: crea notificaciones basadas en progreso (>=50, >=75, >=100) y persistencia en tabla `notificaciones`.

7. Historial de acciones
   - Archivos: controllers/*, views/historial_view.py
   - Comportamiento: registro de eventos (login, CRUD, inscripciones, backups) y visualización para usuarios.

8. Reportes CSV y PDF
   - Archivos: reports/report_generator.py, views/estadisticas_view.py
   - Comportamiento: exportar APUTS y estadísticas; PDF opcional con reportlab.

9. Backup y restauración de la DB
   - Archivos: database/database.py, views/perfil_view.py
   - Comportamiento: copia física del archivo sqlite y restore por path.

10. UI y temas
   - Archivos: utils/theme.py, views/dashboard_view.py
   - Comportamiento: paletas light/dark, dashboard con tarjetas y actividad recent, layouts responsive (scrollbars y canvas)


   
