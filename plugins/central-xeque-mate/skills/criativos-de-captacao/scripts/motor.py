"""Tela, texto que acende com a fala, cores da marca e curvas de movimento.

Tudo é desenhado em dobro (S = 2) e reduzido no fim, para as bordas saírem lisas.
As medidas que as cenas usam são sempre em 1080 x 1920.
"""
import colorsys
import os
import random
import re
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fontes')
# Os nomes são os mesmos do marca.md. O padrão é a marca da eXp; a do corretor entra por cima.
PADRAO = {'escuro': '#0C0F24', 'fundo': '#FFFFFF', 'texto': '#0C0F24', 'destaque': '#506CAA', 'claro_sobre_escuro': '#FFFFFF',
          'destaque_sobre_escuro': None, 'nome': '', 'assinatura': '', 'frase': '', 'foto': None, 'logo': None, 'com_logo': False,
          'fonte_titulo': 'Manrope-Bold.ttf', 'fonte_texto': 'Manrope-SemiBold.ttf', 'fonte_numero': None, 'fonte_rotulo': None}


# ---------------------------------------------------------------- curvas
def lim(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def trecho(t, ini, dur):
    return lim((t - ini) / dur) if dur > 0 else float(t >= ini)


def sai(p):       # chega rápido e pousa
    return 1 if p >= 1 else 1 - 2 ** (-10 * p)


def vai(p):       # acelera e freia
    return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2


def entre(a, b, p):
    return a + (b - a) * p


# ---------------------------------------------------------------- cores
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


def mix(a, b, p):
    a, b = rgb(a), rgb(b)
    return tuple(int(round(x + (y - x) * lim(p))) for x, y in zip(a, b))


def luz(c):
    r, g, b = (x / 255 for x in rgb(c))
    return .2126 * r + .7152 * g + .0722 * b


def contraste(a, b):
    def l(c):
        return sum(k * (x / 3294.6 if x <= 10 else ((x / 255 + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), rgb(c)))
    a, b = sorted((l(a), l(b)))
    return (b + .05) / (a + .05)


def ate_ler(cor, fundo, minimo, passo):
    """Clareia (passo > 0) ou escurece a cor, sem mudar o tom, até dar para ler no fundo."""
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in rgb(cor)))
    c = rgb(cor)
    while contraste(c, fundo) < minimo and 0 < l + passo < 1:
        l += passo
        c = tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l, max(s, .6) if s > .12 and passo > 0 else s))
    return c


def paleta(marca):
    """Tira todas as cores do vídeo das cores do marca.md."""
    m = dict(PADRAO)
    m.update({k: v for k, v in (marca or {}).items() if v})
    for k in ('fonte_titulo', 'fonte_texto', 'fonte_numero', 'fonte_rotulo'):
        m[k] = m[k] or m['fonte_titulo' if k == 'fonte_numero' else 'fonte_texto']
        if not os.path.isfile(m[k]):
            m[k] = os.path.join(FONTES, m[k])
        if not os.path.isfile(m[k]):
            raise SystemExit(f'não achei a fonte {k}: {m[k]}')
    esc, des, branco, claro = (rgb(m[k]) for k in ('escuro', 'destaque', 'claro_sobre_escuro', 'fundo'))
    if luz(esc) > .2:                             # marca sem cor escura: escurece a que veio
        esc = mix(esc, '#000000', .85)
    if luz(claro) < .7:
        claro = (255, 255, 255)
    acento = rgb(m['destaque_sobre_escuro'] or des)
    m.update(fundo=esc, claro=claro, branco=branco, destaque=des, acento=ate_ler(acento, esc, 7.5, .01),
             cartao=mix(esc, branco, .06), linha=mix(esc, branco, .17), apagado=mix(esc, branco, .30), cinza=mix(esc, branco, .56),
             parede=mix(mix(esc, des, .24), branco, .03), tinta=ate_ler(m['texto'], claro, 7, -.01),
             no_destaque=branco if contraste(des, branco) >= 3.2 else mix(esc, '#000000', .1),
             destaque_no_claro=ate_ler(des, claro, 4.5, -.01))
    return m


