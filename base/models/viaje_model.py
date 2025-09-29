from base.config.mysqlconnection import connectToMySQL
from dotenv import load_dotenv
from flask import flash
import os

load_dotenv()


def get_db_name():
    return os.getenv("MYSQL_DB", "viajes")


class Viaje:
    def __init__(self, data):
        self.id = data['id']
        self.viaje = data['viaje']
        self.destino = data.get('destino')
        self.descripcion = data.get('descripcion')
        self.fecha_inicio = data.get('fecha_inicio')
        self.fecha_fin = data.get('fecha_fin')
        self.visibilidad = data.get('visibilidad')
        self.usuario_id = data['usuario_id']
        self.creado_en = data.get('created_at')
        self.actualizado_en = data.get('updated_at')
        # Resolver autor desde columna directa o alias calculado
        self.autor = data.get('autor') or data.get('autor_nombre')

    @staticmethod
    def validar_form(data):
        ok = True
        if not data.get('destino') or len(data['destino'].strip()) < 3:
            flash('El destino debe tener al menos 3 caracteres', 'cita')
            ok = False
        if not data.get('fecha_inicio'):
            flash('La fecha de inicio es obligatoria', 'cita')
            ok = False
        if not data.get('fecha_fin'):
            flash('La fecha de fin es obligatoria', 'cita')
            ok = False
        return ok

    @classmethod
    def obtener_por_id(cls, viaje_id):
        query = (
            "SELECT v.*, COALESCE(v.autor, CONCAT(u.nombre,' ',u.apellido)) AS autor_nombre "
            "FROM viajes_guardados v JOIN usuarios u ON u.id = v.usuario_id "
            "WHERE v.id=%(id)s;"
        )
        rows = connectToMySQL(get_db_name()).query_db(query, {"id": viaje_id})
        if not rows:
            return None
        return cls(rows[0])

    @classmethod
    def crear(cls, data):
        if not cls.validar_form(data):
            return False
        query = (
            "INSERT INTO viajes_guardados (viaje, destino, descripcion, fecha_inicio, fecha_fin, visibilidad, autor, usuario_id) "
            "VALUES (%(viaje)s, %(destino)s, %(descripcion)s, %(fecha_inicio)s, %(fecha_fin)s, 'publico', %(autor)s, %(usuario_id)s);"
        )
        return connectToMySQL(get_db_name()).query_db(query, data)

    @classmethod
    def listar_por_usuario(cls, usuario_id):
        # Viajes propios públicos
        query_propios = (
            "SELECT v.*, COALESCE(v.autor, CONCAT(u.nombre,' ',u.apellido)) AS autor_nombre "
            "FROM viajes_guardados v JOIN usuarios u ON u.id = v.usuario_id "
            "WHERE v.usuario_id = %(uid)s AND v.visibilidad='publico' "
            "ORDER BY v.created_at DESC;"
        )
        propios = connectToMySQL(get_db_name()).query_db(query_propios, {"uid": usuario_id}) or []

        # Viajes de otros a los que me uní (favoritos)
        query_joined = (
            "SELECT v.*, COALESCE(v.autor, CONCAT(u.nombre,' ',u.apellido)) AS autor_nombre "
            "FROM favoritos f "
            "JOIN viajes_guardados v ON v.id = f.viaje_id "
            "JOIN usuarios u ON u.id = v.usuario_id "
            "WHERE f.usuario_id = %(uid)s AND v.usuario_id <> %(uid)s AND v.visibilidad='publico' "
            "ORDER BY v.created_at DESC;"
        )
        joined = connectToMySQL(get_db_name()).query_db(query_joined, {"uid": usuario_id}) or []

        filas = propios + [r for r in joined]
        return [cls(r) for r in filas]

    @classmethod
    def listar_otros_publicos(cls, usuario_id):
        # Viajes de otros usuarios públicos (excluye a los que ya me uní)
        # + los propios cancelados (privados)
        query = (
            "SELECT v.*, COALESCE(v.autor, CONCAT(u.nombre,' ',u.apellido)) AS autor_nombre FROM viajes_guardados v "
            "JOIN usuarios u ON u.id = v.usuario_id "
            "WHERE (v.visibilidad='publico' AND v.usuario_id <> %(uid)s "
            "       AND NOT EXISTS (SELECT 1 FROM favoritos f WHERE f.viaje_id = v.id AND f.usuario_id = %(uid)s)) "
            "   OR (v.visibilidad='privado' AND v.usuario_id = %(uid)s) "
            "ORDER BY v.created_at DESC;"
        )
        rows = connectToMySQL(get_db_name()).query_db(query, {"uid": usuario_id})
        if not rows:
            return []
        return [cls(r) for r in rows]

    @classmethod
    def cancelar(cls, viaje_id, usuario_id):
        # Usamos visibilidad como 'cancelado' lógico: lo hacemos privado
        query = (
            "UPDATE viajes_guardados SET visibilidad='privado' WHERE id=%(id)s AND usuario_id=%(uid)s;"
        )
        return connectToMySQL(get_db_name()).query_db(query, {"id": viaje_id, "uid": usuario_id})

    @classmethod
    def borrar(cls, viaje_id, usuario_id):
        query = "DELETE FROM viajes_guardados WHERE id=%(id)s AND usuario_id=%(uid)s;"
        return connectToMySQL(get_db_name()).query_db(query, {"id": viaje_id, "uid": usuario_id})

    @classmethod
    def unirse(cls, viaje_id, usuario_id):
        # Marcar como favorito (join). Índice único evita duplicados
        query = (
            "INSERT INTO favoritos (usuario_id, viaje_id) VALUES (%(uid)s, %(vid)s);"
        )
        res = connectToMySQL(get_db_name()).query_db(query, {"uid": usuario_id, "vid": viaje_id})
        if res is False:
            flash('No se pudo unir al viaje (ya estás unido o error de BD).', 'cita')
            return False
        return res

    @classmethod
    def reactivar(cls, viaje_id, usuario_id):
        # Reactivar viaje propio (volverlo público)
        query = (
            "UPDATE viajes_guardados SET visibilidad='publico' WHERE id=%(id)s AND usuario_id=%(uid)s;"
        )
        return connectToMySQL(get_db_name()).query_db(query, {"id": viaje_id, "uid": usuario_id})

    @classmethod
    def salir(cls, viaje_id, usuario_id):
        # Dejar de participar en un viaje ajeno (quitar de favoritos)
        query = "DELETE FROM favoritos WHERE usuario_id=%(uid)s AND viaje_id=%(vid)s;"
        return connectToMySQL(get_db_name()).query_db(query, {"uid": usuario_id, "vid": viaje_id})


