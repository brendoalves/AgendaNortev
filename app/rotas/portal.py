"""Portal do cliente: proprietário, corretor, inquilino e administração."""
import json
from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import db
from ..dados_demo import BAIRROS, COMODIDADES, TIPOS, sugerir_preco
from ..integracoes import multcrm
from ..modelos import AlertaBusca, CadastroCorretor, Contato, Documento, EventoCRM, Foto, Imovel, Mensagem, Proposta, Visita
from ..utilitarios import confere_csrf, exige_login, exige_papel, salvar_foto, usuario_atual

bp = Blueprint("portal", __name__)


def meus_imoveis():
    u = usuario_atual()
    if u.e_admin:
        return Imovel.query.order_by(Imovel.criado_em.desc())
    return Imovel.query.filter((Imovel.dono_id == u.id) | (Imovel.corretor_id == u.id)).order_by(Imovel.criado_em.desc())


def _ids_meus():
    return [i.id for i in meus_imoveis().all()]


def _contato_meu():
    u = usuario_atual()
    return Contato.query.filter((Contato.usuario_id == u.id) | (Contato.email == u.email)).all()


def visitas_q():
    u = usuario_atual()
    if u.anuncia:
        return Visita.query.filter(Visita.imovel_id.in_(_ids_meus()))
    return Visita.query.filter(Visita.contato_id.in_([c.id for c in _contato_meu()]))


def propostas_q():
    u = usuario_atual()
    if u.anuncia:
        return Proposta.query.filter(Proposta.imovel_id.in_(_ids_meus()))
    return Proposta.query.filter(Proposta.contato_id.in_([c.id for c in _contato_meu()]))


def mensagens_q():
    u = usuario_atual()
    if u.e_admin:
        return Mensagem.query
    if u.anuncia:
        return Mensagem.query.filter(Mensagem.imovel_id.in_(_ids_meus()))
    return Mensagem.query.filter(Mensagem.contato_id.in_([c.id for c in _contato_meu()]))


@bp.app_context_processor
def contadores():
    u = usuario_atual()
    if not u or not request.path.startswith("/portal"):
        return {}
    return dict(
        n_imoveis=meus_imoveis().filter_by(status="ativo").count(),
        n_visitas=visitas_q().filter(Visita.status.in_(["pendente", "confirmada"])).count(),
        n_visitas_pend=visitas_q().filter_by(status="pendente").count(),
        n_propostas=propostas_q().filter_by(status="em_analise").count(),
        n_msgs=mensagens_q().filter_by(lida=False, de_equipe=False).count() if u.anuncia else mensagens_q().filter_by(lida=False, de_equipe=True).count(),
        n_eventos_pend=EventoCRM.query.filter(EventoCRM.status.in_(["pendente", "erro"])).count() if u.e_admin else 0,
        crm_configurado=multcrm.configurado(),
    )


@bp.route("/")
@exige_login
def painel():
    u = usuario_atual()
    proximas = visitas_q().filter(Visita.status.in_(["pendente", "confirmada"]), Visita.inicio >= datetime.now().replace(hour=0, minute=0)).order_by(Visita.inicio).limit(4).all()
    props = propostas_q().filter_by(status="em_analise").order_by(Proposta.criado_em.desc()).limit(3).all()
    imoveis = meus_imoveis().limit(4).all() if u.anuncia else []
    favs = u.favoritos.limit(3).all() if not u.anuncia else []
    alertas = AlertaBusca.query.filter(AlertaBusca.contato_id.in_([c.id for c in _contato_meu()]), AlertaBusca.ativo.is_(True)).all()
    return render_template("portal/painel.html", proximas=proximas, props=props, imoveis=imoveis, favs=favs, alertas=alertas)


