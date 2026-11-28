"""Pontos de interesse de Fortaleza e região para a seção "Por perto" da página do imóvel.
Coordenadas aproximadas (WGS84). Em produção, troque por uma consulta ao OpenStreetMap/Google Places."""
import math

POIS = [
    # (categoria, nome, lat, lng)
    ("Shoppings", "Shopping Iguatemi Bosque", -3.7560, -38.4895), ("Shoppings", "RioMar Fortaleza", -3.7395, -38.4715), ("Shoppings", "Shopping Aldeota", -3.7360, -38.4990),
    ("Shoppings", "Shopping Del Paseo", -3.7330, -38.4960), ("Shoppings", "North Shopping Fortaleza", -3.7380, -38.5610), ("Shoppings", "Shopping Parangaba", -3.7760, -38.5660),
    ("Shoppings", "Shopping Benfica", -3.7395, -38.5390), ("Shoppings", "Via Sul Shopping", -3.7780, -38.4790), ("Shoppings", "RioMar Kennedy", -3.7210, -38.5660), ("Shoppings", "Shopping Avenida", -3.7490, -38.5080),
    ("Praias", "Praia de Iracema", -3.7200, -38.5150), ("Praias", "Praia do Meireles (Beira Mar)", -3.7240, -38.4930), ("Praias", "Praia do Mucuripe", -3.7190, -38.4790),
    ("Praias", "Praia do Futuro", -3.7420, -38.4420), ("Praias", "Praia da Barra do Ceará", -3.7020, -38.5900), ("Praias", "Praia do Porto das Dunas", -3.8230, -38.3900),
    ("Parques", "Parque do Cocó", -3.7520, -38.4750), ("Parques", "Parque Rio Branco", -3.7510, -38.5050), ("Parques", "Parque Adahil Barreto", -3.7490, -38.4860),
    ("Parques", "Parque Rachel de Queiroz", -3.7440, -38.5680), ("Parques", "Passeio Público", -3.7210, -38.5280), ("Parques", "Lagoa de Messejana", -3.8300, -38.4870),
    ("Parques", "Lagoa do Papicu", -3.7365, -38.4690), ("Parques", "Parque da Liberdade (Cidade da Criança)", -3.7320, -38.5230),
    ("Hospitais", "Hospital Geral de Fortaleza (HGF)", -3.7500, -38.5170), ("Hospitais", "Hospital Monte Klinikum", -3.7340, -38.4970), ("Hospitais", "Hospital São Carlos", -3.7380, -38.4950),
    ("Hospitais", "Hospital Regional Unimed", -3.7490, -38.4860), ("Hospitais", "Instituto Dr. José Frota (IJF)", -3.7290, -38.5230), ("Hospitais", "Hospital Albert Sabin", -3.7350, -38.5330),
    ("Hospitais", "Hospital Universitário Walter Cantídio", -3.7450, -38.5370), ("Hospitais", "Hospital Antônio Prudente", -3.7400, -38.5020), ("Hospitais", "Hospital Gastroclínica", -3.7340, -38.5030),
    ("Universidades", "UFC Campus do Benfica", -3.7410, -38.5390), ("Universidades", "UFC Campus do Pici", -3.7450, -38.5740), ("Universidades", "Unifor", -3.7700, -38.4790),
    ("Universidades", "UECE Campus Itaperi", -3.7900, -38.5560), ("Universidades", "Unichristus Aldeota", -3.7380, -38.4990), ("Universidades", "IFCE Campus Fortaleza", -3.7440, -38.5350),
    ("Transporte", "Estação Central-Chico da Silva (Metrô)", -3.7230, -38.5330), ("Transporte", "Estação Benfica (Metrô)", -3.7430, -38.5380), ("Transporte", "Estação Parangaba (Metrô)", -3.7740, -38.5690),
    ("Transporte", "Estação Papicu (VLT)", -3.7410, -38.4700), ("Transporte", "Estação Iate (VLT)", -3.7230, -38.4800), ("Transporte", "Terminal do Papicu", -3.7405, -38.4710),
    ("Transporte", "Terminal da Parangaba", -3.7770, -38.5660), ("Transporte", "Terminal de Messejana", -3.8310, -38.4910), ("Transporte", "Aeroporto Pinto Martins", -3.7760, -38.5320),
    ("Transporte", "Rodoviária Engenheiro João Thomé", -3.7530, -38.5300),
    ("Mercados", "Mercado Central de Fortaleza", -3.7240, -38.5250), ("Mercados", "Mercado dos Peixes (Mucuripe)", -3.7200, -38.4770), ("Mercados", "Mercado de São Sebastião", -3.7320, -38.5350),
    ("Mercados", "Mercado dos Pinhões", -3.7310, -38.5110), ("Mercados", "CEASA Maracanaú", -3.8750, -38.6280),
    ("Cultura e lazer", "Centro Dragão do Mar", -3.7225, -38.5180), ("Cultura e lazer", "Theatro José de Alencar", -3.7270, -38.5280), ("Cultura e lazer", "Praça do Ferreira", -3.7280, -38.5270),
    ("Cultura e lazer", "Centro de Eventos do Ceará", -3.7620, -38.4760), ("Cultura e lazer", "Arena Castelão", -3.8070, -38.5220), ("Cultura e lazer", "Beach Park", -3.8260, -38.3890),
    ("Cultura e lazer", "Feirinha da Beira Mar", -3.7250, -38.4920), ("Cultura e lazer", "Centro Cultural Banco do Nordeste", -3.7280, -38.5260),
    ("Escolas", "Colégio Christus (Dionísio Torres)", -3.7470, -38.5040), ("Escolas", "Colégio 7 de Setembro (Aldeota)", -3.7360, -38.5000), ("Escolas", "Colégio Ari de Sá (Aldeota)", -3.7400, -38.5050),
    ("Escolas", "Colégio Santa Cecília (Aldeota)", -3.7350, -38.5070), ("Escolas", "Colégio Militar de Fortaleza", -3.7420, -38.5080), ("Escolas", "Colégio Farias Brito (Aldeota)", -3.7370, -38.4980),
]

