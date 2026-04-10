# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"  # ajusta si tu endpoint de login se llama distinto

#from app.models.user import User  # importa tu modelo

@login_manager.user_loader
def load_user(user_id):
    from app.models.user import User  # import diferido para evitar el ciclo
    return User.query.get(int(user_id))

