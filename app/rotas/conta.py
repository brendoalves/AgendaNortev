"""Entrar, criar conta e sair."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .. import db
from ..integracoes import multcrm
from ..modelos import Contato, Usuario
from ..utilitarios import confere_csrf, limpar_telefone

bp = Blueprint("conta", __name__)


def _destino():
    p = request.args.get("proximo") or request.form.get("proximo") or ""
    return p if p.startswith("/") else url_for("portal.painel")


@bp.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "POST":
        confere_csrf()
        u = Usuario.query.filter_by(email=(request.form.get("email") or "").lower().strip()).first()
        if not u or not u.confere_senha(request.form.get("senha", "")):
            flash("E-mail ou senha não conferem.", "erro")
            return render_template("conta/entrar.html", modo="login", proximo=_destino())
        session["usuario_id"] = u.id
        return redirect(_destino())
    return render_template("conta/entrar.html", modo="login", proximo=_destino())


@bp.route("/criar-conta", methods=["GET", "POST"])
def criar_conta():
    if request.method == "POST":
        confere_csrf()
        email = (request.form.get("email") or "").lower().strip()
        nome = (request.form.get("nome") or "").strip()
        senha = request.form.get("senha", "")
        papel = request.form.get("papel", "inquilino")
        if papel not in ("inquilino", "proprietario", "corretor"):
            papel = "inquilino"
        if not nome or not email or len(senha) < 6:
            flash("Preencha nome, e-mail e uma senha com pelo menos 6 caracteres.", "erro")
            return render_template("conta/entrar.html", modo="criar", proximo=_destino())
        if Usuario.query.filter_by(email=email).first():
            flash("Já existe uma conta com este e-mail. Entre com sua senha.", "erro")
            return redirect(url_for("conta.entrar", proximo=_destino()))
        u = Usuario(nome=nome, email=email, telefone=limpar_telefone(request.form.get("telefone")), papel=papel)
        u.definir_senha(senha)
        db.session.add(u); db.session.flush()
        c = Contato.obter_ou_criar(nome, email, u.telefone, "Site imobiliária: cadastro", u)
        multcrm.registrar_evento("lead.criado", {"contato": multcrm.contato_para_crm(c, "cadastro"), "papel": papel})
        db.session.commit()
        session["usuario_id"] = u.id
        flash(f"Conta criada. Bem-vindo, {u.primeiro_nome}!", "ok")
        return redirect(_destino())
    return render_template("conta/entrar.html", modo="criar", proximo=_destino())


@bp.post("/entrar-demo")
def entrar_demo():
    """Acesso rápido à conta de demonstração (proprietária com imóveis, visitas e propostas)."""
    u = Usuario.query.filter_by(email="mariana@mora.imb.br").first()
    if u:
        session["usuario_id"] = u.id
    return redirect(_destino())


@bp.route("/sair")
def sair():
    session.pop("usuario_id", None)
    return redirect(url_for("site.inicio"))
