#!/usr/bin/env python3
"""Monta o carrossel do imóvel (e as peças irmãs) a partir de um plano.json.

Uso:  python3 montar.py plano.json

O que o código garante:
- A foto do imóvel nunca é redesenhada: só é redimensionada e recortada.
  O único efeito é "esmaecer" a borda da foto na cor de fundo da marca, para
  o texto respirar. Pode ser desligado por página ("esmaecer": false).
- Todo texto sai do plano, que sai do dossiê aprovado. Nada é inventado aqui,
  e o texto que entra é exatamente o texto que sai (sem troca de palavra).
- Cores, fontes e logo vêm da marca do corretor (bloco "marca" do plano).

Modelos de página (detalhes em references/estrutura.md):
  v0.2  capa-gancho, foto-frase, numero-grande, pergunta, para-quem, revelacao (ficha
        com os 6 dados), fechamento-lead, capa-quiz e pista (só story)
  v0.1  capa, destaque, foto-icones, dividido, grade, colagem, galeria, fechamento

Conferência automática (trava o card e manda para _reprovado/): texto fora da tela,
texto em cima da foto num modelo de fundo liso, texto encostando em texto, letra menor que 28 px, contraste baixo e fonte que desenha acento fora do lugar.
Saídas: um PNG por card, _folha.jpg (para a conferência visual) e meta.json
(título por card, quando o plano tem "titulo_meta"). "capas_extras" gera 01b, 01c.
Formatos: 4x5 (1080x1350, padrão), 3x4 (1080x1440), 1x1 (1080x1080), 9x16 (1080x1920).
"""
import colorsys
import json
import os
import sys

import numpy as np
import cobranding
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, features

# algarismos alinhados (R$ 3.750.000 e não algarismos "antigos"), quando o Pillow tem raqm
FEAT = {"features": ["lnum"]} if features.check("raqm") else {}

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "..", "fontes")
ICONES = os.path.join(AQUI, "..", "icones")

TAMANHOS = {"1x1": (1080, 1080), "3x4": (1080, 1440), "4x5": (1080, 1350),
            "9x16": (1080, 1920)}

MARCA_PADRAO = {
    # Marca padrão da Rede = eXp (contrato, 16/12): Dark Navy + Slate Blue, Manrope.
    # Creme/caramelo só entra se vier no marca.md do corretor.
    "fundo": "#FFFFFF", "texto": "#0C0F24", "destaque": "#506CAA", "escuro": "#0C0F24",
    "claro_sobre_escuro": "#FFFFFF",
    # cor do preço e dos detalhes em card escuro; None = o código clareia o destaque até dar para ler
    "destaque_sobre_escuro": None,
    "fonte_titulo": "Manrope-Bold.ttf",
    "fonte_italico": "Manrope-SemiBold.ttf",
    "fonte_numero": "Manrope-Bold.ttf",
    "fonte_titulo_forte": "Manrope-Bold.ttf",
    "fonte_texto": "Manrope-SemiBold.ttf",
    "fonte_forte": "Manrope-Bold.ttf",
    "logo": None, "logo_cor": "#0C0F24", "logo_texto": "eXp Realty",
}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tom(cor, fator):
    r, g, b = [c / 255 for c in cor]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return tuple(int(c * 255) for c in colorsys.hls_to_rgb(hh, max(0, min(1, l * fator)), s))


