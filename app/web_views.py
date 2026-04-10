from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models.controllers.auth_controller import AuthController
web_bp = Blueprint('web', __name__)

# --- Rutas de autenticación existentes ---
@web_bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('web.dashboard'))
    return redirect(url_for('web.login'))

@web_bp.route('/register', methods=['GET', 'POST'])
def register():
    message = None
    success = False
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        result = AuthController.register_user(username, email, password)
        message = result['message']
        success = result['success']
        if success:
            flash(message, 'success')
            return redirect(url_for('web.login'))
        else:
            flash(message, 'error')
    
    return render_template('register.html', message=flash_messages('error') or flash_messages('success'), success=success)

@web_bp.route('/login', methods=['GET', 'POST'])
def login():
    message = None
    success = False
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        result = AuthController.login_user(username, password)
        message = result['message']
        success = result['success']
        if success:
            session['user_id'] = result['user']['id']
            session['username'] = result['user']['username']
            flash(message, 'success')
            return redirect(url_for('web.dashboard'))
        else:
            flash(message, 'error')
    
    return render_template('login.html', message=flash_messages('error') or flash_messages('success'), success=success)

@web_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Debes iniciar sesión para acceder a esta página.', 'error')
        return redirect(url_for('web.login'))
    
    username = session.get('username')
    return render_template('dashboard.html', username=username)

@web_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('Has cerrado sesión exitosamente.', 'success')
    return redirect(url_for('web.login'))

# Helper para flash messages (NO LO NECESITAS SI USAS get_flashed_messages() en el HTML)
# Puedes borrar esta función si ya manejas los flashes directamente en el HTML de la siguiente manera:
# {% with messages = get_flashed_messages(with_categories=true) %}
#     {% if messages %}
#         {% for category, message in messages %}
#             <div class="message {{ category }}">{{ message }}</div>
#         {% endfor %}
#     {% endif %}
# {% endwith %}
def flash_messages(category=None):
    # Ya que he incluido el bloque 'with get_flashed_messages' en los templates,
    # esta función custom de 'flash_messages' ya no es necesaria y podría causar un error
    # si la usas junto con el sistema de flash nativo de Flask.
    # Es mejor confiar en 'get_flashed_messages()' directamente en los templates.
    # Por ahora, la dejaré, pero ten en cuenta que los flashes se mostrarán automáticamente en tus plantillas.
    pass 

# --- NUEVAS RUTAS PARA EL CRUD DE USUARIOS ---

@web_bp.route('/users')
def list_users():
    if 'user_id' not in session:
        flash('Debes iniciar sesión para ver los usuarios.', 'error')
        return redirect(url_for('web.login'))
    
    # Llamar al controlador para obtener todos los usuarios
    result = AuthController.get_all_users()
    if result['success']:
        users = result['users']
    else:
        users = []
        flash(result['message'], 'error')
    
    return render_template('users.html', users=users)

@web_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'user_id' not in session:
        flash('Debes iniciar sesión para editar usuarios.', 'error')
        return redirect(url_for('web.login'))
    
    # Solo un usuario logueado puede editar su propio perfil, o un admin (si tuvieras roles)
    if user_id != session['user_id']:
        flash('No tienes permiso para editar este usuario.', 'error')
        return redirect(url_for('web.dashboard')) # O a la lista de usuarios
        
    user_data = AuthController.get_user_by_id(user_id)
    if not user_data['success']:
        flash(user_data['message'], 'error')
        return redirect(url_for('web.list_users'))

    user = user_data['user']

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form.get('password') # La contraseña puede ser opcional al editar
        
        update_data = {'username': username, 'email': email}
        if password:
            update_data['password'] = password

        result = AuthController.update_user(user_id, **update_data)
        if result['success']:
            flash('Usuario actualizado exitosamente.', 'success')
            session['username'] = username # Actualizar el nombre de usuario en la sesión si cambia
            return redirect(url_for('web.dashboard')) # Redirigir al dashboard o a la lista
        else:
            flash(result['message'], 'error')
    
    return render_template('edit_user.html', user=user)

@web_bp.route('/users/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'user_id' not in session:
        flash('Debes iniciar sesión para eliminar usuarios.', 'error')
        return redirect(url_for('web.login'))
    
    # Un usuario solo puede eliminar su propio perfil (o un admin)
    if user_id != session['user_id']:
        flash('No tienes permiso para eliminar este usuario.', 'error')
        return redirect(url_for('web.dashboard'))
        
    result = AuthController.delete_user(user_id)
    if result['success']:
        session.pop('user_id', None) # Cerrar sesión si el usuario se elimina a sí mismo
        session.pop('username', None)
        flash('Usuario eliminado exitosamente.', 'success')
        return redirect(url_for('web.register')) # Redirigir a registro o login
    else:
        flash(result['message'], 'error')
        return redirect(url_for('web.list_users')) # O a la página del usuario si no se pudo eliminar