# ---------------------------------------------------------------- fontes
_fontes = {}


def fonte(arq, tam):
    k = (arq, round(tam * S))
    if k not in _fontes:
        _fontes[k] = ImageFont.truetype(arq, k[1])
    return _fontes[k]


def largura(texto, f):
    return f.getlength(texto) / S


def quebrar(texto, f, larg):
    texto = re.sub(r'R\$ (?=\S)', 'R$\u00a0', ' '.join(texto.split()))         # valor em reais nunca quebra no meio
    texto = re.sub(r'(\d\*?) (?=(mil|milhão|milhões)\b)', '\\1\u00a0', texto)
    linhas = [[]]
    for p in texto.split(' '):
        if linhas[-1] and largura(' '.join(linhas[-1] + [p]), f) > larg:
            linhas.append([])
        linhas[-1].append(p)
    return [' '.join(x).replace('\u00a0', ' ') for x in linhas]


def caber(texto, arq, tam, larg, linhas=1, minimo=22):
    """Diminui a letra até caber. Se não couber nem no mínimo, para e diz qual texto encurtar."""
    while tam >= minimo:
        f = fonte(arq, tam)
        ls = quebrar(texto, f, larg)
        if len(ls) <= linhas and all(largura(x, f) <= larg for x in ls):
            return f, ls, tam
        tam -= 2
    raise SystemExit(f'texto longo demais para a tela, encurtar: "{texto}"')


# ---------------------------------------------------------------- tela
class Tela:
    def __init__(self, w=W, h=H, fundo=None, img=None):
        self.img = img or Image.new('RGBA' if fundo is None else 'RGB', (round(w * S), round(h * S)), fundo or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def ret(self, x, y, w, h, r=0, cor=None, borda=None, esp=2):
        if w * S < 2 or h * S < 2:
            return
        self.d.rounded_rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), min(r, w / 2, h / 2) * S, cor, borda,
                                 max(1, round(esp * S)) if borda else 0)

    def bola(self, x, y, r, cor=None, borda=None, esp=2):
        self.d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), cor, borda, max(1, round(esp * S)) if borda else 0)

    def linha(self, pts, cor, esp=3):
        self.d.line([(x * S, y * S) for x, y in pts], cor, max(1, round(esp * S)), joint='curve')

    def poli(self, pts, cor):
        self.d.polygon([(x * S, y * S) for x, y in pts], cor)

    def txt(self, x, y, texto, f, cor, lado='l'):
        """y é a linha de base. lado: l esquerda, m centro, r direita."""
        self.d.text((x * S, y * S), texto, font=f, fill=cor, anchor=lado + 's')

    def colar(self, peca, x, y, alfa=1.0, escala=1.0, giro=0.0, centro=False):
        """Cola uma Tela transparente. Com centro=True, x e y são o meio da peça."""
        if alfa <= .004:
            return
        im = peca.img if isinstance(peca, Tela) else peca
        w, h = im.size
        if escala != 1:
            im = im.resize((max(1, round(w * escala)), max(1, round(h * escala))), Image.BILINEAR)
        if giro:
            im = im.rotate(giro, Image.BICUBIC, expand=True)
        px, py = x * S, y * S
        if centro:
            px, py = px - im.width / 2, py - im.height / 2
        elif giro or escala != 1:
            px, py = px + w / 2 - im.width / 2, py + h / 2 - im.height / 2
        a = im.getchannel('A')
        if alfa < 1:
            a = a.point(lambda v: int(v * alfa))
        self.img.paste(im.convert('RGB'), (round(px), round(py)), a)


