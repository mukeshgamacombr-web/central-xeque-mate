#!/usr/bin/env python3
"""Monta o PDF da seleção de imóveis do comprador. Uso: python3 montar.py dados.json busca.pdf

Grava também busca-notas.txt, só para o corretor. Nunca subir as notas para a pasta do comprador.

dados.json (só "comprador", "corretor" e, em cada imóvel, "nome" e "link" são obrigatórios):
{"comprador": "Marina e Rafa", "titulo": "separei 5 apartamentos perto da faculdade",
 "abertura": "2 quartos no Cabral, para entrar em 1º de fevereiro.",
 "resumo": "Os cinco passam dos R$ 2 mil. O B é o que chega mais perto.",
 "corretor": "Bruno Souza", "assinatura": "eXp Realty", "whatsapp": "5541999999999",
 "cor": "#506CAA", "fundo": "#0C0F24", "atualizado": "22/12", "preco_titulo": "Total por mês",
 "destino": {"nome": "Faculdade", "lat": -25.40, "lon": -49.25, "limite_min": 15, "modo": "a pe"},
 "ruas": "mapa/segment.json",
 "fontes": ["texto.ttf", "negrito.ttf"], "destaque_no_escuro": "#AEBBE0", "bairro_texto": ["..."],
 "criterios": ["Até R$ 2 mil", "2 quartos"],
 "imoveis": [{"nome": "Edifício Aroeira", "bairro": "Cabral", "quartos": 2, "m2": 58, "vagas": 1,
   "preco": "R$ 2.350", "custos": [["Aluguel", "R$ 1.800"], ["Condomínio", "R$ 450"]],
   "lat": -25.40, "lon": -49.25, "min": 6, "criterios": ["nao", "sim"],
   "favor": ["..."], "confirmar": ["..."], "fotos": ["fotos/a1.jpg"], "link": "https://...",
   "origem": "carteira|exp|fora", "disponivel": false, "nota_corretor": "..."}],
 "bairro": [["8 min", "Carrefour"]], "falta": ["Comprovante de renda"],
 "sem_links": false,
 "pergunta": "Qual chega mais perto do que vocês querem?", "proximo": "...", "encerrada": false}

"limite_min" é o tempo que o cliente pediu. Se ele não pediu, deixar de fora: o círculo usa 10.
"modo": "a pe" ou "carro". "min" sem valor é estimado pela distância (só a pé).
"disponivel": true só quando o corretor falou com quem anuncia e confirmou. Carteira própria já conta.
"ruas": saída do baixar_mapa.py. Sem ela, o mapa sai sem as ruas, com os pontos, os bairros e a escala.
O mapa é obrigatório: todo imóvel leva "lat" e "lon" e o programa para se faltar. "destino" é opcional
(sem ele, não há círculo). "sem_mapa": true só quando o corretor pedir para tirar o mapa.
"""
import html, io, json, math, os, re, sys, urllib.parse

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
import cobranding
from reportlab.platypus import Paragraph, Table, TableStyle

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H = A4
M = 36
CORES = ["#2E7D5B", "#506CAA", "#8A5BB0", "#B7791F", "#B2474F"]
NOME_SELO = {"sim": "sim", "nao": "não", "?": "confirmar"}
AVISO = "Disponibilidade ainda não confirmada"
AVISO_LINK = "Gostou? Me avise. Por favor, não contate a imobiliária do anúncio."
e = lambda v: html.escape(str(v))


def parar(msg):
    sys.exit("Parei: " + msg)


