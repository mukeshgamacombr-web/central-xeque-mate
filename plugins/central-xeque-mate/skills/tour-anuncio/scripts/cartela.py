#!/usr/bin/env python3
"""Desenha o texto de tela (PNG transparente 1080x1920).

Uso: python3 cartela.py SAIDA.png MODELO 'JSON'
Modelos e campos do JSON:
  pov     {"local","gancho":[linha1,linha2],"ficha","preco","creci"}
  ficha   {"local","preco","ficha","frase","creci"}
  rapido  {"titulo","caixa":[linha1,linha2],"creci"}
  meme    {"topo":[linha1,linha2,...],"creci"}       caixa branca no alto, letra preta
  rotulo  {"texto","creci"}                           palavra grande no meio (troca a cada plano)
  creci   {"creci"}                                   só a assinatura embaixo
  texto   {"linhas":[...],"fonte":"serif|sans|meme","tam":44,"y":760,"faixa":true,"creci"}
          texto livre centralizado. "meme" = letra branca grossa com contorno preto (cara de Reels).
Campos vazios são pulados. O CRECI vai sempre que vier.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, '..', 'fontes')
SER = os.path.join(F, 'LibreCaslonText-Regular.ttf')
SANS = os.path.join(F, 'Manrope-SemiBold.ttf')
SANSB = os.path.join(F, 'Manrope-Bold.ttf')
W, H = 1080, 1920

out, modelo, dados = sys.argv[1], sys.argv[2], json.loads(sys.argv[3] if len(sys.argv) > 3 else '{}')
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
solid = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(solid)  # sem sombra


def faixa(c, h, a):
    for y in range(c - h, c + h):
        k = 1 - abs((y - c) / h)
        bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(a * max(0, k) ** 0.8)))


def larg(t, f, track, dd=d):
    return sum(dd.textlength(c, font=f) for c in t) + track * (len(t) - 1) if track else dd.textlength(t, font=f)


def caber(t, fonte, tam, maxw=980, track=0):
    while tam > 20 and larg(t, ImageFont.truetype(fonte, tam), track) > maxw:
        tam -= 2
    return tam


def linha(t, fonte, tam, y, track=0, fill='white', dd=d, contorno=0):
    if not t:
        return
    tam = caber(t, fonte, tam, track=track)
    f = ImageFont.truetype(fonte, tam)
    x = (W - larg(t, f, track, dd)) / 2
    if contorno:
        dd.text((x, y), t, font=f, fill=fill, stroke_width=contorno, stroke_fill='black'); return
    if track:
        for c in t:
            dd.text((x, y), c, font=f, fill=fill); x += dd.textlength(c, font=f) + track
    else:
        dd.text((x, y), t, font=f, fill=fill)


g = dados.get
if modelo == 'pov':
    faixa(920, 250, 95)
    linha((g('local') or '').upper(), SANS, 30, 740, track=4)
    gl = g('gancho') or []
    for i, t in enumerate(gl[:2]):
        linha(t, SER, 62, 794 + i * 80)
    y = 794 + 80 * max(1, len(gl[:2])) + 16
    linha(g('ficha'), SER, 38, y)
    linha(g('preco'), SER, 54, y + 60)
elif modelo == 'ficha':
    faixa(900, 250, 95)
    linha((g('local') or '').upper(), SANS, 32, 730, track=4)
    linha(g('preco'), SER, 104, 780)
    linha((g('ficha') or '').upper(), SANS, 30, 930, track=3)
    linha(g('frase'), SER, 36, 990)
elif modelo == 'rapido':
    faixa(900, 230, 70)
    linha(g('titulo'), SER, 58, 760)
    cx = [t for t in (g('caixa') or []) if t]
    if cx:
        f = ImageFont.truetype(SANS, 30)
        w = max(sd.textlength(t, font=f) for t in cx) + 60
        sd.rounded_rectangle(((W - w) / 2, 860, (W + w) / 2, 860 + 30 + 50 * len(cx)), radius=14, fill=(255, 255, 255, 235))
        for i, t in enumerate(cx):
            linha(t, SANS, 30, 880 + i * 50, fill=(20, 20, 30, 255), dd=sd)
elif modelo == 'meme':
    topo = [t for t in (g('topo') or []) if t]
    if topo:
        f = ImageFont.truetype(SANSB, 44)
        tams = [caber(t, SANSB, 44, maxw=900) for t in topo]
        w = max(sd.textlength(t, font=ImageFont.truetype(SANSB, s)) for t, s in zip(topo, tams)) + 70
        h = 40 + 60 * len(topo)
        sd.rounded_rectangle(((W - w) / 2, 300, (W + w) / 2, 300 + h), radius=18, fill=(255, 255, 255, 245))
        for i, t in enumerate(topo):
            linha(t, SANSB, 44, 320 + i * 60, fill=(15, 15, 20, 255), dd=sd)
elif modelo == 'rotulo':
    faixa(930, 140, 80)
    linha((g('texto') or '').upper(), SANSB, 96, 870, track=6)

elif modelo == 'texto':
    ls = [t for t in (g('linhas') or []) if t]
    fonte = {'serif': SER, 'sans': SANS, 'meme': SANSB}.get(g('fonte') or 'serif', SER)
    tam = int(g('tam') or 44); y0 = int(g('y') or 760); passo = int(tam * 1.25)
    if g('faixa'):
        faixa(y0 + passo * len(ls) // 2, max(120, passo * len(ls)), 85)
    for i, t in enumerate(ls):
        if g('fonte') == 'meme':
            linha(t, fonte, tam, y0 + i * passo, dd=sd, contorno=max(3, tam // 14))
        else:
            linha(t, fonte, tam, y0 + i * passo)

if g('creci'):
    faixa(1605, 60, 70)
    linha(g('creci'), SANS, 26, 1590, track=1)

a = img.split()[3]
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, int(v * 1.1))))
o = Image.alpha_composite(band, sh)
o = Image.alpha_composite(o, img)
o = Image.alpha_composite(o, solid)
o.save(out)
print(out)
