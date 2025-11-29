from datetime import datetime
import hashlib

class Usuario:
    def __init__(self, id=None, nombre="", apellido="", correo="", password="",
                 codigo_estudiante="", rol="estudiante", fecha_creacion=None, aputs_meta=96):
        self.id = id
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self.password = password
        self.codigo_estudiante = codigo_estudiante
        self.rol = rol
        self.fecha_creacion = fecha_creacion or datetime.now()
        self.aputs_meta = aputs_meta

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'correo': self.correo,
            'codigo_estudiante': self.codigo_estudiante,
            'rol': self.rol,
            'fecha_creacion': self.fecha_creacion,
            'aputs_meta': self.aputs_meta
        }

    @classmethod
    def from_db_row(cls, row):
        return cls(
            id=row['id'],
            nombre=row['nombre'],
            apellido=row['apellido'],
            correo=row['correo'],
            password=row['password'],
            codigo_estudiante=row['codigo_estudiante'],
            rol=row['rol'],
            fecha_creacion=row['fecha_creacion'],
            aputs_meta=row['aputs_meta']
        )

    def get_nombre_completo(self):
        return f"{self.nombre} {self.apellido}"
