# APUTS Manager — Documentación completa (Todo en un único .md)

Versión consolidada de la documentación del subproyecto `aputs_manager`. Este archivo contiene todo lo necesario para entender, ejecutar y entregar la aplicación: resumen, estructura, esquema SQL, lista de funciones, plantilla JIRA, instrucciones de ejecución, pruebas, CI y sugerencias para entrega.

---

## Tabla de contenidos
1. Resumen corto
2. Ubicación del proyecto
3. Estructura de archivos y responsabilidades
4. Esquema de base de datos (SQL)
5. Modelos (clases)
6. Controladores (lógica)
7. Vistas (UI)
8. Export / Reportes
9. Tests y CI
10. Comandos de instalación y ejecución (Windows PowerShell)
11. Credenciales precargadas y datos de ejemplo
12. 10 funcionalidades principales (detalladas)
13. Plantilla JIRA final (lista y ejemplo)
14. Qué falta / gaps para la entrega
15. Artefactos que puedo generar
16. Recomendaciones y trabajos futuros

---

## 1. Resumen corto

APUTS Manager es una aplicación de escritorio (Python + Tkinter) para gestionar APUTS (Actividades de Proyección Social) en la Universidad Tecnológica de Santander (UTS). Implementa autenticación, gestión de APUTS y lugares, inscripciones, estadísticas, historial, notificaciones, export CSV/PDF, backup/restore y un sistema de roles (estudiante/admin).

El objetivo de este documento es ofrecer una referencia única y lista para entregar o pasar a otra IA que genere artefactos adicionales (JIRA, presentaciones, capturas, empaquetado final, etc.).

## 2. Ubicación del proyecto

Ruta del subproyecto: c:\Users\AULA16\Downloads\project\aputs_manager\

---

## 3. Estructura de archivos y responsabilidades (resumen)

- main.py — Entrada de la aplicación (inicia GUI Tkinter)
- run.py — Script alternativo para iniciar la app
- test_app.py — Suite de pruebas con 7 casos de verificación
- requirements.txt — Dependencias (ej. reportlab)
- README.md / INICIO_RAPIDO.md / INSTALACION.md — Documentación del proyecto
- database/database.py — Módulo de DB: creación, esquema, precarga, backup y restore
- models/ — Clases: usuario.py, lugar.py, aput.py
- controllers/ — Lógica: auth_controller.py, aput_controller.py, lugar_controller.py
- views/ — Interfaces GUI (Tkinter): auth_view.py, dashboard_view.py, aputs_view.py, lugares_view.py, estadisticas_view.py, perfil_view.py, historial_view.py, notificaciones_view.py
- reports/report_generator.py — Export CSV y PDF (ReportLab opcional)
- utils/theme.py — Temas UI claro/oscuro

---

## 4. Esquema de base de datos (SQL)

La aplicación crea un archivo SQLite por defecto (aputs_manager.db). Aquí está el esquema SQL exacto para entregar como `schema.sql` o integrar en la documentación.

```sql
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
```

---

## 5. Modelos (clases)

- Usuario
  - Campos: id, nombre, apellido, correo, password (hash SHA-256), codigo_estudiante, rol, fecha_creacion, aputs_meta
  - Métodos: hash_password, to_dict, from_db_row, get_nombre_completo

- Lugar
  - Campos: id, nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima, activo, fecha_creacion
  - Métodos: to_dict, from_db_row

- Aput
  - Campos: id, usuario_id, lugar_id, cantidad, fecha, semestre, observaciones, estado
  - Métodos: to_dict, from_db_row

---

## 6. Controladores (lógica)

- AuthController (controllers/auth_controller.py)
  - login(correo, password): verifica hashing, devuelve usuario, registra historial
  - register(...): valida duplicados, inserta usuario y configuración
  - logout(): registra historial y limpia sesión

- AputController (controllers/aput_controller.py)
  - crear_aput(...), obtener_aputs_usuario(...), actualizar_aput(...), eliminar_aput(...)
  - obtener_estadisticas(usuario_id): total, meta, faltantes, progreso, por_semestre, por semana, mes
  - _verificar_progreso: crea notificaciones al alcanzar 50/75/100%

- LugarController (controllers/lugar_controller.py)
  - crear_lugar, obtener_lugares, obtener_tipo_lugar
  - inscribir_usuario, desinscribir_usuario, esta_inscrito
  - control de capacidad y registro en historial

---

## 7. Vistas (UI)

- auth_view.py — Login y registro
- dashboard_view.py — Dashboard con tarjetas y actividad reciente
- aputs_view.py — CRUD de APUTS, tabla, filtros
- lugares_view.py — Cards de lugares, inscripciones, admin panel
- estadisticas_view.py — Tarjetas y gráficos en Canvas, export PDF/CSV
- perfil_view.py — Opciones de perfil, backups
- historial_view.py — Registro de eventos
- notificaciones_view.py — Mostrar y marcar notificaciones

---

## 8. Export / Reportes

`reports/report_generator.py` ofrece:
- generar_reporte_csv(datos, nombre_archivo)
- generar_reporte_pdf(titulo, datos, nombre_archivo, usuario_nombre)
- generar_reporte_estadisticas_pdf(estadisticas, nombre_archivo, usuario_nombre)

