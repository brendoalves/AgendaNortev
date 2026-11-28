/* Dados de demonstração — imóveis para alugar em Fortaleza e região.
   Em produção, substitua por uma API. As fotos vêm do Unsplash com cópia local de reserva. */
window.MORA = window.MORA || {};

MORA.BAIRROS = {
  "Aldeota":        {lat:-3.7385,lng:-38.5012,cidade:"Fortaleza"},
  "Meireles":       {lat:-3.7285,lng:-38.4960,cidade:"Fortaleza"},
  "Cocó":           {lat:-3.7455,lng:-38.4810,cidade:"Fortaleza"},
  "Praia de Iracema":{lat:-3.7215,lng:-38.5135,cidade:"Fortaleza"},
  "Centro":         {lat:-3.7275,lng:-38.5280,cidade:"Fortaleza"},
  "Dionísio Torres":{lat:-3.7465,lng:-38.5060,cidade:"Fortaleza"},
  "Papicu":         {lat:-3.7405,lng:-38.4705,cidade:"Fortaleza"},
  "Varjota":        {lat:-3.7350,lng:-38.4885,cidade:"Fortaleza"},
  "Fátima":         {lat:-3.7480,lng:-38.5210,cidade:"Fortaleza"},
  "Benfica":        {lat:-3.7410,lng:-38.5390,cidade:"Fortaleza"},
  "Parquelândia":   {lat:-3.7380,lng:-38.5620,cidade:"Fortaleza"},
  "Edson Queiroz":  {lat:-3.7705,lng:-38.4760,cidade:"Fortaleza"},
  "Cambeba":        {lat:-3.7905,lng:-38.4860,cidade:"Fortaleza"},
  "Praia do Futuro":{lat:-3.7420,lng:-38.4460,cidade:"Fortaleza"},
  "Guararapes":     {lat:-3.7585,lng:-38.4860,cidade:"Fortaleza"},
  "Mucuripe":       {lat:-3.7225,lng:-38.4790,cidade:"Fortaleza"},
  "Messejana":      {lat:-3.8305,lng:-38.4905,cidade:"Fortaleza"},
  "Eusébio":        {lat:-3.8900,lng:-38.4520,cidade:"Eusébio"},
  "Porto das Dunas":{lat:-3.8250,lng:-38.3950,cidade:"Aquiraz"},
  "Caucaia":        {lat:-3.7360,lng:-38.6530,cidade:"Caucaia"}
};

MORA.TIPOS = ["Apartamento","Casa","Studio","Cobertura","Kitnet","Flat","Casa em condomínio","Sala comercial"];
MORA.COMODIDADES = ["Piscina","Academia","Portaria 24h","Varanda","Churrasqueira","Salão de festas","Playground","Elevador","Área de serviço","Ar-condicionado","Armários planejados","Quadra","Espaço gourmet","Bicicletário","Pet place","Coworking"];

const UNS = (id, w=1200) => `https://images.unsplash.com/${id}?auto=format&fit=crop&w=${w}&q=75`;
const IMG = (n) => `assets/img/${n}`;

