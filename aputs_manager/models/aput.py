from datetime import datetime

class Aput:
    def __init__(self, id=None, usuario_id=None, lugar_id=None, cantidad=0,
                 fecha=None, semestre="", observaciones="", estado="completado"):
        self.id = id
        self.usuario_id = usuario_id
        self.lugar_id = lugar_id
        self.cantidad = cantidad
        self.fecha = fecha or datetime.now().date()
        self.semestre = semestre
        self.observaciones = observaciones
        self.estado = estado

    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'lugar_id': self.lugar_id,
            'cantidad': self.cantidad,
            'fecha': self.fecha,
            'semestre': self.semestre,
            'observaciones': self.observaciones,
            'estado': self.estado
        }

    @classmethod
    def from_db_row(cls, row):
        return cls(
            id=row['id'],
            usuario_id=row['usuario_id'],
            lugar_id=row['lugar_id'],
            cantidad=row['cantidad'],
            fecha=row['fecha'],
            semestre=row['semestre'] if 'semestre' in row.keys() else "",
            observaciones=row['observaciones'] if 'observaciones' in row.keys() else "",
            estado=row['estado'] if 'estado' in row.keys() else "completado"
        )
