"""Dados de referência (bairros, tipos, comodidades) e carga de demonstração."""
import json
from datetime import date, datetime, timedelta
from pathlib import Path

from . import db
from .modelos import CadastroCorretor, Contato, Documento, EventoCRM, Foto, Imovel, Mensagem, Proposta, Usuario, Visita

_DADOS = json.loads((Path(__file__).parent / "dados_demo.json").read_text(encoding="utf-8"))
BAIRROS = _DADOS["bairros"]
TIPOS = _DADOS["tipos"]
COMODIDADES = _DADOS["comodidades"]
DEPOIMENTOS = _DADOS["depoimentos"]
FAQ = [
    ("busca", "Busca e visitas", [
        ("Preciso criar conta para buscar imóveis?", "Não. A busca e o mapa são abertos. A conta é necessária apenas para salvar favoritos, acompanhar visitas e enviar propostas."),
        ("Como funciona o agendamento de visita?", "Na página do imóvel, escolha o dia e o horário. O corretor responsável confirma pelo WhatsApp em até 2 horas úteis. Você pode remarcar ou cancelar pelo portal."),
        ("O valor do anúncio inclui condomínio e IPTU?", "O destaque é o aluguel. Logo abaixo mostramos condomínio, IPTU e o total mensal, para você comparar sem surpresas."),
        ("Os imóveis aceitam pets?", "Use o filtro \"Aceita pets\". Cada anúncio informa a regra do condomínio; em caso de dúvida, pergunte ao corretor pela página do imóvel."),
        ("Por que a localização exata só aparece depois da visita?", "Por segurança dos moradores atuais. No mapa mostramos a área aproximada, com raio de 250 metros."),
    ]),
    ("contrato", "Proposta, garantia e contrato", [
        ("Preciso de fiador?", "Não. Aceitamos seguro-fiança (a partir de 8% do aluguel por mês), caução de 3 aluguéis ou título de capitalização. A aprovação sai em até 24 horas."),
        ("Que documentos são pedidos na análise?", "RG ou CNH, CPF, comprovante de renda (3 últimos holerites, extrato ou declaração de IR) e comprovante de residência. Autônomos podem enviar extratos bancários de 6 meses."),
        ("Qual renda é exigida?", "Em geral, renda familiar de 3 vezes o valor total mensal (aluguel + condomínio + IPTU). Rendas somadas de até duas pessoas são aceitas."),
        ("Como é feito o reajuste anual?", "Pelo IPCA acumulado nos 12 meses anteriores, salvo acordo diferente no contrato. Avisamos com 30 dias de antecedência."),
        ("Posso sair antes do fim do contrato?", "Sim. Após 12 meses não há multa; antes disso, a multa é proporcional aos meses restantes, limitada a 3 aluguéis, conforme a Lei do Inquilinato."),
    ]),
    ("proprietario", "Para proprietários", [
        ("Quanto custa anunciar?", "Nada. O anúncio é gratuito e sem exclusividade. Você só paga se contratar a locação assistida (1 aluguel na assinatura) ou a administração completa (8% ao mês)."),
        ("Como vocês definem o preço sugerido?", "Comparamos os anúncios ativos no mesmo bairro e tipo de imóvel e calculamos o valor por metro quadrado. É uma referência; você decide o preço final."),
        ("O repasse é garantido mesmo se o inquilino atrasar?", "Sim, na administração completa. Você recebe todo dia 5 e a cobrança do atraso fica por nossa conta."),
        ("Posso pausar ou retirar o anúncio?", "A qualquer momento, pelo portal, em Meus imóveis. Imóveis com visitas marcadas avisam os interessados automaticamente."),
    ]),
    ("corretor", "Para corretores", [
        ("Quem pode se cadastrar como parceiro?", "Corretores com CRECI ativo (pessoa física ou jurídica). Estagiários podem atuar supervisionados por um parceiro."),
        ("Como é a comissão?", "De 60% a 90% do primeiro aluguel, conforme o nível de parceria, mais participação na administração mensal quando o proprietário contrata."),
        ("Em quanto tempo recebo leads?", "Após a validação do CRECI (até 48 horas úteis) e a conversa de boas-vindas, você já entra na distribuição dos bairros escolhidos."),
    ]),
    ("portal", "Portal e conta", [
        ("O que consigo fazer no portal?", "Inquilinos: favoritos, visitas, propostas e mensagens. Proprietários e corretores: cadastro e gestão de imóveis, agenda, propostas, documentos e conversas com interessados."),
        ("Meus dados estão seguros?", "Seguimos a LGPD. Dados são usados apenas para a locação e podem ser excluídos a pedido."),
        ("Esqueci minha senha. E agora?", "Na tela de entrada, clique em \"Esqueci minha senha\" e siga o link enviado para o seu e-mail."),
    ]),
]


