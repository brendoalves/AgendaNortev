"""Páginas públicas do site."""
from datetime import datetime

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, url_for

from .. import db
from ..dados_demo import BAIRROS, COMODIDADES, DEPOIMENTOS, FAQ, TIPOS, sugerir_preco
from ..integracoes import multcrm
from ..modelos import AlertaBusca, CadastroCorretor, Contato, Denuncia, Imovel, Mensagem, Proposta, Usuario, Visita
from ..pontos_interesse import bairros_proximos, por_perto
from ..utilitarios import confere_csrf, limpar_telefone, usuario_atual

bp = Blueprint("site", __name__)

HORARIOS = ["09:00", "10:30", "12:00", "14:00", "15:30", "17:00"]
NO_IMOVEL = {"Varanda", "Ar-condicionado", "Armários planejados", "Área de serviço"}
MOTIVOS_DENUNCIA = ["Imóvel já alugado ou indisponível", "Preço ou informações diferentes do anúncio", "Fotos não correspondem ao imóvel", "Suspeita de golpe ou pedido de pagamento antecipado", "Conteúdo ofensivo ou discriminatório", "Outro"]


def perguntas_automaticas(im, perto):
    """Perguntas e respostas geradas a partir dos dados do anúncio, como nos portais."""
    q = []
    q.append(("O imóvel é mobiliado?", "Sim, o anúncio informa que o imóvel está mobiliado." if im.mobiliado else "Não. O imóvel é entregue sem mobília."))
    q.append(("Aceita pets?", "Sim, o condomínio aceita animais de estimação." if im.aceita_pets else "O anúncio não indica aceitação de pets. Pergunte ao responsável pela página do imóvel."))
    com = set(im.comodidades)
    cond = [c for c in com if c not in NO_IMOVEL]
    if cond:
        q.append(("O que tem no condomínio?", "O condomínio tem " + ", ".join(sorted(cond)).lower() + "."))
    q.append(("Tem vaga de garagem?", f"Sim, {im.vagas} {'vaga' if im.vagas == 1 else 'vagas'}." if im.vagas else "Não há vaga de garagem."))
    if "Elevador" in com:
        q.append(("Tem elevador?", "Sim, o prédio tem elevador."))
    q.append(("Quanto custa por mês, no total?", f"Aluguel de R$ {im.preco:,} mais condomínio de R$ {im.condominio or 0:,} e IPTU de R$ {im.iptu or 0:,}, totalizando R$ {im.total_mensal:,} por mês.".replace(",", ".")))
    for g in perto:
        if g["categoria"] in ("Praias", "Parques", "Transporte", "Shoppings"):
            itens = g["itens"][:2]
            q.append((f"Tem {g['categoria'].lower()} perto?", "Sim: " + " e ".join(f"{i['nome']} ({i['texto']}, cerca de {i['minutos']} min a pé)" for i in itens) + "."))
    q.append(("Precisa de fiador?", "Não. Aceitamos seguro-fiança, caução de 3 aluguéis ou título de capitalização, com aprovação em até 24 horas."))
    return q[:8]


def _ativos():
    return Imovel.query.filter_by(status="ativo")


