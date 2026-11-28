# Animações: o que foi aplicado e o que podemos adicionar

## Aplicadas (CSS/JS puro, sem biblioteca; respeitam `prefers-reduced-motion`)

- Entrada escalonada do herói (rótulo, título, texto, busca, atalhos, foto).
- Revelação ao rolar (`.revelar`, IntersectionObserver) com atrasos por item.
- Contadores animados nos números (`data-contador`).
- Pinos do mapa "caindo" com atraso progressivo; popup surgindo.
- Brilho que atravessa os botões principais ao passar o mouse.
- Onda divisória com movimento lento; pulso no selo "imóveis disponíveis".
- Esqueleto de carregamento (brilho) nas fotos dos cartões e no mapa.
- Cartões sobem e a foto amplia ao passar o mouse; agrupadores crescem.

## Sugestões para a próxima etapa

| Ideia | Como | Custo |
|---|---|---|
| Revelação guiada pela rolagem sem JS | CSS `animation-timeline: view()` | baixo |
| Sequência coreografada (foto do herói "entra" no mapa ao rolar) | GSAP + ScrollTrigger (gratuito desde 2025) | médio |
| Micro-interações com molas (favoritar, abrir filtros) | Motion One (~3 KB) | baixo |
| Ícone animado da marca (chave girando, casa se montando) | Lottie ou Rive a partir de arquivo do designer | médio |
| Parallax leve nas fotos das coleções | CSS `transform` por rolagem | baixo |
| Tipografia grande como herói, 404 criativo | design + CSS | baixo |
| Mapa: cartão no toque (celular), pin cresce ao passar na lista | já existe o hover; ajustar toque | baixo |

Fontes consultadas: Elementor (tendências 2026), School of Motion (sites com grande animação), DEV (micro-animações CSS), motion.dev (Motion vs GSAP), Syncfusion (Motion vs GSAP), Raw Studio (mapas como núcleo da UX imobiliária), Homes.com Engineering (agrupamento de pinos).