Nota: Para PDF se requiere `reportlab` (opcional). Si no está instalado el código devuelve un mensaje útil.

---

## 9. Tests y CI

- Tests: `test_app.py` (7 pruebas): DB, modelos, auth, lugares, aputs, reportes, temas
- CI: `.github/workflows/python-tests.yml` — corre tests en pushes/PR a main/master con Python 3.11

---

## 10. Comandos de instalación y ejecución (Windows PowerShell)

Instalación y entorno:

```powershell
cd c:\Users\AULA16\Downloads\project\aputs_manager
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Ejecutar la aplicación:

```powershell
python main.py
# o
python run.py
```

Ejecutar la suite de pruebas:

```powershell
python test_app.py
```

---

## 11. Credenciales precargadas y datos de ejemplo

- Admin por defecto: `admin@uts.edu` / `admin123` (código ADMIN001)
- 5 lugares precargados: Biblioteca Central (5), Laboratorio (8), Deportes (10), Voluntariado Social (15), Teatro Universitario (12)

---

## 12. 10 funcionalidades principales (descripción ampliada)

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

---

## 13. Plantilla JIRA final / Issues list

Incluye a continuación una plantilla que puedes exportar como CSV para crear issues en JIRA (cada issue corresponde a una funcionalidad o punto de entrega). Repite el bloque con los 10 elementos.

- Issue 1 — Autenticación y validación
  - Resumen: Implementar y documentar sistema de login/registro
  - Descripción: Verificar hashing SHA-256, confirmar creación de admin por defecto, documentar pasos de prueba.
  - Criterios de aceptación: Login exitoso, registro con correo único, registro en historial.

- Issue 2 — CRUD APUTS (registro y edición)
  - Resumen: Validar y documentar CRUD APUTS
  - Criterios: Crear/editar/eliminar registros, validaciones numéricas, filtros funcionales.

- Issue 3 — CRUD Lugares (admin)
  - Resumen: Documentar creación/edición/desactivación de lugares.

- Issue 4 — Inscripciones y control de capacidad
  - Resumen: Documentar flujos de inscripciones y límites de capacidad.

- Issue 5 — Estadísticas y exports
  - Resumen: Export CSV/PDF y resúmenes por periodo.

- Issue 6 — Notificaciones y alertas de progreso
  - Resumen: Documentar creación de notificaciones y tipos.

- Issue 7 — Historial de acciones
  - Resumen: Documentar lo que se registra y cómo consultarlo.

- Issue 8 — Backup / Restore DB
  - Resumen: Incluir guía de restauración y backup manual.

- Issue 9 — Tests y CI
  - Resumen: Añadir tests adicionales y documentar ejecución en CI.

- Issue 10 — Documento final y presentación
  - Resumen: Generar presentación 10 minutos en PDF y `jira_final` ejecutable.

### Ejemplo de issue (error PDF)
**Resumen**: Export PDF sin reportlab instalado

**Descripción**: Si reportlab no está presente, la exportación PDF falla. Se debe mostrar una advertencia y permitir opción CSV alternativa.

**Pasos para reproducir**: abrir la app sin reportlab, ir a Estadísticas -> Exportar PDF

**Resultado actual**: mensaje de error (no instalado reportlab)

**Resultado esperado**: mensaje instruccional con opción CSV o guía para instalar reportlab.

---

## 14. Qué falta / Gaps (para entrega)

- Tablero JIRA / archivos issues (FALTA si se necesita export real)
- Presentación PDF de 10 minutos (FALTA por crear si se desea incluir)
- Capturas de pantalla reales (FALTAN: se pueden generar localmente o usar mockups)
- Empaquetado instalable (opcional) — p.ej., `pyinstaller` para Windows EXE.

---

## 15. Artefactos listos para generar (puedo crearlos ahora mismo)

- `aputs_manager/schema.sql` (ya incluido como sección aquí)
- `docs/10_funcionalidades_aputs_manager.md` (ya resumido arriba)
- `deliverables/jira_issues_aputs_manager.csv` (export CSV para Jira)
- `deliverables/jira_final_aputs_manager.md` (documento final con placeholders para imágenes)
- `presentation/aputs_manager_presentacion.pdf` (10-min slides + notas)
- `deliverables/entrega_final.zip` (paquete final con solo aputs_manager)

Dime cuáles quieres y los creo dentro del repo.

---

## 16. Recomendaciones y trabajos futuros

- Mejorar cobertura de tests unitarios y añadir tests de integración.
- Añadir un API (Flask/FastAPI) si se requiere conectar la UI a un frontend web.
- Empaquetar la app para distribución (pyinstaller) y añadir instalador para Windows.
- Añadir más validaciones de entrada y sanitización para proteger de inputs maliciosos.

---

### Nota final
Este archivo es la versión consolidada en un solo `.md` de toda la documentación del subproyecto `aputs_manager`. Si quieres, puedo ahora:

- Generar el `presentation/aputs_manager_presentacion.pdf` y añadirlo al repo.
- Crear `deliverables/jira_issues_aputs_manager.csv` con 10 issues completos.
- Preparar `deliverables/entrega_final.zip` y dejar todo listo.

¿Qué quieres que haga a continuación (elige una o varias)?
