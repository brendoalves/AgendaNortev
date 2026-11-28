# Referência: funções do Chaves na Mão adotadas

Fonte: páginas públicas de aluguel em Fortaleza e um anúncio real (Itaperi), lidas em 28/11/2026.

| Função no Chaves na Mão | Como está no nosso site |
|---|---|
| "Abrir mapa / Ver na lista" | Alternância lista/mapa na busca (celular) e colunas lado a lado (desktop) |
| "Criar alerta desta busca" | Caixa de alerta na busca; salva filtros, cria lead e evento `alerta.criado` |
| "Ainda há N imóveis nesta busca · Ver mais" | Paginação de 12 em 12 com "Ver mais imóveis" |
| Filtros (tipo, preço, quartos, banheiros, vagas, área, mobiliado, pets, direto com proprietário) | Barra de filtros + "Mais filtros" |
| "Ordenar por" | Relevância, menor/maior preço, maior área, mais recentes |
| Preço + condomínio + IPTU no cartão | Linha "Condomínio · IPTU · total" no cartão e caixa de valores no anúncio |
| "Verificado" (identidade do anunciante) | Selo "Verificado" no cartão e "Identidade verificada" no anunciante |
| "Localização aproximada" | Raio de 250 m no mapa e aviso sob o mapa |
| Buscas relacionadas / mais buscados / por bairro | Blocos no fim da busca e do anúncio (tipo × cidade, bairros próximos) |
| Anúncio: "Solicitar visita" em destaque | Botões "Agendar visita" e "Fazer proposta" fixos na coluna |
| Características "No imóvel" / "No condomínio" + "Ver mais" | Idem |
| Descrição "Ler mais", última atualização | Idem |
| "Por perto, a até X min a pé" (shoppings, parques, transporte, mercados, farmácias, academias, escolas, hospitais) | Base local de ~70 POIs de Fortaleza com distância e minutos; marcadores no mapa |
| "Perguntas sobre este apartamento" | Perguntas e respostas geradas dos dados do anúncio |
| "Sobre o anunciante" (CRECI, imóveis ativos, nível Prata/Ouro, ver estoque) | Cartão do anunciante com nível Bronze/Prata/Ouro e página `/anunciante/<id>` |
| "Ver telefones" + WhatsApp com aviso de termos | "Ver telefone" (gera lead `telefone.visto`) + WhatsApp |
| "Cuidados a serem tomados" + "Denunciar" | Aviso contra pagamento antecipado e formulário de denúncia (`denuncia.recebida`) |
| "No mesmo endereço" | "Outras unidades nesta rua" |
| Breadcrumb tipo › cidade › bairro › rua | Idem |
| URLs `/imoveis-para-alugar/ce-fortaleza/` | `/imoveis-para-alugar/fortaleza/aldeota/`, `/apartamentos-para-alugar/fortaleza/meireles/` |
| Anúncio de imóveis por tipo / por comodidade (home) | Grade "O que você procura?" e coleções |
| Favoritos no cabeçalho | Coração com contador no menu |
| Aviso de cookies | Idem (LGPD) |

Não adotado (por ora): blog, veículos, app, "comparar imóveis", lançamentos/venda.
