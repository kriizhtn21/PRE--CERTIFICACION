from flask import render_template, redirect, request, session, Blueprint, flash
from base.models.usuario_model import Usuario
from bcrypt import hashpw, gensalt


bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')


@bp.route('/procesar_registro', methods=['POST'])
def procesar_registro():
    # Normalizar campos críticos
    form = request.form.copy()
    form['email'] = form.get('email', '').strip().lower()
    form['nombre'] = form.get('nombre', '').strip()
    form['apellido'] = form.get('apellido', '').strip()

    if not Usuario.validar_registro(form):
        return redirect('/')

    password_hash = hashpw(form['password'].encode('utf-8'), gensalt())
    data ={
        **form,
        'password' : password_hash.decode('utf-8')
    }

    usuario_id = Usuario.guardar_usuario(data)
    if not usuario_id:
        flash("Ocurrió un error al registrar el usuario. Verifica la base de datos y conexión.", 'registro')
        return redirect('/')
    session['usuario_id'] = usuario_id
    flash("!Registro exitoso!", 'exito')
    return redirect('/viajes')

@bp.route('/procesar_login', methods=['POST'])
def procesar_login():
    form = request.form.copy()
    form['email'] = form.get('email', '').strip().lower()
    if not Usuario.validar_login(form):
        return redirect('/')

    usuario_db = Usuario.obtener_por_email(form)
    session['usuario_id'] = usuario_db.id
    flash(f"!Bienvenido de nuevo, {usuario_db.nombre}!", 'exito')
    return redirect('/viajes')

@bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')