def luminancia(cor):
    c = [v / 255 for v in cor]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contraste(a, b):
    a, b = luminancia(a), luminancia(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def destaque_no_escuro(marca):
    """Cor de destaque que dá para ler sobre o escuro da marca (mínimo 4,5:1, com folga)."""
    esc = rgb(marca["escuro"])
    painel = [esc, tom(esc, 1.6)]  # o fechamento usa um degradê entre os dois
    le = lambda cor: min(contraste(cor, p) for p in painel) >= 5.0
    pedido = marca.get("destaque_sobre_escuro")
    if pedido:
        if le(rgb(pedido)):
            return rgb(pedido)
        print(f"AVISO: destaque_sobre_escuro {pedido} não dá leitura sobre {marca['escuro']}; clareei a cor.", file=sys.stderr)
    base = rgb(pedido or marca["destaque"])
    for passo in range(135, 400, 5):
        cor = tom(base, passo / 100)
        if le(cor):
            return cor
    return rgb(marca["claro_sobre_escuro"])


# fonte variável abre no peso mais fino: o peso é fixado aqui, pelo uso
PESO = {"fonte_titulo": 700, "fonte_titulo_forte": 700, "fonte_numero": 700, "fonte_forte": 700,
        "fonte_texto": 500, "fonte_italico": 500}


def abrir_fonte(caminho, tam, uso):
    fo = ImageFont.truetype(caminho, tam)
    try:
        eixos = fo.get_variation_axes()
    except OSError:  # fonte comum, sem eixos
        return fo
    valores = []
    for e in eixos:
        nome = e["name"].decode() if isinstance(e["name"], bytes) else str(e["name"])
        v = PESO.get(uso, 500) if nome.lower() in ("weight", "wght") else e["default"]
        valores.append(max(e["minimum"], min(e["maximum"], v)))
    fo.set_variation_by_axes(valores)
    return fo


def caminho_fonte(nome):
    if os.path.isabs(nome) and os.path.exists(nome):
        return nome
    return os.path.join(FONTES, nome)


class Pagina:
    def __init__(self, marca, w, h, base):
        self.m, self.w, self.h, self.base = marca, w, h, base
        self.fundo, self.tx = rgb(marca["fundo"]), rgb(marca["texto"])
        self.ds, self.esc = rgb(marca["destaque"]), rgb(marca["escuro"])
        self.ds_esc = destaque_no_escuro(marca)
        self.img = Image.new("RGB", (w, h), self.fundo)
        self.d = ImageDraw.Draw(self.img)
        self.u = w / 1080.0
        self.mg = 60 * self.u
        self._c = {}
        self.curva = 1.5
        # conferência automática: mapa de quem ocupa cada pixel de texto + problemas achados
        self.rotulos = np.zeros((h, w), dtype=np.int16)
        self.textos = [""]
        self.sobre_foto = np.zeros((h, w), dtype=bool)  # foto que ocupa só parte do card
        self.problemas = []

    # ---------------- utilidades ----------------
    def f(self, qual, tam):
        k = (qual, int(tam))
        if k not in self._c:
            self._c[k] = abrir_fonte(caminho_fonte(self.m[qual]), max(8, int(tam * self.u)), qual)
        return self._c[k]

    def foto(self, f, caixa):
        cam, foco = (f, (0.5, 0.5)) if isinstance(f, str) else (f["foto"], tuple(f.get("foco", (0.5, 0.5))))
        cam = cam if os.path.isabs(cam) else os.path.join(self.base, cam)
        x0, y0, x1, y1 = [int(round(v)) for v in caixa]
        im = ImageOps.exif_transpose(Image.open(cam)).convert("RGB")
        esc = max((x1 - x0) / im.width, (y1 - y0) / im.height)
        if esc > 1.25:
            print(f"AVISO: {os.path.basename(cam)} ampliada {esc:.1f}x (foto pequena demais, vai ficar borrada)", file=sys.stderr)
        im = ImageOps.fit(im, (x1 - x0, y1 - y0), Image.LANCZOS, centering=foco)
        self.img.paste(im, (x0, y0))
        if (x1 - x0) < self.w or (y1 - y0) < self.h:  # foto de card inteiro leva texto por cima, com sombra
            self.sobre_foto[max(0, y0):y1, max(0, x0):x1] = True

    def esmaecer(self, y0, y1, de_cima, forca=0.92):
        alt = int(y1 - y0)
        if alt <= 0:
            return
        mask = Image.new("L", (1, alt))
        for i in range(alt):
            t = i / max(alt - 1, 1)
            t = 1 - t if de_cima else t
            mask.putpixel((0, i), int(255 * forca * (t ** self.curva)))
        self.img.paste(Image.new("RGB", (self.w, alt), self.fundo), (0, int(y0)),
                       mask.resize((self.w, alt)))

    def larg(self, txt, fo, esp=0):
        return self.d.textlength(txt, font=fo, **FEAT) + esp * max(len(txt) - 1, 0)

    def texto(self, x, y, txt, fo, cor, esp=0, alinhar="esq", largura=None):
        esp *= self.u
        w = self.larg(txt, fo, esp)
        if alinhar == "centro":
            x = x + (largura - w) / 2 if largura else x - w / 2
        elif alinhar == "dir":
            x -= w
        if not str(txt).strip():
            return w
        self._dentro_da_tela(x, y, txt, fo, w, esp)
        # máscara só deste texto (para conferir encosto e contraste antes de desenhar)
        mask = Image.new("L", (self.w, self.h), 0)
        dm = ImageDraw.Draw(mask)
        self._desenhar(dm, x, y, txt, fo, 255, esp)
        self._conferir(txt, fo, cor, mask)
        self._desenhar(self.d, x, y, txt, fo, cor, esp)
        return w

    def _dentro_da_tela(self, x, y, txt, fo, w, esp):
        """A máscara corta o que passa da borda, então a medida vem da caixa do texto."""
        cx = self.d.textbbox((x, y), txt, font=fo, **FEAT)
        x0, y0, x1, y1 = cx[0], cx[1], (x + w if esp else cx[2]), cx[3]
        lados = [n for n, fora in (("esquerda", x0 < -1), ("direita", x1 > self.w + 1),
                                   ("em cima", y0 < -1), ("embaixo", y1 > self.h + 1)) if fora]
        if lados:
            curto = (txt[:28] + "…") if len(txt) > 28 else txt
            self.problemas.append(f"texto cortado ({', '.join(lados)}) em \"{curto}\"")

    def _desenhar(self, d, x, y, txt, fo, cor, esp):
        if not esp:
            d.text((x, y), txt, font=fo, fill=cor, **FEAT)
        else:
            for ch in txt:
                d.text((x, y), ch, font=fo, fill=cor, **FEAT)
                x += d.textlength(ch, font=fo, **FEAT) + esp

    def _conferir(self, txt, fo, cor, mask):
        m = np.asarray(mask) > 100
        if not m.any():
            return
        curto = (txt[:28] + "…") if len(txt) > 28 else txt
        # 1) tamanho mínimo: 28 px numa arte de 1080 de largura
        if fo.size < 28 * self.u - 0.5:
            self.problemas.append(f"letra pequena ({fo.size / self.u:.0f} px) em \"{curto}\"")
        # 2) contraste com o que está atrás (pior caso dos pixels sob a letra)
        fundo = np.asarray(self.img, dtype=np.float32)[m] / 255.0
        def lum(c):
            c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
            return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
        lt = float(lum(np.array(cor, dtype=np.float32) / 255.0))
        lf = lum(fundo)
        pior = np.percentile(lf, 90 if lt > 0.5 else 10)
        a, b = max(lt, pior), min(lt, pior)
        razao = (a + 0.05) / (b + 0.05)
        minimo = 3.0 if fo.size >= 40 * self.u else 4.5
        if razao < minimo:
            self.problemas.append(f"contraste baixo ({razao:.1f}:1) em \"{curto}\"")
        # texto que devia ficar no fundo liso e subiu na foto
        if self.sobre_foto[m].mean() > 0.01:
            self.problemas.append(f"texto em cima da foto em \"{curto}\"")
        # 3) encosto: a letra (com 3 px de folga) não pode tocar outro texto
        folga = np.asarray(mask.filter(ImageFilter.MaxFilter(7))) > 100
        outros = self.rotulos[folga]
        outros = set(outros[outros > 0].tolist())
        for o in outros:
            ot = self.textos[o]
            ot = (ot[:28] + "…") if len(ot) > 28 else ot
            self.problemas.append(f"texto encostando: \"{curto}\" x \"{ot}\"")
        self.textos.append(txt)
        self.rotulos[m] = len(self.textos) - 1

    def quebrar(self, txt, fo, largura, esp=0):
        linhas = []
        for par in str(txt).split("\n"):
            atual = ""
            for p in par.split():
                t = (atual + " " + p).strip()
                if not atual or self.larg(t, fo, esp * self.u) <= largura:
                    atual = t
                else:
                    linhas.append(atual)
                    atual = p
            linhas.append(atual)
        return linhas

    def bloco(self, x, y, txt, fo, cor, largura, esp=0, entre=1.18, alinhar="esq"):
        for linha in self.quebrar(txt, fo, largura, esp):
            self.texto(x, y, linha, fo, cor, esp, alinhar, largura)
            y += fo.size * entre
        return y

    def caber(self, txt, qual, tam, largura, esp=0, linhas=1):
        while tam > 12:
            fo = self.f(qual, tam)
            ls = self.quebrar(txt, fo, largura, esp)
            if len(ls) <= linhas and all(self.larg(l, fo, esp * self.u) <= largura for l in ls):
                return fo
            tam -= 2
        return self.f(qual, tam)

    def filete(self, x0, x1, y, cor=None, esp=2):
        if x1 > x0:
            self.d.line([(x0, y), (x1, y)], fill=cor or self.ds, width=max(1, int(esp * self.u)))

    def vline(self, x, y0, y1, cor=None):
        self.d.line([(x, y0), (x, y1)], fill=cor or self.ds, width=max(1, int(1.6 * self.u)))

    def icone(self, nome, cx, cy, tam, cor=None):
        cam = os.path.join(ICONES, f"{nome}.png") if nome else ""
        if not cam or not os.path.exists(cam):
            s = tam / 6
            self.d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=self.ds)
            return
        ic = Image.open(cam).convert("RGBA").resize((int(tam), int(tam)), Image.LANCZOS)
        pint = Image.new("RGBA", ic.size, (cor or self.tx) + (255,))
        pint.putalpha(ic.getchannel("A"))
        self.img.paste(pint, (int(cx - tam / 2), int(cy - tam / 2)), pint)

    def barra(self, x0, y0, x1, y1):
        w, h = int(x1 - x0), int(y1 - y0)
        a, b = tom(self.ds, 0.78), tom(self.ds, 1.22)
        lin = Image.new("RGB", (w, 1))
        for i in range(w):
            t = 1 - abs(2 * i / max(w - 1, 1) - 1) * 0.9
            lin.putpixel((i, 0), tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)))
        self.img.paste(lin.resize((w, h)), (int(x0), int(y0)))

    def marca_junta(self, x, cy, alt, ancora="dir", cor=None):
        """Logo do corretor junto com o da eXp. Só quando o corretor pede ("com_logo")."""
        if not self.m.get("com_logo"):
            return Image.new("RGBA", (0, 0)), (0, 0)
        alt = int(alt * self.u)
        cam = self.m.get("logo")
        if cam:
            cam = cam if os.path.isabs(cam) else os.path.join(self.base, cam)
        meu = cam or None
        txt = self.m.get("logo_texto", "")
        if not meu and txt and txt.strip().lower() != "exp realty":  # marca própria sem arquivo: o texto dela
            fo = self.f("fonte_forte", 34)
            meu = Image.new("RGBA", (int(self.larg(txt, fo)) + 4, int(fo.size * 1.3)), (0, 0, 0, 0))
            ImageDraw.Draw(meu).text((2, 0), txt, font=fo, fill=(0, 0, 0, 255))
        estimada = alt * 4 if meu else alt * 2
        x0 = x - estimada if ancora == "dir" else (x - estimada / 2 if ancora == "centro" else x)
        fundo = cobranding.fundo_de(self.img, (x0, cy - alt / 2, x0 + estimada, cy + alt / 2))
        claro = sum(fundo) / 3 < 140
        tinta = (cor or (rgb(self.m["claro_sobre_escuro"]) if claro else rgb(self.m["logo_cor"]))) if meu else None
        junto = cobranding.dupla(meu, alt, fundo, tinta)
        x0 = x - junto.width if ancora == "dir" else (x - junto.width / 2 if ancora == "centro" else x)
        return junto, (int(x0), int(cy - junto.height / 2))

    def logo(self, x, cy, alt=70, ancora="dir", cor=None):
        if not self.m.get("com_logo"):
            return 0
        junto, onde = self.marca_junta(x, cy, alt, ancora, cor)
        self.img.paste(junto, onde, junto)
        return junto.width

    def logo_entre_filetes(self, cy, cor_logo=None, cor_fil=None):
        lw = self.logo(self.w / 2, cy, 78, "centro", cor_logo)
        if not lw:  # sem logo, sem filete solto
            return
        g = 40 * self.u
        self.filete(self.mg, self.w / 2 - lw / 2 - g, cy, cor_fil)
        self.filete(self.w / 2 + lw / 2 + g, self.w - self.mg, cy, cor_fil)

    def selo(self, txt, cy, italico=False, largura_max=None, logo_dir=False, tam=None):
        fo = self.f("fonte_italico", tam or 46) if italico else self.f("fonte_titulo", tam or 36)
        esp = 0 if italico else 7
        reserva = self.marca_junta(self.w - self.mg, cy, 66)[0].width + 24 * self.u if logo_dir and self.m.get("com_logo") else 0
        area_dir = self.w - self.mg - reserva
        lim = (largura_max or self.w * 0.8)
        if self.larg(txt, fo, esp * self.u) + 72 * self.u > lim:
            fo = self.caber(txt, "fonte_italico" if italico else "fonte_titulo", tam or 46,
                            lim - 72 * self.u, esp, 1)
        bw = self.larg(txt, fo, esp * self.u) + 72 * self.u
        bh = fo.size * 1.55
        cx = (self.mg + area_dir) / 2 if logo_dir else self.w / 2
        x0 = cx - bw / 2
        self.barra(x0, cy - bh / 2, x0 + bw, cy + bh / 2)
        self.texto(cx, cy - fo.size * 0.6, txt, fo, self.fundo, esp, "centro")
        g = 18 * self.u
        self.filete(self.mg, x0 - g, cy)
        self.filete(x0 + bw + g, area_dir - (20 * self.u if logo_dir else 0) if logo_dir else self.w - self.mg, cy)
        if logo_dir:
            self.logo(self.w - self.mg, cy, 66, "dir")

    def linha_icones(self, itens, y0, y1, tam_ic=86, tam_tx=30, cor=None, x0=None, x1=None):
        x0 = self.mg if x0 is None else x0
        x1 = self.w - self.mg if x1 is None else x1
        n = len(itens)
        lc = (x1 - x0) / n
        cor = cor or self.tx
        for i, it in enumerate(itens):
            cx = x0 + lc * (i + 0.5)
            ic = tam_ic * self.u
            self.icone(it.get("icone"), cx, y0 + ic / 2, ic, cor)
            y = y0 + ic + 18 * self.u
            fo = self.caber(it["titulo"].upper(), "fonte_texto", tam_tx, lc - 22 * self.u, 3, 3)
            y = self.bloco(cx - lc / 2 + 11 * self.u, y, it["titulo"].upper(), fo, cor,
                           lc - 22 * self.u, 3, 1.18, "centro")
            if it.get("sub"):
                fs = self.f("fonte_texto", max(28, tam_tx * 0.85))
                self.bloco(cx - lc / 2 + 11 * self.u, y + 2 * self.u, it["sub"].upper(), fs, cor,
                           lc - 22 * self.u, 3, 1.25, "centro")
            if i:
                self.vline(x0 + lc * i, y0, y1)

    # ---------------- modelos ----------------
    def capa(self, p):
        self.foto(p["foto"], (0, 0, self.w, self.h))
        if p.get("esmaecer", True):
            self.curva = 0.9
            self.esmaecer(0, self.h * (0.46 if self.h <= self.w else 0.40), True, 0.97)
            self.esmaecer(self.h * 0.72, self.h, False, 0.97)
        x = self.mg + 60 * self.u
        y = self.mg
        self.logo(self.w - self.mg, self.mg + 40 * self.u, 78)
        if p.get("kicker"):
            self.texto(x, y, p["kicker"].upper(), self.f("fonte_texto", 32), self.tx, 9)
            y += 46 * self.u
        nome = p["titulo"].upper()
        fo = self.caber(nome, "fonte_titulo", 128, self.w * 0.56, 0, 1)
        nw = self.texto(x, y - fo.size * 0.10, nome, fo, tom(self.ds, 0.72))
        self.filete(x + nw + 30 * self.u, self.w - self.mg - 120 * self.u, y + fo.size * 0.55)
        y += fo.size * 1.14  # o título não encosta no que vem embaixo
        if p.get("local"):
            fo = self.caber(p["local"].upper(), "fonte_forte", 30, self.w - x - self.mg - 50 * self.u, 7, 1)
            self.icone("localizacao", x + 14 * self.u, y + fo.size * 0.5, 40 * self.u, self.ds)
            self.texto(x + 50 * self.u, y, p["local"].upper(), fo, self.tx, 7)
            y += fo.size * 1.55
        if p.get("frase"):
            fo = self.caber(p["frase"], "fonte_italico", 70, self.w - 2 * self.mg, 0, 1)
            self.texto(self.w / 2, y, p["frase"], fo, self.tx, 0, "centro")
            y += fo.size * 1.2
        if p.get("selo"):
            fo = self.f("fonte_titulo", 34)
            self.selo(p["selo"], y + fo.size * 0.6, largura_max=self.w * 0.62)
        itens = p.get("itens", [])[:6]
        y_ic = self.h - 165 * self.u
        if p.get("preco"):
            ph, pw = 140 * self.u, self.w * 0.54
            py, px = y_ic - 55 * self.u - ph, (self.w - self.w * 0.54) / 2
            self.d.rounded_rectangle([px, py, px + pw, py + ph], radius=36 * self.u, fill=self.esc,
                                     outline=tom(self.ds, 1.1), width=max(1, int(2 * self.u)))
            self.texto(self.w / 2, py + 16 * self.u, p.get("preco_rotulo", "VALOR"),
                       self.f("fonte_texto", 28), self.fundo, 9, "centro")
            fo = self.caber(p["preco"], "fonte_numero", 92, pw - 60 * self.u, 0, 1)
            self.texto(self.w / 2, py + 40 * self.u, p["preco"], fo, self.fundo, 0, "centro")
            self.filete(self.mg - 20 * self.u, px - 30 * self.u, py + ph * 0.6)
            self.filete(px + pw + 30 * self.u, self.w - self.mg + 20 * self.u, py + ph * 0.6)
        if itens:
            self.linha_icones(itens, y_ic, self.h - 35 * self.u, 56, 21, x0=self.mg - 10 * self.u,
                              x1=self.w - self.mg + 10 * self.u)

    def destaque(self, p):
        self.foto(p["foto"], (0, 0, self.w, self.h))
        if p.get("esmaecer", True):
            self.curva = 0.75
            self.esmaecer(0, self.h * 0.19, True, 0.95)
            self.esmaecer(self.h * (0.50 if self.h <= self.w else 0.56), self.h, False, 0.98)
        x, y = self.mg + 25 * self.u, self.mg - 20 * self.u
        if p.get("kicker"):
            self.texto(x, y, p["kicker"].upper(), self.f("fonte_texto", 21), self.tx, 7)
        fo = self.f("fonte_titulo", 80)
        nw = self.texto(x, y + 14 * self.u, p["titulo"].upper(), fo, tom(self.ds, 0.72))
        self.filete(x + nw + 28 * self.u, self.w - self.mg - 200 * self.u, y + 80 * self.u)
        self.logo(self.w - self.mg, self.mg + 25 * self.u, 78)
        sel_y = self.h - 64 * self.u
        y_ic = sel_y - 85 * self.u - 140 * self.u
        if p.get("frase"):
            fo = self.caber(p["frase"], "fonte_italico", 92, self.w - 2 * self.mg, 0, 1)
            self.texto(self.w / 2, y_ic - fo.size * 1.3, p["frase"], fo, self.tx, 0, "centro")
        itens = p.get("itens", [])[:3]
        if itens:
            self.linha_icones(itens, y_ic, y_ic + 130 * self.u, 88, 28, x0=self.w * 0.10, x1=self.w * 0.90)
        if p.get("selo"):
            self.selo(p["selo"], sel_y, largura_max=self.w * 0.74)

    def foto_icones(self, p):
        yb = self.h * 0.61
        self.foto(p["foto"], (0, 0, self.w, yb))
        y = yb + 95 * self.u
        self.filete(self.mg, self.w - self.mg, y)
        y_logo = self.h - 70 * self.u
        self.linha_icones(p.get("itens", [])[:5], y + 42 * self.u, y_logo - 80 * self.u, 96, 31)
        self.logo_entre_filetes(y_logo)

    def dividido(self, p):
        xs = self.w * 0.525
        sel_y = self.h - 64 * self.u
        self.foto(p["foto"], (0, 0, xs, sel_y - 42 * self.u))
        x0, x1 = xs + 40 * self.u, self.w - self.mg + 15 * self.u
        lw = x1 - x0
        y = self.mg - 18 * self.u
        if p.get("kicker"):
            fo = self.caber(p["kicker"].upper(), "fonte_texto", 25, lw, 5, 1)
            self.texto(x0, y, p["kicker"].upper(), fo, self.tx, 5, "centro", lw)
            y += 62 * self.u
        y = self.bloco(x0, y, p["titulo"], self.f("fonte_italico", 64), self.tx, lw, 0, 1.02, "centro")
        y += 26 * self.u
        self.filete(x0, x1, y)
        itens = p.get("itens", [])[:6]
        linhas = (len(itens) + 1) // 2
        fim = sel_y - 60 * self.u
        ah = (fim - y) / max(linhas, 1)
        cw = lw / 2
        for i, it in enumerate(itens):
            c, r = i % 2, i // 2
            cx = x0 + cw * (c + 0.5)
            ic = min(68 * self.u, ah * 0.33)
            yy = y + r * ah + 18 * self.u
            self.icone(it.get("icone"), cx, yy + ic / 2, ic)
            yy += ic + 6 * self.u
            if it.get("numero"):
                self.texto(cx, yy, str(it["numero"]), self.f("fonte_forte", 32), self.tx, 0, "centro")
                yy += 34 * self.u
            fo = self.caber(it["titulo"].upper(), "fonte_forte", 24, cw - 16 * self.u, 1, 2)
            yy = self.bloco(cx - cw / 2 + 8 * self.u, yy, it["titulo"].upper(), fo, self.tx,
                            cw - 16 * self.u, 1, 1.12, "centro")
            if it.get("sub"):
                self.bloco(cx - cw / 2 + 8 * self.u, yy + 2 * self.u, it["sub"], self.f("fonte_texto", 22),
                           self.tx, cw - 16 * self.u, 0, 1.18, "centro")
            if c == 1:
                self.vline(x0 + cw, y + r * ah + 18 * self.u, y + (r + 1) * ah - 18 * self.u)
            if r < linhas - 1:
                self.filete(x0 + c * cw + (0 if c == 0 else 18 * self.u),
                            x0 + (c + 1) * cw - (18 * self.u if c == 0 else 0),
                            y + (r + 1) * ah, tom(self.ds, 1.2), 1.2)
        if p.get("selo"):
            self.selo(p["selo"], sel_y, True, self.w * 0.70, True, 40)

    def grade(self, p):
        x0, x1 = self.mg + 25 * self.u, self.w - self.mg - 25 * self.u
        y = self.mg - 10 * self.u
        y = self.bloco(x0, y, p["titulo"], self.f("fonte_italico", 78), self.tx, x1 - x0, 0, 1.0, "centro")
        y += 22 * self.u
        self.filete(x0, x1, y)
        sel_y = self.h - 80 * self.u
        fim = sel_y - 75 * self.u
        itens = p.get("itens", [])[:12]
        col = 4 if len(itens) > 9 else 3
        linhas = (len(itens) + col - 1) // col
        ah = (fim - y) / linhas
        cw = (x1 - x0) / col
        for i, it in enumerate(itens):
            c, r = i % col, i // col
            cx = x0 + cw * (c + 0.5)
            ic = min(104 * self.u, ah * 0.46)
            yy = y + r * ah + ah * 0.13
            self.icone(it.get("icone"), cx, yy + ic / 2, ic)
            fo = self.caber(it["titulo"].upper(), "fonte_texto", 28, cw - 14 * self.u, 3, 2)
            self.bloco(cx - cw / 2 + 7 * self.u, yy + ic + 18 * self.u, it["titulo"].upper(), fo, self.tx,
                       cw - 14 * self.u, 3, 1.15, "centro")
            if c:
                self.vline(x0 + cw * c, y + r * ah + ah * 0.12, y + (r + 1) * ah - ah * 0.12)
            if r and c == 0:
                self.filete(x0 - 15 * self.u, x1 + 15 * self.u, y + r * ah, tom(self.ds, 1.25), 1.2)
        self.filete(x0, x1, fim)
        if p.get("selo"):
            self.selo(p["selo"], sel_y, True, self.w * 0.70, True, 46)

    def colagem(self, p):
        fotos = p["fotos"][:3]
        yb = self.h * 0.715
        g = 14 * self.u
        xs = self.w * 0.608
        self.foto(fotos[0], (0, 0, xs, yb))
        if len(fotos) > 1:
            meio = yb / 2
            self.foto(fotos[1], (xs + g, 0, self.w, meio - g / 2))
            self.foto(fotos[-1], (xs + g, meio + g / 2, self.w, yb))
        sel_y = self.h - 66 * self.u
        itens = p.get("itens", [])[:3]
        y0 = yb + 32 * self.u
        if itens:
            lc = (self.w - 2 * self.mg) / len(itens)
            for i, it in enumerate(itens):
                cx = self.mg + lc * (i + 0.5)
                self.icone(it.get("icone"), cx, y0 + 30 * self.u, 66 * self.u)
                yy = y0 + 72 * self.u
                grande = bool(it.get("sub"))
                fo = self.caber(it["titulo"].upper(), "fonte_texto", 40 if grande else 25,
                                lc - 28 * self.u, 4, 1 if grande else 3)
                yy = self.bloco(cx - lc / 2 + 14 * self.u, yy, it["titulo"].upper(), fo, self.tx,
                                lc - 28 * self.u, 4, 1.2, "centro")
                if grande:
                    self.bloco(cx - lc / 2 + 14 * self.u, yy, it["sub"].upper(), self.f("fonte_texto", 23),
                               self.tx, lc - 28 * self.u, 4, 1.25, "centro")
                if i:
                    self.vline(self.mg + lc * i, y0 + 40 * self.u, sel_y - 75 * self.u)
        if p.get("selo"):
            self.selo(p["selo"], sel_y, True, self.w * 0.70, True, 46)

    def galeria(self, p):
        fotos = p["fotos"][:6]
        n = len(fotos)
        g = 10 * self.u
        com_logo = self.m.get("com_logo") and p.get("logo", True)
        base = self.h - (110 * self.u if com_logo else 0)
        vert = self.h > self.w
        linhas = {1: [[0]], 2: [[0, 1]], 3: [[0], [1, 2]], 4: [[0, 1], [2, 3]], 5: [[0, 1], [2, 3, 4]],
                  6: [[0, 1], [2, 3], [4, 5]] if vert else [[0, 1, 2], [3, 4, 5]]}[n]
        alt = (base - g * (len(linhas) + 1)) / len(linhas)
        y = g
        for lin in linhas:
            lw = (self.w - g * (len(lin) + 1)) / len(lin)
            x = g
            for i in lin:
                self.foto(fotos[i], (x, y, x + lw, y + alt))
                x += lw + g
            y += alt + g
        if com_logo:
            self.logo_entre_filetes(self.h - 55 * self.u)

    def fechamento(self, p):
        yb = self.h * (0.30 if self.h <= self.w else 0.34)
        self.foto(p["foto"], (0, 0, self.w, yb + 10 * self.u))
        alt = int(self.h - yb)
        claro = tom(self.esc, 1.6)
        painel = Image.new("RGB", (self.w, alt), self.esc)
        dp = ImageDraw.Draw(painel)
        for i in range(alt):
            t = max(0, 1 - i / (alt * 0.55))
            dp.line([(0, i), (self.w, i)], fill=tuple(int(self.esc[k] + (claro[k] - self.esc[k]) * t) for k in range(3)))
        self.img.paste(painel, (0, int(yb)))
        self.sobre_foto[int(yb):, :] = False
        cl = rgb(self.m["claro_sobre_escuro"])
        ouro = self.ds_esc
        self.filete(0, self.w, yb, ouro, 2.5)
        # distribui os blocos no painel
        blocos = []
        if p.get("kicker"):
            blocos.append(("kicker", 40))
        blocos.append(("titulo", 102))
        if p.get("sub"):
            blocos.append(("sub", 46))
        blocos.append(("fil", 24))
        if p.get("preco"):
            blocos.append(("preco", 138))
        if p.get("condicao"):
            blocos.append(("condicao", 86))
        if p.get("itens"):
            blocos += [("itens", 104)]
        blocos.append(("fil", 14))
        for _ in p.get("linhas", []):
            blocos.append(("linha", 64))
        if p.get("chamada"):
            blocos += [("fil", 24), ("chamada", 92)]
        if p.get("chamada_sub"):
            blocos.append(("chamada_sub", 40))
        total = sum(b[1] for b in blocos) * self.u
        disp = (self.h - 120 * self.u) - (yb + 22 * self.u)
        k = min(1.0, disp / total)
        y = yb + 22 * self.u + max(0, (disp - total) / 2)
        linhas = iter(p.get("linhas", []))
        for nome, alt_b in blocos:
            a = alt_b * self.u * k
            if nome == "kicker":
                fo = self.f("fonte_texto", max(28, 30 * k))
                w = self.texto(self.w / 2, y, p["kicker"].upper(), fo, ouro, 8, "centro")
                self.filete(self.mg + 90 * self.u, self.w / 2 - w / 2 - 24 * self.u, y + fo.size * 0.45, ouro)
                self.filete(self.w / 2 + w / 2 + 24 * self.u, self.w - self.mg - 90 * self.u, y + fo.size * 0.45, ouro)
            elif nome == "titulo":
                fo = self.caber(p["titulo"], "fonte_italico", 78 * k, self.w - 2 * self.mg, 0, 1)
                self.texto(self.w / 2, y, p["titulo"], fo, cl, 0, "centro")
            elif nome == "sub":
                self.texto(self.w / 2, y, p["sub"].upper(), self.f("fonte_texto", max(28, 30 * k)), cl, 6, "centro")
            elif nome == "fil":
                self.filete(self.mg + 30 * self.u, self.w - self.mg - 30 * self.u, y + a / 2, ouro, 1.4)
            elif nome == "preco":
                fo = self.caber(p["preco"], "fonte_numero", 118 * k, self.w - 2 * self.mg, 0, 1)
                self.texto(self.w / 2, y - 8 * self.u, p["preco"], fo, ouro, 0, "centro")
            elif nome == "condicao":
                fo = self.caber(p["condicao"], "fonte_italico", 62 * k, self.w - 2 * self.mg, 0, 1)
                self.texto(self.w / 2, y, p["condicao"], fo, cl, 0, "centro")
            elif nome == "itens":
                its = p["itens"][:3]
                lc = (self.w - 2 * self.mg) / len(its)
                for i, it in enumerate(its):
                    cx = self.mg + lc * (i + 0.5)
                    fo = self.caber(it["titulo"].upper(), "fonte_texto", 32 * k, lc - 110 * self.u, 3, 1)
                    tw = self.larg(it["titulo"].upper(), fo, 3 * self.u)
                    ic = 74 * self.u * k
                    x = cx - (ic + 18 * self.u + tw) / 2
                    self.icone(it.get("icone"), x + ic / 2, y + a * 0.42, ic, ouro)
                    self.texto(x + ic + 18 * self.u, y + a * 0.42 - fo.size * 0.55, it["titulo"].upper(), fo, cl, 3)
                    if i:
                        self.vline(self.mg + lc * i, y + a * 0.05, y + a * 0.8, ouro)
            elif nome == "linha":
                ln = next(linhas)
                it = ln.startswith("_") and ln.endswith("_")
                fo = self.f("fonte_italico", 48 * k) if it else self.f("fonte_titulo", 36 * k)
                self.texto(self.w / 2, y, ln.strip("_"), fo, ouro if it else cl, 0, "centro")
            elif nome == "chamada":
                fo = self.f("fonte_italico", 66 * k)
                self.texto(self.w / 2, y, p["chamada"], fo, cl, 0, "centro")
            elif nome == "chamada_sub":
                self.texto(self.w / 2, y, p["chamada_sub"].upper(), self.f("fonte_texto", max(28, 30 * k)), ouro, 6, "centro")
            y += a
        self.logo_entre_filetes(self.h - 66 * self.u, cl, ouro)

    # ---------------- modelos v0.2 (auditoria 14/12) ----------------
    def scrim(self, y0, y1, de_cima=False, forca=0.62, cor=(0, 0, 0), cheio=1.0):
        """Sombra escura em degradê atrás do texto (não mexe no conteúdo da foto)."""
        alt = int(y1 - y0)
        mask = Image.new("L", (1, alt))
        for i in range(alt):
            t = i / max(alt - 1, 1)
            t = 1 - t if de_cima else t
            t = min(1.0, t / cheio)
            mask.putpixel((0, i), int(255 * forca * (t ** 0.8)))
        self.img.paste(Image.new("RGB", (self.w, alt), cor), (0, int(y0)), mask.resize((self.w, alt)))

    def pilula(self, cx, cy, txt, fo, fundo, cor, esp=0, pad=36):
        tw = self.larg(txt, fo, esp * self.u)
        h = fo.size * 1.7
        x0 = cx - tw / 2 - pad * self.u
        self.d.rounded_rectangle([x0, cy - h / 2, cx + tw / 2 + pad * self.u, cy + h / 2],
                                 radius=h / 2, fill=fundo)
        self.sobre_foto[max(0, int(cy - h / 2)):int(cy + h / 2), max(0, int(x0)):int(cx + tw / 2 + pad * self.u)] = False
        self.texto(cx, cy - fo.size * 0.58, txt, fo, cor, esp, "centro")
        return x0

    def capa_gancho(self, p):
        self.foto(p["foto"], (0, 0, self.w, self.h))
        cl = rgb(self.m["claro_sobre_escuro"])
        x = 72 * self.u
        lw = self.w - 2 * x
        fo = self.caber(p["frase"], "fonte_titulo_forte", 104, lw, 0, 3)
        linhas = self.quebrar(p["frase"], fo, lw)
        alto = len(linhas) * fo.size * 1.08 + (52 * self.u if p.get("kicker") else 0)
        if p.get("texto") == "topo":  # foto com céu ou teto em cima e o assunto embaixo
            y = 170 * self.u + (52 * self.u if p.get("kicker") else 0)
            fim = 170 * self.u + alto
            self.scrim(0, fim + 300 * self.u, True, p.get("sombra", 0.86),
                       cheio=min(1.0, 340 * self.u / (fim + 300 * self.u)))
            self.scrim(self.h * 0.80, self.h, False, 0.45)
        else:
            y = self.h - 250 * self.u - len(linhas) * fo.size * 1.08
            topo_txt = y - (52 * self.u if p.get("kicker") else 0)
            # a sombra começa bem acima do primeiro texto, para nenhuma letra ficar sobre foto clara
            y0s = min(self.h * 0.38, topo_txt - 280 * self.u)
            self.scrim(y0s, self.h, False, p.get("sombra", 0.86), cheio=min(1.0, (topo_txt - y0s + 40 * self.u) / (self.h - y0s)))
            self.scrim(0, self.h * 0.16, True, 0.35)
        self.logo(self.w - self.mg, self.mg + 25 * self.u, 62, "dir", cl)
        if p.get("kicker"):
            self.texto(x, y - 52 * self.u, p["kicker"].upper(), self.f("fonte_forte", 28), cl, 6)
        for l in linhas:
            self.texto(x, y, l, fo, cl)
            y += fo.size * 1.08
        if p.get("chip"):
            fo2 = self.f("fonte_forte", 44)
            tw = self.larg(p["chip"], fo2, 2 * self.u)
            self.pilula(x + tw / 2 + 36 * self.u, self.h - 175 * self.u, p["chip"], fo2, self.ds, cl, 2)

    def foto_frase(self, p):
        self.foto(p["foto"], (0, 0, self.w, self.h))
        cl = rgb(self.m["claro_sobre_escuro"])
        if p.get("faixa", False):
            fh = self.h * 0.24
            self.d.rectangle([0, self.h - fh, self.w, self.h], fill=self.fundo)
            fo = self.caber(p["frase"], "fonte_titulo_forte", 70, self.w - 2 * self.mg - 40 * self.u, 0, 2)
            ls = self.quebrar(p["frase"], fo, self.w - 2 * self.mg)
            y = self.h - fh / 2 - len(ls) * fo.size * 1.05 / 2
            for l in ls:
                self.texto(self.w / 2, y, l, fo, self.tx, 0, "centro")
                y += fo.size * 1.05
        else:
            fo = self.caber(p["frase"], "fonte_titulo_forte", 88, self.w - 2 * 72 * self.u, 0, 3)
            ls = self.quebrar(p["frase"], fo, self.w - 2 * 72 * self.u)
            if p.get("texto") == "topo":
                y = 150 * self.u
                fim = y + len(ls) * fo.size * 1.1 + (60 * self.u if p.get("sub") else 0)
                self.scrim(0, fim + 300 * self.u, True, 0.82, cheio=min(1.0, 340 * self.u / (fim + 300 * self.u)))
            else:
                self.scrim(self.h * 0.45, self.h, False, 0.80)
                y = self.h - 170 * self.u - len(ls) * fo.size * 1.1
            for l in ls:
                self.texto(72 * self.u, y, l, fo, cl)
                y += fo.size * 1.1
            if p.get("sub"):
                self.texto(72 * self.u, y + 30 * self.u, p["sub"].upper(), self.f("fonte_forte", 28), cl, 5)
        self.logo(self.w - self.mg, self.mg + 25 * self.u, 56, "dir", cl if not p.get("faixa") else None)

    def numero_grande(self, p):
        yb = self.h * 0.52
        self.foto(p["foto"], (0, 0, self.w, yb))
        x = 72 * self.u
        lw = self.w - 2 * x
        fo = self.caber(str(p["numero"]), "fonte_numero", 360, lw, 0, 1)
        topo_num = yb + 20 * self.u - self.d.textbbox((0, 0), str(p["numero"]), font=fo, **FEAT)[1]
        self.texto(x, topo_num, str(p["numero"]), fo, self.ds)
        y = topo_num + self.d.textbbox((0, 0), str(p["numero"]), font=fo, **FEAT)[3] + 24 * self.u
        self.texto(x, y, p["rotulo"].upper(), self.caber(p["rotulo"].upper(), "fonte_forte", 50, lw, 6, 1), self.tx, 6)
        y += 85 * self.u
        if p.get("frase"):
            self.bloco(x, y, p["frase"], self.caber(p["frase"], "fonte_italico", 58, lw, 0, 3), self.tx, lw, 0, 1.12)
        self.logo(self.w - self.mg, self.h - 70 * self.u, 52)

    def pergunta(self, p):
        yb = self.h * 0.50
        x = 72 * self.u
        lw = self.w - 2 * x
        fq = self.caber(p["pergunta"].upper(), "fonte_forte", 40, lw, 4, 1)
        fo = self.caber(p["resposta"], "fonte_titulo_forte", 96, lw, 0, 3)
        nl = len(self.quebrar(p["resposta"], fo, lw))
        total = fq.size + 50 * self.u + nl * fo.size * 1.04
        y = (yb - total) / 2 + 20 * self.u
        self.texto(x, y, p["pergunta"].upper(), fq, self.ds, 4)
        y += fq.size + 50 * self.u
        self.bloco(x, y, p["resposta"], fo, self.tx, lw, 0, 1.04)
        self.foto(p["foto"], (0, self.h - (self.h - yb), self.w, self.h))

    def para_quem(self, p):
        x = 80 * self.u
        lw = self.w - 2 * x
        topo = 0
        if p.get("foto"):
            topo = self.h * 0.34
            self.foto(p["foto"], (0, 0, self.w, topo))
        fo_t = self.f("fonte_italico", 96)
        itens = p["itens"]
        fo_i = min((self.caber(it, "fonte_titulo", 64, lw - 120 * self.u, 0, 2) for it in itens), key=lambda f: f.size)
        alt_itens = sum(len(self.quebrar(it, fo_i, lw - 120 * self.u)) * fo_i.size * 1.08 for it in itens)
        gap = 60 * self.u
        total = fo_t.size * 1.1 + 40 * self.u + alt_itens + gap * (len(itens) - 1)
        y = topo + (self.h - 120 * self.u - topo - total) / 2
        self.texto(x, y, p["titulo"], fo_t, self.tx)
        y += fo_t.size * 1.1
        self.filete(x, self.w - x, y)
        y += 40 * self.u
        for it in itens:
            self.icone("check", x + 34 * self.u, y + fo_i.size * 0.62, 66 * self.u, self.ds)
            y = self.bloco(x + 110 * self.u, y, it, fo_i, self.tx, lw - 120 * self.u, 0, 1.08) + gap
        self.logo(self.w - self.mg, self.h - 70 * self.u, 52)

    def fechamento_lead(self, p):
        self.img.paste(Image.new("RGB", (self.w, self.h), self.esc))
        if p.get("foto"):
            self.foto(p["foto"], (0, 0, self.w, self.h * 0.30))
            self.filete(0, self.w, self.h * 0.30, self.ds_esc, 2.5)
        cl = rgb(self.m["claro_sobre_escuro"])
        ouro = self.ds_esc
        topo = self.h * 0.30 if p.get("foto") else 0
        y = topo + (self.h - 140 * self.u - topo - 600 * self.u) / 2
        if p.get("kicker"):
            self.texto(self.w / 2, y, p["kicker"].upper(), self.f("fonte_texto", 32), ouro, 8, "centro")
            y += 70 * self.u
        fo = self.caber(p["preco"], "fonte_numero", 150, self.w - 2 * self.mg, 0, 1)
        self.texto(self.w / 2, y, p["preco"], fo, ouro, 0, "centro")
        y += fo.size * 1.22 + 26 * self.u  # respiro entre o preço e a condição
        if p.get("condicao"):
            fo = self.caber(p["condicao"], "fonte_italico", 66, self.w - 2 * self.mg, 0, 1)
            self.texto(self.w / 2, y, p["condicao"], fo, cl, 0, "centro")
            y += max(fo.size * 1.7, 104 * self.u)
        if p.get("cta"):  # carrossel de perfil; no anúncio o botão do Meta já é a chamada
            fo = self.caber(p["cta"], "fonte_forte", 50, self.w * 0.78, 2, 1)
            self.pilula(self.w / 2, y + fo.size * 0.9, p["cta"], fo, self.ds, cl, 2, 44)
            y += fo.size * 2.6
        if p.get("cta_sub"):
            self.bloco(self.mg, y, p["cta_sub"], self.f("fonte_texto", 34), cl, self.w - 2 * self.mg, 1, 1.25, "centro")
        self.logo_entre_filetes(self.h - 70 * self.u, cl, ouro)

    def capa_quiz(self, p):
        """Capa de topo de funil: pergunta que qualquer pessoa quer responder + opções."""
        self.foto(p["foto"], (0, 0, self.w, self.h))
        self.scrim(0, self.h * 0.30, True, 0.55)
        self.scrim(self.h * 0.30, self.h, False, p.get("sombra", 0.88))
        cl = rgb(self.m["claro_sobre_escuro"])
        self.logo(self.w - self.mg, self.mg + 25 * self.u, 56, "dir", cl)
        x = 72 * self.u
        lw = self.w - 2 * x
        if p.get("kicker"):
            fk = self.f("fonte_forte", 30)
            x0 = x
            tw = self.larg(p["kicker"].upper(), fk, 6 * self.u)
            self.pilula(x0 + tw / 2 + 30 * self.u, self.h * 0.40, p["kicker"].upper(), fk, self.ds, cl, 6, 30)
        fo = self.caber(p["frase"], "fonte_titulo_forte", 112, lw, 0, 3)
        ls = self.quebrar(p["frase"], fo, lw)
        y = self.h * 0.40 + 60 * self.u
        for l in ls:
            self.texto(x, y, l, fo, cl)
            y += fo.size * 1.08
        ops = p.get("opcoes", [])
        if ops:
            y += 40 * self.u
            n = len(ops)
            gap = 22 * self.u
            cw = (lw - gap * (n - 1)) / n
            ch = 112 * self.u
            fl = self.f("fonte_forte", 30)
            fv = self.caber(max(ops, key=len).split(" ", 1)[-1], "fonte_numero", 58, cw - 30 * self.u, 0, 1)
            for i, o in enumerate(ops):
                letra, valor = (o.split(" ", 1) + [""])[:2]
                cx0 = x + i * (cw + gap)
                self.d.rounded_rectangle([cx0, y, cx0 + cw, y + ch], radius=18 * self.u,
                                         outline=cl, width=max(2, int(3 * self.u)))
                self.texto(cx0 + cw / 2, y + 12 * self.u, letra, fl, self.ds_esc, 3, "centro")
                self.texto(cx0 + cw / 2, y + 40 * self.u, valor, fv, cl, 0, "centro")
            y += ch
        if p.get("rodape"):
            self.texto(x, self.h - 92 * self.u, p["rodape"], self.f("fonte_texto", 30), cl, 1)

    def pista(self, p):
        """numero-grande com etiqueta de pista (carrossel de jogo)."""
        self.numero_grande(p)
        if p.get("etiqueta"):
            fo = self.f("fonte_forte", 28)
            tw = self.larg(p["etiqueta"].upper(), fo, 5 * self.u)
            cl = rgb(self.m["claro_sobre_escuro"])
            self.pilula(self.w - self.mg - tw / 2 - 30 * self.u, self.mg + 20 * self.u,
                        p["etiqueta"].upper(), fo, self.ds, cl, 5, 30)

    def revelacao(self, p):
        """Resposta do jogo + ficha com os 6 dados obrigatórios."""
        x = 72 * self.u
        lw = self.w - 2 * x
        y = 70 * self.u
        if p.get("kicker"):
            self.texto(self.w / 2, y, p["kicker"].upper(), self.f("fonte_forte", 32), tom(self.ds, 0.72), 8, "centro")
            y += 64 * self.u
        fo = self.caber(p["preco"], "fonte_numero", 170, lw, 0, 1)
        self.texto(self.w / 2, y, p["preco"], fo, self.tx, 0, "centro")
        y += fo.size * 1.22  # Manrope (padrão eXp) ocupa mais altura que a Garamond
        if p.get("frase"):
            fi = self.f("fonte_italico", 54)
            y = self.bloco(x, y, p["frase"], fi, self.tx, lw, 0, 1.1, "centro") + 26 * self.u
        self.filete(x, self.w - x, y)
        y += 34 * self.u
        itens = p.get("ficha", [])
        cols = 2
        rows = (len(itens) + 1) // cols
        lim = self.h - 150 * self.u
        rh = (lim - y) / max(rows, 1)
        cw = lw / cols
        ic = min(100 * self.u, rh * 0.6)
        for i, it in enumerate(itens):
            r, c = divmod(i, cols)
            cx0 = x + c * cw
            cy = y + r * rh + rh / 2
            self.icone(it.get("icone"), cx0 + ic / 2 + 4 * self.u, cy, ic, self.ds)
            tx0 = cx0 + ic + 28 * self.u
            tw = cw - ic - 40 * self.u
            pend = it.get("pendente")
            ft = self.caber(it["titulo"], "fonte_forte", 46, tw, 0, 2)
            ls = self.quebrar(it["titulo"], ft, tw)
            fs = self.f("fonte_texto", 30)
            sub = it.get("sub", "")
            ls2 = self.quebrar(sub.upper(), fs, tw, 2 * self.u) if sub else []
            tot = len(ls) * ft.size * 1.12 + (len(ls2) * fs.size * 1.3 + 6 * self.u if ls2 else 0)
            yy = cy - tot / 2
            cor = rgb("#B23A2E") if pend else self.tx
            for l in ls:
                self.texto(tx0, yy, l, ft, cor)
                yy += ft.size * 1.12
            yy += 6 * self.u
            for l in ls2:
                self.texto(tx0, yy, l, fs, cor, 2)
                yy += fs.size * 1.3
        self.logo_entre_filetes(self.h - 70 * self.u)

    def extras(self, p, i, n, claro=False):
        """Contador e seta sempre numa pílula escura: ficam legíveis sobre qualquer foto."""
        cl = rgb(self.m["claro_sobre_escuro"])
        fundo = self.esc
        if p.get("contador"):
            fo = self.f("fonte_forte", 28)
            txt = f"{i}/{n}"
            tw = self.larg(txt, fo, 2 * self.u)
            self.pilula(self.mg + tw / 2 + 22 * self.u, self.mg + 14 * self.u, txt, fo, fundo, cl, 2, 22)
        if p.get("seta"):
            fo = self.f("fonte_forte", 28)
            txt = "ARRASTE"
            tw = self.larg(txt, fo, 4 * self.u)
            L = 56 * self.u
            larg_total = tw + 18 * self.u + L
            xd = self.w - self.mg
            ya = self.h - 80 * self.u
            h = fo.size * 1.7
            self.d.rounded_rectangle([xd - larg_total - 30 * self.u, ya - h / 2, xd + 8 * self.u, ya + h / 2],
                                     radius=h / 2, fill=fundo)
            xa = xd - 14 * self.u
            self.d.line([(xa - L, ya), (xa, ya)], fill=cl, width=max(2, int(3 * self.u)))
            self.d.line([(xa - 16 * self.u, ya - 12 * self.u), (xa, ya), (xa - 16 * self.u, ya + 12 * self.u)],
                        fill=cl, width=max(2, int(3 * self.u)), joint="curve")
            self.texto(xa - L - 18 * self.u, ya - fo.size * 0.6, txt, fo, cl, 4, "dir")