@bp.post("/alertas/<int:alerta_id>/remover")
@exige_login
def remover_alerta(alerta_id):
    confere_csrf()
    a = db.session.get(AlertaBusca, alerta_id) or abort(404)
    if a.contato_id not in [c.id for c in _contato_meu()] and not usuario_atual().e_admin:
        abort(403)
    a.ativo = False; db.session.commit()
    flash("Alerta removido.", "ok")
    return redirect(url_for("portal.painel"))


@bp.route("/imoveis")
@exige_papel("proprietario", "corretor")
def imoveis():
    return render_template("portal/imoveis.html", imoveis=meus_imoveis().all())


@bp.post("/imoveis/<int:imovel_id>/status")
@exige_papel("proprietario", "corretor")
def imovel_status(imovel_id):
    confere_csrf()
    im = db.session.get(Imovel, imovel_id) or abort(404)
    if im.id not in _ids_meus():
        abort(403)
    novo = request.form.get("status")
    if novo in ("ativo", "pausado", "alugado"):
        im.status = novo
        multcrm.registrar_evento("imovel.atualizado", {"imovel": multcrm.imovel_para_crm(im), "status": novo})
        db.session.commit()
        flash({"ativo": "Anúncio publicado.", "pausado": "Anúncio pausado.", "alugado": "Imóvel marcado como alugado."}[novo], "ok")
    return redirect(request.referrer or url_for("portal.imoveis"))


def _ler_form_imovel(im):
    f = request.form
    im.titulo = (f.get("titulo") or "").strip()
    im.tipo = f.get("tipo") if f.get("tipo") in TIPOS else TIPOS[0]
    im.bairro = f.get("bairro") if f.get("bairro") in BAIRROS else list(BAIRROS)[0]
    im.cidade = BAIRROS[im.bairro]["cidade"]
    im.endereco = (f.get("endereco") or "").strip()
    im.cep = f.get("cep")
    im.quartos = f.get("quartos", 0, type=int); im.banheiros = f.get("banheiros", 1, type=int); im.vagas = f.get("vagas", 0, type=int)
    im.area = f.get("area", 0, type=int)
    im.descricao = (f.get("descricao") or "").strip()
    im.comodidades = [c for c in f.getlist("comodidades") if c in COMODIDADES]
    im.preco = f.get("preco", 0, type=int); im.condominio = f.get("condominio", 0, type=int); im.iptu = f.get("iptu", 0, type=int)
    im.mobiliado = bool(f.get("mobiliado")); im.aceita_pets = bool(f.get("pets"))
    lat, lng = f.get("lat", type=float), f.get("lng", type=float)
    im.lat, im.lng = (lat, lng) if lat and lng else (BAIRROS[im.bairro]["lat"], BAIRROS[im.bairro]["lng"])


@bp.route("/imoveis/novo", methods=["GET", "POST"])
@bp.route("/imoveis/<int:imovel_id>/editar", methods=["GET", "POST"])
@exige_papel("proprietario", "corretor")
def imovel_form(imovel_id=None):
    u = usuario_atual()
    im = db.session.get(Imovel, imovel_id) if imovel_id else None
    if imovel_id and (not im or im.id not in _ids_meus()):
        abort(404)
    if request.method == "POST":
        confere_csrf()
        novo = im is None
        if novo:
            im = Imovel(dono=u, corretor=u if u.papel == "corretor" else None, status="rascunho")
            db.session.add(im)
        _ler_form_imovel(im)
        erros = []
        if len(im.titulo) < 8: erros.append("Dê um título com pelo menos 8 caracteres.")
        if not im.endereco: erros.append("Informe o endereço.")
        if not im.area: erros.append("Informe a área.")
        if im.preco < 100: erros.append("Informe o valor do aluguel.")
        if request.form.get("acao") == "publicar" and not request.form.get("aceite"):
            erros.append("Confirme a declaração de autorização para publicar.")
        if erros:
            db.session.rollback()
            for e in erros: flash(e, "erro")
            return render_template("portal/imovel_form.html", im=None if novo else im, dados=request.form, comodidades=COMODIDADES, bairros=BAIRROS)
        db.session.flush()
        if not im.codigo:
            im.codigo = f"MR-{im.id:04d}"
        ordem = len(im.fotos)
        for arq in request.files.getlist("fotos")[:12]:
            if arq and arq.filename:
                try:
                    salvar_foto(arq, im, ordem); ordem += 1
                except Exception:
                    flash(f"Não foi possível ler a imagem {arq.filename}.", "erro")
        if request.form.get("acao") == "publicar":
            im.status = "ativo"
            multcrm.registrar_evento("imovel.publicado", {"imovel": multcrm.imovel_para_crm(im), "proprietario": {"nome": u.nome, "email": u.email, "telefone": u.telefone}})
            flash("Anúncio publicado! Ele já aparece na busca e no mapa.", "ok")
        else:
            im.status = im.status if im.status in ("ativo", "pausado", "alugado") else "rascunho"
            flash("Rascunho salvo.", "ok")
        db.session.commit()
        return redirect(url_for("portal.imoveis"))
    return render_template("portal/imovel_form.html", im=im, dados=None, comodidades=COMODIDADES, bairros=BAIRROS)


