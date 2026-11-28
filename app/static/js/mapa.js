/* Mapa interativo (Leaflet).
   - Camada base: tiles do OpenStreetMap, suavizados por CSS para combinar com a identidade.
   - Reserva vetorial: se os tiles não carregarem (sem internet/bloqueio), desenha Fortaleza e os 19
     municípios da região metropolitana a partir das malhas oficiais do IBGE (static/geo/rmf.json),
     com mar, rótulos de municípios e de bairros. Proporções reais, nada de grade inventada.
   - Pinos de preço com agrupamento (Leaflet.markercluster) e animação de entrada. */
(function(){
  const S = window.SITE = window.SITE || {};
  S.CENTRO = [-3.7405, -38.5000];
  S.BAIRROS_ROTULOS = [["Centro",-3.7275,-38.5280],["Praia de Iracema",-3.7215,-38.5135],["Meireles",-3.7285,-38.4960],["Mucuripe",-3.7225,-38.4790],["Aldeota",-3.7385,-38.5012],["Varjota",-3.7350,-38.4885],["Cocó",-3.7455,-38.4810],["Papicu",-3.7405,-38.4705],["Praia do Futuro",-3.7420,-38.4460],["Dionísio Torres",-3.7465,-38.5060],["Fátima",-3.7480,-38.5210],["Benfica",-3.7410,-38.5390],["Parquelândia",-3.7380,-38.5620],["Montese",-3.7560,-38.5300],["Guararapes",-3.7585,-38.4860],["Edson Queiroz",-3.7705,-38.4760],["Cambeba",-3.7905,-38.4860],["Messejana",-3.8305,-38.4905],["Parangaba",-3.7760,-38.5640],["Barra do Ceará",-3.7050,-38.5850],["Antônio Bezerra",-3.7380,-38.5880],["Conjunto Ceará",-3.7760,-38.6020],["Sapiranga",-3.7850,-38.4650],["Lagoa Redonda",-3.8130,-38.4550],["Passaré",-3.7950,-38.5300],["José Walter",-3.8200,-38.5450],["Mondubim",-3.8050,-38.5700],["Maraponga",-3.7950,-38.5600]];
  S.brl = (n) => 'R$ ' + Math.round(Number(n)||0).toLocaleString('pt-BR');
  S.esc = (s) => String(s==null?'':s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const reduzido = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- reserva vetorial (IBGE) ---------- */
  const cache = {};
  const carregar = (nome) => cache[nome] || (cache[nome] = fetch(`/static/geo/${nome}.json`).then(r => r.ok ? r.json() : null).catch(() => null));
  const carregarGeo = () => carregar('rmf');
  const ESTILO_VIAS = {motorway:{color:'#f0c36d',weight:3.2}, trunk:{color:'#f3cf87',weight:2.8}, primary:{color:'#ffffff',weight:2.4}, secondary:{color:'#ffffff',weight:1.4}, costa:{color:'#7fb2d9',weight:1.4}};
  async function camadasDetalhe(mapa, grupo){
    // camadas opcionais baixadas por ferramentas/baixar_geo.py (OpenStreetMap): água/parques, vias e bairros
    const [agua, vias, bairros] = await Promise.all([carregar('agua'), carregar('vias'), carregar('bairros')]);
    if(agua) L.geoJSON(agua, {interactive:false, style: f => f.properties.classe === 'agua' ? {color:'#9cc6e6', weight:1, fillColor:'#cfe3f5', fillOpacity:1} : f.properties.classe === 'parque' ? {color:'#b9dcb9', weight:1, fillColor:'#d5ecd9', fillOpacity:1} : {color:'#d6dbe4', weight:1, fillColor:'#e8ebf0', fillOpacity:1}}).addTo(grupo);
    if(bairros){
      const camadaBairros = L.geoJSON(bairros, {interactive:false, style: {color:'#b7c6dd', weight:.9, fill:false, dashArray:'3 3'}});
      const rotulos = L.layerGroup(); bairros.features.forEach(f => { const c = centroide(f); if(f.properties.nome) rotulo(f.properties.nome, c[0], c[1], 'rotulo-mapa--bairro').addTo(rotulos); });
      const ajustar = () => { const z = mapa.getZoom(); const on = z >= 13; [camadaBairros, rotulos].forEach(l => { if(on && !mapa.hasLayer(l)) l.addTo(mapa); if(!on && mapa.hasLayer(l)) mapa.removeLayer(l); }); };
      mapa.on('zoomend', ajustar); ajustar();
      S._bairrosGeo = bairros;
    }
    if(vias) L.geoJSON(vias, {interactive:false, style: f => Object.assign({opacity:.95, lineCap:'round'}, ESTILO_VIAS[f.properties.classe] || {color:'#fff', weight:1})}).addTo(grupo);
    return !!(agua || vias || bairros);
  }
  const rotulo = (texto, lat, lng, classe) => L.marker([lat, lng], {icon: L.divIcon({className:'', html:`<span class="rotulo-mapa ${classe||''}">${S.esc(texto)}</span>`, iconSize:[0,0]}), interactive:false, keyboard:false});
  const centroide = (f) => { const g = f.geometry; const anel = g.type === 'MultiPolygon' ? g.coordinates.sort((a,b)=>b[0].length-a[0].length)[0][0] : g.coordinates[0]; let x=0,y=0; anel.forEach(p => { x+=p[0]; y+=p[1]; }); return [y/anel.length, x/anel.length]; };
  async function ativarReserva(mapa, el){
    el.classList.add('mapa--reserva');
    const geo = await carregarGeo();
    const grupo = L.layerGroup().addTo(mapa);
    if(geo){
      // terra (municípios) sobre o fundo azul do mar; Fortaleza em destaque
      L.geoJSON(geo, {style: f => ({color: '#9fb6d8', weight: f.properties.nome === 'Fortaleza' ? 1.6 : 1, fillColor: f.properties.nome === 'Fortaleza' ? '#f7f9fc' : '#eef2f7', fillOpacity: 1, opacity: .9}), interactive:false}).addTo(grupo);
      geo.features.forEach(f => { const c = centroide(f); rotulo(f.properties.nome, c[0], c[1], f.properties.nome === 'Fortaleza' ? 'rotulo-mapa--cidade' : 'rotulo-mapa--municipio').addTo(grupo); });
    }
    const detalhado = await camadasDetalhe(mapa, grupo);
    if(!detalhado){
      const bairros = L.layerGroup();
      S.BAIRROS_ROTULOS.forEach(([n,lat,lng]) => rotulo(n, lat, lng, 'rotulo-mapa--bairro').addTo(bairros));
      const ajustar = () => { const z = mapa.getZoom(); if(z >= 13) { if(!mapa.hasLayer(bairros)) bairros.addTo(mapa); } else if(mapa.hasLayer(bairros)) mapa.removeLayer(bairros); };
      mapa.on('zoomend', ajustar); ajustar();
    }
    mapa.on('zoomend', () => el.classList.toggle('mapa--longe', mapa.getZoom() < 11));
    const nota = document.createElement('div'); nota.className = 'mapa-nota'; nota.textContent = detalhado ? 'Mapa vetorial · IBGE + OpenStreetMap' : 'Mapa vetorial · limites IBGE'; el.appendChild(nota);
  }

  /* ---------- criação ---------- */
  S.criarMapa = (id, opts={}) => {
    const el = document.getElementById(id); if(!el) return null;
    el.classList.add('mapa--carregando');
    const mapa = L.map(el, {center: opts.centro || S.CENTRO, zoom: opts.zoom || 13, minZoom: 9, maxZoom: 19, scrollWheelZoom: opts.scroll !== false, zoomControl:false,
      maxBounds: L.latLngBounds([-4.7,-39.7],[-3.2,-37.9]), maxBoundsViscosity: .6, zoomSnap: .5, wheelPxPerZoomLevel: 90});
    L.control.zoom({position:'topright'}).addTo(mapa);
    L.control.scale({imperial:false, position:'bottomleft'}).addTo(mapa);
    const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>', className:'tiles-suaves', crossOrigin:true});
    let ok = 0, ruim = 0, decidido = false;
    const pronto = () => { el.classList.remove('mapa--carregando'); };
    osm.on('tileload', () => { ok++; if(!decidido && ok >= 2){ decidido = true; pronto(); } });
    osm.on('tileerror', () => { ruim++; if(!decidido && ruim >= 3 && ok === 0){ decidido = true; mapa.removeLayer(osm); ativarReserva(mapa, el).then(pronto); } });
    osm.addTo(mapa);
    setTimeout(() => { if(!decidido && ok === 0){ decidido = true; mapa.removeLayer(osm); ativarReserva(mapa, el).then(pronto); } }, 5000);
    // botão "minha localização" opcional
    if(opts.localizar !== false && navigator.geolocation){
      const Loc = L.Control.extend({onAdd(){ const b = L.DomUtil.create('button','leaflet-bar botao-localizar'); b.type='button'; b.title='Perto de mim'; b.innerHTML='◎'; L.DomEvent.on(b,'click',e=>{ L.DomEvent.stop(e); navigator.geolocation.getCurrentPosition(p=>{ mapa.flyTo([p.coords.latitude,p.coords.longitude],15); L.circleMarker([p.coords.latitude,p.coords.longitude],{radius:7,color:'#fff',weight:2,fillColor:'#1f6feb',fillOpacity:1}).addTo(mapa); }, ()=>{ if(S.toast) S.toast('Não foi possível obter sua localização.'); }); }); return b; }});
      new Loc({position:'topright'}).addTo(mapa);
    }
    return mapa;
  };

  /* ---------- contorno do bairro escolhido (quando bairros.json existir) ---------- */
  S.destacarBairro = async (mapa, nome) => {
    if(!nome) return null;
    const bairros = await carregar('bairros'); if(!bairros) return null;
    const norm = t => (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
    const f = bairros.features.find(x => norm(x.properties.nome) === norm(nome)); if(!f) return null;
    const camada = L.geoJSON(f, {interactive:false, style:{color:'#1f6feb', weight:2.5, fillColor:'#1f6feb', fillOpacity:.07, dashArray:'6 4'}}).addTo(mapa);
    mapa.fitBounds(camada.getBounds().pad(.08)); return camada;
  };

  /* ---------- pinos ---------- */
  S.iconePreco = (im, quente, i) => L.divIcon({className:'', html:`<div class="pino ${quente?'quente':''} ${im.destaque?'pino--destaque':''}" data-id="${im.id}" style="animation-delay:${Math.min(i||0,24)*35}ms">${S.brl(im.preco)}</div>`, iconSize:[0,0], iconAnchor:[0,8], popupAnchor:[0,-20]});
  const specs = (im) => `<div class="specs">${im.quartos?`<span>🛏 ${im.quartos}</span>`:''}${im.vagas?`<span>🚗 ${im.vagas}</span>`:''}<span>▢ ${im.area} m²</span></div>`;
  S.popup = (im) => `<a class="popup" href="${im.url}"><img src="${S.esc(im.foto)}" data-reserva="${S.esc(im.foto_reserva)}" onerror="if(this.dataset.reserva&&this.src!==this.dataset.reserva){this.src=this.dataset.reserva}else{this.onerror=null}" alt=""><div><div class="onde">${S.esc(im.bairro)}, ${S.esc(im.cidade)}</div><div class="preco">${S.brl(im.preco)}<small style="font-size:.7rem;font-weight:600;color:#5b6b87">/mês</small></div>${specs(im)}<span class="ir">Ver imóvel ›</span></div></a>`;
  S.marcadores = (mapa, lista, aoPassar, opts={}) => {
    const usarCluster = opts.cluster !== false && window.L && L.markerClusterGroup;
    const grupo = usarCluster ? L.markerClusterGroup({showCoverageOnHover:false, maxClusterRadius: 44, disableClusteringAtZoom: 15, spiderfyOnMaxZoom:true, animate: !reduzido,
      iconCreateFunction: c => { const n = c.getChildCount(); const t = n >= 20 ? 'grande' : n >= 8 ? 'medio' : ''; return L.divIcon({html:`<div class="agrupador ${t}"><b>${n}</b><span>imóveis</span></div>`, className:'', iconSize:[48,48]}); }}) : L.featureGroup();
    const marc = {};
    lista.forEach((im, i) => { if(im.lat == null) return; const mk = L.marker([im.lat, im.lng], {icon:S.iconePreco(im, false, i), riseOnHover:true}).bindPopup(S.popup(im), {closeButton:true, autoPanPadding:[40,40]}); mk.im = im;
      if(aoPassar){ mk.on('mouseover', () => aoPassar(im.id, true)); mk.on('mouseout', () => aoPassar(im.id, false)); }
      grupo.addLayer(mk); marc[im.id] = mk; });
    grupo.addTo(mapa);
    return {grupo, marc, destacar(id, on){ const mk = marc[id]; if(!mk) return; mk.setIcon(S.iconePreco(mk.im, on)); mk.setZIndexOffset(on ? 1000 : 0); }};
  };
})();
