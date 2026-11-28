"""Modelos de dados. Nomes em português, alinhados ao vocabulário do MultCRM (contato, compromisso, origem)."""
import json
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from . import db


def agora():
    return datetime.now()


class Usuario(db.Model):
    __tablename__ = "usuarios"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    telefone = db.Column(db.String(30))
    papel = db.Column(db.String(20), default="inquilino")  # inquilino | proprietario | corretor | admin
    senha_hash = db.Column(db.String(255), nullable=False)
    creci = db.Column(db.String(40))
    verificado = db.Column(db.Boolean, default=False)  # identidade conferida pela equipe (selo "Anunciante verificado")
    criado_em = db.Column(db.DateTime, default=agora)
    multcrm_contato_id = db.Column(db.Integer)  # id do contato no MultCRM, quando sincronizado

    imoveis = db.relationship("Imovel", back_populates="dono", lazy="dynamic", foreign_keys="Imovel.dono_id")

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def confere_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    @property
    def iniciais(self):
        partes = [p for p in self.nome.split() if p]
        return "".join(p[0].upper() for p in partes[:2]) or "?"

    @property
    def primeiro_nome(self):
        return self.nome.split()[0] if self.nome else ""

    @property
    def e_admin(self):
        return self.papel == "admin"

    @property
    def anuncia(self):
        return self.papel in ("proprietario", "corretor", "admin")


favoritos = db.Table(
    "favoritos",
    db.Column("usuario_id", db.Integer, db.ForeignKey("usuarios.id"), primary_key=True),
    db.Column("imovel_id", db.Integer, db.ForeignKey("imoveis.id"), primary_key=True),
)


class Imovel(db.Model):
    __tablename__ = "imoveis"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True)
    titulo = db.Column(db.String(160), nullable=False)
    tipo = db.Column(db.String(40), nullable=False, index=True)
    finalidade = db.Column(db.String(20), default="aluguel")
    endereco = db.Column(db.String(200))
    bairro = db.Column(db.String(80), index=True)
    cidade = db.Column(db.String(80), default="Fortaleza")
    uf = db.Column(db.String(2), default="CE")
    cep = db.Column(db.String(10))
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    preco = db.Column(db.Integer, nullable=False)  # aluguel mensal em reais
    condominio = db.Column(db.Integer, default=0)
    iptu = db.Column(db.Integer, default=0)
    quartos = db.Column(db.Integer, default=0)
    banheiros = db.Column(db.Integer, default=1)
    vagas = db.Column(db.Integer, default=0)
    area = db.Column(db.Integer, default=0)
    mobiliado = db.Column(db.Boolean, default=False)
    aceita_pets = db.Column(db.Boolean, default=False)
    destaque = db.Column(db.Boolean, default=False)
    descricao = db.Column(db.Text)
    comodidades_json = db.Column(db.Text, default="[]")
    status = db.Column(db.String(20), default="ativo", index=True)  # rascunho | em_revisao | ativo | pausado | alugado
    visualizacoes = db.Column(db.Integer, default=0)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    dono_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    corretor_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    dono = db.relationship("Usuario", foreign_keys=[dono_id], back_populates="imoveis")
    corretor = db.relationship("Usuario", foreign_keys=[corretor_id])
    fotos = db.relationship("Foto", back_populates="imovel", order_by="Foto.ordem", cascade="all, delete-orphan")
    fas = db.relationship("Usuario", secondary=favoritos, backref=db.backref("favoritos", lazy="dynamic"))

    @property
    def comodidades(self):
        try:
            return json.loads(self.comodidades_json or "[]")
        except ValueError:
            return []

    @comodidades.setter
    def comodidades(self, lista):
        self.comodidades_json = json.dumps(list(lista), ensure_ascii=False)

    @property
    def total_mensal(self):
        return (self.preco or 0) + (self.condominio or 0) + (self.iptu or 0)

    @property
    def capa(self):
        return self.fotos[0] if self.fotos else None

    def foto_url(self, i=0):
        if not self.fotos:
            return "/static/img/sala-clara.jpg"
        f = self.fotos[min(i, len(self.fotos) - 1)]
        return f.url

    def foto_reserva(self, i=0):
        if not self.fotos:
            return "/static/img/sala-clara.jpg"
        f = self.fotos[min(i, len(self.fotos) - 1)]
        return f.reserva or f.url

    def para_json(self, resumo=True):
        d = {
            "id": self.id, "codigo": self.codigo, "titulo": self.titulo, "tipo": self.tipo,
            "bairro": self.bairro, "cidade": self.cidade, "preco": self.preco, "condominio": self.condominio,
            "iptu": self.iptu, "total_mensal": self.total_mensal, "quartos": self.quartos, "banheiros": self.banheiros,
            "vagas": self.vagas, "area": self.area, "mobiliado": self.mobiliado, "aceita_pets": self.aceita_pets,
            "destaque": self.destaque, "lat": self.lat, "lng": self.lng, "status": self.status,
            "foto": self.foto_url(0), "foto_reserva": self.foto_reserva(0), "url": f"/imovel/{self.id}",
        }
        if not resumo:
            d.update({"endereco": self.endereco, "descricao": self.descricao, "comodidades": self.comodidades,
                      "fotos": [{"url": f.url, "reserva": f.reserva} for f in self.fotos]})
        return d


