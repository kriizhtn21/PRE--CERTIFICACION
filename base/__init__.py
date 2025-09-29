from flask import Flask, render_template, session, redirect
from base.models.usuario_model import Usuario
from datetime import datetime
from base.controllers.usuario import bp as usuarios_bp
from base.controllers.viajes import bp as viajes_bp
from base.models.viaje_model import Viaje
import os

# importar controllers


#definir un filtro de jinja2 para formatear fechas
def format_date(value, format='%Y-%m-%d'):
    """Convierte una cadena de fecha en un objeto datetime y lo formatea."""
    if isinstance(value, str):
        value = datetime.strptime(value, '%Y-%m-%d')
    return value.strftime(format)


def create_app():
    app = Flask (__name__)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DEBUG=True,
    )

    # Registrar los Blueprints
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(viajes_bp)

    # Registrar el filtro de la fecha en la aplicacion
    app.add_template_filter(format_date, 'format_date')

    @app.context_processor
    def inject_usuario_actual():
        usuario = None
        if 'usuario_id' in session:
            usuario = Usuario.obtener_por_id(session['usuario_id'])
        return dict(usuario_actual=usuario)


    @app.route('/')
    def index():
        # Siempre mostrar la página de inicio de sesión como home
        return render_template('auth.html')

    @app.route('/dashboard')
    def dashboard():
        return redirect('/viajes')

    # Ruta de diagnóstico simple (solo si DEBUG)
    if os.getenv('FLASK_ENV') == 'development':
        @app.route('/debug/db')
        def debug_db():
            from base.config.mysqlconnection import connectToMySQL
            try:
                res = connectToMySQL(os.getenv('MYSQL_DB', 'viajes')).query_db('SHOW TABLES;')
                return {'ok': True, 'db': os.getenv('MYSQL_DB', 'viajes'), 'tables': res}
            except Exception as e:
                return {'ok': False, 'error': str(e)}, 500

    return app