def conferir_acentos(marca):
    """Trava fonte que desenha acento deslocado (aconteceu com a Cormorant: ê e í tortos)."""
    ruins = []
    for chave, nome in marca.items():
        if not chave.startswith("fonte_") or not nome:
            continue
        fo = abrir_fonte(caminho_fonte(nome), 120, chave)
        d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
        # palavra com acento x mesma palavra sem acento: o acento tem que cair sobre a sua letra
        for com, sem, k in (("Perequê", "Pereque", 6), ("Itajaí", "Itajaı", 5), ("você", "voce", 3),
                            ("mão", "mao", 1)):
            ims = []
            for t in (com, sem):
                im = Image.new("L", (1400, 320), 0)
                ImageDraw.Draw(im).text((40, 80), t, font=fo, fill=255, **FEAT)
                ims.append(np.asarray(im) > 100)
            dif = ims[0] & ~ims[1]
            if not dif.any():
                continue
            x0 = 40 + d0.textlength(sem[:k], font=fo, **FEAT)
            x1 = 40 + d0.textlength(sem[:k + 1], font=fo, **FEAT)
            cols = np.where(dif.any(axis=0))[0]
            folga = 0.25 * (x1 - x0)
            dentro = ((cols >= x0 - folga) & (cols <= x1 + folga)).mean()
            if dentro < 0.8:
                ruins.append(f"{nome} desenha o acento de \"{com}\" fora do lugar")
                break
    return sorted(set(ruins))


