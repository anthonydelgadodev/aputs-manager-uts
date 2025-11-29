# APUTS Manager — Documentación completa (aputs_manager)

Este documento recopila toda la información relevante del subproyecto `aputs_manager` en formato Markdown. Está pensado para ser usado tal cual o pasado a otra IA para generar artefactos (JIRA, presentaciones, imágenes, entregables).

---

## 1. Resumen corto

APUTS Manager es una aplicación de escritorio (Python + Tkinter) para gestionar APUTS (Actividades de Proyección Social) en la Universidad Tecnológica de Santander (UTS).

Funciones clave: autenticación, CRUD de APUTS, gestión de lugares, inscripciones, estadísticas, historial, notificaciones, export CSV/PDF, backup/restore, control de roles (estudiante/admin), y tests.

## 2. Ubicación

Carpeta principal del subproyecto:

`c:\Users\AULA16\Downloads\project\aputs_manager\`

## 3. Archivos y estructura principal

- `main.py` — Entrada principal (arranca la interfaz Tkinter)
- `run.py` — Script auxiliar para iniciar la app
- `test_app.py` — Suite de pruebas (7 pruebas automatizadas)
- `requirements.txt` — Dependencias Python (p. ej. reportlab)
- `README.md`, `INICIO_RAPIDO.md`, `INSTALACION.md` — Documentación de uso
- `database/database.py` — Creación de la base de datos, esquema, backups y restauración
- `models/` — `usuario.py`, `lugar.py`, `aput.py` (POO)
- `controllers/` — `auth_controller.py`, `aput_controller.py`, `lugar_controller.py` (lógica)
- `views/` — Interfaces Tkinter: `auth_view.py`, `dashboard_view.py`, `aputs_view.py`, `lugares_view.py`, `estadisticas_view.py`, `perfil_view.py`, `historial_view.py`, `notificaciones_view.py`
- `reports/report_generator.py` — Export CSV/PDF (ReportLab opcional)
- `utils/theme.py` — Gestión de temas (claro / oscuro)

## 4. Base de datos (resumen del esquema)

La app crea automáticamente un archivo SQLite por defecto (normalmente `aputs_manager.db` dentro de `database/`). El esquema contiene 7 tablas:

- `usuarios`
- `lugares`
- `aputs`
- `inscripciones`
- `historial`
- `notificaciones`
- `configuracion`

La base de datos se precarga con un usuario administrador por defecto y 5 lugares de ejemplo cuando se inicia por primera vez.

## 5. Modelos

- `Usuario` — campos: id, nombre, apellido, correo, password (SHA-256), codigo_estudiante, rol, fecha_creacion, aputs_meta
- `Lugar` — campos: id, nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima, activo, fecha_creacion
- `Aput` — campos: id, usuario_id, lugar_id, cantidad, fecha, semestre, observaciones, estado

## 6. Controladores / Lógica de negocio

- `AuthController` — login, register, logout, historial
- `AputController` — crear/leer/actualizar/eliminar APUTs, estadísticas, verificaciones de progreso y notificaciones
- `LugarController` — CRUD de lugares, inscripciones, comprobación de capacidad, tipos de lugar

## 7. Behaviour / UI (vistas)

- `auth_view.py`: Login y registro con validación
- `dashboard_view.py`: Dashboard con tarjetas de estadísticas y actividad reciente
- `aputs_view.py`: Formulario y tabla CRUD de APUTS, filtros
- `lugares_view.py`: Búsqueda y cards de lugares; panel admin para editar/crear
- `estadisticas_view.py`: Gráficos de progreso, exportador PDF/CSV
- `perfil_view.py`: Información de usuario, backup/restore
- `historial_view.py`: Ver historial de acciones
- `notificaciones_view.py`: Mostrar y marcar notificaciones

## 8. Export / reportes

- `report_generator.py` soporta `generar_reporte_csv` y dos funciones de PDF para tablas y estadísticas.
- Nota: PDF requiere `reportlab`. En `requirements.txt` se indica `reportlab==4.0.7`.

## 9. Tests y CI

- `test_app.py` — 7 pruebas (DB, modelos, auth, lugares, aputs, reportes, tema).
- `.github/workflows/python-tests.yml` — configura CI que ejecuta el test suite (Python 3.11).

## 10. Instrucciones (Windows PowerShell)

Instalación y ejecución:

```powershell
cd c:\Users\AULA16\Downloads\project\aputs_manager
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Ejecutar pruebas:

```powershell
python test_app.py
```

## 11. Credenciales de ejemplo y datos precargados

- Admin: `admin@uts.edu` / `admin123`
- Lugares precargados: Biblioteca Central (5), Laboratorio (8), Deportes (10), Voluntariado Social (15), Teatro (12)

## 12. Qué faltaría entregar (opcional / no implementado dentro del repo)

- Tablero de JIRA / export de JIRA — no hay issues ni board en el repo.
- Presentación PDF de 10 minutos — no incluida por defecto.

---

Si quieres que divida esta información en varios archivos Markdown (funcionalidades, Jira final, esquema SQL, presentación en MD con notas), dime y los creo aquí mismo.