def aplicar_filtros(q, args):
    f = {}
    if args.get("bairro"):
        f["bairro"] = args["bairro"]; q = q.filter(Imovel.bairro == args["bairro"])
    if args.get("cidade"):
        f["cidade"] = args["cidade"]; q = q.filter(Imovel.cidade == args["cidade"])
    if args.get("tipo"):
        f["tipo"] = args["tipo"]; q = q.filter(Imovel.tipo == args["tipo"])
    if args.get("preco_max", type=int):
        f["preco_max"] = args.get("preco_max", type=int); q = q.filter(Imovel.preco <= f["preco_max"])
    if args.get("preco_min", type=int):
        f["preco_min"] = args.get("preco_min", type=int); q = q.filter(Imovel.preco >= f["preco_min"])
    if args.get("quartos", type=int):
        f["quartos"] = args.get("quartos", type=int); q = q.filter(Imovel.quartos >= f["quartos"])
    if args.get("vagas", type=int):
        f["vagas"] = args.get("vagas", type=int); q = q.filter(Imovel.vagas >= f["vagas"])
    if args.get("area_min", type=int):
        f["area_min"] = args.get("area_min", type=int); q = q.filter(Imovel.area >= f["area_min"])
    if args.get("banheiros", type=int):
        f["banheiros"] = args.get("banheiros", type=int); q = q.filter(Imovel.banheiros >= f["banheiros"])
    if args.get("comodidade"):
        f["comodidade"] = args["comodidade"]; q = q.filter(Imovel.comodidades_json.contains(f'"{args["comodidade"]}"'))
    if args.get("proprietario"):
        f["proprietario"] = 1; q = q.join(Usuario, Imovel.dono_id == Usuario.id).filter(Usuario.papel == "proprietario")
    if args.get("mobiliado"):
        f["mobiliado"] = 1; q = q.filter(Imovel.mobiliado.is_(True))
    if args.get("pets"):
        f["pets"] = 1; q = q.filter(Imovel.aceita_pets.is_(True))
    if args.get("favoritos") and usuario_atual():
        f["favoritos"] = 1; q = q.filter(Imovel.id.in_([i.id for i in usuario_atual().favoritos]))
    bbox = args.get("bbox")  # sul,oeste,norte,leste
    if bbox:
        try:
            s, o, n, l = [float(x) for x in bbox.split(",")]
            f["bbox"] = bbox; q = q.filter(Imovel.lat.between(s, n), Imovel.lng.between(o, l))
        except ValueError:
            pass
    ordem = args.get("ordem", "rel")
    f["ordem"] = ordem
    if ordem == "menor":
        q = q.order_by(Imovel.preco.asc())
    elif ordem == "maior":
        q = q.order_by(Imovel.preco.desc())
    elif ordem == "area":
        q = q.order_by(Imovel.area.desc())
    elif ordem == "novo":
        q = q.order_by(Imovel.criado_em.desc())
    else:
        q = q.order_by(Imovel.destaque.desc(), Imovel.id.asc())
    return q, f


@bp.route("/")
def inicio():
    destaques = _ativos().filter_by(destaque=True).limit(3).all()
    if len(destaques) < 3:
        destaques = _ativos().order_by(Imovel.visualizacoes.desc()).limit(3).all()
    mapa = [i.para_json() for i in _ativos().all() if i.lat]
    contagem_tipos = dict(db.session.query(Imovel.tipo, db.func.count(Imovel.id)).filter(Imovel.status == "ativo").group_by(Imovel.tipo).all())
    return render_template("site/inicio.html", destaques=destaques, depoimentos=DEPOIMENTOS, mapa=mapa, contagem_tipos=contagem_tipos)


POR_PAGINA = 12


def descricao_filtros(f):
    partes = []
    if f.get("tipo"): partes.append(f["tipo"] + "s" if not f["tipo"].endswith("s") else f["tipo"])
    else: partes.append("Imóveis")
    partes.append("para alugar em " + (f.get("bairro") or f.get("cidade") or current_app.config["CIDADE_BASE"]))
    if f.get("quartos"): partes.append(f"com {f['quartos']}+ quartos")
    if f.get("preco_max"): partes.append(f"até R$ {f['preco_max']:,}".replace(",", "."))
    if f.get("mobiliado"): partes.append("mobiliados")
    if f.get("pets"): partes.append("que aceitam pets")
    return " ".join(partes)


@bp.route("/imoveis")
def imoveis():
    q, filtros = aplicar_filtros(_ativos(), request.args)
    todos = q.all()
    pagina = max(1, request.args.get("pagina", 1, type=int))
    lista = todos[: pagina * POR_PAGINA]
    restantes = max(0, len(todos) - len(lista))
    # buscas relacionadas (SEO), como nos grandes portais
    cidade = filtros.get("cidade") or current_app.config["CIDADE_BASE"]
    por_tipo = [(t, _ativos().filter_by(tipo=t).count()) for t in TIPOS]
    por_bairro = db.session.query(Imovel.bairro, db.func.count(Imovel.id)).filter(Imovel.status == "ativo").group_by(Imovel.bairro).order_by(db.func.count(Imovel.id).desc()).limit(12).all()
    return render_template("site/imoveis.html", imoveis=lista, total=len(todos), restantes=restantes, pagina=pagina, filtros=filtros,
                           descricao=descricao_filtros(filtros), mapa=[i.para_json() for i in todos if i.lat],
                           por_tipo=[x for x in por_tipo if x[1]], por_bairro=por_bairro, cidade=cidade)


def _slug(t):
    import unicodedata, re as _re
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    return _re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def _por_slug(valores, slug):
    return next((v for v in valores if _slug(v) == slug), None)