@bp.post("/imoveis/<int:imovel_id>/fotos/<int:foto_id>/remover")
@exige_papel("proprietario", "corretor")
def remover_foto(imovel_id, foto_id):
    confere_csrf()
    foto = db.session.get(Foto, foto_id)
    if not foto or foto.imovel_id != imovel_id or imovel_id not in _ids_meus():
        abort(404)
    db.session.delete(foto); db.session.commit()
    flash("Foto removida.", "ok")
    return redirect(url_for("portal.imovel_form", imovel_id=imovel_id))


@bp.route("/favoritos")
@exige_login
def favoritos():
    return render_template("portal/favoritos.html", imoveis=usuario_atual().favoritos.all())


@bp.route("/visitas")
@exige_login
def visitas():
    return render_template("portal/visitas.html", visitas=visitas_q().order_by(Visita.inicio.desc()).all())


@bp.post("/visitas/<int:visita_id>/status")
@exige_login
def visita_status(visita_id):
    confere_csrf()
    v = db.session.get(Visita, visita_id) or abort(404)
    if v.id not in [x.id for x in visitas_q().all()]:
        abort(403)
    novo = request.form.get("status")
    if novo in ("confirmada", "realizada", "cancelada", "pendente"):
        v.status = novo
        multcrm.registrar_evento("visita.atualizada", {"visitaId": v.id, "compromissoId": v.multcrm_compromisso_id, "status": novo,
                                                       "contato": multcrm.contato_para_crm(v.contato), "imovel": multcrm.imovel_para_crm(v.imovel)})
        db.session.commit()
        flash(f"Visita {novo}.", "ok")
    return redirect(request.referrer or url_for("portal.visitas"))


@bp.route("/propostas")
@exige_login
def propostas():
    return render_template("portal/propostas.html", propostas=propostas_q().order_by(Proposta.criado_em.desc()).all())


@bp.post("/propostas/<int:proposta_id>/status")
@exige_papel("proprietario", "corretor")
def proposta_status(proposta_id):
    confere_csrf()
    p = db.session.get(Proposta, proposta_id) or abort(404)
    if p.imovel_id not in _ids_meus():
        abort(403)
    novo = request.form.get("status")
    if novo in ("aceita", "recusada", "contraproposta"):
        p.status = novo
        multcrm.registrar_evento("proposta.atualizada", {"propostaId": p.id, "status": novo, "contato": multcrm.contato_para_crm(p.contato),
                                                         "imovel": multcrm.imovel_para_crm(p.imovel), "valor": p.valor})
        if novo == "aceita":
            p.contato.status = "Cliente"
        db.session.commit()
        flash("Proposta aceita. Vamos preparar o contrato." if novo == "aceita" else "Proposta recusada.", "ok")
    return redirect(url_for("portal.propostas"))


