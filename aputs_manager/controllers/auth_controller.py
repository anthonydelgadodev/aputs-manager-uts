from models.usuario import Usuario
import hashlib

class AuthController:
    def __init__(self, database):
        self.db = database
        self.current_user = None

    def login(self, correo, password):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            password_hash = hashlib.sha256(password.encode()).hexdigest()

            cursor.execute('''
                SELECT * FROM usuarios WHERE correo = ? AND password = ?
            ''', (correo, password_hash))

            row = cursor.fetchone()
            self.db.close()

            if row:
                self.current_user = Usuario.from_db_row(row)
                self._registrar_historial(self.current_user.id, "Inicio de sesión", f"Login exitoso desde {correo}")
                return True, self.current_user
            else:
                return False, "Credenciales incorrectas"

        except Exception as e:
            self.db.close()
            return False, f"Error al iniciar sesión: {str(e)}"

    def register(self, nombre, apellido, correo, password, codigo_estudiante):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM usuarios WHERE correo = ?", (correo,))
            if cursor.fetchone():
                self.db.close()
                return False, "El correo ya está registrado"

            cursor.execute("SELECT id FROM usuarios WHERE codigo_estudiante = ?", (codigo_estudiante,))
            if cursor.fetchone():
                self.db.close()
                return False, "El código de estudiante ya está registrado"

            password_hash = hashlib.sha256(password.encode()).hexdigest()

            cursor.execute('''
                INSERT INTO usuarios (nombre, apellido, correo, password, codigo_estudiante)
                VALUES (?, ?, ?, ?, ?)
            ''', (nombre, apellido, correo, password_hash, codigo_estudiante))

            usuario_id = cursor.lastrowid

            cursor.execute('''
                INSERT INTO configuracion (usuario_id) VALUES (?)
            ''', (usuario_id,))

            conn.commit()
            self.db.close()

            self._registrar_historial(usuario_id, "Registro", "Nuevo usuario registrado")

            return True, "Usuario registrado exitosamente"

        except Exception as e:
            self.db.close()
            return False, f"Error al registrar usuario: {str(e)}"

    def logout(self):
        if self.current_user:
            self._registrar_historial(self.current_user.id, "Cierre de sesión", "Usuario cerró sesión")
        self.current_user = None

    def _registrar_historial(self, usuario_id, accion, detalle):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO historial (usuario_id, accion, detalle)
                VALUES (?, ?, ?)
            ''', (usuario_id, accion, detalle))
            conn.commit()
            self.db.close()
        except:
            pass

    def get_current_user(self):
        return self.current_user

    def is_admin(self):
        return self.current_user and self.current_user.rol == 'admin'