@bp.route("/imoveis-para-alugar/<cidade>/")
@bp.route("/imoveis-para-alugar/<cidade>/<bairro>/")
@bp.route("/<tipo_slug>-para-alugar/<cidade>/")
@bp.route("/<tipo_slug>-para-alugar/<cidade>/<bairro>/")
def imoveis_seo(cidade, bairro=None, tipo_slug=None):
    """URLs amigáveis no padrão dos portais: /apartamentos-para-alugar/fortaleza/aldeota/."""
    cidades = sorted({b["cidade"] for b in BAIRROS.values()})
    args = {}
    c = _por_slug(cidades, cidade)
    if not c:
        abort(404)
    args["cidade"] = c
    if bairro:
        b = _por_slug(list(BAIRROS), bairro)
        if not b:
            abort(404)
        args["bairro"] = b
    if tipo_slug:
        t = next((t for t in TIPOS if _slug(t) + "s" == tipo_slug or _slug(t) == tipo_slug), None)
        if not t:
            abort(404)
        args["tipo"] = t
    return redirect(url_for("site.imoveis", **args), code=302)


@bp.post("/alertas")
def criar_alerta():
    """Cria um alerta desta busca (recebe novidades por e-mail/WhatsApp) e registra o lead no CRM."""
    confere_csrf()
    import json as _json
    filtros = {k: v for k, v in request.form.items() if k.startswith("f_") and v}
    filtros = {k[2:]: v for k, v in filtros.items()}
    c = _contato_do_form("alerta de busca")
    a = AlertaBusca(contato=c, filtros_json=_json.dumps(filtros, ensure_ascii=False), descricao=request.form.get("descricao", "")[:200],
                    frequencia=request.form.get("frequencia", "diaria"))
    db.session.add(a); db.session.flush()
    multcrm.registrar_evento("alerta.criado", {"alertaId": a.id, "contato": multcrm.contato_para_crm(c, "alerta de busca"), "filtros": filtros, "descricao": a.descricao, "frequencia": a.frequencia})
    db.session.commit()
    flash("Alerta criado. Avisaremos quando entrar um imóvel com esse perfil.", "ok")
    return redirect(request.referrer or url_for("site.imoveis"))


@bp.route("/imovel/<int:imovel_id>")
def imovel(imovel_id):
    im = db.session.get(Imovel, imovel_id)
    if not im or (im.status != "ativo" and not (usuario_atual() and (usuario_atual().e_admin or usuario_atual().id == im.dono_id))):
        abort(404)
    im.visualizacoes = (im.visualizacoes or 0) + 1
    db.session.commit()
    similares = (_ativos().filter(Imovel.id != im.id).filter((Imovel.bairro == im.bairro) | (Imovel.tipo == im.tipo))
                 .order_by(Imovel.destaque.desc()).limit(3).all())
    u = usuario_atual()
    perto = por_perto(im.lat, im.lng)
    resp = im.corretor or im.dono
    ativos_anunciante = Imovel.query.filter(Imovel.status == "ativo", (Imovel.corretor_id == resp.id) | (Imovel.dono_id == resp.id)).count() if resp else 0
    rua = (im.endereco or "").split(",")[0].strip()
    mesmo_endereco = _ativos().filter(Imovel.id != im.id, Imovel.endereco.like(f"{rua}%")).limit(4).all() if rua else []
    return render_template("site/imovel.html", im=im, similares=similares, horarios=HORARIOS, perto=perto, perguntas=perguntas_automaticas(im, perto),
                           resp=resp, ativos_anunciante=ativos_anunciante, nivel=("Ouro" if ativos_anunciante >= 6 else "Prata" if ativos_anunciante >= 3 else "Bronze"),
                           mesmo_endereco=mesmo_endereco, bairros_perto=bairros_proximos(im.bairro, BAIRROS), no_imovel=[c for c in im.comodidades if c in NO_IMOVEL],
                           no_condominio=[c for c in im.comodidades if c not in NO_IMOVEL], motivos=MOTIVOS_DENUNCIA,
                           favorito=bool(u and im in u.favoritos), hoje=datetime.now().date())


@bp.post("/imovel/<int:imovel_id>/telefone")
def ver_telefone(imovel_id):
    """Revela o telefone do anunciante e registra o interesse como lead (evento para o CRM)."""
    im = db.session.get(Imovel, imovel_id) or abort(404)
    resp = im.corretor or im.dono
    u = usuario_atual()
    if u:
        c = Contato.obter_ou_criar(u.nome, u.email, u.telefone, f"{current_app.config['MULTCRM_ORIGEM']}: viu telefone", u)
        multcrm.registrar_evento("telefone.visto", {"contato": multcrm.contato_para_crm(c, "viu telefone"), "imovel": multcrm.imovel_para_crm(im)})
    else:
        multcrm.registrar_evento("telefone.visto", {"contato": None, "imovel": multcrm.imovel_para_crm(im), "anonimo": True})
    db.session.commit()
    tel = (resp.telefone if resp and resp.telefone else None) or ("+" + current_app.config["WHATSAPP"])
    return jsonify({"telefone": tel, "nome": resp.nome if resp else "Equipe"})


