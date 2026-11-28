# Site da imobiliária (HTML + Python) — integrado ao MultCRM

Site de locação de imóveis com mapa interativo, portal do cliente e cadastro de corretores, feito em **Python (Flask) + HTML/CSS/JS**, na linguagem visual dos sites da Multimedia Tecnologia e preparado para integrar com o **MultCRM**.

> A pasta `AgendaNortevSource/` é o projeto Java antigo e não faz parte deste site.

## Rodando

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.exemplo .env          # ajuste marca, WhatsApp e, quando houver, as chaves do MultCRM
python run.py                 # http://localhost:5000
```

Na primeira execução o banco SQLite (`instance/imobiliaria.db`) é criado e recebe dados de demonstração: 20 imóveis em Fortaleza e região, visitas, propostas e mensagens.

Contas de demonstração (senha `123456`):

| E-mail | Papel |
|---|---|
| `mariana@mora.imb.br` | proprietária com imóveis, visitas e propostas |
| `rafael@mora.imb.br` | corretor |
| `pedro@exemplo.com` | inquilino |
| `admin@mora.imb.br` | administração (fila do MultCRM, cadastros de corretores) |

Produção: `gunicorn -w 2 -b 0.0.0.0:8000 run:app` atrás de um proxy (Nginx). Para PostgreSQL, defina `DATABASE_URL`.

## O que o site tem

**Público**
- `/` início: busca, destaques, mapa interativo com pinos de preço, bloco para proprietários, números, depoimentos, chamada para corretores.
- `/imoveis` busca com mapa (Leaflet + OpenStreetMap): filtros por bairro, tipo, preço, quartos, banheiros, vagas, área, comodidade, mobiliado, pets, direto com o proprietário, favoritos; ordenação; paginação ("Ver mais imóveis"); "Buscar nesta área"; lista e mapa sincronizados; **alerta desta busca**; buscas relacionadas por tipo e bairro (SEO).
- `/imovel/<id>` página do imóvel: galeria, valores com total mensal, características separadas (no imóvel / no condomínio), descrição com "ler mais", mapa com **"Por perto"** (shoppings, praias, parques, hospitais, transporte, escolas, com distância e minutos a pé), perguntas automáticas sobre o anúncio, **agendar visita**, **fazer proposta**, **enviar mensagem**, WhatsApp, **ver telefone** (vira lead), compartilhar, cartão do anunciante com nível e estoque, cuidados e **denunciar anúncio**, outras unidades na mesma rua, bairros próximos e buscas relacionadas.
- `/anunciante/<id>` estoque do corretor ou proprietário, com mapa.
- URLs amigáveis (SEO) no padrão dos portais: `/imoveis-para-alugar/fortaleza/aldeota/`, `/apartamentos-para-alugar/fortaleza/meireles/`, `/casas-para-alugar/eusebio/`.
- `/anunciar` (simulador de aluguel e planos), `/corretor` (cadastro de corretor parceiro com CRECI e bairros), `/sobre`, `/como-funciona`, `/duvidas`, `/contato`.

**Conta e portal** (`/entrar`, `/criar-conta`, `/portal`)
- Papéis: inquilino, proprietário, corretor e admin.
- Visão geral com indicadores; meus imóveis (publicar, pausar, editar); **cadastro de imóvel em 4 etapas** (informações com marcador no mapa, fotos com arrastar e soltar, valores com sugestão de preço, publicar) e prévia ao vivo; favoritos; visitas (confirmar, realizar, cancelar); propostas (aceitar, recusar); documentos; mensagens (conversas por contato e imóvel).
- Admin: **fila de integração com o MultCRM** (eventos, payloads, reenvio) e aprovação de corretores.

**API** (`/api`)
- `GET /api/imoveis?bairro=&tipo=&preco_max=&quartos=&bbox=…` JSON dos imóveis (usado pelo mapa; `&html=1` devolve os cartões renderizados).
- `GET /api/imoveis/<id>`, `GET /api/sugerir-preco?bairro=&tipo=&area=`, `GET /api/saude`.
- `POST /api/multcrm/webhook` (cabeçalho `X-Segredo`) recebe atualizações do CRM.
- `GET /api/multcrm/eventos` (admin) lista a fila.

## Mapa

- Base: tiles do OpenStreetMap, suavizados por CSS para combinar com a identidade. Pinos com o preço, agrupamento automático (Leaflet.markercluster) até o zoom de bairro, animação de entrada, botão "perto de mim", escala.
- Reserva vetorial: se os tiles não carregarem (sem internet ou bloqueio de rede), o mapa desenha Fortaleza e os 19 municípios da região metropolitana a partir das **malhas oficiais do IBGE** (`app/static/geo/rmf.json`, 77 KB), com mar, rótulos de municípios e de bairros. Proporções reais.
- Camadas de detalhe (opcionais): rode `python ferramentas/baixar_geo.py` em uma máquina com internet livre. O script baixa do OpenStreetMap os limites dos bairros de Fortaleza, vias principais, orla, lagoas e parques e grava `bairros.json`, `vias.json` e `agua.json` em `app/static/geo/`. Com eles, o mapa de reserva fica completo e a busca passa a contornar o bairro filtrado no mapa real.
- Para trocar o estilo do mapa por um provedor próprio (Mapbox, MapTiler), mude a URL em `app/static/js/mapa.js`.

## Integração com o MultCRM

Arquivo: `app/integracoes/multcrm.py`.

1. Toda ação relevante gera um **evento** na tabela `eventos_crm` (padrão *outbox*): `lead.criado`, `alerta.criado`, `telefone.visto`, `denuncia.recebida`, `visita.agendada`, `visita.atualizada`, `proposta.enviada`, `proposta.atualizada`, `mensagem.recebida`, `contato.recebido`, `corretor.cadastrado`, `corretor.atualizado`, `imovel.publicado`, `imovel.atualizado`.
2. Com `MULTCRM_URL` e `MULTCRM_TOKEN` definidos, o evento é enviado na hora (`POST {MULTCRM_URL}/eventos`, JSON `{tipo, dados}`, `Authorization: Bearer`). Sem configuração, fica **pendente** na fila e aparece no portal do admin.
3. `flask crm-sync` reenvia pendentes e falhas (agende no cron). `flask semear --forcar` recria a base de demonstração. `flask criar-admin email senha` cria um administrador.
4. O MultCRM pode avisar o site por webhook: `compromisso.atualizado` (muda status da visita), `contato.atualizado`, `proposta.atualizada`, `imovel.atualizado`.

Os payloads usam o vocabulário do MultCRM: `contato {nome, email, telefone, origem, status: "Lead"}`, `compromisso {titulo, inicio, tipo: "Visita", local, contatoNome, lembreteWhatsapp}`, `imovel {codigo, titulo, bairro, preco, url}`. Quando o contrato real da API for fechado, só `_enviar_http` precisa mudar.

## Estrutura

```
run.py / config.py / requirements.txt / .env.exemplo
app/
  __init__.py        fábrica da aplicação
  modelos.py         Usuario, Imovel, Foto, Contato, Visita, Proposta, Mensagem, CadastroCorretor, Documento, EventoCRM
  dados_demo.py/json bairros, tipos, comodidades, FAQ e carga de demonstração
  pontos_interesse.py pontos de interesse de Fortaleza para a seção "Por perto"
  utilitarios.py     filtros Jinja, sessão, CSRF, upload de fotos
  comandos.py        comandos flask (crm-sync, semear, criar-admin)
  integracoes/multcrm.py
  rotas/             site.py (público), conta.py, portal.py, api.py
  templates/         base.html, componentes/, site/, conta/, portal/
  static/            css/estilo.css (tokens da Multimedia), js/site.js, js/mapa.js, vendor/leaflet, img/
instance/            banco SQLite e uploads (fora do git)
```

## Marca (white-label)

Nome, cidade, WhatsApp, e-mail, CRECI e endereço vêm do `.env` (`NOME_MARCA`, `CIDADE_BASE`, `WHATSAPP`, …). As cores e a tipografia ficam nos tokens no topo de `app/static/css/estilo.css`, com os mesmos nomes usados nos sites da Multimedia (`--azul-profundo`, `--azul-marca`, `--agua`, `--papel`, `--raio-card`…).