def sugerir_preco(bairro, tipo, area):
    """Média de R$/m² dos anúncios ativos do mesmo bairro (e tipo, se houver). Retorna (valor, m2, qtd)."""
    base = Imovel.query.filter_by(status="ativo", bairro=bairro)
    mesmos = base.filter_by(tipo=tipo).all() or base.all()
    com_area = [i for i in mesmos if i.area]
    if not com_area:
        return None, None, 0
    m2 = sum(i.preco / i.area for i in com_area) / len(com_area)
    return round(m2 * (area or 0) / 50) * 50, round(m2), len(com_area)


def semear_se_vazio():
    if Usuario.query.first():
        return False
    semear()
    return True


def _u(nome, email, papel, senha="123456", telefone=None, creci=None):
    u = Usuario(nome=nome, email=email, papel=papel, telefone=telefone, creci=creci)
    u.definir_senha(senha)
    db.session.add(u)
    return u


def semear():
    _u("Administração", "admin@mora.imb.br", "admin", telefone="(85) 3000-4512")
    mariana = _u("Mariana Albuquerque", "mariana@mora.imb.br", "proprietario", telefone="(85) 9 8877-1234", creci="CRECI-CE 12.345")
    rafael = _u("Rafael Nogueira", "rafael@mora.imb.br", "corretor", telefone="(85) 9 9871-0001", creci="CRECI-CE 9.871")
    camila = _u("Camila Teixeira", "camila@mora.imb.br", "corretor", telefone="(85) 9 9152-0202", creci="CRECI-CE 15.202")
    pedro = _u("Pedro Lima", "pedro@exemplo.com", "inquilino", telefone="(85) 9 9123-4567")
    for u in (mariana, rafael, camila):
        u.verificado = True
    db.session.flush()
    por_nome = {"Mariana Albuquerque": mariana, "Rafael Nogueira": rafael, "Camila Teixeira": camila}

    for d in _DADOS["imoveis"]:
        im = Imovel(codigo=f"MR-{d['id']:04d}", titulo=d["titulo"], tipo=d["tipo"], endereco=d["endereco"], bairro=d["bairro"],
                    cidade=BAIRROS.get(d["bairro"], {}).get("cidade", "Fortaleza"), lat=d["lat"], lng=d["lng"], preco=d["preco"],
                    condominio=d.get("condominio", 0), iptu=d.get("iptu", 0), quartos=d["quartos"], banheiros=d["banheiros"],
                    vagas=d["vagas"], area=d["area"], mobiliado=d["mobiliado"], aceita_pets=d["pets"], destaque=d["destaque"],
                    descricao=d["desc"], status="ativo", visualizacoes=120 + d["id"] * 37)
        im.comodidades = d["comodidades"]
        responsavel = por_nome.get(d["corretor"]["nome"], rafael)
        im.corretor = responsavel
        im.dono = responsavel
        for i, f in enumerate(d["fotos"]):
            im.fotos.append(Foto(url=f["url"], reserva=f["reserva"], ordem=i))
        db.session.add(im)
    db.session.flush()

    ids = [i.id for i in Imovel.query.filter_by(dono_id=mariana.id).order_by(Imovel.id).limit(3)]
    c_pedro = Contato.obter_ou_criar("Pedro Lima", "pedro@exemplo.com", "(85) 9 9123-4567", "Site imobiliária: visita", pedro)
    c_ana = Contato.obter_ou_criar("Ana Beatriz Rocha", "ana.rocha@exemplo.com", "(85) 9 8811-2233", "Site imobiliária: proposta")
    c_joao = Contato.obter_ou_criar("João Victor Sales", "joao.sales@exemplo.com", "(85) 9 9666-0101", "Site imobiliária: visita")
    c_carla = Contato.obter_ou_criar("Carla Menezes", "carla.m@exemplo.com", "(85) 9 8123-9900", "Site imobiliária: visita")
    hoje = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    db.session.add_all([
        Visita(imovel_id=ids[0], contato=c_pedro, inicio=hoje + timedelta(days=1, hours=10, minutes=30), status="confirmada"),
        Visita(imovel_id=ids[1], contato=c_ana, inicio=hoje + timedelta(days=1, hours=15, minutes=30), status="pendente"),
        Visita(imovel_id=ids[0], contato=c_joao, inicio=hoje + timedelta(days=2, hours=9), status="pendente"),
        Visita(imovel_id=ids[2], contato=c_carla, inicio=hoje + timedelta(days=3, hours=14), status="confirmada"),
        Visita(imovel_id=ids[1], contato=c_pedro, inicio=hoje - timedelta(days=2) + timedelta(hours=17), status="realizada"),
        Proposta(imovel_id=ids[0], contato=c_pedro, valor=2300, inicio_desejado=date.today() + timedelta(days=15), prazo_meses=30, observacoes="Renda comprovada, sem pets."),
        Proposta(imovel_id=ids[1], contato=c_ana, valor=2750, inicio_desejado=date.today() + timedelta(days=10), prazo_meses=36, observacoes="Posso assinar essa semana."),
        Mensagem(imovel_id=ids[0], contato=c_pedro, texto="Olá! O condomínio inclui água e gás?", criado_em=datetime.now() - timedelta(hours=5)),
        Mensagem(imovel_id=ids[1], contato=c_ana, texto="Bom dia! Vocês aceitam seguro-fiança da Porto?", criado_em=datetime.now() - timedelta(hours=26), lida=True),
        Mensagem(imovel_id=ids[1], contato=c_ana, texto="Aceitamos sim, Ana. Porto, Tokio e Pottencial.", de_equipe=True, lida=True, criado_em=datetime.now() - timedelta(hours=25)),
        Documento(usuario_id=mariana.id, imovel_id=ids[0], titulo="Contrato de locação", detalhe="Assinado digitalmente em 02/11/2025", status="assinado"),
        Documento(usuario_id=mariana.id, imovel_id=ids[0], titulo="Laudo de vistoria de entrada", detalhe="Fotos e checklist", status="concluido"),
        Documento(usuario_id=mariana.id, imovel_id=ids[1], titulo="Contrato de locação", detalhe="Aguardando assinatura do inquilino", status="pendente"),
        Documento(usuario_id=mariana.id, titulo="Comprovante de IPTU 2026", detalhe="Envie o carnê ou a guia anual", status="faltando"),
        Documento(usuario_id=mariana.id, imovel_id=ids[0], titulo="Apólice do seguro-fiança", detalhe="Porto Seguro · vigência 12 meses", status="vigente"),
        Documento(usuario_id=mariana.id, titulo="Termo de autorização de anúncio", detalhe="Autoriza a divulgação dos imóveis", status="assinado"),
        CadastroCorretor(contato=Contato.obter_ou_criar("Fernanda Lopes", "fernanda.lopes@exemplo.com", "(85) 9 9444-7788", "Site imobiliária: corretor"),
                         cpf="***.***.***-10", creci="18.301/CE", situacao="Ativo", bairros_json='["Aldeota","Meireles","Cocó"]', experiencia="3 a 7 anos", foco="Locação residencial", status="em_analise"),
        EventoCRM(tipo="visita.agendada", payload_json=json.dumps({"contato": {"nome": "Pedro Lima", "email": "pedro@exemplo.com", "telefone": "(85) 9 9123-4567", "origem": "Site imobiliária: visita", "status": "Lead"}, "compromisso": {"titulo": "Visita · Apartamento 2 quartos na Aldeota", "inicio": (hoje + timedelta(days=1, hours=10, minutes=30)).strftime("%Y-%m-%dT%H:%M"), "tipo": "Visita", "lembreteWhatsapp": True}}, ensure_ascii=False)),
    ])
    db.session.commit()