def conferir(d):
    if not d.get("comprador") or not d.get("corretor"):
        parar("faltam o comprador e o corretor.")
    for nome in re.split(r"\s+e\s+", d["comprador"].strip()):
        if len(nome.split()) != 1:
            parar("use só o primeiro nome de cada comprador.")
    imoveis = d.get("imoveis", [])
    if len(imoveis) > 5:
        parar("no máximo 5 imóveis por documento.")
    for i in imoveis:
        u = str(i.get("link", ""))
        if not re.match(r"https://[^\s\"<>]+$", u) or "wa.me" in u or "whatsapp" in u:
            parar(f"falta o link do anúncio (https) em: {i.get('nome', '?')}.")
        for v in i.get("criterios", []):
            if v not in NOME_SELO:
                parar(f"critério de {i['nome']} precisa ser sim, nao ou ?.")
    if not d.get("sem_mapa") and not d.get("encerrada"):
        falta = [str(i.get("nome", "?")) for i in imoveis if not tem_ponto(i)]
        if falta:
            parar("o mapa é obrigatório e falta a localização (lat e lon) de: " + ", ".join(falta)
                  + ". Pegue no anúncio ou no Google Maps (passo 4 da skill).")
        dest = d.get("destino")
        if dest and not tem_ponto(dest):
            parar("o destino está sem lat e lon. Pegue no Google Maps ou tire o destino.")
    for k in ("cor", "fundo"):
        if k in d and not re.fullmatch(r"#[0-9a-fA-F]{6}", d[k]):
            parar(f"{k} precisa ser uma cor como #506CAA.")
    # nada de dado pessoal no que o cliente lê
    fora = {"link", "lat", "lon", "fotos", "nota_corretor", "whatsapp", "ruas"}
    limpo = lambda o: ({k: limpo(v) for k, v in o.items() if k not in fora} if isinstance(o, dict)
                       else [limpo(v) for v in o] if isinstance(o, list) else o)
    texto = json.dumps(limpo(d), ensure_ascii=False)
    for nome, padrao in {"e-mail": r"[\w.+-]+@[\w-]+\.\w+", "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
                         "telefone": r"\(?\b\d{2}\)?[\s-]?9?\d{4}[\s-]?\d{4}\b"}.items():
        if re.search(padrao, texto):
            parar(f"há {nome} nos dados. A página não leva isso.")


def tem_ponto(o):
    return all(isinstance(o.get(k), (int, float)) and o[k] for k in ("lat", "lon"))


def tem_ruas(d):
    return bool(d.get("ruas")) and os.path.exists(d["ruas"])


def confirmado(i):
    return bool(i.get("disponivel", i.get("origem") == "carteira"))


def fontes(marca=None):
    """marca: [arquivo do texto, arquivo do negrito] da marca do corretor."""
    try:
        for n, a in zip(("T", "B"), marca or ["Manrope-SemiBold.ttf", "Manrope-Bold.ttf"]):
            pdfmetrics.registerFont(TTFont(n, os.path.join(AQUI, "..", "fontes", a)))
        pdfmetrics.registerFontFamily("T", normal="T", bold="B", italic="T", boldItalic="B")
        return "T", "B"
    except Exception:
        return "Helvetica", "Helvetica-Bold"