def folha(arquivos, destino, larg=360):
    ims = [Image.open(a).convert("RGB") for a in arquivos]
    if not ims:
        return
    h = int(larg * ims[0].height / ims[0].width)
    sheet = Image.new("RGB", (len(ims) * (larg + 12) + 12, h + 24), "white")
    for k, im in enumerate(ims):
        sheet.paste(im.resize((larg, h), Image.LANCZOS), (12 + k * (larg + 12), 12))
    sheet.save(destino, quality=86)


def montar(plano_path):
    base = os.path.dirname(os.path.abspath(plano_path))
    with open(plano_path, encoding="utf-8") as fh:
        plano = json.load(fh)
    marca = dict(MARCA_PADRAO)
    marca.update({k: v for k, v in plano.get("marca", {}).items() if v is not None})
    ruins = conferir_acentos(marca)
    if ruins:
        sys.exit("TRAVA (fonte): " + "; ".join(ruins) + ". Troque a fonte na marca antes de gerar.")
    saida = os.path.join(base, plano.get("saida", "saida"))
    padrao = plano.get("formatos", ["4x5"])
    paginas = plano["paginas"]
    if len(paginas) > 10:
        print(f"AVISO: {len(paginas)} cards. O anúncio do Meta aceita no máximo 10.", file=sys.stderr)
    # capas extras (teste A/B do anúncio): entram como 01b, 01c...
    lista = [(i, f"{i:02d}", p) for i, p in enumerate(paginas, 1)]
    for k, p in enumerate(plano.get("capas_extras", [])):
        lista.append((1, f"01{'bcdefg'[k]}", p))
    feitos, travas, meta = {}, [], []
    for i, rot, p in lista:
        for fmt in p.get("formatos", padrao):
            w, h = TAMANHOS[fmt]
            pg = Pagina(marca, w, h, base)
            getattr(pg, p["modelo"].replace("-", "_"))(p)
            pg.extras(p, i, len(paginas))
            pasta = os.path.join(saida, fmt)
            os.makedirs(pasta, exist_ok=True)
            nome = f"{rot}-{p['modelo']}.png"
            if pg.problemas:
                os.makedirs(os.path.join(pasta, "_reprovado"), exist_ok=True)
                pg.img.save(os.path.join(pasta, "_reprovado", nome))
                for pr in dict.fromkeys(pg.problemas):
                    travas.append(f"card {rot} ({fmt}, {p['modelo']}): {pr}")
                continue
            pg.img.save(os.path.join(pasta, nome))
            feitos.setdefault(fmt, []).append(os.path.join(pasta, nome))
            print(f"{fmt}/{nome}")
        if p.get("titulo_meta"):
            meta.append({"card": rot, "titulo": p["titulo_meta"]})
    for fmt, arqs in feitos.items():
        folha(sorted(a for a in arqs), os.path.join(saida, fmt, "_folha.jpg"))
    if meta:
        with open(os.path.join(saida, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=1)
    if travas:
        print("\nTRAVA: estes cards NÃO saíram (estão em _reprovado/ só para olhar):", file=sys.stderr)
        for t in travas:
            print("  - " + t, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    montar(sys.argv[1])
