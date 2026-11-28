/* mora. — mapa interativo (Leaflet). Usa tiles do OpenStreetMap; se os tiles não carregarem
   (sem rede ou bloqueio de conteúdo), desenha um mapa esquemático para que os marcadores continuem úteis. */
(function(){
  const M = window.MORA = window.MORA || {};
  M.FORTALEZA = [-3.7405, -38.5000];

  /* camada esquemática: quadras, avenidas, parques e o mar, desenhadas por tile */
  const Schematic = L.GridLayer.extend({
    createTile: function(coords){
      const size = this.getTileSize();
      const c = document.createElement('canvas'); c.width = size.x; c.height = size.y;
      const ctx = c.getContext('2d');
      const b = this._tileCoordsToBounds(coords);
      const n = b.getNorth(), s = b.getSouth(), w = b.getWest(), e = b.getEast();
      // costa aproximada: litoral norte (Barra do Ceará → Mucuripe) e litoral leste (Praia do Futuro)
      const isSea = (lat, lng) => {
        if(lng < -38.465) return lat > (-3.700 - 0.25*(lng + 38.59));
        const lngCoast = -38.465 + (-3.72 - lat) * 0.44;
        return lat > -3.714 || lng > lngCoast;
      };
      ctx.fillStyle = '#f1efe8'; ctx.fillRect(0,0,size.x,size.y);
      // mar
      ctx.fillStyle = '#bfe0ef';
      const step = 4;
      for(let y=0;y<size.y;y+=step){
        const lat = n - (n-s)*(y/size.y);
        for(let x=0;x<size.x;x+=step){
          const lng = w + (e-w)*(x/size.x);
          if(isSea(lat, lng)) ctx.fillRect(x,y,step,step);
        }
      }
      // parques (Cocó e Parque Rio Branco, aprox.)
      const parks = [[-3.7425,-38.4765,0.009,0.006],[-3.7515,-38.4885,0.006,0.004],[-3.7450,-38.5230,0.002,0.002]];
      ctx.fillStyle = '#cfe6cf';
      parks.forEach(p => {
        const x = (p[1]-w)/(e-w)*size.x, y = (n-p[0])/(n-s)*size.y;
        const rw = p[3]/(e-w)*size.x, rh = p[2]/(n-s)*size.y;
        ctx.beginPath(); ctx.ellipse(x,y,Math.max(rw,1),Math.max(rh,1),0.4,0,Math.PI*2); ctx.fill();
      });
      // malha viária com espaçamento que depende do zoom
      const z = coords.z;
      if(z >= 12){
        const gap = z >= 15 ? 28 : z >= 14 ? 40 : 64;
        ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = z>=15?3:2;
        const seed = (coords.x*73856093 ^ coords.y*19349663) >>> 0;
        const off = seed % gap;
        ctx.beginPath();
        for(let x=off;x<size.x;x+=gap){ ctx.moveTo(x,0); ctx.lineTo(x,size.y); }
        for(let y=(seed>>3)%gap;y<size.y;y+=gap){ ctx.moveTo(0,y); ctx.lineTo(size.x,y); }
        ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,255,1)'; ctx.lineWidth = z>=15?6:4; ctx.beginPath();
        ctx.moveTo(0,size.y*0.3+((seed>>5)%40)); ctx.lineTo(size.x,size.y*0.35+((seed>>7)%40)); ctx.stroke();
      }
      ctx.strokeStyle = 'rgba(0,0,0,.03)'; ctx.strokeRect(0.5,0.5,size.x-1,size.y-1);
      return c;
    }
  });

  M.labels = [["Aldeota",-3.7385,-38.5012],["Meireles",-3.7285,-38.4960],["Cocó",-3.7455,-38.4810],["Praia de Iracema",-3.7215,-38.5135],["Centro",-3.7275,-38.5280],["Dionísio Torres",-3.7465,-38.5060],["Papicu",-3.7405,-38.4705],["Varjota",-3.7350,-38.4885],["Mucuripe",-3.7225,-38.4790],["Benfica",-3.7410,-38.5390],["Parque do Cocó",-3.7520,-38.4750],["Edson Queiroz",-3.7705,-38.4760]];

  M.createMap = (elId, opts={}) => {
    const el = document.getElementById(elId); if(!el) return null;
    const map = L.map(el, {center: opts.center || M.FORTALEZA, zoom: opts.zoom || 13, scrollWheelZoom: opts.scroll !== false, zoomControl:false});
    L.control.zoom({position:'topright'}).addTo(map);
    const schematic = new Schematic({minZoom:3,maxZoom:19}).addTo(map);
    const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'});
    let okTiles = 0, badTiles = 0, decided = false;
    osm.on('tileload', () => { okTiles++; if(!decided && okTiles>=2){ decided = true; map.removeLayer(schematic); el.classList.add('tiles-ok'); } });
    osm.on('tileerror', () => { badTiles++; if(!decided && badTiles>=3 && okTiles===0){ decided = true; map.removeLayer(osm); M.labelLayer(map); const note = document.createElement('div'); note.className='map-fallback-note'; note.textContent='Mapa esquemático · tiles indisponíveis'; el.appendChild(note); } });
    osm.addTo(map);
    setTimeout(() => { if(!decided && okTiles===0){ decided = true; map.removeLayer(osm); M.labelLayer(map); } }, 6000);
    return map;
  };

  M.labelLayer = (map) => {
    M.labels.forEach(([n,lat,lng]) => {
      L.marker([lat,lng], {icon: L.divIcon({className:'', html:`<span style="font:600 11px/1 Inter,system-ui,sans-serif;color:#51607a;white-space:nowrap;text-shadow:0 0 3px #fff,0 0 3px #fff">${n}</span>`, iconSize:[0,0]}), interactive:false, keyboard:false}).addTo(map);
    });
  };

  M.priceIcon = (im, hot) => L.divIcon({className:'', html:`<div class="price-pin ${hot?'hot':''}" data-id="${im.id}">${M.brl(im.preco)}</div>`, iconSize:[0,0], iconAnchor:[0,8], popupAnchor:[0,-20]});

  M.popupHtml = (im) => `<a class="popup-card" href="imovel.html?id=${im.id}">
    <img src="${M.esc(M.fotoSrc(im,0))}" data-fb="${M.esc(M.fotoFallback(im,0))}" onerror="if(this.dataset.fb&&this.src!==this.dataset.fb){this.src=this.dataset.fb}else{this.onerror=null}" alt="">
    <div><div class="where">${M.esc(im.bairro)}, Fortaleza</div><div class="price">${M.brl(im.preco)}<small style="font-size:.7rem;font-weight:600;color:#5f6b7a">/mês</small></div>${M.specsHtml(im,true)}<span class="go">Ver imóvel ${M.icon.chev}</span></div></a>`;

  M.addMarkers = (map, list, onHover) => {
    const group = L.featureGroup().addTo(map);
    const markers = {};
    list.forEach(im => {
      const mk = L.marker([im.lat, im.lng], {icon: M.priceIcon(im), riseOnHover:true}).bindPopup(M.popupHtml(im), {closeButton:true, autoPanPadding:[40,40]});
      mk.imId = im.id;
      if(onHover){ mk.on('mouseover', () => onHover(im.id, true)); mk.on('mouseout', () => onHover(im.id, false)); }
      mk.addTo(group); markers[im.id] = mk;
    });
    return {group, markers};
  };
})();
