# mora. — site da imobiliária (aluguel de imóveis)

Site estático (HTML, CSS e JavaScript puro, sem build) para uma imobiliária digital de locação em Fortaleza e região.

## Páginas

| Arquivo | O que faz |
|---|---|
| `index.html` | Página inicial: busca, destaques, mapa interativo, chamada para proprietários e corretores |
| `imoveis.html` | Busca com mapa interativo (Leaflet), filtros, ordenação, "Buscar nesta área", lista sincronizada com os pinos |
| `imovel.html?id=N` | Página do imóvel: galeria, valores, comodidades, mapa, agendar visita, fazer proposta, enviar mensagem |
| `portal.html` | Portal do cliente (proprietário/corretor): visão geral, meus imóveis, cadastro em 4 etapas com prévia e mapa, favoritos, visitas, propostas, documentos, mensagens |
| `entrar.html` | Entrar / criar conta (inquilino, proprietário ou corretor) e conta de demonstração |
| `corretor.html` | Cadastre-se como corretor parceiro: benefícios, comissões e formulário com CRECI |
| `anunciar.html` | Anuncie seu imóvel: passo a passo, simulador de aluguel e comparação de planos |
| `sobre.html` | Quem somos: história, valores, números e time |
| `como-funciona.html` | Passo a passo para quem aluga e para quem anuncia, garantias e prazos |
| `duvidas.html` | Perguntas frequentes com busca |
| `contato.html` | Contato, canais, mapa do escritório e vagas |

## Como rodar

Abra `index.html` no navegador ou sirva a pasta com qualquer servidor estático, por exemplo:

```bash
cd mora
python3 -m http.server 8080
# http://localhost:8080
```

## Como funciona por dentro

- `assets/js/data.js`: imóveis de demonstração (20 anúncios com coordenadas reais de bairros de Fortaleza), bairros, tipos e comodidades. Em produção, substitua por uma API.
- `assets/js/app.js`: cabeçalho, rodapé, sessão, favoritos, cartões e utilidades.
- `assets/js/map.js`: mapa Leaflet com tiles do OpenStreetMap. Se os tiles não carregarem (sem internet ou bloqueio), um mapa esquemático desenhado em canvas entra no lugar para que os pinos continuem úteis.
- O portal, favoritos, visitas, propostas e mensagens são guardados no `localStorage` do navegador (demonstração). Imóveis publicados pelo portal aparecem na busca pública.
- Fotos: carregadas do Unsplash, com cópias locais em `assets/img` como reserva.
- Leaflet 1.9.4 está em `assets/vendor` (sem dependência de CDN).
