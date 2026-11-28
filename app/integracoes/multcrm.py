"""Integração com o MultCRM (Multimedia Tecnologia).

Como funciona
-------------
1. Toda ação relevante do site chama `registrar_evento(tipo, payload)`, que grava um `EventoCRM`
   na fila local (outbox). O site nunca depende do CRM estar no ar.
2. `sincronizar_pendentes()` (comando `flask crm-sync`, agendado por cron, ou disparado após cada ação
   quando `MULTCRM_URL` está configurada) envia cada evento por HTTP e guarda a resposta.
3. O MultCRM pode avisar o site de mudanças (visita confirmada, proposta aceita, contato atualizado)
   pelo webhook `POST /api/multcrm/webhook`, protegido por `MULTCRM_SEGREDO_WEBHOOK`.

Formato dos eventos
-------------------
Os payloads usam o vocabulário do MultCRM:
- contato: {nome, email, telefone, origem, status: "Lead"}
- compromisso: {titulo, inicio "AAAA-MM-DDTHH:MM", fim, tipo: "Visita", local, contatoNome, descricao, lembreteWhatsapp}
- imovel: {codigo, titulo, bairro, cidade, preco, url}

Quando a URL e o token forem definidos pela equipe da Multimedia, basta ajustar `_enviar_http` se o
contrato da API for diferente do esperado; o restante do site não muda.
"""
import json
from datetime import datetime

import requests
from flask import current_app, url_for

from .. import db
from ..modelos import EventoCRM


def configurado():
    return bool(current_app.config.get("MULTCRM_URL"))


def contato_para_crm(contato, origem_detalhe=None):
    origem = current_app.config["MULTCRM_ORIGEM"]
    if origem_detalhe:
        origem = f"{origem}: {origem_detalhe}"
    return {"nome": contato.nome, "email": contato.email, "telefone": contato.telefone,
            "origem": contato.origem or origem, "status": contato.status or "Lead",
            "idExterno": contato.id, "multcrmContatoId": contato.multcrm_contato_id}


def imovel_para_crm(imovel):
    if not imovel:
        return None
    try:
        url = url_for("site.imovel", imovel_id=imovel.id, _external=True)
    except RuntimeError:
        url = f"/imovel/{imovel.id}"
    return {"codigo": imovel.codigo, "titulo": imovel.titulo, "tipo": imovel.tipo, "bairro": imovel.bairro,
            "cidade": imovel.cidade, "preco": imovel.preco, "totalMensal": imovel.total_mensal, "url": url}


def registrar_evento(tipo, payload, enviar_agora=True):
    """Grava o evento na fila. Se o CRM estiver configurado, tenta enviar na hora."""
    payload = dict(payload)
    payload.setdefault("empresa", current_app.config.get("MULTCRM_EMPRESA") or None)
    payload.setdefault("quando", datetime.now().strftime("%Y-%m-%dT%H:%M"))
    ev = EventoCRM(tipo=tipo, payload_json=json.dumps(payload, ensure_ascii=False, default=str))
    db.session.add(ev)
    db.session.flush()
    if enviar_agora and configurado():
        _enviar(ev)
    return ev


def _enviar_http(ev):
    """Envio HTTP. Contrato esperado: POST {MULTCRM_URL}/eventos com JSON {tipo, dados} e Bearer token."""
    cfg = current_app.config
    url = cfg["MULTCRM_URL"].rstrip("/") + "/eventos"
    cabecalhos = {"Authorization": f"Bearer {cfg['MULTCRM_TOKEN']}", "Content-Type": "application/json",
                  "X-Empresa": str(cfg.get("MULTCRM_EMPRESA") or "")}
    r = requests.post(url, json={"tipo": ev.tipo, "dados": ev.payload}, headers=cabecalhos, timeout=12)
    r.raise_for_status()
    try:
        return r.json()
    except ValueError:
        return {"status": r.status_code}


