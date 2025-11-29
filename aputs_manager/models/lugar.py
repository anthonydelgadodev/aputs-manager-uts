from datetime import datetime

class Lugar:
    def __init__(self, id=None, nombre="", descripcion="", aputs_otorgados=0,
                 tipo="", ubicacion="", capacidad_maxima=0, activo=1, fecha_creacion=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.aputs_otorgados = aputs_otorgados
        self.tipo = tipo
        self.ubicacion = ubicacion
        self.capacidad_maxima = capacidad_maxima
        self.activo = activo
        self.fecha_creacion = fecha_creacion or datetime.now()

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'aputs_otorgados': self.aputs_otorgados,
            'tipo': self.tipo,
            'ubicacion': self.ubicacion,
            'capacidad_maxima': self.capacidad_maxima,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion
        }

    @classmethod
    def from_db_row(cls, row):
        return cls(
            id=row['id'],
            nombre=row['nombre'],
            descripcion=row['descripcion'],
            aputs_otorgados=row['aputs_otorgados'],
            tipo=row['tipo'] if 'tipo' in row.keys() else "",
            ubicacion=row['ubicacion'] if 'ubicacion' in row.keys() else "",
            capacidad_maxima=row['capacidad_maxima'] if 'capacidad_maxima' in row.keys() else 0,
            activo=row['activo'],
            fecha_creacion=row['fecha_creacion']
        )
