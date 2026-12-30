#!/usr/bin/env python3
"""Desenha um "print" de conversa (estilo app de mensagens genérico) em PNG transparente 1080x1920.

Uso: python3 print_conversa.py SAIDA.png 'JSON'
JSON: {"contato":"Cliente","msgs":[{"de":"ele","texto":"...","hora":"19:02"},{"de":"eu","texto":"..."}],
       "topo":["linha 1","linha 2"], "y":980, "creci":"Nome · CRECI"}
- "de": "ele" (balão branco à esquerda) ou "eu" (balão verde à direita).
- A conversa é sempre de mentira, claramente piada: nunca cliente real, nome real ou número real.
- "topo" (opcional): texto de meme no alto, letra branca com contorno.
"""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(AQUI, '..', 'fontes')
SANS = os.path.join(F, 'Manrope-SemiBold.ttf'); SANSB = os.path.join(F, 'Manrope-Bold.ttf')
W, H = 1080, 1920
out, dados = sys.argv[1], json.loads(sys.argv[2])
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
fm = ImageFont.truetype(SANS, 34); fh = ImageFont.truetype(SANS, 22); fc = ImageFont.truetype(SANSB, 34)
CW = 720; x0 = (W - CW) // 2; y = int(dados.get('y', 980))
# cartão do print
linhas = []
for m in dados['msgs']:
    ls = textwrap.wrap(m['texto'], 26) or ['']
    linhas.append((m, ls))
alt = 90 + sum(30 + 44 * len(ls) + 30 for _, ls in linhas) + 20
if alt > 1440 - 500:
    sys.exit('conversa longa demais para a safe zone: encurtar as mensagens')
y = max(500, min(y, 1440 - alt))  # o print inteiro fica acima da legenda do Instagram
card = Image.new('RGBA', (CW, alt), (236, 229, 221, 255)); cd = ImageDraw.Draw(card)
cd.rectangle((0, 0, CW, 80), fill=(32, 44, 51, 255))
cd.ellipse((24, 16, 72, 64), fill=(160, 170, 175, 255))
cd.text((90, 20), dados.get('contato', 'Cliente'), font=fc, fill='white')
yy = 100
for m, ls in linhas:
    tw = max(cd.textlength(l, font=fm) for l in ls); bw = int(tw + 40 + 80); bh = 44 * len(ls) + 30
    eu = m.get('de') == 'eu'
    bx = CW - bw - 20 if eu else 20
    cd.rounded_rectangle((bx, yy, bx + bw, yy + bh), radius=18, fill=(217, 253, 211, 255) if eu else (255, 255, 255, 255))
    for i, l in enumerate(ls):
        cd.text((bx + 20, yy + 12 + 44 * i), l, font=fm, fill=(17, 27, 33))
    cd.text((bx + bw - 70, yy + bh - 30), m.get('hora', ''), font=fh, fill=(102, 119, 129))
    yy += bh + 30
mask = Image.new('L', card.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW, alt), radius=28, fill=255)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y + 10, x0 + CW + 6, y + alt + 10), radius=28, fill=(0, 0, 0, 110))
sh = sh.filter(ImageFilter.GaussianBlur(14))
img = Image.alpha_composite(sh, img); img.paste(card, (x0, y), mask); d = ImageDraw.Draw(img)


def linha(t, fonte, tam, yv, contorno=0):
    while tam > 20 and d.textlength(t, font=ImageFont.truetype(fonte, tam)) > 940:
        tam -= 2
    f = ImageFont.truetype(fonte, tam); x = (W - d.textlength(t, font=f)) / 2
    d.text((x, yv), t, font=f, fill='white', stroke_width=contorno, stroke_fill='black')


for i, t in enumerate(dados.get('topo') or []):
    linha(t, SANSB, 60, 330 + i * 76, contorno=4)
if dados.get('creci'):
    linha(dados['creci'], SANS, 26, 1380, contorno=2)
img.save(out); print(out)
