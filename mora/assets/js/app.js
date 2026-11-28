/* mora. — utilidades compartilhadas: cabeçalho, rodapé, sessão, favoritos, cartões, formatação. */
(function(){
  const M = window.MORA = window.MORA || {};

  /* ---------- armazenamento seguro ---------- */
  M.store = {
    get(k, def){ try{ const v = localStorage.getItem('mora.'+k); return v===null ? def : JSON.parse(v); }catch(e){ return def; } },
    set(k, v){ try{ localStorage.setItem('mora.'+k, JSON.stringify(v)); }catch(e){} },
    del(k){ try{ localStorage.removeItem('mora.'+k); }catch(e){} }
  };

  /* ---------- formatação ---------- */
  M.brl = (n) => 'R$ ' + Math.round(Number(n)||0).toLocaleString('pt-BR');
  M.plural = (n, s, p) => n + ' ' + (n===1 ? s : p);
  M.esc = (s) => String(s==null?'':s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  M.param = (k) => { try{ const u = new URLSearchParams(location.search); if(u.has(k)) return u.get(k); const h = new URLSearchParams(location.hash.replace(/^#/,'')); return h.get(k); }catch(e){ return null; } };
  M.dateBR = (iso) => { if(!iso) return ''; const [y,m,d] = iso.split('-'); return `${d}/${m}/${y}`; };

  /* ---------- ícones ---------- */
  M.icon = {
    pin:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    home:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8v10a1 1 0 0 1-1 1h-5v-7h-6v7H4a1 1 0 0 1-1-1z"/></svg>',
    search:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    bed:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v7"/><path d="M3 18h18M5 9V6h14v3M9 9V7h6v2"/></svg>',
    bath:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M6 12V5a2 2 0 0 1 4 0"/><path d="M6 19l-1 2M18 19l1 2"/></svg>',
    car:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 16l1.5-5h11L19 16"/><rect x="3" y="12" width="18" height="6" rx="2"/><circle cx="7.5" cy="18" r="1.5"/><circle cx="16.5" cy="18" r="1.5"/></svg>',
    area:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h5V4M20 15h-5v5"/></svg>',
    heart:'<svg viewBox="0 0 24 24"><path d="M12 21s-7-4.6-9.3-9A5.4 5.4 0 0 1 12 6.3 5.4 5.4 0 0 1 21.3 12C19 16.4 12 21 12 21z"/></svg>',
    tag:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13l-7 7-10-10V3h7z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>',
    building:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M10 21v-3h4v3"/></svg>',
    filter:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h16M7 12h10M10 18h4"/></svg>',
    map:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/></svg>',
    list:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/></svg>',
    chev:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>',
    check:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></svg>',
    x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    menu:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    cal:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
    hand:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 11V6a1.5 1.5 0 0 1 3 0v5M10 10V4.5a1.5 1.5 0 0 1 3 0V11M13 10.5V6a1.5 1.5 0 0 1 3 0v6.5M16 12a1.5 1.5 0 0 1 3 0v3a6 6 0 0 1-6 6h-2a6 6 0 0 1-5-2.7L3.5 15a1.5 1.5 0 0 1 2.5-1.6L7 14.5"/></svg>',
    doc:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
    chat:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1.1-4.3A8 8 0 1 1 21 12z"/></svg>',
    plus:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
    photo:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-8 8"/></svg>',
    shield:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4" stroke-linecap="round"/></svg>',
    users:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 13.5a6.5 6.5 0 0 1 3.5 6.5"/></svg>',
    star:'<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4 6.1 20.5l1.2-6.5L2.5 9.4l6.6-.9z"/></svg>',
    target:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>',
    logout:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4M15 8l4 4-4 4M19 12H9"/></svg>'
  };
  M.logoSvg = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M5 29V15a11 11 0 0 1 22 0v14h-7V15a4 4 0 0 0-8 0v14z" fill="#1fa75a"/></svg>';

  /* ---------- sessão ---------- */
  M.user = () => M.store.get('user', null);
  M.login = (u) => { M.store.set('user', u); };
  M.logout = () => { M.store.del('user'); location.href = 'index.html'; };
  M.initials = (n) => (n||'?').split(' ').filter(Boolean).slice(0,2).map(s=>s[0].toUpperCase()).join('');

  /* ---------- favoritos ---------- */
  M.favs = () => M.store.get('favoritos', []);
  M.isFav = (id) => M.favs().includes(id);
  M.toggleFav = (id) => {
    const f = M.favs(); const i = f.indexOf(id);
    if(i>=0) f.splice(i,1); else f.push(id);
    M.store.set('favoritos', f);
    document.querySelectorAll(`.fav[data-id="${id}"]`).forEach(b => b.classList.toggle('on', i<0));
    M.toast(i<0 ? 'Imóvel salvo nos favoritos' : 'Removido dos favoritos');
  };

  /* ---------- imóveis (base + cadastrados no portal) ---------- */
  M.all = () => {
    const extra = M.store.get('imoveis', []).filter(x => x.status === 'ativo');
    return M.IMOVEIS.concat(extra);
  };
  M.byId = (id) => M.all().find(x => String(x.id) === String(id));
  M.fotoSrc = (im, i=0) => { const f = (im.fotos && im.fotos[i]) || im.fotos && im.fotos[0]; if(!f) return 'assets/img/sala-clara.jpg'; return Array.isArray(f) ? f[0] : f; };
  M.fotoFallback = (im, i=0) => { const f = (im.fotos && im.fotos[i]) || im.fotos && im.fotos[0]; return Array.isArray(f) ? f[1] : 'assets/img/sala-clara.jpg'; };
  M.imgTag = (im, i, cls) => `<img src="${M.esc(M.fotoSrc(im,i))}" data-fb="${M.esc(M.fotoFallback(im,i))}" onerror="if(this.dataset.fb&&this.src!==this.dataset.fb){this.src=this.dataset.fb}else{this.onerror=null}" alt="${M.esc(im.titulo)}" loading="lazy"${cls?` class="${cls}"`:''}>`;

  M.specsHtml = (im, compact) => {
    const parts = [];
    if(im.quartos) parts.push(`<span>${M.icon.bed}${compact ? im.quartos : M.plural(im.quartos,'quarto','quartos')}</span>`);
    if(im.banheiros && !compact) parts.push(`<span>${M.icon.bath}${M.plural(im.banheiros,'banheiro','banheiros')}</span>`);
    if(im.vagas) parts.push(`<span>${M.icon.car}${compact ? im.vagas : M.plural(im.vagas,'vaga','vagas')}</span>`);
    parts.push(`<span>${M.icon.area}${im.area} m²</span>`);
    return `<div class="specs">${parts.join('')}</div>`;
  };

  M.cardHtml = (im, opts={}) => {
    const tag = im.destaque ? '<span class="tag">Destaque</span>' : (im.mobiliado ? '<span class="tag">Mobiliado</span>' : '');
    const href = `imovel.html?id=${im.id}`;
    return `<article class="card ${opts.row?'row':''}" data-id="${im.id}">
      <a class="media" href="${href}" aria-label="${M.esc(im.titulo)}">${M.imgTag(im,0)}${tag}</a>
      <button class="fav ${M.isFav(im.id)?'on':''}" data-id="${im.id}" aria-label="Favoritar" onclick="MORA.toggleFav(${JSON.stringify(im.id)})">${M.icon.heart}</button>
      <div class="body">
        <div class="where">${M.icon.pin}${M.esc(im.bairro)}, ${M.esc((M.BAIRROS[im.bairro]||{}).cidade||im.cidade||'Fortaleza')}</div>
        <h3><a href="${href}">${M.esc(opts.row ? im.titulo : im.bairro)}</a></h3>
        <div class="price">${M.brl(im.preco)}<small>/mês</small></div>
        ${M.specsHtml(im)}
      </div>
    </article>`;
  };

  /* ---------- toast ---------- */
  M.toast = (msg) => {
    let t = document.querySelector('.toast');
    if(!t){ t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role','status'); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add('show');
    clearTimeout(M._tt); M._tt = setTimeout(()=>t.classList.remove('show'), 2600);
  };

  /* ---------- cabeçalho e rodapé ---------- */
  M.renderHeader = () => {
    const el = document.getElementById('header'); if(!el) return;
    const page = (location.pathname.split('/').pop() || 'index.html');
    const u = M.user();
    const link = (href, label) => `<a href="${href}" ${page===href?'aria-current="page"':''}>${label}</a>`;
    el.className = 'site-header';
    el.innerHTML = `<div class="wrap">
      <a class="logo" href="index.html">${M.logoSvg}mora<span class="dot">.</span></a>
      <button class="menu-btn" aria-label="Abrir menu" aria-expanded="false" onclick="MORA.toggleMenu(this)">${M.icon.menu}</button>
      <nav class="nav" id="nav">
        ${link('imoveis.html','Alugar')}
        ${link('anunciar.html','Anunciar imóvel')}
        ${link('como-funciona.html','Como funciona')}
        ${link('corretor.html','Para corretores')}
        ${u ? `<a href="portal.html" class="user-chip"><span class="avatar">${M.initials(u.nome)}</span>${M.esc(u.nome.split(' ')[0])}</a>` : `<a href="entrar.html" class="btn-enter">Entrar</a>`}
      </nav></div>`;
  };
  M.toggleMenu = (btn) => { const n = document.getElementById('nav'); const open = n.classList.toggle('open'); btn.setAttribute('aria-expanded', open); };

  M.renderFooter = () => {
    const el = document.getElementById('footer'); if(!el) return;
    el.className = 'site-footer';
    el.innerHTML = `<div class="wrap">
      <div class="top">
        <div><a class="logo" href="index.html">${M.logoSvg}mora<span class="dot">.</span></a><p class="tagline">Encontre. Alugue. More. A imobiliária digital de Fortaleza e região metropolitana.</p></div>
        <div><h4>Para você</h4><ul><li><a href="imoveis.html">Buscar imóveis</a></li><li><a href="imoveis.html?favoritos=1">Meus favoritos</a></li><li><a href="como-funciona.html">Como funciona</a></li><li><a href="duvidas.html">Dúvidas frequentes</a></li></ul></div>
        <div><h4>Para proprietários</h4><ul><li><a href="anunciar.html">Anunciar imóvel</a></li><li><a href="portal.html">Portal do proprietário</a></li><li><a href="corretor.html">Cadastre-se como corretor</a></li></ul></div>
        <div><h4>A mora.</h4><ul><li><a href="sobre.html">Quem somos</a></li><li><a href="contato.html">Contato</a></li><li><a href="contato.html#trabalhe">Trabalhe conosco</a></li></ul></div>
      </div>
      <div class="bottom"><span>© ${new Date().getFullYear()} mora. Negócios Imobiliários Ltda. · CRECI-CE J-4.512</span><span>Av. Santos Dumont, 1510 · Aldeota, Fortaleza-CE</span></div>
    </div>`;
  };

  document.addEventListener('DOMContentLoaded', () => { M.renderHeader(); M.renderFooter(); });
})();
