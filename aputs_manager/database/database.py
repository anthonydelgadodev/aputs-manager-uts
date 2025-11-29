import sqlite3
import os
from datetime import datetime
import hashlib

class Database:
    def __init__(self, db_name="aputs_manager.db"):
        self.db_path = os.path.join(os.path.dirname(__file__), db_name)
        self.connection = None
        self.create_tables()

    def connect(self):
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()

    def create_tables(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute('''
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
            )
        ''')

        cursor.execute('''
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
            )
        ''')

        cursor.execute('''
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
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inscripciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                lugar_id INTEGER NOT NULL,
                fecha_inscripcion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                activo INTEGER DEFAULT 1,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE,
                FOREIGN KEY (lugar_id) REFERENCES lugares (id) ON DELETE CASCADE,
                UNIQUE(usuario_id, lugar_id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                accion TEXT NOT NULL,
                detalle TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notificaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                mensaje TEXT NOT NULL,
                tipo TEXT DEFAULT 'info',
                leida INTEGER DEFAULT 0,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER UNIQUE NOT NULL,
                tema TEXT DEFAULT 'light',
                notificaciones_activas INTEGER DEFAULT 1,
                idioma TEXT DEFAULT 'es',
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
            )
        ''')

        conn.commit()
        self.close()
        self._create_default_data()

    def _create_default_data(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM usuarios WHERE rol = 'admin'")
        row = cursor.fetchone()
        admin_count = row['count'] if row and row['count'] is not None else 0
        admin_exists = admin_count > 0

        if not admin_exists:
            admin_password = self._hash_password("admin123")
            cursor.execute('''
                INSERT INTO usuarios (nombre, apellido, correo, password, codigo_estudiante, rol)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', ("Admin", "Sistema", "admin@uts.edu", admin_password, "ADMIN001", "admin"))

        cursor.execute("SELECT COUNT(*) as count FROM lugares")
        row = cursor.fetchone()
        lugares_count = row['count'] if row and row['count'] is not None else 0
        lugares_exist = lugares_count > 0

        if not lugares_exist:
            lugares_default = [
                ("Biblioteca Central", "Actividades de lectura y estudio", 5, "Académico", "Campus Central", 30),
                ("Laboratorio de Computación", "Prácticas de programación", 8, "Técnico", "Edificio A", 25),
                ("Deportes", "Actividades deportivas", 10, "Deportivo", "Polideportivo", 40),
                ("Voluntariado Social", "Apoyo comunitario", 15, "Social", "Varios", 20),
                ("Teatro Universitario", "Actividades culturales", 12, "Cultural", "Teatro UTS", 15)
            ]

            cursor.executemany('''
                INSERT INTO lugares (nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', lugares_default)

        conn.commit()
        self.close()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def backup_database(self, backup_path):
        import shutil
        try:
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception as e:
            print(f"Error en backup: {e}")
            return False

    def restore_database(self, backup_path):
        import shutil
        try:
            shutil.copy2(backup_path, self.db_path)
            return True
        except Exception as e:
            print(f"Error en restore: {e}")
            return False
