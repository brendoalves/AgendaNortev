"""Configuração da aplicação. Valores vêm de variáveis de ambiente (arquivo .env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-troque-esta-chave")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or f"sqlite:///{BASE / 'instance' / 'imobiliaria.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 24 * 1024 * 1024  # 24 MB por envio de fotos
    PASTA_UPLOADS = BASE / "instance" / "uploads"

    # Marca (white-label)
    NOME_MARCA = os.getenv("NOME_MARCA", "mora.")
    CIDADE_BASE = os.getenv("CIDADE_BASE", "Fortaleza")
    WHATSAPP = os.getenv("WHATSAPP", "5585980004512")
    EMAIL_CONTATO = os.getenv("EMAIL_CONTATO", "ola@mora.imb.br")
    CRECI_EMPRESA = os.getenv("CRECI_EMPRESA", "CRECI-CE J-4.512")
    ENDERECO_EMPRESA = os.getenv("ENDERECO_EMPRESA", "Av. Santos Dumont, 1510 · Aldeota, Fortaleza-CE")

    # MultCRM
    MULTCRM_URL = os.getenv("MULTCRM_URL", "")
    MULTCRM_TOKEN = os.getenv("MULTCRM_TOKEN", "")
    MULTCRM_EMPRESA = os.getenv("MULTCRM_EMPRESA", "")
    MULTCRM_SEGREDO_WEBHOOK = os.getenv("MULTCRM_SEGREDO_WEBHOOK", "")
    MULTCRM_ORIGEM = os.getenv("MULTCRM_ORIGEM", "Site imobiliária")
