/* Comportamentos comuns: menu, toast, favoritos, imagens de reserva. */
(function(){
  const S = window.SITE = window.SITE || {};
  S.toast = (msg, erro) => { let t = document.querySelector('.toast'); if(!t){ t = document.createElement('div'); t.className='toast'; t.setAttribute('role','status'); document.body.appendChild(t); }
    t.textContent = msg; t.classList.toggle('toast--erro', !!erro); t.classList.add('mostrar'); clearTimeout(S._tt); S._tt = setTimeout(()=>t.classList.remove('mostrar'), 3200); };
  S.menu = (btn) => { const n = document.getElementById('nav'); const aberto = n.classList.toggle('aberto'); btn.setAttribute('aria-expanded', aberto); };
  S.favoritar = async (btn, id) => {
    try{ const r = await fetch(`/favoritar/${id}`, {method:'POST', headers:{'X-CSRF': document.querySelector('meta[name=csrf]').content}});
      const d = await r.json();
      if(r.status === 401){ S.toast('Entre para salvar favoritos.'); setTimeout(()=>location.href = d.entrar, 900); return; }
      document.querySelectorAll(`.favorito[data-id="${id}"]`).forEach(b => b.classList.toggle('ligado', d.favorito));
      S.toast(d.favorito ? 'Imóvel salvo nos favoritos' : 'Removido dos favoritos');
    }catch(e){ S.toast('Não foi possível salvar agora.', true); }
  };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-flash]').forEach((el, i) => setTimeout(() => S.toast(el.dataset.flash, el.dataset.tipo === 'erro'), 200 + i*3400));
  });
})();