class Foto(db.Model):
    __tablename__ = "fotos"
    id = db.Column(db.Integer, primary_key=True)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"), nullable=False)
    url = db.Column(db.String(400), nullable=False)
    reserva = db.Column(db.String(400))  # cópia local usada se a URL externa falhar
    ordem = db.Column(db.Integer, default=0)
    imovel = db.relationship("Imovel", back_populates="fotos")


class Contato(db.Model):
    """Pessoa que interagiu com o site (lead). Espelha o conceito de contato do MultCRM."""
    __tablename__ = "contatos"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), index=True)
    telefone = db.Column(db.String(30), index=True)
    origem = db.Column(db.String(80))
    status = db.Column(db.String(20), default="Lead")  # Lead | Cliente | Inativo (vocabulário MultCRM)
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    multcrm_contato_id = db.Column(db.Integer)
    criado_em = db.Column(db.DateTime, default=agora)

    @staticmethod
    def obter_ou_criar(nome, email=None, telefone=None, origem=None, usuario=None):
        q = None
        if email:
            q = Contato.query.filter_by(email=email.lower().strip()).first()
        if not q and telefone:
            q = Contato.query.filter_by(telefone=telefone.strip()).first()
        if q:
            return q
        c = Contato(nome=nome.strip(), email=(email or "").lower().strip() or None, telefone=(telefone or "").strip() or None,
                    origem=origem, usuario_id=usuario.id if usuario else None)
        db.session.add(c)
        db.session.flush()
        return c


class Visita(db.Model):
    __tablename__ = "visitas"
    id = db.Column(db.Integer, primary_key=True)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"), nullable=False)
    contato_id = db.Column(db.Integer, db.ForeignKey("contatos.id"), nullable=False)
    inicio = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="pendente")  # pendente | confirmada | realizada | cancelada
    observacoes = db.Column(db.Text)
    multcrm_compromisso_id = db.Column(db.Integer)
    criado_em = db.Column(db.DateTime, default=agora)
    imovel = db.relationship("Imovel", backref=db.backref("visitas", lazy="dynamic"))
    contato = db.relationship("Contato")


class Proposta(db.Model):
    __tablename__ = "propostas"
    id = db.Column(db.Integer, primary_key=True)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"), nullable=False)
    contato_id = db.Column(db.Integer, db.ForeignKey("contatos.id"), nullable=False)
    valor = db.Column(db.Integer, nullable=False)
    inicio_desejado = db.Column(db.Date)
    prazo_meses = db.Column(db.Integer, default=30)
    observacoes = db.Column(db.Text)
    status = db.Column(db.String(20), default="em_analise")  # em_analise | aceita | recusada | contraproposta
    criado_em = db.Column(db.DateTime, default=agora)
    imovel = db.relationship("Imovel", backref=db.backref("propostas", lazy="dynamic"))
    contato = db.relationship("Contato")

    @property
    def percentual(self):
        return round(self.valor / self.imovel.preco * 100) if self.imovel and self.imovel.preco else 100


