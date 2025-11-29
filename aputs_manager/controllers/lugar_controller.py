from models.lugar import Lugar

class LugarController:
    def __init__(self, database):
        self.db = database

    def crear_lugar(self, nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO lugares (nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima))

            conn.commit()
            lugar_id = cursor.lastrowid
            self.db.close()

            return True, lugar_id

        except Exception as e:
            self.db.close()
            return False, f"Error al crear lugar: {str(e)}"

    def obtener_lugares(self, activos_solo=True, filtro_texto="", tipo_filtro=""):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            query = "SELECT * FROM lugares WHERE 1=1"
            params = []

            if activos_solo:
                query += " AND activo = 1"

            if filtro_texto:
                query += " AND (nombre LIKE ? OR descripcion LIKE ?)"
                params.extend([f"%{filtro_texto}%", f"%{filtro_texto}%"])

            if tipo_filtro:
                query += " AND tipo = ?"
                params.append(tipo_filtro)

            query += " ORDER BY nombre"

            cursor.execute(query, params)
            rows = cursor.fetchall()
            self.db.close()

            lugares = [Lugar.from_db_row(row) for row in rows]
            return lugares

        except Exception as e:
            self.db.close()
            return []

    def obtener_lugar(self, lugar_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM lugares WHERE id = ?", (lugar_id,))
            row = cursor.fetchone()
            self.db.close()

            if row:
                return Lugar.from_db_row(row)
            return None

        except Exception as e:
            self.db.close()
            return None

    def actualizar_lugar(self, lugar_id, nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE lugares
                SET nombre = ?, descripcion = ?, aputs_otorgados = ?, tipo = ?, ubicacion = ?, capacidad_maxima = ?
                WHERE id = ?
            ''', (nombre, descripcion, aputs_otorgados, tipo, ubicacion, capacidad_maxima, lugar_id))

            conn.commit()
            self.db.close()
            return True, "Lugar actualizado"

        except Exception as e:
            self.db.close()
            return False, f"Error al actualizar: {str(e)}"

    def eliminar_lugar(self, lugar_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute("UPDATE lugares SET activo = 0 WHERE id = ?", (lugar_id,))

            conn.commit()
            self.db.close()
            return True, "Lugar desactivado"

        except Exception as e:
            self.db.close()
            return False, f"Error al desactivar: {str(e)}"

    def inscribir_usuario(self, usuario_id, lugar_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT COUNT(*) as inscritos FROM inscripciones
                WHERE lugar_id = ? AND activo = 1
            ''', (lugar_id,))
            row = cursor.fetchone()
            inscritos = row['inscritos'] if row and row['inscritos'] is not None else 0

            cursor.execute("SELECT capacidad_maxima FROM lugares WHERE id = ?", (lugar_id,))
            row = cursor.fetchone()
            capacidad = row['capacidad_maxima'] if row and row['capacidad_maxima'] is not None else 0

            if capacidad > 0 and inscritos >= capacidad:
                self.db.close()
                return False, "El lugar ha alcanzado su capacidad máxima"

            cursor.execute('''
                INSERT OR REPLACE INTO inscripciones (usuario_id, lugar_id, activo)
                VALUES (?, ?, 1)
            ''', (usuario_id, lugar_id))

            conn.commit()
            self.db.close()

            self._registrar_historial(usuario_id, "Inscripción", f"Se inscribió en lugar ID {lugar_id}")
            return True, "Inscripción exitosa"

        except Exception as e:
            self.db.close()
            return False, f"Error al inscribir: {str(e)}"

    def desinscribir_usuario(self, usuario_id, lugar_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE inscripciones SET activo = 0
                WHERE usuario_id = ? AND lugar_id = ?
            ''', (usuario_id, lugar_id))

            conn.commit()
            self.db.close()

            self._registrar_historial(usuario_id, "Desinscripción", f"Se desinscribió del lugar ID {lugar_id}")
            return True, "Desinscripción exitosa"

        except Exception as e:
            self.db.close()
            return False, f"Error al desinscribir: {str(e)}"

    def obtener_inscripciones_usuario(self, usuario_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT l.*, i.fecha_inscripcion
                FROM inscripciones i
                JOIN lugares l ON i.lugar_id = l.id
                WHERE i.usuario_id = ? AND i.activo = 1
                ORDER BY i.fecha_inscripcion DESC
            ''', (usuario_id,))

            rows = cursor.fetchall()
            self.db.close()

            lugares = []
            for row in rows:
                lugar = Lugar.from_db_row(row)
                lugar_dict = lugar.to_dict()
                lugar_dict['fecha_inscripcion'] = row['fecha_inscripcion']
                lugares.append(lugar_dict)

            return lugares

        except Exception as e:
            self.db.close()
            return []

    def esta_inscrito(self, usuario_id, lugar_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT COUNT(*) as count FROM inscripciones
                WHERE usuario_id = ? AND lugar_id = ? AND activo = 1
            ''', (usuario_id, lugar_id))

            count = cursor.fetchone()['count']
            self.db.close()

            return count > 0

        except Exception as e:
            self.db.close()
            return False

    def obtener_tipos_lugar(self):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute("SELECT DISTINCT tipo FROM lugares WHERE tipo IS NOT NULL AND tipo != '' ORDER BY tipo")
            rows = cursor.fetchall()
            self.db.close()

            return [row['tipo'] for row in rows]

        except Exception as e:
            self.db.close()
            return []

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