@bp.route("/documentos")
@exige_login
def documentos():
    u = usuario_atual()
    docs = Documento.query.order_by(Documento.criado_em.desc()).all() if u.e_admin else Documento.query.filter_by(usuario_id=u.id).all()
    return render_template("portal/documentos.html", docs=docs)


@bp.route("/mensagens", methods=["GET", "POST"])
@exige_login
def mensagens():
    u = usuario_atual()
    if request.method == "POST":
        confere_csrf()
        contato_id = request.form.get("contato_id", type=int); imovel_id = request.form.get("imovel_id", type=int)
        texto = (request.form.get("texto") or "").strip()
        if texto and contato_id:
            m = Mensagem(contato_id=contato_id, imovel_id=imovel_id, texto=texto, de_equipe=u.anuncia, lida=True)
            db.session.add(m); db.session.commit()
        return redirect(url_for("portal.mensagens", c=contato_id, i=imovel_id or 0))
    todas = mensagens_q().order_by(Mensagem.criado_em.asc()).all()
    conversas = {}
    for m in todas:
        chave = (m.contato_id, m.imovel_id or 0)
        conversas.setdefault(chave, []).append(m)
    chaves = sorted(conversas, key=lambda k: conversas[k][-1].criado_em, reverse=True)
    sel = (request.args.get("c", type=int), request.args.get("i", 0, type=int))
    if sel not in conversas:
        sel = chaves[0] if chaves else None
    if sel:
        for m in conversas[sel]:
            if (u.anuncia and not m.de_equipe) or (not u.anuncia and m.de_equipe):
                m.lida = True
        db.session.commit()
    return render_template("portal/mensagens.html", conversas=[(k, conversas[k]) for k in chaves], sel=sel, atual=conversas.get(sel, []))


@bp.route("/integracao", methods=["GET", "POST"])
@exige_papel("admin")
def integracao():
    if request.method == "POST":
        confere_csrf()
        acao = request.form.get("acao")
        if acao == "sincronizar":
            ok, falhas = multcrm.sincronizar_pendentes()
            flash(f"Sincronização: {ok} enviados, {falhas} com falha." if multcrm.configurado() else "Configure MULTCRM_URL e MULTCRM_TOKEN no arquivo .env para enviar.", "ok" if multcrm.configurado() else "erro")
        elif acao == "ignorar" and request.form.get("evento_id", type=int):
            ev = db.session.get(EventoCRM, request.form.get("evento_id", type=int))
            if ev: ev.status = "ignorado"; db.session.commit()
        return redirect(url_for("portal.integracao"))
    eventos = EventoCRM.query.order_by(EventoCRM.id.desc()).limit(100).all()
    resumo = {s: EventoCRM.query.filter_by(status=s).count() for s in ("pendente", "enviado", "erro", "ignorado")}
    contatos = Contato.query.order_by(Contato.criado_em.desc()).limit(50).all()
    alertas = AlertaBusca.query.filter_by(ativo=True).order_by(AlertaBusca.criado_em.desc()).limit(50).all()
    return render_template("portal/integracao.html", eventos=eventos, resumo=resumo, contatos=contatos, alertas=alertas)


@bp.route("/corretores", methods=["GET", "POST"])
@exige_papel("admin")
def corretores():
    if request.method == "POST":
        confere_csrf()
        cad = db.session.get(CadastroCorretor, request.form.get("id", type=int)) or abort(404)
        novo = request.form.get("status")
        if novo in ("aprovado", "recusado", "em_analise"):
            cad.status = novo
            multcrm.registrar_evento("corretor.atualizado", {"cadastroId": cad.id, "status": novo, "contato": multcrm.contato_para_crm(cad.contato)})
            db.session.commit()
        return redirect(url_for("portal.corretores"))
    return render_template("portal/corretores.html", cadastros=CadastroCorretor.query.order_by(CadastroCorretor.criado_em.desc()).all())
