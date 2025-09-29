# Importamos la librería pymysql para interactuar con MySQL
import pymysql.cursors
import os
from dotenv import load_dotenv

# Carga variables de entorno desde .env (si existe)
load_dotenv(".env")

# Valores por defecto sensatos; pueden ser sobreescritos por .env
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "admin4B")
MYSQL_DB = os.getenv("MYSQL_DB", "viajes")


# Esta clase proporciona una instancia para conectarse a la base de datos MySQL
class MySQLConnection:
    # Método constructor que recibe el nombre de la base de datos como parámetro
    def __init__(self, db):
        # Configuración de la conexión
        try:
            connection = pymysql.connect(
                host=MYSQL_HOST,              # Dirección del servidor de la base de datos
                port=MYSQL_PORT,              # Puerto de la base de datos
                user=MYSQL_USER,              # Nombre de usuario de la base de datos
                password=MYSQL_PASSWORD,      # Contraseña del usuario de la base de datos (vacía si no se define)
                db=db or MYSQL_DB,            # Nombre de la base de datos
                charset="utf8mb4",           # Codificación de caracteres
                cursorclass=pymysql.cursors.DictCursor,  # Resultados como diccionarios
                autocommit=True,
            )
        except Exception as e:
            # Mensaje de ayuda si la conexión falla
            missing = []
            for var in ["MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_DB"]:
                if not os.getenv(var):
                    missing.append(var)
            hint = f" Variables faltantes: {', '.join(missing)}." if missing else ""
            print(f"Error al conectar a MySQL: {e}.{hint}")
            raise
        self.connection = connection
        self.db_name = db or MYSQL_DB

    # Método para ejecutar consultas SQL en la base de datos
    # Recibe una consulta SQL (query) y opcionalmente datos (data) para consultas parametrizadas
    def query_db(self, query, data=None):
        with self.connection.cursor() as cursor:
            try:
                if data:
                    print("Running Query:", cursor.mogrify(query, data))
                cursor.execute(query, data)
                if query.lower().find("insert") >= 0:
                    self.connection.commit()
                    return cursor.lastrowid
                elif query.lower().find("select") >= 0:
                    result = cursor.fetchall()
                    return result
                else:
                    self.connection.commit()
            except Exception as e:
                print("[DB ERROR] DB=", self.db_name, "| Query=", query, "| Error:", e)
                return False
            finally:
                pass


def connectToMySQL(db):
    return MySQLConnection(db)