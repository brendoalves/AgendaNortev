/* Mapa interativo (Leaflet) com tiles do OpenStreetMap e camada esquemática de reserva. */
(function(){
  const S = window.SITE = window.SITE || {};
  S.CENTRO = [-3.7405, -38.5000];
  const Esquematico = L.GridLayer.extend({
    createTile: function(coords){
      const size = this.getTileSize(); const c = document.createElement('canvas'); c.width = size.x; c.height = size.y;
      const ctx = c.getContext('2d'); const b = this._tileCoordsToBounds(coords);
      const n = b.getNorth(), s = b.getSouth(), w = b.getWest(), e = b.getEast();
      const mar = (lat, lng) => { if(lng < -38.465) return lat > (-3.700 - 0.25*(lng + 38.59)); return lat > -3.714 || lng > (-38.465 + (-3.72 - lat) * 0.44); };
      ctx.fillStyle = '#eef2f7'; ctx.fillRect(0,0,size.x,size.y); ctx.fillStyle = '#cfe3f5';
      for(let y=0;y<size.y;y+=4){ const lat = n - (n-s)*(y/size.y); for(let x=0;x<size.x;x+=4){ const lng = w + (e-w)*(x/size.x); if(mar(lat,lng)) ctx.fillRect(x,y,4,4); } }
      ctx.fillStyle = '#d5ecd9';
      [[-3.7425,-38.4765,0.009,0.006],[-3.7515,-38.4885,0.006,0.004]].forEach(p => { const x=(p[1]-w)/(e-w)*size.x, y=(n-p[0])/(n-s)*size.y, rw=p[3]/(e-w)*size.x, rh=p[2]/(n-s)*size.y; ctx.beginPath(); ctx.ellipse(x,y,Math.max(rw,1),Math.max(rh,1),.4,0,Math.PI*2); ctx.fill(); });
      const z = coords.z;
      if(z >= 12){ const gap = z>=15?28:z>=14?40:64; const seed = (coords.x*73856093 ^ coords.y*19349663)>>>0; ctx.strokeStyle='rgba(255,255,255,.95)'; ctx.lineWidth = z>=15?3:2; ctx.beginPath();
        for(let x=seed%gap;x<size.x;x+=gap){ ctx.moveTo(x,0); ctx.lineTo(x,size.y); } for(let y=(seed>>3)%gap;y<size.y;y+=gap){ ctx.moveTo(0,y); ctx.lineTo(size.x,y); } ctx.stroke();
        ctx.lineWidth = z>=15?6:4; ctx.beginPath(); ctx.moveTo(0,size.y*.3+((seed>>5)%40)); ctx.lineTo(size.x,size.y*.35+((seed>>7)%40)); ctx.stroke(); }
      return c;
    }
  });
  const rotulos = [["Aldeota",-3.7385,-38.5012],["Meireles",-3.7285,-38.4960],["Cocó",-3.7455,-38.4810],["Praia de Iracema",-3.7215,-38.5135],["Centro",-3.7275,-38.5280],["Dionísio Torres",-3.7465,-38.5060],["Papicu",-3.7405,-38.4705],["Varjota",-3.7350,-38.4885],["Mucuripe",-3.7225,-38.4790],["Benfica",-3.7410,-38.5390],["Parque do Cocó",-3.7520,-38.4750],["Edson Queiroz",-3.7705,-38.4760]];
  S.brl = (n) => 'R$ ' + Math.round(Number(n)||0).toLocaleString('pt-BR');
  S.esc = (s) => String(s==null?'':s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  S.criarMapa = (id, opts={}) => {
    const el = document.getElementById(id); if(!el) return null;
    const mapa = L.map(el, {center: opts.centro || S.CENTRO, zoom: opts.zoom || 13, scrollWheelZoom: opts.scroll !== false, zoomControl:false});
    L.control.zoom({position:'topright'}).addTo(mapa);
    const esq = new Esquematico({minZoom:3,maxZoom:19}).addTo(mapa);
    const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'});
    let ok=0, ruim=0, decidido=false;
    const reserva = () => { decidido = true; mapa.removeLayer(osm); rotulos.forEach(([n,lat,lng]) => L.marker([lat,lng],{icon:L.divIcon({className:'',html:`<span style="font:600 11px/1 Archivo,Inter,sans-serif;color:#51607a;white-space:nowrap;text-shadow:0 0 3px #fff,0 0 3px #fff">${n}</span>`,iconSize:[0,0]}),interactive:false,keyboard:false}).addTo(mapa)); const nota=document.createElement('div'); nota.className='mapa-nota'; nota.textContent='Mapa esquemático · tiles indisponíveis'; el.appendChild(nota); };
    osm.on('tileload', () => { ok++; if(!decidido && ok>=2){ decidido = true; mapa.removeLayer(esq); } });
    osm.on('tileerror', () => { ruim++; if(!decidido && ruim>=3 && ok===0) reserva(); });
    osm.addTo(mapa); setTimeout(() => { if(!decidido && ok===0) reserva(); }, 6000);
    return mapa;
  };
  S.iconePreco = (im, quente) => L.divIcon({className:'', html:`<div class="pino ${quente?'quente':''}" data-id="${im.id}">${S.brl(im.preco)}</div>`, iconSize:[0,0], iconAnchor:[0,8], popupAnchor:[0,-20]});
  const specs = (im) => `<div class="specs">${im.quartos?`<span>🛏 ${im.quartos}</span>`:''}${im.vagas?`<span>🚗 ${im.vagas}</span>`:''}<span>▢ ${im.area} m²</span></div>`;
  S.popup = (im) => `<a class="popup" href="${im.url}"><img src="${S.esc(im.foto)}" data-reserva="${S.esc(im.foto_reserva)}" onerror="if(this.dataset.reserva&&this.src!==this.dataset.reserva){this.src=this.dataset.reserva}else{this.onerror=null}" alt=""><div><div class="onde">${S.esc(im.bairro)}, ${S.esc(im.cidade)}</div><div class="preco">${S.brl(im.preco)}<small style="font-size:.7rem;font-weight:600;color:#5b6b87">/mês</small></div>${specs(im)}<span class="ir">Ver imóvel ›</span></div></a>`;
  S.marcadores = (mapa, lista, aoPassar) => {
    const grupo = L.featureGroup().addTo(mapa); const marc = {};
    lista.forEach(im => { if(im.lat==null) return; const mk = L.marker([im.lat, im.lng], {icon:S.iconePreco(im), riseOnHover:true}).bindPopup(S.popup(im), {closeButton:true, autoPanPadding:[40,40]}); mk.im = im;
      if(aoPassar){ mk.on('mouseover', () => aoPassar(im.id, true)); mk.on('mouseout', () => aoPassar(im.id, false)); }
      mk.addTo(grupo); marc[im.id] = mk; });
    return {grupo, marc};
  };
})();
