# app/controllers/auth_controller.py
from flask import flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.user import User  # asegúrate que exista app/models/user.py con clase User


class AuthController:
    @staticmethod
    def login(username: str, password: str) -> bool:
        user = User.query.filter_by(username=username).first()
        if not user:
            flash("Usuario no encontrado", "error")
            return False
        if not check_password_hash(user.password_hash, password):
            flash("Contraseña incorrecta", "error")
            return False

        login_user(user)  # inicia sesión
        flash("Sesión iniciada", "success")
        return True

    @staticmethod
    def logout():
        logout_user()
        flash("Sesión cerrada", "success")

    @staticmethod
    def register(username: str, password: str) -> bool:
        # Si ya existe, no duplica
        if User.query.filter_by(username=username).first():
            flash("El usuario ya existe", "error")
            return False

        user = User(
            username=username,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash("Usuario registrado", "success")
        return True
