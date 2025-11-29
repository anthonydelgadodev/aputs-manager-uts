from models.aput import Aput
from datetime import datetime, timedelta

class AputController:
    def __init__(self, database):
        self.db = database

    def crear_aput(self, usuario_id, lugar_id, cantidad, fecha, semestre, observaciones=""):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO aputs (usuario_id, lugar_id, cantidad, fecha, semestre, observaciones)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (usuario_id, lugar_id, cantidad, fecha, semestre, observaciones))

            conn.commit()
            aput_id = cursor.lastrowid
            self.db.close()

            self._registrar_historial(usuario_id, "APUT creado", f"Registró {cantidad} APUTS")
            self._verificar_progreso(usuario_id)

            return True, aput_id

        except Exception as e:
            self.db.close()
            return False, f"Error al crear APUT: {str(e)}"

    def obtener_aputs_usuario(self, usuario_id, filtros=None):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            query = '''
                SELECT a.*, l.nombre as lugar_nombre, l.tipo as lugar_tipo
                FROM aputs a
                JOIN lugares l ON a.lugar_id = l.id
                WHERE a.usuario_id = ?
            '''
            params = [usuario_id]

            if filtros:
                if filtros.get('fecha_inicio'):
                    query += " AND a.fecha >= ?"
                    params.append(filtros['fecha_inicio'])
                if filtros.get('fecha_fin'):
                    query += " AND a.fecha <= ?"
                    params.append(filtros['fecha_fin'])
                if filtros.get('semestre'):
                    query += " AND a.semestre = ?"
                    params.append(filtros['semestre'])
                if filtros.get('lugar_tipo'):
                    query += " AND l.tipo = ?"
                    params.append(filtros['lugar_tipo'])

            query += " ORDER BY a.fecha DESC"

            cursor.execute(query, params)
            rows = cursor.fetchall()
            self.db.close()

            aputs = []
            for row in rows:
                aput = Aput.from_db_row(row)
                aput_dict = aput.to_dict()
                aput_dict['lugar_nombre'] = row['lugar_nombre']
                aput_dict['lugar_tipo'] = row['lugar_tipo']
                aputs.append(aput_dict)

            return aputs

        except Exception as e:
            self.db.close()
            return []

    def actualizar_aput(self, aput_id, cantidad, fecha, semestre, observaciones):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE aputs
                SET cantidad = ?, fecha = ?, semestre = ?, observaciones = ?
                WHERE id = ?
            ''', (cantidad, fecha, semestre, observaciones, aput_id))

            conn.commit()
            self.db.close()
            return True, "APUT actualizado"

        except Exception as e:
            self.db.close()
            return False, f"Error al actualizar: {str(e)}"

    def eliminar_aput(self, aput_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM aputs WHERE id = ?", (aput_id,))

            conn.commit()
            self.db.close()
            return True, "APUT eliminado"

        except Exception as e:
            self.db.close()
            return False, f"Error al eliminar: {str(e)}"

    def obtener_estadisticas(self, usuario_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            # Total APUTS
            cursor.execute('''
                SELECT SUM(cantidad) as total FROM aputs WHERE usuario_id = ?
            ''', (usuario_id,))
            row = cursor.fetchone()
            total_aputs = row['total'] if row and row['total'] is not None else 0

            # Meta del usuario
            cursor.execute('''
                SELECT aputs_meta FROM usuarios WHERE id = ?
            ''', (usuario_id,))
            row = cursor.fetchone()
            meta = row['aputs_meta'] if row and row['aputs_meta'] is not None else 96

            faltantes = max(0, meta - total_aputs)
            progreso = (total_aputs / meta * 100) if meta > 0 else 0

            # Estadísticas por periodo: convertir fechas a ISO strings para evitar adaptadores
            fecha_inicio_semana = (datetime.now() - timedelta(days=datetime.now().weekday())).date().isoformat()
            cursor.execute('''
                SELECT SUM(cantidad) as semana FROM aputs
                WHERE usuario_id = ? AND fecha >= ?
            ''', (usuario_id, fecha_inicio_semana))
            row = cursor.fetchone()
            aputs_semana = row['semana'] if row and row['semana'] is not None else 0

            fecha_inicio_mes = datetime.now().replace(day=1).date().isoformat()
            cursor.execute('''
                SELECT SUM(cantidad) as mes FROM aputs
                WHERE usuario_id = ? AND fecha >= ?
            ''', (usuario_id, fecha_inicio_mes))
            row = cursor.fetchone()
            aputs_mes = row['mes'] if row and row['mes'] is not None else 0

            cursor.execute('''
                SELECT semestre, SUM(cantidad) as total
                FROM aputs WHERE usuario_id = ?
                GROUP BY semestre
            ''', (usuario_id,))
            por_semestre = {row['semestre']: row['total'] for row in cursor.fetchall()}

            self.db.close()

            return {
                'total': total_aputs,
                'meta': meta,
                'faltantes': faltantes,
                'progreso': round(progreso, 2),
                'semana': aputs_semana,
                'mes': aputs_mes,
                'por_semestre': por_semestre
            }

        except Exception as e:
            self.db.close()
            return None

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

    def _verificar_progreso(self, usuario_id):
        stats = self.obtener_estadisticas(usuario_id)
        if stats:
            progreso = stats['progreso']
            if progreso >= 100:
                self._crear_notificacion(usuario_id, "¡Felicitaciones! Has completado tu meta de APUTS", "success")
            elif progreso >= 75:
                self._crear_notificacion(usuario_id, f"¡Excelente! Llevas {progreso}% de tu meta", "info")
            elif progreso >= 50:
                self._crear_notificacion(usuario_id, f"Vas por buen camino: {progreso}% completado", "info")

    def _crear_notificacion(self, usuario_id, mensaje, tipo):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO notificaciones (usuario_id, mensaje, tipo)
                VALUES (?, ?, ?)
            ''', (usuario_id, mensaje, tipo))
            conn.commit()
            self.db.close()
        except:
            pass
