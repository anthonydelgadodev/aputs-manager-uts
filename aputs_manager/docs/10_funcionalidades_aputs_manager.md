# 10 Funcionalidades principales — APUTS Manager

Este archivo describe, con detalle, las 10 funcionalidades principales del subproyecto `aputs_manager` y apunta a los ficheros/clases más relevantes para cada una.

## 1. Autenticación (Login / Registro)
- Archivos clave: `controllers/auth_controller.py`, `views/auth_view.py`, `models/usuario.py`.
- Resumen: Login con verificación de password (SHA-256), registro con control de email y código único, logout y registro en `historial`.

## 2. CRUD de APUTS
- Archivos clave: `controllers/aput_controller.py`, `views/aputs_view.py`, `models/aput.py`.
- Resumen: Crear/editar/eliminar APUTs, campos: cantidad, fecha, semestre, observaciones. Validaciones en vista y persistencia en `aputs`.

## 3. CRUD de Lugares
- Archivos clave: `controllers/lugar_controller.py`, `views/lugares_view.py`, `models/lugar.py`.
- Resumen: Crear y editar lugares (nombre, descripcion, puntos APUT), control de capacidad, búsqueda y filtros.

## 4. Inscripciones en Lugares
- Archivos clave: `controllers/lugar_controller.py`, `views/lugares_view.py`.
- Resumen: Inscribir / desinscribir usuarios a lugares. Control de capacidad máxima mediante `inscripciones.activo`.

## 5. Estadísticas y progreso personal
- Archivos clave: `controllers/aput_controller.py`, `views/estadisticas_view.py`.
- Resumen: Cálculo de total, meta, faltantes, progreso (%) y APUTS por semana/mes/semestre. Visualización en canvas y tarjetas.

## 6. Notificaciones automáticas
- Archivos clave: `controllers/aput_controller.py`, `views/notificaciones_view.py`.
- Resumen: Generación automática de notificaciones (50%, 75%, 100%) y persistencia en `notificaciones`.

## 7. Historial de acciones
- Archivos clave: `controllers/auth_controller.py`, `controllers/aput_controller.py`, `controllers/lugar_controller.py`, `views/historial_view.py`.
- Resumen: Registro de eventos importantes (login, registro, creación/edición/eliminación, inscripciones) guardado en tabla `historial`.

## 8. Export de datos (CSV / PDF)
- Archivos clave: `reports/report_generator.py`, `views/estadisticas_view.py`.
- Resumen: Exportación CSV para listados y exportación PDF para tablas y estadísticas (ReportLab opcional).

## 9. Backup y restauración de la base de datos
- Archivos clave: `database/database.py`, `views/perfil_view.py`.
- Resumen: `backup_database(path)` y `restore_database(path)` con copia de archivos SQLite.

## 10. Temas UI y Dashboard interactivo
- Archivos clave: `utils/theme.py`, `views/dashboard_view.py`.
- Resumen: Paletas claro/oscuro, tarjetas de estadísticas, acciones rápidas y actividad reciente.

---

Cada funcionalidad tiene validaciones en las vistas y manejo de errores en los controladores. Si quieres, genero un archivo CSV con 10 issues JIRA (uno por funcionalidad) y el `jira_final` para la entrega en la misma carpeta `docs/`.