def _enviar(ev):
    ev.tentativas = (ev.tentativas or 0) + 1
    try:
        resposta = _enviar_http(ev)
        ev.status = "enviado"
        ev.enviado_em = datetime.now()
        ev.resposta = json.dumps(resposta, ensure_ascii=False)[:2000]
        _aplicar_ids(ev, resposta)
    except Exception as e:  # rede, 4xx, 5xx
        ev.status = "erro"
        ev.resposta = str(e)[:2000]
    return ev.status == "enviado"


def _aplicar_ids(ev, resposta):
    """Se o CRM devolver ids, guarda-os para as próximas chamadas."""
    if not isinstance(resposta, dict):
        return
    from ..modelos import Contato, Visita
    dados = ev.payload
    cid = resposta.get("contatoId") or (resposta.get("contato") or {}).get("id")
    if cid and dados.get("contato", {}).get("idExterno"):
        c = db.session.get(Contato, dados["contato"]["idExterno"])
        if c:
            c.multcrm_contato_id = cid
    comp = resposta.get("compromissoId") or (resposta.get("compromisso") or {}).get("id")
    if comp and dados.get("visitaId"):
        v = db.session.get(Visita, dados["visitaId"])
        if v:
            v.multcrm_compromisso_id = comp


def sincronizar_pendentes(limite=100):
    """Reenvia eventos pendentes ou com erro. Retorna (enviados, falhas)."""
    if not configurado():
        return 0, 0
    enviados = falhas = 0
    pendentes = (EventoCRM.query.filter(EventoCRM.status.in_(["pendente", "erro"]), EventoCRM.tentativas < 10)
                 .order_by(EventoCRM.id).limit(limite).all())
    for ev in pendentes:
        if _enviar(ev):
            enviados += 1
        else:
            falhas += 1
    db.session.commit()
    return enviados, falhas


def processar_webhook(dados):
    """Aplica uma notificação vinda do MultCRM. Retorna texto do que foi feito."""
    from ..modelos import Contato, Proposta, Visita, Imovel
    tipo = dados.get("tipo", "")
    d = dados.get("dados", {}) or {}
    if tipo == "compromisso.atualizado":
        v = None
        if d.get("visitaId"):
            v = db.session.get(Visita, d["visitaId"])
        elif d.get("compromissoId"):
            v = Visita.query.filter_by(multcrm_compromisso_id=d["compromissoId"]).first()
        if v and d.get("situacao"):
            mapa = {"Confirmado": "confirmada", "Realizado": "realizada", "Cancelado": "cancelada", "Agendado": "pendente"}
            v.status = mapa.get(d["situacao"], v.status)
            db.session.commit()
            return f"visita {v.id} -> {v.status}"
        return "visita não encontrada"
    if tipo == "contato.atualizado":
        c = None
        if d.get("idExterno"):
            c = db.session.get(Contato, d["idExterno"])
        elif d.get("email"):
            c = Contato.query.filter_by(email=d["email"].lower()).first()
        if c:
            c.multcrm_contato_id = d.get("id", c.multcrm_contato_id)
            if d.get("status"):
                c.status = d["status"]
            db.session.commit()
            return f"contato {c.id} atualizado"
        return "contato não encontrado"
    if tipo == "proposta.atualizada" and d.get("propostaId"):
        p = db.session.get(Proposta, d["propostaId"])
        if p and d.get("status") in ("aceita", "recusada", "em_analise", "contraproposta"):
            p.status = d["status"]
            db.session.commit()
            return f"proposta {p.id} -> {p.status}"
    if tipo == "imovel.atualizado" and d.get("codigo"):
        im = Imovel.query.filter_by(codigo=d["codigo"]).first()
        if im and d.get("status") in ("ativo", "pausado", "alugado"):
            im.status = d["status"]
            db.session.commit()
            return f"imóvel {im.codigo} -> {im.status}"
    return "evento ignorado"
