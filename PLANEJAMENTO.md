# Planejamento — site da imobiliária (mora.) integrado ao MultCRM

Documento de referência do projeto: objetivo, decisões, arquitetura, linguagem visual, integração, funcionalidades, pesquisa e pendências. Complementa o `README.md` (como rodar) e os documentos em `docs/`.

## 1. Objetivo

Site moderno de **locação de imóveis** para Fortaleza e região metropolitana, com:

- busca com **mapa interativo** (pinos de preço, agrupamento, "buscar nesta área");
- **portal do cliente** (proprietário, corretor, inquilino e administração) com cadastro de imóveis em etapas;
- **cadastro de corretores parceiros**, páginas institucionais (quem somos, como funciona, dúvidas, contato);
- base em **HTML + Python (Flask)**, sem build de front-end, fácil de hospedar;
- preparado para **integração com o MultCRM** (Multimedia Tecnologia): cada ação relevante vira contato/compromisso no CRM;
- **linguagem visual dos sites da Multimedia**, com a estrutura leve do mockup aprovado (herói claro, busca em pílula, cartões, faixa suave do mapa).

Marca de demonstração: **mora.** ("Encontre. Alugue. More."). Nome, cidade, WhatsApp, CRECI e endereço são configuráveis no `.env` (white-label para qualquer imobiliária cliente, por exemplo as que já estão no MultCRM).

## 2. Histórico de decisões

| Data | Decisão |
|---|---|
| 28/11/2026 | Protótipo estático (HTML/JS) a partir dos mockups "mora." em verde. |
| 28/11/2026 | Troca para projeto novo em **Python (Flask)**, abandonando o Java antigo (`AgendaNortevSource/` ficou intocado, só como legado). |
| 28/11/2026 | Adoção da **linguagem visual da Multimedia** (multimediatecnologia.com.br): paleta azul (`--azul-profundo`, `--azul-marca`, `--agua`), fonte Archivo, raios 16/10/28, sombras e divisórias onduladas; tokens com os mesmos nomes do site deles. |
| 28/11/2026 | Página inicial **clara**, na estrutura do mockup, mantendo os tons azuis. |
| 28/11/2026 | Mapa com **tiles do OpenStreetMap** + agrupamento + reserva vetorial com **malhas do IBGE** (19 municípios da RMF). |
| 28/11/2026 | Funções inspiradas no **Chaves na Mão** (busca e página do anúncio). |
| 28/11/2026 | Integração MultCRM por **fila de eventos (outbox)** + webhook de retorno; contrato HTTP isolado em uma função. |

## 3. Arquitetura

```
run.py / config.py / requirements.txt / .env.exemplo
app/
  __init__.py          fábrica Flask, SQLAlchemy, blueprints, semeadura
  modelos.py           Usuario, Imovel, Foto, Contato, Visita, Proposta, Mensagem, CadastroCorretor,
                       Documento, EventoCRM, AlertaBusca, Denuncia
  rotas/site.py        páginas públicas, formulários (visita, proposta, mensagem, contato, corretor,
                       alerta, telefone, denúncia), anunciante, URLs amigáveis
  rotas/conta.py       entrar, criar conta, demo, sair (sessão + senha com hash)
  rotas/portal.py      painel, meus imóveis, cadastro em 4 etapas, favoritos, visitas, propostas,
                       documentos, mensagens, integração (admin), corretores (admin)
  rotas/api.py         /api/imoveis (JSON p/ mapa), sugerir-preco, webhook MultCRM, saúde
  integracoes/multcrm.py  fila de eventos, envio HTTP, webhook
  pontos_interesse.py  POIs de Fortaleza para "Por perto"
  dados_demo.py/json   bairros com coordenadas, tipos, comodidades, FAQ, carga de demonstração
  utilitarios.py       filtros Jinja (brl, data), CSRF, login, upload de fotos (Pillow)
  templates/           base, componentes (ícones, cartão, onda), site/, conta/, portal/
  static/css/estilo.css  tokens Multimedia + componentes + animações
  static/js/site.js    menu, toast, favoritos, revelação ao rolar, contadores, cookies, compartilhar
  static/js/mapa.js    Leaflet: tiles, clusters, pinos, reserva vetorial IBGE/OSM, contorno de bairro
  static/geo/rmf.json  malhas IBGE da região metropolitana (77 KB)
  static/vendor/       Leaflet 1.9.4 e Leaflet.markercluster 1.5.3 (sem CDN)
ferramentas/baixar_geo.py  baixa bairros/vias/orla/água/parques do OpenStreetMap
instance/              banco SQLite e uploads (fora do git)
```

Banco: SQLite por padrão; PostgreSQL via `DATABASE_URL`. Produção: `gunicorn run:app` atrás de Nginx.

## 4. Linguagem visual (tokens)

Extraída do CSS do site da Multimedia:

- Cores: `--azul-profundo #0b2350`, `--azul-noite #123b7a`, `--azul-marca #1f6feb`, `--azul-claro #4fa8f5`, `--agua #4fd1c5`, `--ciano-claro #7fe0f0`, `--roxo #7b5ce6`, `--papel #f5f8fc`, `--texto #16233f`, `--texto-suave #5b6b87`, `--linha #dce5f0`.
- Degradês: escuro (azul-profundo → #14417f), botão (azul-marca → azul-claro), destaque (ciano → água).
- Raios: cartão 16, botão 10, bloco 28, pílula 999. Sombras suaves azuladas. Fonte **Archivo**.
- Tom de voz: frases curtas, benefício direto, verbo no imperativo ("Buscar imóveis", "Falar com a gente", "Quero ser parceiro").
- Tema escuro automático (prefers-color-scheme) com os mesmos tokens.

## 5. Integração com o MultCRM

- Toda ação relevante gera um evento em `eventos_crm` (padrão *outbox*). Tipos: `lead.criado`, `alerta.criado`, `visita.agendada`, `visita.atualizada`, `proposta.enviada`, `proposta.atualizada`, `mensagem.recebida`, `contato.recebido`, `corretor.cadastrado`, `corretor.atualizado`, `imovel.publicado`, `imovel.atualizado`, `telefone.visto`, `denuncia.recebida`.
- Payload no vocabulário do MultCRM: `contato {nome, email, telefone, origem, status: "Lead"}`, `compromisso {titulo, inicio, tipo: "Visita", local, contatoNome, lembreteWhatsapp}`, `imovel {codigo, titulo, bairro, cidade, preco, url}`.
- Envio: `POST {MULTCRM_URL}/eventos` com `Authorization: Bearer`, JSON `{tipo, dados}`. Sem configuração, os eventos ficam pendentes e visíveis no portal do admin ("MultCRM"). Reenvio: `flask crm-sync`.
- Retorno: `POST /api/multcrm/webhook` (cabeçalho `X-Segredo`) com `compromisso.atualizado`, `contato.atualizado`, `proposta.atualizada`, `imovel.atualizado`.
- Origem dos contatos: "Site imobiliária: visita | proposta | mensagem | contato | corretor | cadastro | alerta de busca | viu telefone".
- Pendência: confirmar com a equipe da Multimedia o contrato real da API do MultCRM; só `_enviar_http` em `app/integracoes/multcrm.py` precisa mudar.

## 6. Funcionalidades

**Público**: início (busca, destaques, tipos, coleções, mapa, proprietários, números, depoimentos, corretores), busca com mapa e filtros completos, página do imóvel (galeria, valores, características imóvel/condomínio, descrição, mapa, "Por perto", perguntas automáticas, agendar visita, proposta, mensagem, WhatsApp, ver telefone, compartilhar, anunciante com nível, cuidados, denunciar, mesma rua, bairros próximos, buscas relacionadas), anunciar (simulador de preço, planos), corretor (benefícios, comissões, cadastro com CRECI), quem somos, como funciona, dúvidas, contato, estoque do anunciante, URLs amigáveis.

**Conta e portal**: papéis inquilino/proprietário/corretor/admin; visão geral com indicadores; meus imóveis (publicar, pausar, editar); cadastro em 4 etapas com prévia ao vivo, marcador no mapa, fotos por arrastar e soltar e sugestão de preço; favoritos; visitas; propostas; documentos; mensagens; alertas; admin: fila MultCRM, contatos, alertas, cadastros de corretores.

**Inspirado no Chaves na Mão** (ver `docs/referencia-chaves-na-mao.md`).

## 7. Mapa

- Tiles OSM suavizados; pinos com preço; agrupamento até zoom 15; animação de entrada; escala; "perto de mim"; limites de navegação na RMF.
- Reserva vetorial: malhas IBGE (municípios) + camadas OSM opcionais (bairros, vias, orla, água, parques) geradas por `ferramentas/baixar_geo.py`.
- Com `bairros.json`, a busca contorna o bairro filtrado no mapa real.
- Evolução sugerida: provedor de tiles com estilo próprio (MapTiler/Mapbox) e POIs via OpenStreetMap/Google Places.

## 8. Animações (ver `docs/animacoes.md`)

Aplicadas: entrada escalonada do herói, revelação ao rolar, contadores, pinos caindo, brilho nos botões, onda animada, esqueleto de carregamento, pulso no selo. Todas respeitam `prefers-reduced-motion`.

## 9. Pendências e próximos passos

1. Contrato da API do MultCRM (URL, token, formato) e teste ponta a ponta.
2. Rodar `ferramentas/baixar_geo.py` com internet livre e versionar os arquivos gerados.
3. Fotos reais dos imóveis (hoje: Unsplash + recortes dos mockups) e logo definitivo da marca cliente.
4. E-mail transacional (alertas de busca, confirmação de visita) e envio de WhatsApp (pode sair do MultCRM).
5. Deploy: Gunicorn + Nginx + PostgreSQL; HTTPS; backups de `instance/uploads`.
6. SEO: sitemap.xml, meta tags Open Graph por imóvel, páginas por bairro com texto próprio.
7. Testes automatizados (pytest) a partir dos roteiros usados nesta sessão.
