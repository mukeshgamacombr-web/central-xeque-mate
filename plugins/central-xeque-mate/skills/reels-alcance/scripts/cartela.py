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

Em qualquer modelo:
  "marca": {"fonte_titulo","fonte_texto","fonte_forte"}  arquivos .ttf/.otf da marca do corretor
  "quadro": "quadro.jpg"      um quadro do vídeo: o script vê se o fundo é claro e escurece atrás do texto
  "fundo_claro": true|false   decide na mão (céu, parede branca, piscina de dia)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, '..', 'fontes')
W, H = 1080, 1920
# Safe zone dos Reels: nada de texto fora daqui (o Instagram cobre o topo, o canto direito e a parte de baixo)
TOPO, FUNDO, LADO, DIREITA = 280, 1440, 70, 880   # DIREITA vale de y=750 para baixo, onde ficam os botões

out, modelo, dados = sys.argv[1], sys.argv[2], json.loads(sys.argv[3] if len(sys.argv) > 3 else '{}')
marca = dados.get('marca') or {}
# (arquivo, peso): o peso só vale para fonte variável, que abre no mais fino
SER = (marca.get('fonte_titulo') or os.path.join(F, 'LibreCaslonText-Regular.ttf'), 600)
SANS = (marca.get('fonte_texto') or os.path.join(F, 'Manrope-SemiBold.ttf'), 600)
SANSB = (marca.get('fonte_forte') or marca.get('fonte_texto') or os.path.join(F, 'Manrope-Bold.ttf'), 700)


def abrir(fonte, tam):
    f = ImageFont.truetype(fonte[0], tam)
    try:
        eixos = f.get_variation_axes()
    except OSError:  # fonte comum, sem eixos
        return f
    v = []
    for e in eixos:
        nome = e['name'].decode() if isinstance(e['name'], bytes) else str(e['name'])
        v.append(max(e['minimum'], min(e['maximum'], fonte[1] if nome.lower() in ('weight', 'wght') else e['default'])))
    f.set_variation_by_axes(v)
    return f


for uso, arq in marca.items():
    if not uso.startswith('fonte_') or not arq:
        continue
    if not os.path.isfile(arq):
        sys.exit(f'não achei a fonte da marca: {arq}')
    f = ImageFont.truetype(arq, 60)
    vazio = bytes(f.getmask('\uffff'))
    falta = [c for c in 'ãçéêíóõú$²' if bytes(f.getmask(c)) in (b'', vazio)]
    if falta:
        sys.exit(f'a fonte {os.path.basename(arq)} não tem: {" ".join(falta)}. Usar outra fonte da marca ou a padrão.')


def fundo_e_claro(caminho):
    """Olha o miolo do quadro, onde o texto entra: claro demais para letra branca?"""
    im = Image.open(caminho).convert('L').resize((90, 160)).crop((8, 55, 82, 140))
    v = sorted(im.tobytes())
    return v[int(len(v) * 0.8)] > 125


CLARO = dados.get('fundo_claro')
if CLARO is None:
    CLARO = bool(dados.get('quadro')) and fundo_e_claro(dados['quadro'])
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
solid = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(solid)  # sem sombra


def faixa(c, h, a):
    if CLARO:  # mais alta, mais escura e com o miolo cheio
        h, a = int(h * 1.35), 175
    for y in range(max(0, c - h), min(H, c + h)):
        k = 1 - abs((y - c) / h)
        if CLARO:
            k = min(1, k * 2.6)
        bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(a * max(0, k) ** 0.8)))


def larg(t, f, track, dd=d):
    return sum(dd.textlength(c, font=f) for c in t) + track * (len(t) - 1) if track else dd.textlength(t, font=f)


def caber(t, fonte, tam, maxw=W - 2 * LADO, track=0):
    while tam > 20 and larg(t, abrir(fonte, tam), track) > maxw:
        tam -= 2
    return tam


def linha(t, fonte, tam, y, track=0, fill='white', dd=d, contorno=0):
    if not t:
        return
    y = max(TOPO, min(y, FUNDO - tam))
    maxw = 2 * (DIREITA - W // 2) if y + tam > 750 else W - 2 * LADO
    tam = caber(t, fonte, tam, maxw, track)
    f = abrir(fonte, tam)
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
        f = abrir(SANS, 30)
        w = max(sd.textlength(t, font=f) for t in cx) + 60
        sd.rounded_rectangle(((W - w) / 2, 860, (W + w) / 2, 860 + 30 + 50 * len(cx)), radius=14, fill=(255, 255, 255, 235))
        for i, t in enumerate(cx):
            linha(t, SANS, 30, 880 + i * 50, fill=(20, 20, 30, 255), dd=sd)
elif modelo == 'meme':
    topo = [t for t in (g('topo') or []) if t]
    if topo:
        f = abrir(SANSB, 44)
        tams = [caber(t, SANSB, 44, maxw=870) for t in topo]
        w = max(sd.textlength(t, font=abrir(SANSB, s)) for t, s in zip(topo, tams)) + 70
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
    y0 = max(TOPO, min(y0, FUNDO - passo * len(ls)))  # o bloco inteiro fica na safe zone
    if g('faixa') or (CLARO and g('fonte') != 'meme'):  # a letra 'meme' já tem contorno preto
        faixa(y0 + passo * len(ls) // 2, max(120, passo * len(ls)), 85)
    for i, t in enumerate(ls):
        if g('fonte') == 'meme':
            linha(t, fonte, tam, y0 + i * passo, dd=sd, contorno=max(3, tam // 14))
        else:
            linha(t, fonte, tam, y0 + i * passo)

if g('creci'):
    faixa(FUNDO - 45, 60, 70)
    linha(g('creci'), SANS, 26, FUNDO - 60, track=1)

a = img.split()[3]
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, int(v * 1.1))))
o = Image.alpha_composite(band, sh)
o = Image.alpha_composite(o, img)
o = Image.alpha_composite(o, solid)
o.save(out)
print(out)
