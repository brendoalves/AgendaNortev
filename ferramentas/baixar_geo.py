#!/usr/bin/env python3
"""Baixa do OpenStreetMap (Overpass) as camadas vetoriais de Fortaleza usadas pelo mapa de reserva:
bairros (limites oficiais mapeados no OSM), vias principais, orla, lagoas/rios e parques.

Uso (na sua máquina, com internet livre):
    python ferramentas/baixar_geo.py

Gera em app/static/geo/: bairros.json, vias.json, agua.json. O mapa carrega o que existir;
sem esses arquivos ele usa só os municípios do IBGE (rmf.json). Só biblioteca padrão do Python.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "app" / "static" / "geo"
SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://lz4.overpass-api.de/api/interpreter"]
BBOX = "-3.95,-38.75,-3.62,-38.35"  # sul, oeste, norte, leste (Fortaleza e vizinhança)

CONSULTAS = {
    "bairros": f'[out:json][timeout:120];area["name"="Fortaleza"]["admin_level"="8"]["boundary"="administrative"]->.f;relation["boundary"="administrative"]["admin_level"="10"](area.f);out geom;',
    "vias": f'[out:json][timeout:120];(way["highway"~"^(motorway|trunk|primary|secondary)$"]({BBOX});way["natural"="coastline"]({BBOX}););out geom;',
    "agua": f'[out:json][timeout:120];(way["natural"="water"]["name"]({BBOX});relation["natural"="water"]["name"]({BBOX});way["leisure"="park"]["name"]({BBOX});relation["leisure"="park"]["name"]({BBOX});way["aeroway"="aerodrome"]({BBOX}););out geom;',
}


def consultar(q):
    dados = urllib.parse.urlencode({"data": q}).encode()
    erro = None
    for url in SERVIDORES:
        for tentativa in range(2):
            try:
                req = urllib.request.Request(url, data=dados, headers={"User-Agent": "mora-imobiliaria/1.0 (geo fallback)"})
                with urllib.request.urlopen(req, timeout=180) as r:
                    return json.load(r)
            except Exception as e:  # noqa: BLE001
                erro = e
                print(f"  {url}: {e} (tentativa {tentativa + 1})")
                time.sleep(5)
    raise SystemExit(f"Nenhum servidor Overpass respondeu: {erro}")


def rnd(lon, lat):
    return [round(lon, 5), round(lat, 5)]


def way_coords(el):
    return [rnd(p["lon"], p["lat"]) for p in el.get("geometry", [])]


def montar_aneis(rel):
    """Junta os membros 'outer' de uma relação em anéis fechados (suficiente para bairros/parques/lagoas)."""
    segs = [way_coords(m) for m in rel.get("members", []) if m.get("type") == "way" and m.get("role") in ("outer", "") and m.get("geometry")]
    aneis = []
    while segs:
        anel = segs.pop(0)
        mudou = True
        while mudou and anel[0] != anel[-1]:
            mudou = False
            for i, s in enumerate(segs):
                if s[0] == anel[-1]:
                    anel += s[1:]; segs.pop(i); mudou = True; break
                if s[-1] == anel[-1]:
                    anel += list(reversed(s))[1:]; segs.pop(i); mudou = True; break
                if s[-1] == anel[0]:
                    anel = s[:-1] + anel; segs.pop(i); mudou = True; break
                if s[0] == anel[0]:
                    anel = list(reversed(s))[:-1] + anel; segs.pop(i); mudou = True; break
        if anel[0] != anel[-1]:
            anel.append(anel[0])
        if len(anel) >= 4:
            aneis.append(anel)
    return aneis


def para_geojson(resposta, tipo):
    feats = []
    for el in resposta.get("elements", []):
        tags = el.get("tags", {})
        props = {"nome": tags.get("name", "")}
        if tipo == "vias":
            props["classe"] = tags.get("highway") or ("costa" if tags.get("natural") == "coastline" else "")
            if el["type"] == "way" and len(el.get("geometry", [])) >= 2:
                feats.append({"type": "Feature", "properties": props, "geometry": {"type": "LineString", "coordinates": way_coords(el)}})
            continue
        props["classe"] = "agua" if tags.get("natural") == "water" else "parque" if tags.get("leisure") == "park" else "aeroporto" if tags.get("aeroway") else "bairro"
        if el["type"] == "way" and len(el.get("geometry", [])) >= 4:
            c = way_coords(el)
            if c[0] != c[-1]:
                c.append(c[0])
            feats.append({"type": "Feature", "properties": props, "geometry": {"type": "Polygon", "coordinates": [c]}})
        elif el["type"] == "relation":
            aneis = montar_aneis(el)
            if aneis:
                feats.append({"type": "Feature", "properties": props, "geometry": {"type": "MultiPolygon", "coordinates": [[a] for a in aneis]}})
    return {"type": "FeatureCollection", "features": feats}


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    for nome, q in CONSULTAS.items():
        print(f"Baixando {nome}…")
        gj = para_geojson(consultar(q), nome)
        caminho = DESTINO / f"{nome}.json"
        caminho.write_text(json.dumps(gj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"  {len(gj['features'])} feições → {caminho} ({caminho.stat().st_size // 1024} KB)")
    print("Pronto. Recarregue o site: o mapa de reserva passa a desenhar bairros, vias, orla, água e parques.")


if __name__ == "__main__":
    sys.exit(main())