ICONES = {"Shoppings": "🛍️", "Praias": "🏖️", "Parques": "🌳", "Hospitais": "🏥", "Universidades": "🎓", "Transporte": "🚉", "Mercados": "🛒", "Cultura e lazer": "🎭", "Escolas": "🏫"}


def distancia_m(lat1, lng1, lat2, lng2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def formatar_distancia(m):
    if m < 1000:
        return f"{int(round(m / 10.0) * 10)} m"
    return f"{m / 1000:.1f} km".replace(".", ",")


def por_perto(lat, lng, raio_m=3000, por_categoria=3):
    """Agrupa os POIs em até `raio_m` por categoria, os mais próximos primeiro. Inclui minutos a pé (80 m/min)."""
    if lat is None or lng is None:
        return []
    grupos = {}
    for cat, nome, la, lo in POIS:
        d = distancia_m(lat, lng, la, lo)
        if d <= raio_m:
            grupos.setdefault(cat, []).append({"nome": nome, "distancia": d, "texto": formatar_distancia(d), "minutos": max(1, int(round(d / 80))), "lat": la, "lng": lo})
    saida = []
    for cat, itens in grupos.items():
        itens.sort(key=lambda x: x["distancia"])
        saida.append({"categoria": cat, "icone": ICONES.get(cat, "📍"), "itens": itens[:por_categoria]})
    saida.sort(key=lambda g: g["itens"][0]["distancia"])
    return saida


def bairros_proximos(bairro, bairros, n=6):
    """Bairros mais próximos pelo centroide, para o bloco "bairros próximos"."""
    if bairro not in bairros:
        return []
    b = bairros[bairro]
    outros = [(nome, distancia_m(b["lat"], b["lng"], d["lat"], d["lng"])) for nome, d in bairros.items() if nome != bairro]
    outros.sort(key=lambda x: x[1])
    return [nome for nome, _ in outros[:n]]
