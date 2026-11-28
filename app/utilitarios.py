"""Filtros de template, contexto global, autenticação por sessão e tratamento de imagens."""
import re
import secrets
from datetime import datetime
from functools import wraps

from flask import abort, current_app, g, redirect, request, session, url_for
from PIL import Image, ImageOps

from . import db
from .modelos import Foto, Usuario


def brl(valor):
    try:
        v = int(round(float(valor or 0)))
    except (TypeError, ValueError):
        return "R$ 0"
    return "R$ " + f"{v:,}".replace(",", ".")


def plural(n, s, p):
    return f"{n} {s if n == 1 else p}"


def data_br(d, hora=False):
    if not d:
        return ""
    return d.strftime("%d/%m/%Y" + (" às %H:%M" if hora else ""))


def rotulo_status(s):
    return {"ativo": "ativo", "pausado": "pausado", "rascunho": "rascunho", "em_revisao": "em revisão", "alugado": "alugado",
            "pendente": "pendente", "confirmada": "confirmada", "realizada": "realizada", "cancelada": "cancelada",
            "em_analise": "em análise", "aceita": "aceita", "recusada": "recusada", "contraproposta": "contraproposta",
            "assinado": "assinado", "concluido": "concluído", "faltando": "faltando", "vigente": "vigente",
            "enviado": "enviado", "erro": "erro", "ignorado": "ignorado", "aprovado": "aprovado"}.get(s, s or "")


def classe_status(s):
    return {"ativo": "ok", "confirmada": "ok", "aceita": "ok", "assinado": "ok", "concluido": "ok", "vigente": "ok", "enviado": "ok", "aprovado": "ok",
            "pendente": "aviso", "em_analise": "aviso", "em_revisao": "aviso", "contraproposta": "aviso",
            "realizada": "info", "alugado": "info", "cancelada": "perigo", "recusada": "perigo", "erro": "perigo",
            "pausado": "neutro", "rascunho": "neutro", "faltando": "neutro", "ignorado": "neutro"}.get(s, "neutro")


def usuario_atual():
    if "usuario_id" not in session:
        return None
    if not hasattr(g, "_usuario"):
        g._usuario = db.session.get(Usuario, session["usuario_id"])
    return g._usuario


def exige_login(f):
    @wraps(f)
    def interno(*a, **kw):
        if not usuario_atual():
            return redirect(url_for("conta.entrar", proximo=request.full_path if request.query_string else request.path))
        return f(*a, **kw)
    return interno


def exige_papel(*papeis):
    def deco(f):
        @wraps(f)
        def interno(*a, **kw):
            u = usuario_atual()
            if not u:
                return redirect(url_for("conta.entrar", proximo=request.path))
            if u.papel not in papeis and u.papel != "admin":
                abort(403)
            return f(*a, **kw)
        return interno
    return deco


def token_csrf():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(24)
    return session["_csrf"]


def confere_csrf():
    enviado = request.form.get("_csrf") or request.headers.get("X-CSRF")
    if not enviado or enviado != session.get("_csrf"):
        abort(400, "Sessão expirada. Recarregue a página e tente de novo.")


def limpar_telefone(t):
    return re.sub(r"[^\d+() -]", "", t or "").strip()


def salvar_foto(arquivo, imovel, ordem=0):
    """Redimensiona (máx. 1600px) e guarda em instance/uploads; devolve a Foto criada."""
    img = Image.open(arquivo.stream)
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((1600, 1600))
    nome = f"{imovel.id}-{secrets.token_hex(6)}.jpg"
    img.save(current_app.config["PASTA_UPLOADS"] / nome, "JPEG", quality=84, optimize=True)
    url = url_for("site.upload", nome=nome)
    foto = Foto(imovel=imovel, url=url, reserva=url, ordem=ordem)
    db.session.add(foto)
    return foto


def registrar(app):
    app.jinja_env.filters["brl"] = brl
    app.jinja_env.filters["plural"] = plural
    app.jinja_env.filters["data_br"] = data_br
    app.jinja_env.filters["rotulo_status"] = rotulo_status
    app.jinja_env.filters["classe_status"] = classe_status

    @app.context_processor
    def contexto():
        from .dados_demo import BAIRROS, TIPOS
        cfg = app.config
        return dict(usuario=usuario_atual(), marca=cfg["NOME_MARCA"], cidade_base=cfg["CIDADE_BASE"], whatsapp=cfg["WHATSAPP"],
                    email_contato=cfg["EMAIL_CONTATO"], creci_empresa=cfg["CRECI_EMPRESA"], endereco_empresa=cfg["ENDERECO_EMPRESA"],
                    BAIRROS=BAIRROS, TIPOS=TIPOS, csrf=token_csrf, ano=datetime.now().year,
                    n_favoritos=(usuario_atual().favoritos.count() if usuario_atual() else 0))

    @app.errorhandler(404)
    def nao_encontrado(e):
        from flask import render_template
        return render_template("site/erro.html", codigo=404, mensagem="Não encontramos esta página."), 404

    @app.errorhandler(403)
    def proibido(e):
        from flask import render_template
        return render_template("site/erro.html", codigo=403, mensagem="Você não tem acesso a esta área."), 403
