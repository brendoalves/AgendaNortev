"""API JSON: busca para o mapa, sugestão de preço e webhook do MultCRM."""
import hmac

from flask import Blueprint, abort, current_app, jsonify, render_template, request

from .. import db
from ..dados_demo import sugerir_preco
from ..integracoes import multcrm
from ..modelos import EventoCRM, Imovel
from ..utilitarios import exige_papel, usuario_atual
from .site import aplicar_filtros

bp = Blueprint("api", __name__)


@bp.get("/imoveis")
def imoveis():
    q, filtros = aplicar_filtros(Imovel.query.filter_by(status="ativo"), request.args)
    lista = q.limit(300).all()
    html = render_template("componentes/lista_cartoes.html", imoveis=lista, linha=True) if request.args.get("html") else None
    return jsonify({"total": len(lista), "filtros": filtros, "itens": [i.para_json() for i in lista], "html": html})


@bp.get("/imoveis/<int:imovel_id>")
def imovel(imovel_id):
    im = db.session.get(Imovel, imovel_id)
    if not im or im.status != "ativo":
        abort(404)
    return jsonify(im.para_json(resumo=False))


@bp.get("/sugerir-preco")
def sugerir():
    valor, m2, qtd = sugerir_preco(request.args.get("bairro", ""), request.args.get("tipo", ""), request.args.get("area", 0, type=int))
    return jsonify({"valor": valor, "m2": m2, "referencias": qtd, "faixa": [round(valor * 0.92 / 50) * 50, round(valor * 1.08 / 50) * 50] if valor else None})


@bp.post("/multcrm/webhook")
def webhook():
    """Recebe notificações do MultCRM. Autenticação por cabeçalho X-Segredo (ou ?segredo=)."""
    segredo = current_app.config.get("MULTCRM_SEGREDO_WEBHOOK")
    enviado = request.headers.get("X-Segredo") or request.args.get("segredo", "")
    if not segredo or not hmac.compare_digest(segredo, enviado):
        abort(401)
    dados = request.get_json(silent=True) or {}
    resultado = multcrm.processar_webhook(dados)
    return jsonify({"ok": True, "resultado": resultado})


@bp.get("/multcrm/eventos")
@exige_papel("admin")
def eventos():
    evs = EventoCRM.query.order_by(EventoCRM.id.desc()).limit(200).all()
    return jsonify([{"id": e.id, "tipo": e.tipo, "status": e.status, "tentativas": e.tentativas, "criado_em": e.criado_em.isoformat(),
                     "payload": e.payload, "resposta": e.resposta} for e in evs])


@bp.get("/saude")
def saude():
    return jsonify({"ok": True, "imoveis": Imovel.query.filter_by(status="ativo").count(), "crm": "configurado" if multcrm.configurado() else "fila local",
                    "eventos_pendentes": EventoCRM.query.filter(EventoCRM.status.in_(["pendente", "erro"])).count()})