class Doc:
    def __init__(self, d, saida):
        self.d = d
        self.T, self.B = fontes(d.get("fontes"))
        self.claro = HexColor(d.get("destaque_no_escuro", "#AEBBE0"))
        self.cor, self.fundo = HexColor(d.get("cor", "#506CAA")), HexColor(d.get("fundo", "#0C0F24"))
        self.tinta, self.cinza = HexColor("#0C0F24"), HexColor("#5B6080")
        self.c = canvas.Canvas(saida, pagesize=A4)
        self.c.setTitle(f"Sua busca · {d['comprador']}")
        self.c.setAuthor(d["corretor"])

    def texto(self, t, x, y, larg, tam=11, cor=None, fonte=None, entre=1.4):
        """Parágrafo com o topo em y. Devolve o y de baixo."""
        st = ParagraphStyle("p", fontName=fonte or self.T, fontSize=tam, leading=tam * entre, textColor=cor or self.tinta)
        p = Paragraph(t, st)
        _, h = p.wrap(larg, H)
        p.drawOn(self.c, x, y - h)
        return y - h

    def caixa(self, x, y, w, h, cor, r=8):
        self.c.setFillColor(cor)
        self.c.roundRect(x, y, w, h, r, fill=1, stroke=0)

    def etiqueta(self, t, x, y, fundo, cor=white, tam=9, fonte=None):
        w = self.c.stringWidth(t, fonte or self.B, tam) + 14
        self.caixa(x, y, w, tam + 9, fundo, (tam + 9) / 2)
        self.c.setFillColor(cor)
        self.c.setFont(fonte or self.B, tam)
        self.c.drawString(x + 7, y + 5.5, t)
        return w

    def fim_de_pagina(self):
        self.c.setFillColor(self.cinza)
        self.c.setFont(self.T, 8)
        self.c.drawString(M, 22, f"{self.d['corretor']} · Atualizado em {self.d.get('atualizado', '')}. Valores anunciados, podem mudar.")
        self.c.showPage()

    def titulo(self, t, sub=""):
        y = self.texto(e(t), M, H - M, W - 2 * M, 22, fonte=self.B, entre=1.2) - 6
        if sub:
            y = self.texto(e(sub), M, y, W - 2 * M, 11, self.cinza) - 6
        return y - 8

    # ---------- mapa ----------
    def mapa(self, x0, y0, w, h):
        d, c = self.d, self.c
        dest = d.get("destino") or {}
        com = [(n, i) for n, i in enumerate(d["imoveis"]) if tem_ponto(i)]
        if d.get("sem_mapa") or not com:
            return False
        tem_destino = tem_ponto(dest)
        limite, carro = dest.get("limite_min") or 10, dest.get("modo") == "carro"
        raio = limite * (400 if carro else 80) / 1.3 if tem_destino else 0  # metros, linha reta
        # sem destino, o centro do mapa é o meio dos imóveis
        lat0 = dest["lat"] if tem_destino else sum(round(i["lat"], 3) for _, i in com) / len(com)
        lon0 = dest["lon"] if tem_destino else sum(round(i["lon"], 3) for _, i in com) / len(com)
        k = 111320 * math.cos(math.radians(lat0))
        m = lambda lat, lon: ((lon - lon0) * k, (lat - lat0) * 110540)
        # ponto aproximado (cerca de 100 m): o documento nunca mostra o endereço
        pts = [m(round(i["lat"], 3), round(i["lon"], 3)) for _, i in com]
        borda = raio or 450  # sem destino, nunca aproximar a ponto de mostrar o prédio
        xs = [p[0] for p in pts] + ([-raio, raio] if tem_destino else [])
        ys = [p[1] for p in pts] + ([-raio, raio] if tem_destino else [])
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        esc = min((w - 90) / max(max(xs) - min(xs), 2 * borda), (h - 70) / max(max(ys) - min(ys), 2 * borda))
        p = lambda mx, my: (x0 + w / 2 + (mx - cx) * esc, y0 + h / 2 + (my - cy) * esc)
        c.saveState()
        cl = c.beginPath()
        cl.roundRect(x0, y0, w, h, 12)
        c.clipPath(cl, stroke=0, fill=0)
        c.setFillColor(HexColor("#EEF0F5"))
        c.rect(x0, y0, w, h, fill=1, stroke=0)
        ruas = d.get("ruas")
        if ruas and os.path.exists(ruas):
            larg = {"motorway": 6, "trunk": 6, "primary": 5.5, "secondary": 4.5, "tertiary": 3.5, "residential": 1.8, "unclassified": 1.8}
            rotulos = {}
            if w / esc > 5000:  # mapa aberto demais: só as ruas principais
                larg = {"motorway": 4, "trunk": 4, "primary": 3.2, "secondary": 2.2, "tertiary": 1.3}
            segs = [r for r in json.load(open(ruas, encoding="utf-8"))
                    if r["geometry"]["type"] == "LineString" and r.get("class") in larg]
            for r in sorted(segs, key=lambda r: larg[r["class"]]):
                xy = [p(*m(lat, lon)) for lon, lat in r["geometry"]["coordinates"]]
                grande = r["class"] in ("motorway", "trunk", "primary", "secondary", "tertiary")
                c.setStrokeColor(HexColor("#C3CBE0") if grande else white)
                c.setLineWidth(larg[r["class"]])
                c.setLineCap(1)
                pa = c.beginPath()
                pa.moveTo(*xy[0])
                for q in xy[1:]:
                    pa.lineTo(*q)
                c.drawPath(pa, stroke=1, fill=0)
                nome = (r.get("names") or {}).get("primary")
                if grande and nome:
                    a, b = xy[0], xy[-1]
                    comp, meio = math.dist(a, b), xy[len(xy) // 2]
                    if x0 + 60 < meio[0] < x0 + w - 60 and y0 + 30 < meio[1] < y0 + h - 30 and comp > rotulos.get(nome, (25,))[0]:
                        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                        rotulos[nome] = (comp, meio, ang - 180 if ang > 90 else ang + 180 if ang < -90 else ang)
            postos = []
            for nome, (_, meio, ang) in sorted(rotulos.items(), key=lambda t: -t[1][0]):
                if len(postos) < 7 and all(math.dist(meio, o) > 70 for o in postos):
                    postos.append(meio)
                    c.saveState()
                    c.translate(*meio)
                    c.rotate(ang)
                    c.setFillColor(HexColor("#5A6486"))
                    c.setFont(self.B, 7)
                    c.drawCentredString(0, -2.5, nome.replace("Avenida", "Av.").replace("Rua", "R."))
                    c.restoreState()
        fx, fy = p(0, 0)
        if tem_destino:
            c.saveState()
            c.setFillColor(self.cor)
            c.setFillAlpha(0.1)
            c.circle(fx, fy, raio * esc, fill=1, stroke=0)
            c.restoreState()
            c.setStrokeColor(self.cor)
            c.setLineWidth(1.8)
            c.setDash(6, 4)
            c.circle(fx, fy, raio * esc, fill=0, stroke=1)
            c.setDash()
        c.restoreState()

        def rotulo(txt, x, y, cor):
            tw = c.stringWidth(txt, self.B, 10) + 16
            x = min(max(x, x0 + tw / 2 + 4), x0 + w - tw / 2 - 4)
            self.caixa(x - tw / 2, y, tw, 19, cor, 9.5)
            c.setFillColor(white)
            c.setFont(self.B, 10)
            c.drawCentredString(x, y + 6, txt)
            return (x - tw / 2, y, x + tw / 2, y + 19)

        ocupado = []
        if tem_destino:
            c.setFillColor(self.fundo)
            c.setStrokeColor(white)
            c.setLineWidth(2.5)
            c.circle(fx, fy, 7, fill=1, stroke=1)
            ocupado.append(rotulo(str(dest.get("nome", "Destino"))[:24], fx, fy - 28, self.fundo))
        self.escala(x0, y0, esc)
        for (n, i), pt in zip(com, pts):
            x, y = p(*pt)
            cor = HexColor(CORES[n])
            txt = f"{n + 1} · {i.get('preco', '')}".rstrip(" ·")
            tw = c.stringWidth(txt, self.B, 10) + 16
            ly = y + 9
            for desvio in (0, 22, -38, 44, -60, 66):
                ly = y + 9 + desvio
                if not any(x - tw / 2 < o[2] and x + tw / 2 > o[0] and ly < o[3] and ly + 19 > o[1] for o in ocupado):
                    break
            c.setStrokeColor(cor)
            c.setLineWidth(1.5)
            c.line(x, y, x, ly + 9)
            c.setFillColor(cor)
            c.setStrokeColor(white)
            c.circle(x, y, 4.5, fill=1, stroke=1)
            r = rotulo(txt, x, ly, cor)
            ocupado.append(r)
            if not tem_ruas(d) and i.get("bairro"):  # sem as ruas, o bairro situa o ponto
                c.setFillColor(self.tinta)
                c.setFont(self.B, 8)
                c.drawCentredString(min(max(x, x0 + 45), x0 + w - 45), y - 15, str(i["bairro"])[:22])
            c.linkRect("", f"f{n}", r, relative=0)
        return True

    def escala(self, x0, y0, esc):
        c = self.c
        metros = next((v for v in (5000, 2000, 1000, 500, 200, 100) if v * esc <= 110), 100)
        larg = metros * esc
        self.caixa(x0 + 10, y0 + 10, larg + 16, 24, white, 6)
        c.setStrokeColor(self.tinta)
        c.setLineWidth(1.5)
        c.line(x0 + 18, y0 + 18, x0 + 18 + larg, y0 + 18)
        c.setFillColor(self.tinta)
        c.setFont(self.T, 7)
        c.drawString(x0 + 18, y0 + 23, f"{metros // 1000} km" if metros >= 1000 else f"{metros} m")

    # ---------- páginas ----------
    def capa(self):
        d, c = self.d, self.c
        c.setFillColor(self.fundo)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(self.claro)
        c.setFont(self.T, 9)
        c.drawString(M, H - M, f"{d['corretor']} · {d.get('assinatura', '')}".rstrip(" ·"))
        # co-branding: o logo do corretor sai junto com o da eXp; sem o dele, só o da eXp
        meu = d.get("logo")
        junto = ImageReader(cobranding.dupla(meu if meu and os.path.exists(meu) else None, 120, self.fundo.hexval()[2:]))
        iw, ih = junto.getSize()
        k = min(26 / ih, 190 / iw)
        c.drawImage(junto, W - M - iw * k, H - M - 8, iw * k, ih * k, mask="auto")
        qtd = len(d["imoveis"])
        titulo = d.get("titulo") or f"separei {qtd} {'imóvel' if qtd == 1 else 'imóveis'} para você"
        y = self.texto(e(f"{d['comprador']}, {titulo}"), M, H - M - 14, W - 2 * M, 25, white, self.B, 1.18) - 8
        dest = d.get("destino") or {}
        if d.get("abertura"):
            y = self.texto(e(d["abertura"]), M, y, W - 2 * M, 11.5, white) - 4
        linhas = 40 + 17 * qtd
        alt = min(y - 14 - linhas - 30, 470)
        if self.mapa(M, y - 14 - alt, W - 2 * M, alt):
            y = y - 14 - alt - 8
            limite = dest.get("limite_min") or 10
            modo = "de carro" if dest.get("modo") == "carro" else "a pé"
            fonte = " Ruas: Overture Maps e OpenStreetMap." if tem_ruas(d) else ""
            circulo = f"O círculo marca cerca de {limite} minutos {modo}. " if tem_ponto(dest) else ""
            y = self.texto(e(f"{circulo}Os pontos mostram a região, sem o endereço exato. Toque num preço para ver o imóvel.{fonte}"),
                           M, y, W - 2 * M, 8, self.claro) - 8
        else:
            y -= 16
        for n, i in enumerate(d["imoveis"]):
            y -= 17
            self.etiqueta(str(n + 1), M, y - 2, HexColor(CORES[n]))
            c.setFillColor(white)
            c.setFont(self.B, 10)
            c.drawString(M + 26, y + 3, f"{i['nome'][:34]} · {i.get('preco', '')}".rstrip(" ·"))
            if not confirmado(i):
                c.setFillColor(HexColor("#FFD27A"))
                c.setFont(self.T, 8.5)
                c.drawRightString(W - M, y + 3, AVISO)
            c.linkRect("", f"f{n}", (M, y - 3, W - M, y + 14), relative=0)
        c.showPage()

    def quadro(self):
        d, c = self.d, self.c
        ims, crit = d["imoveis"], d.get("criterios", [])
        if len(ims) < 2:
            return
        y = self.titulo("Lado a lado", d.get("resumo", ""))
        cab = ParagraphStyle("c", fontName=self.B, fontSize=9.5, leading=12, textColor=self.tinta)
        cel = ParagraphStyle("v", parent=cab, alignment=1, fontSize=9)
        linhas = [[Paragraph("O que vocês pediram" if " e " in d["comprador"] else "O que você pediu", cab)] + [Paragraph(f'<font color="white">{n + 1}</font>', cel) for n in range(len(ims))]]
        estilo = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), .6, HexColor("#E3E5F0")),
                  ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]
        for n in range(len(ims)):
            estilo.append(("BACKGROUND", (n + 1, 0), (n + 1, 0), HexColor(CORES[n])))
        linhas.append([Paragraph(e(d.get("preco_titulo", "Preço")), cab)] + [Paragraph(f"<b>{e(i.get('preco', '?'))}</b>", cel) for i in ims])
        fundos = {"sim": ("#E2F3EA", "#1C6B47"), "nao": ("#FBE6E7", "#A32F3B"), "?": ("#FDF0D5", "#8A5A00")}

        def selo(col, lin, v, txt):
            bg, fg = fundos[v]
            estilo.append(("BACKGROUND", (col, lin), (col, lin), HexColor(bg)))
            return Paragraph(f'<font color="{fg}"><b>{txt}</b></font>', cel)

        for j, nome in enumerate(crit):
            lin = len(linhas)
            vals = [(i.get("criterios", []) + ["?"] * len(crit))[j] for i in ims]
            linhas.append([Paragraph(e(nome), cab)] + [selo(n + 1, lin, v, NOME_SELO[v]) for n, v in enumerate(vals)])
        lin = len(linhas)
        linhas.append([Paragraph("Disponível hoje", cab)] + [selo(n + 1, lin, "sim" if confirmado(i) else "?", "sim" if confirmado(i) else "não confirmado") for n, i in enumerate(ims)])
        larg = W - 2 * M
        col = min(78, (larg - 145) / len(ims))
        t = Table(linhas, colWidths=[larg - col * len(ims)] + [col] * len(ims))
        t.setStyle(TableStyle(estilo))
        _, h = t.wrapOn(c, larg, y - 40)
        t.drawOn(c, M, y - h)
        self.texto("Onde diz “confirmar”, o anúncio não mostra o suficiente. Tempo até o destino é estimado.", M, y - h - 10, larg, 8, self.cinza)
        self.fim_de_pagina()

    def foto(self, caminho, x, y, w, h):
        from PIL import Image, ImageOps
        c = self.c
        try:
            im = ImageOps.exif_transpose(Image.open(caminho)).convert("RGB")
            im = ImageOps.fit(im, (int(w * 2.2), int(h * 2.2)))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=82)
            buf.seek(0)
            c.drawImage(ImageReader(buf), x, y, w, h)
        except Exception:
            c.setFillColor(HexColor("#EEF0F5"))
            c.rect(x, y, w, h, fill=1, stroke=0)
            c.setFillColor(self.cinza)
            c.setFont(self.T, 9)
            c.drawCentredString(x + w / 2, y + h / 2, "foto no anúncio")

    def ficha(self, n, i, topo):
        c, larg = self.c, W - 2 * M
        c.bookmarkPage(f"f{n}", fit="XYZ", left=0, top=topo + 10)
        fh = 138
        fotos = i.get("fotos", [])[:3]
        gw = larg * .66
        self.foto(fotos[0] if fotos else "", M, topo - fh, gw, fh)
        for k in (0, 1):
            self.foto(fotos[k + 1] if len(fotos) > k + 1 else "", M + gw + 3, topo - fh + (1 - k) * (fh / 2 + 1.5), larg - gw - 3, fh / 2 - 1.5)
        self.etiqueta(f"{n + 1} · {i.get('preco', '')}".rstrip(" ·"), M + 8, topo - 24, HexColor(CORES[n]), tam=11)
        if not confirmado(i):
            self.etiqueta(AVISO, M + 8, topo - fh + 8, HexColor("#FDF0D5"), HexColor("#8A5A00"), 9)
        y = self.texto(e(i["nome"]), M, topo - fh - 6, larg, 15, fonte=self.B)
        v = i.get("vagas")
        dest = self.d.get("destino") or {}
        mins = i.get("min")
        if mins is None and dest.get("lat") and i.get("lat") and dest.get("modo") != "carro":
            dx = (i["lon"] - dest["lon"]) * 111320 * math.cos(math.radians(dest["lat"]))
            mins = max(1, round(math.hypot(dx, (i["lat"] - dest["lat"]) * 110540) * 1.3 / 80))
        dados = [i.get("bairro"), i.get("quartos") and f"{i['quartos']} quartos", i.get("m2") and f"{i['m2']} m²",
                 v is not None and f"{v} vaga{'s' if v != 1 else ''}",
                 mins and f"cerca de {mins} min {'de carro' if dest.get('modo') == 'carro' else 'a pé'}"]
        y = self.texto(e(" · ".join(str(x) for x in dados if x)), M, y, larg, 9.5, self.cinza) - 5
        custos = i.get("custos", [])[:4]
        if custos:
            cw = (larg - 6 * (len(custos) - 1)) / len(custos)
            for k, (rot, val) in enumerate(custos):
                x = M + k * (cw + 6)
                self.caixa(x, y - 28, cw, 28, HexColor("#F1F3F9"), 6)
                c.setFillColor(self.cinza); c.setFont(self.T, 7.5); c.drawString(x + 7, y - 11, str(rot))
                c.setFillColor(self.tinta); c.setFont(self.B, 10.5); c.drawString(x + 7, y - 23, str(val))
            y -= 34
        meio = (larg - 12) / 2
        baixos = []
        for k, (tit, cor, lista) in enumerate([("A favor", "#1C6B47", i.get("favor", [])), ("A confirmar ou pesar", "#8A5A00", i.get("confirmar", []))]):
            x = M + k * (meio + 12)
            yy = self.texto(f"<b>{tit}</b>", x, y, meio, 9, HexColor(cor), self.B) - 1
            for item in lista[:3]:
                yy = self.texto("• " + e(item), x, yy, meio, 9, entre=1.3)
            baixos.append(yy)
        y = min(baixos) - 22
        x = M
        if not self.d.get("sem_links"):
            w = self.etiqueta("Abrir o anúncio", x, y, self.cor, tam=9.5)
            c.linkURL(i["link"], (x, y, x + w, y + 19))
            x += w + 8
        com_aviso = not self.d.get("sem_links") and i.get("origem") != "carteira"
        if i.get("lat") and i.get("lon"):
            w = self.etiqueta("Ver a região no mapa", x, y, HexColor("#EEF1FA"), HexColor("#2C4277"), 9.5)
            q = f"{round(i['lat'], 3)},{round(i['lon'], 3)}"
            c.linkURL("https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q), (x, y, x + w, y + 19))
        if com_aviso:   # link de outra imobiliária leva o aviso junto
            self.texto(f"<b>{e(AVISO_LINK)}</b>", M, y - 5, larg, 9, HexColor("#8A5A00"), self.B)

    def fichas(self):
        for n, i in enumerate(self.d["imoveis"]):
            self.ficha(n, i, H - M if n % 2 == 0 else H / 2 - 6)
            if n % 2 == 1 or n == len(self.d["imoveis"]) - 1:
                self.fim_de_pagina()

    def final(self, zap):
        d, c, larg = self.d, self.c, W - 2 * M
        y = H - M
        if d.get("encerrada"):
            y = self.texto("Busca encerrada. Obrigado por confiar em mim.", M, y, larg, 14) - 16
        if d.get("bairro_texto"):
            y = self.titulo("Sobre o bairro")
            for txt in d["bairro_texto"]:
                y = self.texto(e(txt), M, y, larg, 11) - 7
            y -= 12
        if d.get("bairro"):
            y = self.texto("Perto de você", M, y, larg, 18, fonte=self.B) - 8
            cw = (larg - 18) / 4
            for k, (val, nome) in enumerate(d["bairro"][:8]):
                x, yy = M + (k % 4) * (cw + 6), y - 46 - (k // 4) * 52
                self.caixa(x, yy, cw, 46, HexColor("#F1F3F9"))
                c.setFillColor(self.cor); c.setFont(self.B, 16); c.drawString(x + 9, yy + 24, str(val))
                c.setFillColor(self.tinta); c.setFont(self.T, 8.5); c.drawString(x + 9, yy + 10, str(nome)[:26])
            y -= 52 * ((len(d["bairro"][:8]) + 3) // 4) + 16
        for tit, itens in [("O que falta de você", d.get("falta", [])), ("Próximo passo", [d["proximo"]] if d.get("proximo") else [])]:
            if itens and not d.get("encerrada"):
                y = self.texto(tit, M, y, larg, 13, self.cor, self.B) - 4
                for item in itens:
                    y = self.texto("• " + e(item) if len(itens) > 1 else e(item), M, y, larg, 11) - 2
                y -= 14
        if d.get("pergunta") and not d.get("encerrada"):
            self.caixa(M, y - 84, larg, 84, self.fundo, 12)
            self.texto(e(d["pergunta"]), M + 18, y - 16, larg - 36, 15, white, self.B)
            y -= 70
        if zap:
            t = f"Falar com {d['corretor'].split()[0]} no WhatsApp"
            w = self.etiqueta(t, M + 18, y, self.cor, tam=10.5)
            c.linkURL(f"https://wa.me/{zap}", (M + 18, y, M + 18 + w, y + 20))
        self.fim_de_pagina()


def notas(d, caminho):
    L = [f"NOTAS SÓ PARA O CORRETOR · busca de {d['comprador']}", "Não subir para a pasta do comprador.", ""]
    for n, i in enumerate(d.get("imoveis", [])):
        L.append(f"{n + 1} · {i['nome']} · {i.get('origem', 'fora')}")
        L.append(f"  Link: {i['link']}" + ("  (fora do documento, a pedido)" if d.get("sem_links") else ""))
        if not confirmado(i):
            L.append("  CONFIRMAR com quem anuncia: disponibilidade, preço" + (" e parceria" if i.get("origem", "fora") == "fora" else "") + ". O documento avisa o cliente que não está confirmado.")
        if i.get("nota_corretor"):
            L.append("  " + str(i["nota_corretor"]))
        L.append("")
    if d.get("imoveis") and not d.get("sem_mapa") and not tem_ruas(d):
        L.append("MAPA SEM AS RUAS: o mapa das ruas não baixou. Saiu com os pontos, os bairros e a escala.")
    open(caminho, "w", encoding="utf-8").write("\n".join(L))


def main(entrada, saida):
    d = json.load(open(entrada, encoding="utf-8"))
    conferir(d)
    base = os.path.dirname(os.path.abspath(entrada))
    rel = lambda p: os.path.join(base, p) if p else p
    d["ruas"] = rel(d.get("ruas"))
    d["logo"] = rel(d.get("logo"))
    for i in d.setdefault("imoveis", []):
        i["fotos"] = [rel(f) for f in i.get("fotos", [])]
    zap = re.sub(r"\D", "", str(d.get("whatsapp", "")))
    doc = Doc(d, saida)
    if not d.get("encerrada") and d["imoveis"]:
        doc.capa()
        doc.quadro()
        doc.fichas()
    doc.final(zap)
    doc.c.save()
    nome_notas = os.path.splitext(saida)[0] + "-notas.txt"
    notas(d, nome_notas)
    print("ok:", saida, "| notas do corretor:", nome_notas)
    if d["imoveis"] and not d.get("encerrada") and not d.get("sem_mapa") and not tem_ruas(d):
        print("AVISO: o mapa saiu sem as ruas. Diga isso ao corretor.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
