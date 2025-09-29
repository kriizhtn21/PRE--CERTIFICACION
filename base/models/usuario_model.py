# Modelo de Usuario
# Encapsula la lógica relacionada con los usuarios en la base de datos.

from base.config.mysqlconnection import connectToMySQL
import re
from flask import flash
from bcrypt import checkpw
from dotenv import load_dotenv
import os

# Expresión regular para validar emails
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+$')

load_dotenv()

def get_db_name():
    """Obtiene el nombre de la base de datos en tiempo de ejecución."""
    return os.getenv("MYSQL_DB", "viajes")


class Usuario:
    """Representa a un usuario y sus operaciones en la base de datos."""

    def __init__(self, data):
        # Atributos esperados según esquema SQL `usuarios`
        self.id = data['id']
        self.nombre = data['nombre'].capitalize()
        self.apellido = data['apellido'].capitalize()
        self.email = data['email']
        self.password = data['password']
        # Mapear nombres de columnas a propiedades utilizadas en templates
        self.creado_en = data.get('created_at')
        self.actualizado_en = data.get('updated_at')

    @classmethod
    def guardar_usuario(cls, data):
        """Guarda un nuevo usuario y devuelve su id."""
        payload = data.copy()
        payload['nombre'] = payload['nombre'].capitalize()
        payload['apellido'] = payload['apellido'].capitalize()
        query = (
            "INSERT INTO usuarios (nombre, apellido, email, password) "
            "VALUES (%(nombre)s, %(apellido)s, %(email)s, %(password)s);"
        )
        return connectToMySQL(get_db_name()).query_db(query, payload)

    @classmethod
    def obtener_por_email(cls, data):
        """Busca un usuario por email y devuelve instancia o None."""
        query = "SELECT * FROM usuarios WHERE email = %(email)s;"
        resultado = connectToMySQL(get_db_name()).query_db(query, data)
        if resultado is False:
            flash("Error de base de datos al buscar el email.", 'login')
            return None
        if not resultado:
            return None
        return cls(resultado[0])

    @classmethod
    def obtener_por_id(cls, usuario_id):
        """Busca un usuario por id y devuelve instancia o None."""
        query = "SELECT * FROM usuarios WHERE id = %(id)s;"
        data = {"id": usuario_id}
        resultado = connectToMySQL(get_db_name()).query_db(query, data)
        if not resultado:
            return None
        return cls(resultado[0])

    @staticmethod
    def validar_registro(usuario):
        """Valida el formulario de registro. Usa flash en caso de error."""
        is_valid = True
        # Email único
        query = "SELECT id FROM usuarios WHERE email = %(email)s;"
        resultado = connectToMySQL(get_db_name()).query_db(query, usuario)
        if resultado is False:
            flash("Error de base de datos al validar el email.", 'registro')
            return False
        if resultado:
            flash("El email ya está registrado.", 'registro')
            is_valid = False
        # Formato email
        if not EMAIL_REGEX.match(usuario['email']):
            flash("Formato de email inválido.", 'registro')
            is_valid = False
        # Nombre y apellido
        if len(usuario['nombre']) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", 'registro')
            is_valid = False
        if len(usuario['apellido']) < 3:
            flash("El apellido debe tener al menos 3 caracteres.", 'registro')
            is_valid = False
        # Password
        if len(usuario['password']) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", 'registro')
            is_valid = False
        if usuario['password'] != usuario['confirm_password']:
            flash("Las contraseñas no coinciden.", 'registro')
            is_valid = False
        return is_valid

    @staticmethod
    def validar_login(usuario):
        """Valida login: existencia y contraseña correcta."""
        user_in_db = Usuario.obtener_por_email(usuario)
        if not user_in_db:
            flash("Email no registrado.", 'login')
            return False
        if not checkpw(usuario['password'].encode('utf-8'), user_in_db.password.encode('utf-8')):
            flash("Contraseña incorrecta.", 'login')
            return False
        return True