@bp.post("/imovel/<int:imovel_id>/denunciar")
def denunciar(imovel_id):
    confere_csrf()
    im = db.session.get(Imovel, imovel_id) or abort(404)
    d = Denuncia(imovel=im, motivo=request.form.get("motivo"), detalhes=request.form.get("detalhes"), email=request.form.get("email"))
    db.session.add(d); db.session.flush()
    multcrm.registrar_evento("denuncia.recebida", {"denunciaId": d.id, "imovel": multcrm.imovel_para_crm(im), "motivo": d.motivo, "detalhes": d.detalhes, "email": d.email})
    db.session.commit()
    flash("Denúncia registrada. Nossa equipe analisa em até 1 dia útil.", "ok")
    return redirect(url_for("site.imovel", imovel_id=im.id))


@bp.route("/anunciante/<int:usuario_id>")
def anunciante(usuario_id):
    """Estoque do anunciante (corretor ou proprietário), como a página "ver estoque" dos portais."""
    a = db.session.get(Usuario, usuario_id) or abort(404)
    lista = _ativos().filter((Imovel.corretor_id == a.id) | (Imovel.dono_id == a.id)).order_by(Imovel.destaque.desc(), Imovel.criado_em.desc()).all()
    if not lista and not (usuario_atual() and usuario_atual().e_admin):
        abort(404)
    return render_template("site/anunciante.html", a=a, imoveis=lista, mapa=[i.para_json() for i in lista if i.lat],
                           nivel=("Ouro" if len(lista) >= 6 else "Prata" if len(lista) >= 3 else "Bronze"))


