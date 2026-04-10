from app.models import db, User
from werkzeug.security import generate_password_hash, check_password_hash

class AuthController:
    
    @staticmethod
    def register_user(username, email, password):
        # Verificar si el usuario ya existe
        if User.query.filter_by(username=username).first():
            return {'success': False, 'message': 'El usuario ya existe'}
        
        if User.query.filter_by(email=email).first():
            return {'success': False, 'message': 'El email ya está registrado'}
        
        # Crear nuevo usuario con contraseña encriptada
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # ✅ Devolver el usuario en formato serializable
        return {
            'success': True,
            'message': 'Usuario registrado exitosamente',
            'user': new_user.to_dict()   # <---- aquí el cambio
        }
    
    @staticmethod
    def login_user(username, password):
        user = User.query.filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password, password):
            return {'success': False, 'message': 'Usuario o contraseña incorrectos'}
        
        # ✅ Convertir el objeto User a diccionario antes de devolverlo
        return {
            'success': True,
            'message': 'Login exitoso',
            'user': user.to_dict()   # <---- aquí el cambio
        }
    
    @staticmethod
    def get_all_users():
        users = User.query.all()
        users_list = [user.to_dict() for user in users]  # ✅ más limpio
        return {'success': True, 'users': users_list}
    
    @staticmethod
    def get_user_by_id(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': 'Usuario no encontrado'}
        
        return {'success': True, 'user': user.to_dict()}  # ✅ simplificado
    
    @staticmethod
    def update_user(user_id, username=None, email=None, password=None):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': 'Usuario no encontrado'}
        
        if username:
            user.username = username
        if email:
            user.email = email
        if password:
            user.password = generate_password_hash(password)
        
        db.session.commit()
        return {
            'success': True,
            'message': 'Usuario actualizado exitosamente',
            'user': user.to_dict()   # ✅ devolvemos el usuario actualizado
        }
    
    @staticmethod
    def delete_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': 'Usuario no encontrado'}
        
        db.session.delete(user)
        db.session.commit()
        return {'success': True, 'message': 'Usuario eliminado exitosamente'}
