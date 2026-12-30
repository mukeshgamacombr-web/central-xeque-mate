#!/usr/bin/env python3
"""3 stories 1080x1920 da levantada de mão. Uso: stories.py plano.json saida/"""
import json, sys, os
import cobranding
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1920
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, "..", "fontes")

def font(n, bold=True):
    return ImageFont.truetype(os.path.join(F, "Manrope-%s.ttf" % ("Bold" if bold else "SemiBold")), n)

def linhas(d, texto, f, largura):
    out, atual = [], ""
    for p in texto.replace("R$ ", "R$\u00a0").replace(" mil", "\u00a0mil").split(" "):
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) <= largura:
            atual = t
        else:
            if atual: out.append(atual)
            atual = p
    return out + [atual]

def bloco(d, texto, y, tam, cor, largura=912, bold=True, x=84):
    f = font(tam, bold)
    ls = linhas(d, texto, f, largura)
    if any(d.textlength(l, font=f) > largura for l in ls):
        sys.exit("Texto não cabe: " + texto)
    for l in ls:
        d.text((x, y), l, font=f, fill=cor)
        y += int(tam * 1.22)
    return y

def altura(d, texto, tam, largura=912):
    return len(linhas(d, texto, font(tam), largura)) * int(tam * 1.22)

def foto(caminho, w, h):
    return ImageOps.fit(ImageOps.exif_transpose(Image.open(caminho)).convert("RGB"), (w, h), Image.LANCZOS)

def capa(caminho, escuro):
    """Foto cheia com degradê escuro na metade de baixo."""
    base = foto(caminho, W, H)
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        grad.putpixel((0, y), int(245 * min(1, max(0, (y - 620) / 620))))
    return Image.composite(Image.new("RGB", (W, H), escuro), base, grad.resize((W, H)))

def main():
    plano = json.load(open(sys.argv[1], encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    m = plano["marca"]
    escuro, destaque, claro = m["escuro"], m["destaque"], m.get("claro", "#FFFFFF")
    ims = plano["imoveis"]
    if len(ims) != 3:
        sys.exit("O plano precisa de 3 imóveis.")
    p = lambda i: os.path.join(base, ims[i]["foto"])
    meu = os.path.join(base, m["logo"]) if m.get("logo") else None

    def marca(t, y):
        """Só quando o corretor pede ("com_logo"): o logo dele junto com o da eXp."""
        if not m.get("com_logo"):
            return
        fundo = cobranding.fundo_de(t, (84, y, 400, y + 64))
        junto = cobranding.dupla(meu, 64, fundo, larg_max=600)
        t.paste(junto, (84, y), junto)

    # 1. pergunta
    t = capa(p(0), escuro); d = ImageDraw.Draw(t)
    y = 1560 - altura(d, plano["pergunta"], 96)
    d.rectangle((84, y - 46, 244, y - 34), fill=destaque)
    bloco(d, plano["pergunta"], y, 96, claro)
    marca(t, 270)
    t.save(os.path.join(saida, "story-1.png"))

    # 2. as 3 opções (zona segura: 250 em cima, 340 embaixo)
    t = Image.new("RGB", (W, H), escuro); d = ImageDraw.Draw(t)
    y = bloco(d, plano["titulo"], 230, 62, claro) + 30
    alt = 260 if m.get("com_logo") else 290   # com logo a foto encolhe para ele caber
    for i, im in enumerate(ims):
        t.paste(foto(p(i), 912, alt), (84, y))
        yy = bloco(d, im["preco"], y + alt + 16, 58, claro)
        yy = bloco(d, im["linha"], yy - 4, 36, claro, bold=False)
        d.rectangle((84, yy + 10, 164, yy + 16), fill=destaque)
        y = yy + 40
    marca(t, 1650)
    if y > (1650 if m.get("com_logo") else 1700):
        sys.exit("Os 3 imóveis não couberam: encurte o título e as linhas.")
    t.save(os.path.join(saida, "story-2.png"))

    # 3. pedido
    t = capa(p(2), escuro); d = ImageDraw.Draw(t)
    y = 1390 - altura(d, plano["pedido"], 82)
    y = bloco(d, plano["pedido"], y, 82, claro) + 48
    f = font(52)
    larg = int(d.textlength(plano["botao"], font=f)) + 120
    if larg > 912:
        sys.exit("Botão comprido demais.")
    d.rounded_rectangle((84, y, 84 + larg, y + 126), radius=63, fill=destaque)
    d.text((144, y + 30), plano["botao"], font=f, fill=claro)
    marca(t, 270)
    t.save(os.path.join(saida, "story-3.png"))
    print("3 stories em", saida)

if __name__ == "__main__":
    main()