def _contato_do_form(origem):
    nome = (request.form.get("nome") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    tel = limpar_telefone(request.form.get("telefone"))
    u = usuario_atual()
    if u and not nome:
        nome, email, tel = u.nome, u.email, u.telefone or tel
    if not nome or not (email or tel):
        abort(400, "Informe nome e um contato (e-mail ou WhatsApp).")
    return Contato.obter_ou_criar(nome, email, tel, f"{current_app.config['MULTCRM_ORIGEM']}: {origem}", u)


@bp.post("/imovel/<int:imovel_id>/visita")
def agendar_visita(imovel_id):
    confere_csrf()
    im = db.session.get(Imovel, imovel_id) or abort(404)
    try:
        inicio = datetime.strptime(f"{request.form['data']} {request.form['hora']}", "%Y-%m-%d %H:%M")
    except (KeyError, ValueError):
        abort(400, "Data ou horário inválidos.")
    c = _contato_do_form("visita")
    v = Visita(imovel=im, contato=c, inicio=inicio, observacoes=request.form.get("observacoes"))
    db.session.add(v); db.session.flush()
    multcrm.registrar_evento("visita.agendada", {
        "visitaId": v.id, "contato": multcrm.contato_para_crm(c, "visita"), "imovel": multcrm.imovel_para_crm(im),
        "compromisso": {"titulo": f"Visita · {im.titulo}", "inicio": inicio.strftime("%Y-%m-%dT%H:%M"), "tipo": "Visita",
                        "local": f"{im.endereco} · {im.bairro}", "contatoNome": c.nome, "lembreteWhatsapp": True,
                        "descricao": f"Agendada pelo site. Código {im.codigo}."}})
    db.session.commit()
    flash("Visita solicitada. Você receberá a confirmação no WhatsApp.", "ok")
    return redirect(url_for("site.imovel", imovel_id=im.id) + "#agendar")


@bp.post("/imovel/<int:imovel_id>/proposta")
def enviar_proposta(imovel_id):
    confere_csrf()
    im = db.session.get(Imovel, imovel_id) or abort(404)
    valor = request.form.get("valor", type=int)
    if not valor or valor < 100:
        abort(400, "Informe o valor da proposta.")
    try:
        inicio = datetime.strptime(request.form.get("inicio", ""), "%Y-%m-%d").date()
    except ValueError:
        inicio = None
    c = _contato_do_form("proposta")
    p = Proposta(imovel=im, contato=c, valor=valor, inicio_desejado=inicio, prazo_meses=request.form.get("prazo", 30, type=int),
                 observacoes=request.form.get("observacoes"))
    db.session.add(p); db.session.flush()
    multcrm.registrar_evento("proposta.enviada", {"propostaId": p.id, "contato": multcrm.contato_para_crm(c, "proposta"),
                                                  "imovel": multcrm.imovel_para_crm(im), "proposta": {"valor": valor, "inicio": str(inicio or ""),
                                                  "prazoMeses": p.prazo_meses, "observacoes": p.observacoes}})
    db.session.commit()
    flash("Proposta enviada ao proprietário. Resposta em até 48 horas.", "ok")
    return redirect(url_for("site.imovel", imovel_id=im.id) + "#agendar")


@bp.post("/imovel/<int:imovel_id>/mensagem")
def enviar_mensagem(imovel_id):
    confere_csrf()
    im = db.session.get(Imovel, imovel_id) or abort(404)
    texto = (request.form.get("texto") or "").strip()
    if not texto:
        abort(400, "Escreva a mensagem.")
    c = _contato_do_form("mensagem")
    m = Mensagem(imovel=im, contato=c, texto=texto)
    db.session.add(m); db.session.flush()
    multcrm.registrar_evento("mensagem.recebida", {"mensagemId": m.id, "contato": multcrm.contato_para_crm(c, "mensagem"),
                                                   "imovel": multcrm.imovel_para_crm(im), "texto": texto})
    db.session.commit()
    flash("Mensagem enviada. O corretor responde em até 2 horas úteis.", "ok")
    return redirect(url_for("site.imovel", imovel_id=im.id) + "#agendar")


@bp.post("/favoritar/<int:imovel_id>")
def favoritar(imovel_id):
    u = usuario_atual()
    if not u:
        return jsonify({"ok": False, "entrar": url_for("conta.entrar", proximo=request.referrer or "/")}), 401
    im = db.session.get(Imovel, imovel_id) or abort(404)
    if im in u.favoritos:
        u.favoritos.remove(im); ligado = False
    else:
        u.favoritos.append(im); ligado = True
    db.session.commit()
    return jsonify({"ok": True, "favorito": ligado, "total": u.favoritos.count()})


@bp.route("/anunciar")
def anunciar():
    return render_template("site/anunciar.html")


@bp.route("/corretor", methods=["GET", "POST"])
def corretor():
    if request.method == "POST":
        confere_csrf()
        bairros = request.form.getlist("bairros")[:5]
        if not bairros:
            flash("Escolha pelo menos um bairro de atuação.", "erro")
            return redirect(url_for("site.corretor") + "#cadastro")
        c = _contato_do_form("corretor")
        cad = CadastroCorretor(contato=c, cpf=request.form.get("cpf"), creci=f"{request.form.get('creci')}/{request.form.get('uf', 'CE')}",
                               situacao=request.form.get("situacao"), experiencia=request.form.get("experiencia"), foco=request.form.get("foco"),
                               sobre=request.form.get("sobre"))
        import json
        cad.bairros_json = json.dumps(bairros, ensure_ascii=False)
        db.session.add(cad); db.session.flush()
        multcrm.registrar_evento("corretor.cadastrado", {"cadastroId": cad.id, "contato": multcrm.contato_para_crm(c, "corretor"),
                                                        "corretor": {"creci": cad.creci, "situacao": cad.situacao, "bairros": bairros,
                                                                     "experiencia": cad.experiencia, "foco": cad.foco}})
        db.session.commit()
        return render_template("site/corretor.html", bairros=BAIRROS, enviado=cad)
    return render_template("site/corretor.html", bairros=BAIRROS, enviado=None)


@bp.route("/sobre")
def sobre():
    total = Imovel.query.count()
    return render_template("site/sobre.html", total=total)


@bp.route("/como-funciona")
def como_funciona():
    return render_template("site/como_funciona.html")


@bp.route("/duvidas")
def duvidas():
    return render_template("site/duvidas.html", faq=FAQ)


@bp.route("/contato", methods=["GET", "POST"])
def contato():
    if request.method == "POST":
        confere_csrf()
        c = _contato_do_form("contato")
        texto = (request.form.get("mensagem") or "").strip()
        assunto = request.form.get("assunto", "Contato")
        m = Mensagem(contato=c, texto=f"[{assunto}] {texto}")
        db.session.add(m); db.session.flush()
        multcrm.registrar_evento("contato.recebido", {"contato": multcrm.contato_para_crm(c, "contato"), "assunto": assunto, "texto": texto})
        db.session.commit()
        return render_template("site/contato.html", enviado=c)
    return render_template("site/contato.html", enviado=None)


@bp.route("/uploads/<path:nome>")
def upload(nome):
    return send_from_directory(current_app.config["PASTA_UPLOADS"], nome)