# ---------------------------------------------------------------- texto que acende
class Frase:
    """Uma frase falada. As palavras entre * * acendem na cor da marca."""
    X, Y, LARG, TAM, PASSO = 60, 330, 960, 64, 75

    def __init__(self, m, texto, tempos, acesa=False, y=None, topo=None):
        self.Y = topo or self.Y
        self.m, self.acesa = m, acesa
        self.ini, self.fim = tempos[0][0], tempos[-1][1]
        itens, dentro = [], False
        for bruto in texto.split():
            if bruto.startswith('*'):
                dentro = True
            itens.append((bruto.replace('*', ''), dentro))
            if bruto.rstrip('.,?!:').endswith('*'):
                dentro = False
        limpo = ' '.join(p for p, _ in itens)
        self.f, linhas, tam = caber(limpo, m['fonte_titulo'], self.TAM, self.LARG, 3, 48)
        if y:                                                              # em cima do vídeo, a frase encosta no botão
            self.Y = y - (len(linhas) - 1) * tam * self.PASSO / self.TAM
        self.itens, i = [], 0
        for n, ln in enumerate(linhas):
            ps = ln.split()
            for j, p in enumerate(ps):
                x = self.X + largura(' '.join(ps[:j]) + (' ' if j else ''), self.f)
                self.itens.append((x, self.Y + n * tam * self.PASSO / self.TAM, p, itens[i][1], tempos[i][0]))
                i += 1

    def desenhar(self, q, t, fundo, sombra=False):
        a = 1 if self.acesa else trecho(t, self.ini - .15, .15)
        sobe = 0 if self.acesa else (1 - sai(trecho(t, self.ini - .15, .5))) * 14
        if a < .2:
            return
        for x, y, p, forte, quando in self.itens:
            if sombra:                                                     # em cima do vídeo do corretor
                q.txt(x + 2, y + sobe + 3, p, self.f, (0, 0, 0))
            k = trecho(t, quando, .18)
            cor = self.m['acento'] if forte else self.m['branco']
            base = self.m['branco'] if self.acesa else mix(fundo, cor, .5 if sombra else .30)
            q.txt(x, y + sobe, p, self.f, mix(fundo, mix(base, cor, k), a))


# ---------------------------------------------------------------- desenhos usados em várias cenas
def predios(q, x, y, w, h, corpo, janela_on, janela_off, semente=3, acesas=.45):
    r = random.Random(semente)
    for fx, fw, fh, cols in ((.08, .26, .62, 3), (.38, .30, .92, 3), (.72, .22, .48, 3)):
        bx, bw, bh = x + fx * w, fw * w, fh * h
        by = y + h - bh
        q.ret(bx, by, bw, bh, 0, corpo)
        lins = max(2, round(bh / (h * .13)))
        cw, ch = bw / cols, (bh - h * .04) / lins
        for l in range(lins):
            for c in range(cols):
                q.ret(bx + c * cw + cw * .2, by + h * .04 + l * ch + ch * .22, cw * .6, ch * .5, 2,
                      janela_on if r.random() < acesas else janela_off)


def parede(m):
    """A parede de anúncios bem apagada que desliza no fundo. Volta a imagem e o tamanho do ciclo."""
    passo = 484
    q = Tela(W, H + 2 * passo, m['fundo'])
    p, f = m['parede'], m['fundo']
    for l in range(-1, (H + 2 * passo) // passo + 1):
        for c in range(3):
            x, y = -10 + c * 394, l * passo
            q.ret(x, y, 356, 190, 10, mix(f, p, .55))
            predios(q, x, y + 20, 356, 170, mix(f, p, .9), mix(f, p, 1.0), mix(f, p, .35), 3 + c)
            for i, lw in enumerate((180, 280, 230)):
                q.ret(x + 20, y + 240 + i * 52, lw, 18, 9, mix(f, p, .32))
    return q.img, passo


def botao(q, m, texto, x, y, w, h, alfa, fundo, toque=0.0):
    q.ret(x, y + (1 - alfa) * 16, w, h, 16, mix(mix(fundo, m['destaque'], alfa), '#FFFFFF', .16 * toque))
    f, _, _ = caber(texto, m['fonte_titulo'], h * .37, w - 60)
    q.txt(x + w / 2, y + h * .63 + (1 - alfa) * 16, texto, f, mix(fundo, m['no_destaque'], alfa), 'm')
