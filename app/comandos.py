"""Comandos de linha: flask crm-sync, flask semear, flask criar-admin."""
import click
from flask import current_app

from . import db


def registrar(app):
    @app.cli.command("crm-sync")
    def crm_sync():
        """Envia ao MultCRM os eventos pendentes da fila."""
        from .integracoes import multcrm
        if not multcrm.configurado():
            click.echo("MULTCRM_URL não configurada. Os eventos ficam na fila local.")
            return
        ok, falhas = multcrm.sincronizar_pendentes()
        click.echo(f"Enviados: {ok} · Falhas: {falhas}")

    @app.cli.command("semear")
    @click.option("--forcar", is_flag=True, help="Apaga e recria os dados de demonstração.")
    def semear(forcar):
        """Cria os dados de demonstração."""
        from .dados_demo import semear, semear_se_vazio
        if forcar:
            db.drop_all(); db.create_all(); semear(); click.echo("Base recriada com dados de demonstração.")
        else:
            click.echo("Semeado." if semear_se_vazio() else "A base já tem dados; use --forcar para recriar.")

    @app.cli.command("criar-admin")
    @click.argument("email")
    @click.argument("senha")
    @click.option("--nome", default="Administrador")
    def criar_admin(email, senha, nome):
        """Cria um usuário administrador."""
        from .modelos import Usuario
        u = Usuario.query.filter_by(email=email.lower()).first() or Usuario(email=email.lower())
        u.nome, u.papel = nome, "admin"
        u.definir_senha(senha)
        db.session.add(u); db.session.commit()
        click.echo(f"Admin pronto: {email}")
