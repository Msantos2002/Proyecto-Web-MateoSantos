# app/__init__.py
from flask import Flask
from config import Config
from app.extensions import db
from app.auth_views import auth_bp # Tu blueprint de API
from app.web_views import web_bp    # <-- Nuevo blueprint para vistas web

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    # Registrar el blueprint de la API (si aún lo quieres para usos futuros)
    app.register_blueprint(auth_bp, url_prefix='/api')
    
    # Registrar el blueprint de las vistas web (sin prefijo para que sean las rutas principales)
    app.register_blueprint(web_bp) 
    
    with app.app_context():
        db.create_all()
    
    return app