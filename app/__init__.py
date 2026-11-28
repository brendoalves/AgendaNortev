"""Fábrica da aplicação Flask da imobiliária."""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(config_object="config.Config"):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)
    app.config["PASTA_UPLOADS"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    from . import utilitarios
    utilitarios.registrar(app)

    from .rotas import site, conta, portal, api
    app.register_blueprint(site.bp)
    app.register_blueprint(conta.bp)
    app.register_blueprint(portal.bp, url_prefix="/portal")
    app.register_blueprint(api.bp, url_prefix="/api")

    from . import comandos
    comandos.registrar(app)

    with app.app_context():
        db.create_all()
        from .dados_demo import semear_se_vazio
        semear_se_vazio()

    return app
