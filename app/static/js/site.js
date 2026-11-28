/* Comportamentos comuns: menu, toast, favoritos, revelação ao rolar, contadores, compartilhar, cookies. */
(function(){
  const S = window.SITE = window.SITE || {};
  const reduzido = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  S.toast = (msg, erro) => { let t = document.querySelector('.toast'); if(!t){ t = document.createElement('div'); t.className='toast'; t.setAttribute('role','status'); document.body.appendChild(t); }
    t.textContent = msg; t.classList.toggle('toast--erro', !!erro); t.classList.add('mostrar'); clearTimeout(S._tt); S._tt = setTimeout(()=>t.classList.remove('mostrar'), 3200); };
  S.menu = (btn) => { const n = document.getElementById('nav'); const aberto = n.classList.toggle('aberto'); btn.setAttribute('aria-expanded', aberto); };
  S.csrf = () => (document.querySelector('meta[name=csrf]')||{}).content || '';
  S.favoritar = async (btn, id) => {
    try{ const r = await fetch(`/favoritar/${id}`, {method:'POST', headers:{'X-CSRF': S.csrf()}}); const d = await r.json();
      if(r.status === 401){ S.toast('Entre para salvar favoritos.'); setTimeout(()=>location.href = d.entrar, 900); return; }
      document.querySelectorAll(`.favorito[data-id="${id}"]`).forEach(b => b.classList.toggle('ligado', d.favorito));
      const c = document.getElementById('contaFav'); if(c){ c.textContent = d.total; c.hidden = !d.total; }
      S.toast(d.favorito ? 'Imóvel salvo nos favoritos' : 'Removido dos favoritos');
    }catch(e){ S.toast('Não foi possível salvar agora.', true); }
  };
  S.compartilhar = async (titulo) => {
    const url = location.href.split('#')[0];
    try{ if(navigator.share){ await navigator.share({title: titulo || document.title, url}); return; } }catch(e){ return; }
    try{ await navigator.clipboard.writeText(url); S.toast('Link copiado.'); }catch(e){ window.prompt('Copie o link:', url); }
  };
  S.contar = (el) => { const alvo = el.dataset.contador; const num = parseFloat(alvo.replace(/\./g,'').replace(',','.')); if(isNaN(num) || reduzido){ el.textContent = alvo; return; }
    const dec = (alvo.split(',')[1]||'').length, ini = performance.now(), dur = 1200;
    const passo = (t) => { const p = Math.min(1, (t-ini)/dur), e = 1 - Math.pow(1-p, 3); const v = num*e; el.textContent = v.toLocaleString('pt-BR', {minimumFractionDigits:dec, maximumFractionDigits:dec}); if(p<1) requestAnimationFrame(passo); else el.textContent = alvo; };
    requestAnimationFrame(passo); };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-flash]').forEach((el, i) => setTimeout(() => S.toast(el.dataset.flash, el.dataset.tipo === 'erro'), 200 + i*3400));
    // revelação ao rolar
    const alvos = document.querySelectorAll('.revelar, [data-contador]');
    if('IntersectionObserver' in window && !reduzido){
      const io = new IntersectionObserver(es => es.forEach(e => { if(e.isIntersecting){ e.target.classList.add('visto'); if(e.target.dataset.contador) S.contar(e.target); io.unobserve(e.target); } }), {threshold:.05, rootMargin:'0px 0px 12% 0px'});
      alvos.forEach(a => io.observe(a));
      setTimeout(() => alvos.forEach(a => { if(!a.classList.contains('visto') && a.getBoundingClientRect().top < innerHeight * 1.2){ a.classList.add('visto'); if(a.dataset.contador) S.contar(a); } }), 400);
    } else { alvos.forEach(a => { a.classList.add('visto'); if(a.dataset.contador) a.textContent = a.dataset.contador; }); }
    // imagens dos cartões: tira o brilho quando carregam
    document.querySelectorAll('.cartao .midia img').forEach(img => { const ok = () => { img.classList.add('carregada'); img.closest('.midia').style.animation = 'none'; }; if(img.complete && img.naturalWidth) ok(); else { img.addEventListener('load', ok); img.addEventListener('error', ok); } });
    // aviso de cookies (LGPD)
    try{ if(!localStorage.getItem('cookies-ok')){ const c = document.createElement('div'); c.className = 'cookies'; c.innerHTML = '<span>Usamos cookies para melhorar sua navegação e lembrar suas preferências. <a href="/duvidas#termos">Política de privacidade</a>.</span><button class="botao botao--principal botao--pequeno" type="button">Entendi</button>'; c.querySelector('button').onclick = () => { try{ localStorage.setItem('cookies-ok','1'); }catch(e){} c.remove(); }; document.body.appendChild(c); } }catch(e){}
  });
})();