class Mensagem(db.Model):
    __tablename__ = "mensagens"
    id = db.Column(db.Integer, primary_key=True)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"))
    contato_id = db.Column(db.Integer, db.ForeignKey("contatos.id"), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    de_equipe = db.Column(db.Boolean, default=False)  # True = resposta do proprietário/corretor
    lida = db.Column(db.Boolean, default=False)
    criado_em = db.Column(db.DateTime, default=agora)
    imovel = db.relationship("Imovel", backref=db.backref("mensagens", lazy="dynamic"))
    contato = db.relationship("Contato")


class CadastroCorretor(db.Model):
    __tablename__ = "cadastros_corretor"
    id = db.Column(db.Integer, primary_key=True)
    contato_id = db.Column(db.Integer, db.ForeignKey("contatos.id"), nullable=False)
    cpf = db.Column(db.String(20))
    creci = db.Column(db.String(40))
    situacao = db.Column(db.String(40))
    bairros_json = db.Column(db.Text, default="[]")
    experiencia = db.Column(db.String(40))
    foco = db.Column(db.String(40))
    sobre = db.Column(db.Text)
    status = db.Column(db.String(20), default="em_analise")  # em_analise | aprovado | recusado
    criado_em = db.Column(db.DateTime, default=agora)
    contato = db.relationship("Contato")

    @property
    def bairros(self):
        try:
            return json.loads(self.bairros_json or "[]")
        except ValueError:
            return []


class Documento(db.Model):
    __tablename__ = "documentos"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"))
    titulo = db.Column(db.String(160), nullable=False)
    detalhe = db.Column(db.String(200))
    status = db.Column(db.String(20), default="pendente")  # assinado | concluido | pendente | faltando | vigente
    arquivo = db.Column(db.String(400))
    criado_em = db.Column(db.DateTime, default=agora)


class EventoCRM(db.Model):
    """Fila de saída (outbox) para o MultCRM. Cada ação relevante do site vira um evento aqui;
    o sincronizador envia ao CRM e guarda a resposta. Assim o site funciona mesmo sem o CRM no ar."""
    __tablename__ = "eventos_crm"
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(40), nullable=False, index=True)  # lead.criado | visita.agendada | proposta.enviada | ...
    payload_json = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="pendente", index=True)  # pendente | enviado | erro | ignorado
    tentativas = db.Column(db.Integer, default=0)
    resposta = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    enviado_em = db.Column(db.DateTime)

    @property
    def payload(self):
        try:
            return json.loads(self.payload_json)
        except ValueError:
            return {}


class AlertaBusca(db.Model):
    """Alerta de busca: o interessado recebe novidades que batem com os filtros (como nos grandes portais)."""
    __tablename__ = "alertas_busca"
    id = db.Column(db.Integer, primary_key=True)
    contato_id = db.Column(db.Integer, db.ForeignKey("contatos.id"), nullable=False)
    filtros_json = db.Column(db.Text, default="{}")
    descricao = db.Column(db.String(200))
    frequencia = db.Column(db.String(20), default="diaria")  # imediata | diaria | semanal
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    contato = db.relationship("Contato")

    @property
    def filtros(self):
        try:
            return json.loads(self.filtros_json or "{}")
        except ValueError:
            return {}


class Denuncia(db.Model):
    """Denúncia de anúncio (conteúdo enganoso, imóvel indisponível, golpe)."""
    __tablename__ = "denuncias"
    id = db.Column(db.Integer, primary_key=True)
    imovel_id = db.Column(db.Integer, db.ForeignKey("imoveis.id"), nullable=False)
    motivo = db.Column(db.String(80))
    detalhes = db.Column(db.Text)
    email = db.Column(db.String(160))
    status = db.Column(db.String(20), default="aberta")  # aberta | analisada | improcedente
    criado_em = db.Column(db.DateTime, default=agora)
    imovel = db.relationship("Imovel")
