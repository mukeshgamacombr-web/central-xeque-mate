#!/usr/bin/env python3
"""Kit de entrada do corretor. Uso: python3 kit.py kit.json pasta_de_saida

Gera placa, cartão (frente e verso), foto de perfil, capa, assinatura e apresentação
de uma página, na marca do corretor. O texto que entra é o texto que sai.
Obrigatórios: nome, telefone (com DDD) e creci. "empresa" é "eXp Realty" se não vier.
"""
import json
import os
import re
import sys

import cobranding
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fontes")


def conferir_telefone(tel):
    """Telefone errado numa placa custa caro: confere DDD e quantidade de dígitos."""
    n = re.sub(r"\D", "", str(tel))
    if len(n) in (12, 13) and n.startswith("55"):
        n = n[2:]
    if len(n) not in (10, 11):
        return f"telefone '{tel}' tem {len(n)} dígitos; precisa de DDD + 8 ou 9 (ex.: (16) 99000-0000)"
    if n[0] == "0" or n[1] == "0":
        return f"telefone '{tel}': o DDD {n[:2]} não existe"
    if len(n) == 11 and n[2] != "9":
        return f"telefone '{tel}': celular com 9 dígitos começa com 9"
    return None


def contraste(a, b):
    def lum(cor):
        c = [v / 255 for v in ImageColor.getrgb(cor)[:3]]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    a, b = lum(a), lum(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


class Kit:
    def __init__(self, d, saida):
        self.d, self.saida = d, saida
        m = d.get("marca", {})
        self.empresa = d.get("empresa") or "eXp Realty"
        self.registro = f"{self.empresa} · CRECI {d['creci']}"
        self.escuro = m.get("escuro", "#0C0F24")
        self.destaque = m.get("destaque", "#506CAA")
        self.fundo = m.get("fundo", "#FFFFFF")
        self.texto = m.get("texto", "#0C0F24")
        self.claro = m.get("claro_sobre_escuro", "#FFFFFF")
        self.forte = m.get("fonte_forte_arquivo", os.path.join(FONTES, "Manrope-Bold.ttf"))
        self.fina = m.get("fonte_texto_arquivo", os.path.join(FONTES, "Manrope-SemiBold.ttf"))

    def fonte(self, tam, forte=True):
        fo = ImageFont.truetype(self.forte if forte else self.fina, tam)
        try:
            eixos = fo.get_variation_axes()
        except OSError:  # fonte comum, sem eixos
            return fo
        # fonte variável abre no peso mais fino: fixa 700 no título e 500 no texto
        valores = []
        for e in eixos:
            nome = e["name"].decode() if isinstance(e["name"], bytes) else str(e["name"])
            v = (700 if forte else 500) if nome.lower() in ("weight", "wght") else e["default"]
            valores.append(max(e["minimum"], min(e["maximum"], v)))
        fo.set_variation_by_axes(valores)
        return fo

    def linhas(self, dr, texto, f, largura):
        out, atual = [], ""
        for p in str(texto).split():
            t = (atual + " " + p).strip()
            if dr.textlength(t, font=f) <= largura or not atual:
                atual = t
            else:
                out.append(atual)
                atual = p
        return out + [atual] if atual else out

    def escrever(self, dr, x, y, texto, tam, cor, largura, forte=True, max_linhas=2):
        """Reduz a letra até caber em max_linhas. Devolve o y logo abaixo."""
        if not texto:
            return y
        while True:
            f = self.fonte(tam, forte)
            ls = self.linhas(dr, texto, f, largura)
            if (len(ls) <= max_linhas and all(dr.textlength(l, font=f) <= largura for l in ls)) or tam <= 12:
                break
            tam = int(tam * 0.93)
        for l in ls:
            dr.text((x, y), l, font=f, fill=cor)
            y += int(tam * 1.25)
        return y

    def imagem(self, chave, caixa):
        p = self.d.get(chave)
        if not p or not os.path.exists(p):
            return None
        return ImageOps.contain(ImageOps.exif_transpose(Image.open(p)).convert("RGBA"), caixa)

    def marca(self, img, direita, meio, alt, fundo, chave="logo"):
        """Logo do corretor junto com o da eXp (co-branding), alinhado pela direita."""
        caminho = self.d.get(chave)
        junto = cobranding.dupla(caminho if caminho and os.path.exists(caminho) else None, alt, fundo, larg_max=img.width * 0.45)
        img.paste(junto, (int(direita - junto.width), int(meio - junto.height / 2)), junto)
        return junto.width

    def salvar(self, img, nome, dpi=None):
        caminho = os.path.join(self.saida, nome)
        img.save(caminho, **({"dpi": (dpi, dpi)} if dpi else {}))
        print(caminho)

    def nova(self, w, h, cor):
        img = Image.new("RGB", (w, h), cor)
        return img, ImageDraw.Draw(img)

    def placa(self):
        img, dr = self.nova(3200, 2400, self.escuro)
        self.escrever(dr, 200, 130, "VENDE", 520, self.claro, 2800, max_linhas=1)
        self.escrever(dr, 200, 850, self.d["telefone"], 330, self.claro, 2800, max_linhas=1)
        # faixa na cor da marca: é o que faz a placa ser reconhecida de longe
        dr.rectangle((0, 1500, 3200, 2400), fill=self.destaque)
        sobre = max((self.claro, self.escuro), key=lambda c: contraste(c, self.destaque))
        usado = self.marca(img, 3000, 1950, 280, self.destaque, "logo_claro" if sobre == self.claro else "logo")
        largura = 2800 - usado - 120
        self.escrever(dr, 200, 1700, self.d["nome"], 210, sobre, largura, max_linhas=1)
        self.escrever(dr, 200, 2050, self.registro, 120, sobre, largura, False, 1)
        self.salvar(img, "placa-80x60.png", 102)

    def cartao(self):
        img, dr = self.nova(1122, 697, self.escuro)  # 9 x 5 cm + 3 mm de sangria, 300 dpi
        logo = self.d.get("logo_claro")
        if logo and os.path.exists(logo):
            junto = cobranding.dupla(logo, 150, self.escuro, larg_max=900)
            img.paste(junto, ((1122 - junto.width) // 2, (697 - junto.height) // 2), junto)
        else:
            self.marca(img, 1032, 590, 90, self.escuro)
            tam = 80
            while dr.textlength(self.d["nome"], font=self.fonte(tam)) > 920 and tam > 30:
                tam -= 4
            dr.text((561, 348), self.d["nome"], font=self.fonte(tam), fill=self.claro, anchor="mm")
        self.salvar(img, "cartao-frente.png", 300)
        img, dr = self.nova(1122, 697, self.fundo)
        dr.rectangle((0, 0, 40, 697), fill=self.destaque)
        y = self.escrever(dr, 100, 90, self.d["nome"], 72, self.texto, 920)
        y = self.escrever(dr, 100, y + 8, self.d.get("frase", ""), 36, self.destaque, 920, False, 2)
        for t in [self.d["telefone"], self.d.get("email"), self.d.get("instagram"), self.registro]:
            y = self.escrever(dr, 100, max(y + 6, 340) if t == self.d["telefone"] else y + 6, t, 40, self.texto, 920, False, 1)
        self.marca(img, 1062, 100, 64, self.fundo)
        self.salvar(img, "cartao-verso.png", 300)

    def perfil(self):
        img, dr = self.nova(1080, 1080, self.escuro)
        foto = self.d.get("foto")
        if foto and os.path.exists(foto):
            f = ImageOps.fit(ImageOps.exif_transpose(Image.open(foto)).convert("RGB"), (980, 980), centering=(0.5, 0.35))
            mascara = Image.new("L", f.size, 0)
            ImageDraw.Draw(mascara).ellipse((0, 0, 980, 980), fill=255)
            dr.ellipse((30, 30, 1050, 1050), fill=self.destaque)
            img.paste(f, (50, 50), mascara)
        else:
            iniciais = "".join(p[0] for p in self.d["nome"].split()[:2]).upper()
            dr.text((540, 540), iniciais, font=self.fonte(400), fill=self.claro, anchor="mm")
        self.salvar(img, "perfil.png")

    def capa(self):
        img, dr = self.nova(1640, 624, self.escuro)
        dr.rectangle((0, 604, 1640, 624), fill=self.destaque)
        self.marca(img, 1560, 530, 70, self.escuro, "logo_claro")
        y = self.escrever(dr, 120, 150, self.d.get("frase", self.d["nome"]), 74, self.claro, 1400)
        self.escrever(dr, 120, y + 30, f"{self.d['nome']} · {self.d.get('regiao', '')}", 36, self.claro, 1400, False, 1)
        self.salvar(img, "capa.png")

    def assinatura(self):
        img, dr = self.nova(600, 200, self.fundo)
        dr.rectangle((0, 0, 10, 200), fill=self.destaque)
        y = self.escrever(dr, 34, 24, self.d["nome"], 34, self.texto, 540, True, 1)
        for t in [self.d.get("frase"), self.d["telefone"], self.registro]:
            y = self.escrever(dr, 34, y + 2, t, 20, self.texto, 540, False, 1)
        self.marca(img, 582, 165, 36, self.fundo)
        self.salvar(img, "assinatura.png")

    def apresentacao(self):
        img, dr = self.nova(1240, 1754, self.fundo)
        dr.rectangle((0, 0, 1240, 560), fill=self.escuro)
        y = self.escrever(dr, 90, 120, self.d["nome"], 80, self.claro, 700)
        self.escrever(dr, 90, y + 20, self.d.get("frase", ""), 40, self.claro, 700, False, 4)
        foto = self.imagem("foto", (340, 420))
        if foto:
            img.paste(foto, (1240 - 90 - foto.width, 90), foto)
        y = 640
        for bloco in self.d.get("apresentacao", [])[:4]:
            y = self.escrever(dr, 90, y, bloco["titulo"], 44, self.destaque, 1060, True, 1) + 6
            for item in bloco["itens"][:5]:
                y = self.escrever(dr, 90, y, "• " + item, 30, self.texto, 1060, False, 2)
            y += 36
        if y > 1620:
            sys.exit("apresentação: texto demais para uma página, encurte os blocos")
        self.escrever(dr, 90, 1650, f"{self.d['telefone']} · {self.d.get('instagram', '')} · {self.registro}", 30, self.texto, 1060, False, 1)
        self.marca(img, 1150, 490, 80, self.escuro, "logo_claro")
        self.salvar(img, "apresentacao-a4.png", 150)
        img.save(os.path.join(self.saida, "apresentacao-a4.pdf"), resolution=150)


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    for campo in ("nome", "telefone", "creci"):
        if not d.get(campo):
            sys.exit(f"falta '{campo}' no kit.json")
    erro = conferir_telefone(d["telefone"])
    if erro:
        sys.exit(erro)
    os.makedirs(sys.argv[2], exist_ok=True)
    k = Kit(d, sys.argv[2])
    for peca in d.get("pecas", ["placa", "cartao", "perfil", "capa", "assinatura", "apresentacao"]):
        getattr(k, peca)()


if __name__ == "__main__":
    main()