MORA.IMOVEIS = [
  {id:1, titulo:"Apartamento 2 quartos na Aldeota", tipo:"Apartamento", bairro:"Aldeota", endereco:"Rua Silva Jatahy, 123", preco:2400, condominio:480, iptu:90, quartos:2, banheiros:2, vagas:1, area:72, mobiliado:false, pets:true, destaque:true,
   lat:-3.7372,lng:-38.5035, fotos:[[UNS("photo-1522708323590-d24dbb6b0267"),IMG("sala-aldeota.jpg")],[UNS("photo-1556912172-45b7abe8b7e1"),IMG("cozinha.jpg")],[UNS("photo-1505693416388-ac5ce068fe85"),IMG("quarto.jpg")]],
   comodidades:["Varanda","Portaria 24h","Elevador","Área de serviço","Academia"], desc:"Apartamento arejado em prédio com portaria 24h, a 5 minutos a pé do Shopping Aldeota. Sala ampla com varanda, cozinha com armários planejados e dois quartos com ventilação cruzada. Prédio aceita pets de pequeno porte.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:2, titulo:"Apartamento 3 quartos com vista mar no Meireles", tipo:"Apartamento", bairro:"Meireles", endereco:"Av. Beira Mar, 2800", preco:3000, condominio:750, iptu:140, quartos:3, banheiros:2, vagas:2, area:94, mobiliado:true, pets:false, destaque:true,
   lat:-3.7268,lng:-38.4930, fotos:[[UNS("photo-1502672260266-1c1ef2d93688"),IMG("varanda-meireles.jpg")],[UNS("photo-1484154218962-a197022b5858"),IMG("sala-clara.jpg")],[UNS("photo-1536376072261-38c75010e6c9"),IMG("quarto.jpg")]],
   comodidades:["Varanda","Piscina","Academia","Portaria 24h","Elevador","Salão de festas","Ar-condicionado"], desc:"Vista frontal para a Beira Mar, mobiliado e pronto para morar. Varanda gourmet integrada à sala, suíte com closet, dependência completa. Condomínio com piscina, academia e salão de festas.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:3, titulo:"Apartamento 2 quartos ao lado do Parque do Cocó", tipo:"Apartamento", bairro:"Cocó", endereco:"Rua Dr. Gilberto Studart, 410", preco:2750, condominio:620, iptu:110, quartos:2, banheiros:2, vagas:1, area:81, mobiliado:false, pets:true, destaque:true,
   lat:-3.7440,lng:-38.4830, fotos:[[UNS("photo-1493809842364-78817add7ffb"),IMG("sala-coco.jpg")],[UNS("photo-1560448204-e02f11c3d0e2"),IMG("sala-clara.jpg")],[UNS("photo-1505691938895-1758d7feb511"),IMG("quarto.jpg")]],
   comodidades:["Varanda","Piscina","Playground","Portaria 24h","Elevador","Pet place","Bicicletário"], desc:"Apartamento de frente para a área verde do Parque do Cocó, com nascente e brisa constante. Cozinha americana, lavabo, duas vagas de bicicleta e pet place no condomínio.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:4, titulo:"Studio mobiliado na Praia de Iracema", tipo:"Studio", bairro:"Praia de Iracema", endereco:"Rua dos Tabajaras, 88", preco:1800, condominio:390, iptu:60, quartos:1, banheiros:1, vagas:0, area:34, mobiliado:true, pets:false, destaque:false,
   lat:-3.7205,lng:-38.5150, fotos:[[UNS("photo-1536376072261-38c75010e6c9"),IMG("quarto.jpg")],[UNS("photo-1484154218962-a197022b5858"),IMG("cozinha.jpg")]],
   comodidades:["Ar-condicionado","Portaria 24h","Elevador","Coworking","Academia"], desc:"Studio completo a duas quadras da praia, no polo gastronômico da Iracema. Mobília nova, cozinha compacta equipada e coworking no prédio. Ideal para quem trabalha remoto.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:5, titulo:"Casa 3 quartos com quintal no Dionísio Torres", tipo:"Casa", bairro:"Dionísio Torres", endereco:"Rua Marcos Macêdo, 1370", preco:2850, condominio:0, iptu:180, quartos:3, banheiros:3, vagas:2, area:160, mobiliado:false, pets:true, destaque:false,
   lat:-3.7470,lng:-38.5045, fotos:[[UNS("photo-1600585154340-be6161a56a0c"),IMG("sala-previa.jpg")],[UNS("photo-1600607687939-ce8a6c25118c"),IMG("sala-clara.jpg")],[UNS("photo-1556912172-45b7abe8b7e1"),IMG("cozinha.jpg")]],
   comodidades:["Churrasqueira","Área de serviço","Armários planejados","Varanda"], desc:"Casa térrea reformada, com quintal gramado, churrasqueira e duas vagas cobertas. Rua tranquila e arborizada, perto do Colégio Christus e do North Shopping Jóquei.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:6, titulo:"Kitnet reformada no Centro", tipo:"Kitnet", bairro:"Centro", endereco:"Rua Barão do Rio Branco, 1515", preco:950, condominio:210, iptu:35, quartos:1, banheiros:1, vagas:0, area:28, mobiliado:false, pets:false, destaque:false,
   lat:-3.7262,lng:-38.5265, fotos:[[UNS("photo-1554995207-c18c203602cb"),IMG("sala-clara.jpg")],[UNS("photo-1505693416388-ac5ce068fe85"),IMG("quarto.jpg")]],
   comodidades:["Portaria 24h","Elevador"], desc:"Kitnet com piso novo, banheiro reformado e janela ampla. A poucos metros da Praça do Ferreira e do metrô Central-Chico da Silva.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:7, titulo:"Cobertura duplex no Meireles", tipo:"Cobertura", bairro:"Meireles", endereco:"Rua Vicente Leite, 950", preco:6500, condominio:1400, iptu:380, quartos:4, banheiros:4, vagas:3, area:240, mobiliado:false, pets:true, destaque:false,
   lat:-3.7320,lng:-38.4985, fotos:[[UNS("photo-1512917774080-9991f1c4c750"),IMG("hero-varanda.jpg")],[UNS("photo-1600596542815-ffad4c1539a9"),IMG("varanda-meireles.jpg")],[UNS("photo-1484154218962-a197022b5858"),IMG("cozinha.jpg")]],
   comodidades:["Piscina","Churrasqueira","Espaço gourmet","Academia","Portaria 24h","Elevador","Ar-condicionado","Salão de festas"], desc:"Cobertura duplex com piscina privativa e espaço gourmet no terraço. Quatro suítes, três vagas e vista de 180° para o mar. Prédio de alto padrão com lazer completo.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:8, titulo:"Apartamento 3 quartos no Papicu", tipo:"Apartamento", bairro:"Papicu", endereco:"Rua Coronel Jucá, 330", preco:2200, condominio:520, iptu:85, quartos:3, banheiros:2, vagas:1, area:88, mobiliado:false, pets:true, destaque:false,
   lat:-3.7398,lng:-38.4720, fotos:[[UNS("photo-1560448204-e02f11c3d0e2"),IMG("sala-clara.jpg")],[UNS("photo-1522708323590-d24dbb6b0267"),IMG("sala-aldeota.jpg")]],
   comodidades:["Piscina","Playground","Portaria 24h","Elevador","Quadra","Salão de festas"], desc:"Três quartos sendo uma suíte, em condomínio com quadra e piscina. A 10 minutos do RioMar Fortaleza e do terminal do Papicu.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:9, titulo:"Flat com serviços na Varjota", tipo:"Flat", bairro:"Varjota", endereco:"Rua Frederico Borges, 540", preco:2100, condominio:650, iptu:70, quartos:1, banheiros:1, vagas:1, area:42, mobiliado:true, pets:false, destaque:false,
   lat:-3.7342,lng:-38.4890, fotos:[[UNS("photo-1505691938895-1758d7feb511"),IMG("quarto.jpg")],[UNS("photo-1484154218962-a197022b5858"),IMG("cozinha.jpg")]],
   comodidades:["Piscina","Academia","Portaria 24h","Elevador","Ar-condicionado","Coworking"], desc:"Flat mobiliado com limpeza semanal e enxoval inclusos no condomínio. No coração da Varjota, cercado de restaurantes e cafés.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:10, titulo:"Apartamento 2 quartos na Fátima", tipo:"Apartamento", bairro:"Fátima", endereco:"Av. Pontes Vieira, 1200", preco:1650, condominio:380, iptu:55, quartos:2, banheiros:1, vagas:1, area:60, mobiliado:false, pets:true, destaque:false,
   lat:-3.7490,lng:-38.5195, fotos:[[UNS("photo-1493809842364-78817add7ffb"),IMG("sala-coco.jpg")],[UNS("photo-1536376072261-38c75010e6c9"),IMG("quarto.jpg")]],
   comodidades:["Portaria 24h","Área de serviço","Playground"], desc:"Apartamento bem conservado em prédio familiar, próximo ao Hospital Geral de Fortaleza e à Av. 13 de Maio. Excelente custo-benefício.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:11, titulo:"Casa 4 quartos em condomínio no Eusébio", tipo:"Casa em condomínio", bairro:"Eusébio", endereco:"Rodovia CE-040, km 8 — Cond. Alphaville Eusébio", preco:5200, condominio:980, iptu:260, quartos:4, banheiros:5, vagas:4, area:320, mobiliado:false, pets:true, destaque:false,
   lat:-3.8860,lng:-38.4560, fotos:[[UNS("photo-1600047509807-ba8f99d2cdde"),IMG("hero-varanda.jpg")],[UNS("photo-1600585154340-be6161a56a0c"),IMG("sala-previa.jpg")],[UNS("photo-1556912172-45b7abe8b7e1"),IMG("cozinha.jpg")]],
   comodidades:["Piscina","Churrasqueira","Espaço gourmet","Portaria 24h","Quadra","Playground","Academia"], desc:"Casa em condomínio fechado com piscina, espaço gourmet e quatro suítes. Segurança 24h, área verde e clube completo para a família.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:12, titulo:"Apartamento 2 quartos no Benfica", tipo:"Apartamento", bairro:"Benfica", endereco:"Av. da Universidade, 2300", preco:1400, condominio:300, iptu:45, quartos:2, banheiros:1, vagas:1, area:58, mobiliado:false, pets:true, destaque:false,
   lat:-3.7415,lng:-38.5380, fotos:[[UNS("photo-1554995207-c18c203602cb"),IMG("sala-clara.jpg")],[UNS("photo-1505693416388-ac5ce068fe85"),IMG("quarto.jpg")]],
   comodidades:["Portaria 24h","Área de serviço","Elevador"], desc:"A cinco minutos da UFC e do Shopping Benfica. Dois quartos, sala com janelão e cozinha com armários. Ótimo para estudantes e professores.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:13, titulo:"Apartamento 3 quartos na Parquelândia", tipo:"Apartamento", bairro:"Parquelândia", endereco:"Rua Dom Jerônimo, 650", preco:1900, condominio:420, iptu:70, quartos:3, banheiros:2, vagas:2, area:96, mobiliado:false, pets:true, destaque:false,
   lat:-3.7375,lng:-38.5630, fotos:[[UNS("photo-1560448204-e02f11c3d0e2"),IMG("sala-clara.jpg")],[UNS("photo-1522708323590-d24dbb6b0267"),IMG("sala-aldeota.jpg")]],
   comodidades:["Piscina","Salão de festas","Portaria 24h","Elevador","Playground"], desc:"Apartamento espaçoso com duas vagas, perto do North Shopping. Prédio com piscina e salão de festas, rua calma.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:14, titulo:"Apartamento 2 quartos no Edson Queiroz", tipo:"Apartamento", bairro:"Edson Queiroz", endereco:"Av. Washington Soares, 4500", preco:2050, condominio:450, iptu:80, quartos:2, banheiros:2, vagas:1, area:66, mobiliado:false, pets:true, destaque:false,
   lat:-3.7710,lng:-38.4740, fotos:[[UNS("photo-1493809842364-78817add7ffb"),IMG("sala-coco.jpg")],[UNS("photo-1556912172-45b7abe8b7e1"),IMG("cozinha.jpg")]],
   comodidades:["Piscina","Academia","Portaria 24h","Elevador","Pet place","Espaço gourmet"], desc:"Condomínio clube em frente à Unifor, com piscina, academia e pet place. Apartamento novo, nunca habitado.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:15, titulo:"Casa 3 quartos no Cambeba", tipo:"Casa", bairro:"Cambeba", endereco:"Rua Padre Pedro de Alencar, 90", preco:2300, condominio:0, iptu:120, quartos:3, banheiros:2, vagas:2, area:140, mobiliado:false, pets:true, destaque:false,
   lat:-3.7915,lng:-38.4850, fotos:[[UNS("photo-1600607687939-ce8a6c25118c"),IMG("sala-previa.jpg")],[UNS("photo-1600596542815-ffad4c1539a9"),IMG("hero-varanda.jpg")]],
   comodidades:["Churrasqueira","Área de serviço","Varanda"], desc:"Casa com varanda, churrasqueira e quintal, próxima ao Centro Administrativo do Estado. Boa oferta de escolas e mercados na vizinhança.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:16, titulo:"Apartamento 2 quartos na Praia do Futuro", tipo:"Apartamento", bairro:"Praia do Futuro", endereco:"Av. Zezé Diogo, 3200", preco:2600, condominio:580, iptu:95, quartos:2, banheiros:2, vagas:1, area:70, mobiliado:true, pets:false, destaque:false,
   lat:-3.7430,lng:-38.4470, fotos:[[UNS("photo-1502672260266-1c1ef2d93688"),IMG("varanda-meireles.jpg")],[UNS("photo-1536376072261-38c75010e6c9"),IMG("quarto.jpg")]],
   comodidades:["Piscina","Varanda","Portaria 24h","Elevador","Ar-condicionado"], desc:"Mobiliado, de frente para o mar, a passos das barracas da Praia do Futuro. Varanda com rede e pôr do sol garantido.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:17, titulo:"Sala comercial na Aldeota", tipo:"Sala comercial", bairro:"Aldeota", endereco:"Av. Santos Dumont, 1510 — sala 804", preco:1700, condominio:520, iptu:90, quartos:0, banheiros:1, vagas:1, area:45, mobiliado:false, pets:false, destaque:false,
   lat:-3.7355,lng:-38.4995, fotos:[[UNS("photo-1497366216548-37526070297c"),IMG("sala-clara.jpg")],[UNS("photo-1486406146926-c627a92ad1ab"),IMG("sala-previa.jpg")]],
   comodidades:["Portaria 24h","Elevador","Ar-condicionado","Bicicletário"], desc:"Sala com 45 m², copa e banheiro privativo em edifício empresarial na Santos Dumont. Vaga de garagem e recepção no térreo.", corretor:{nome:"Rafael Nogueira",creci:"CRECI-CE 9.871",foto:"RN"}},
  {id:18, titulo:"Apartamento 1 quarto no Mucuripe", tipo:"Apartamento", bairro:"Mucuripe", endereco:"Av. Abolição, 4000", preco:2000, condominio:490, iptu:75, quartos:1, banheiros:1, vagas:1, area:48, mobiliado:true, pets:true, destaque:false,
   lat:-3.7230,lng:-38.4800, fotos:[[UNS("photo-1484154218962-a197022b5858"),IMG("sala-clara.jpg")],[UNS("photo-1505691938895-1758d7feb511"),IMG("quarto.jpg")]],
   comodidades:["Piscina","Academia","Portaria 24h","Elevador","Pet place"], desc:"Um quarto mobiliado perto do Mercado dos Peixes e do calçadão da Beira Mar. Prédio novo com academia e aceita pets.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}},
  {id:19, titulo:"Casa 2 quartos em Porto das Dunas", tipo:"Casa", bairro:"Porto das Dunas", endereco:"Rua das Dunas, 55", preco:2900, condominio:350, iptu:100, quartos:2, banheiros:2, vagas:2, area:110, mobiliado:true, pets:true, destaque:false,
   lat:-3.8230,lng:-38.3960, fotos:[[UNS("photo-1600596542815-ffad4c1539a9"),IMG("hero-varanda.jpg")],[UNS("photo-1600585154340-be6161a56a0c"),IMG("sala-previa.jpg")]],
   comodidades:["Piscina","Churrasqueira","Varanda","Portaria 24h"], desc:"Casa de praia mobiliada em condomínio a 300 m do mar e do Beach Park. Varanda com churrasqueira e piscina coletiva.", corretor:{nome:"Mariana Albuquerque",creci:"CRECI-CE 12.345",foto:"MA"}},
  {id:20, titulo:"Apartamento 3 quartos em Caucaia", tipo:"Apartamento", bairro:"Caucaia", endereco:"Av. Central, 980 — Jurema", preco:1250, condominio:260, iptu:40, quartos:3, banheiros:1, vagas:1, area:64, mobiliado:false, pets:true, destaque:false,
   lat:-3.7370,lng:-38.6520, fotos:[[UNS("photo-1554995207-c18c203602cb"),IMG("sala-clara.jpg")],[UNS("photo-1536376072261-38c75010e6c9"),IMG("quarto.jpg")]],
   comodidades:["Playground","Portaria 24h","Área de serviço"], desc:"Três quartos em condomínio com playground e portaria, perto da BR-222 e do terminal de ônibus. Boa opção para famílias.", corretor:{nome:"Camila Teixeira",creci:"CRECI-CE 15.202",foto:"CT"}}
];

MORA.DEPOIMENTOS = [
  {nome:"Juliana M.", papel:"Inquilina, Aldeota", texto:"Achei o apartamento pelo mapa em uma tarde e visitei no dia seguinte. Todo o contrato foi digital."},
  {nome:"Carlos E.", papel:"Proprietário, Cocó", texto:"Cadastrei meu imóvel pelo portal em dez minutos. Em uma semana recebi três propostas e fechei com a melhor."},
  {nome:"Fernanda L.", papel:"Corretora parceira", texto:"O portal organiza visitas, propostas e documentos no mesmo lugar. Consigo atender mais clientes com menos planilha."}
];
