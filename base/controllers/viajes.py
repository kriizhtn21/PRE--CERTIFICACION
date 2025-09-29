from flask import Blueprint, request, redirect, session, flash, render_template
from base.models.viaje_model import Viaje

bp = Blueprint('viajes', __name__, url_prefix='/viajes')


@bp.route('/', methods=['GET'])
def listar():
    if 'usuario_id' not in session:
        return redirect('/')
    uid = session['usuario_id']
    mis_viajes = Viaje.listar_por_usuario(uid)
    otros_viajes = Viaje.listar_otros_publicos(uid)
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(uid)
    return render_template('viajes/index.html', usuario=usuario, mis_viajes=mis_viajes, otros_viajes=otros_viajes)


@bp.route('/nuevo', methods=['GET'])
def nuevo():
    if 'usuario_id' not in session:
        return redirect('/')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    return render_template('viajes/nuevo.html', usuario=usuario)


@bp.route('/<int:viaje_id>', methods=['GET'])
def detalle(viaje_id):
    if 'usuario_id' not in session:
        return redirect('/')
    viaje = Viaje.obtener_por_id(viaje_id)
    if not viaje:
        flash('Viaje no encontrado.', 'cita')
        return redirect('/viajes')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    return render_template('viajes/detalle.html', usuario=usuario, viaje=viaje)


@bp.route('/agregar', methods=['POST'])
def agregar():
    if 'usuario_id' not in session:
        return redirect('/')
    destino = request.form.get('destino', '').strip()
    data = {
        'viaje': destino,  # Usamos destino como nombre del viaje
        'destino': destino,
        'descripcion': request.form.get('descripcion', '').strip(),
        'fecha_inicio': request.form.get('fecha_inicio'),
        'fecha_fin': request.form.get('fecha_fin'),
        'autor': request.form.get('autor') or '',  # Será fijado desde sesión abajo
        'usuario_id': session['usuario_id'],
    }
    # Forzar autor desde la sesión
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    if usuario:
        data['autor'] = f"{usuario.nombre} {usuario.apellido}"
    res = Viaje.crear(data)
    if not res:
        flash('No se pudo crear el viaje. Revisa los datos.', 'cita')
    else:
        flash('¡Viaje creado!', 'exito')
    return redirect('/viajes')


@bp.route('/cancelar/<int:viaje_id>', methods=['POST'])
def cancelar(viaje_id):
    if 'usuario_id' not in session:
        return redirect('/')
    uid = session['usuario_id']
    viaje = Viaje.obtener_por_id(viaje_id)
    if viaje and viaje.usuario_id == uid:
        # Cancelar propio -> volver privado
        Viaje.cancelar(viaje_id, uid)
        flash('Has cancelado esta actividad.', 'exito')
    else:
        # Si no es propio, interpretar cancelar como salir del viaje (quitar favorito)
        Viaje.salir(viaje_id, uid)
        flash('Has salido de este viaje.', 'exito')
    return redirect('/viajes')


@bp.route('/eliminar/<int:viaje_id>', methods=['POST'])
def eliminar(viaje_id):
    if 'usuario_id' not in session:
        return redirect('/')
    Viaje.borrar(viaje_id, session['usuario_id'])
    flash('Viaje eliminado.', 'exito')
    return redirect('/viajes')


@bp.route('/unirse/<int:viaje_id>', methods=['POST'])
def unirse(viaje_id):
    if 'usuario_id' not in session:
        return redirect('/')
    uid = session['usuario_id']
    viaje = Viaje.obtener_por_id(viaje_id)
    if viaje and viaje.usuario_id == uid:
        # Si es propio y está cancelado (privado), reactivar
        Viaje.reactivar(viaje_id, uid)
        flash('Te has unido a este viaje.', 'exito')
    else:
        # Unirse a viaje de otra persona
        Viaje.unirse(viaje_id, uid)
        flash('Te has unido a este viaje.', 'exito')
    return redirect('/viajes')


