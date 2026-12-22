"""As animações. Cada classe recebe a marca, os dados e a agenda (nome do acontecimento -> segundo) e desenha no tempo t.

Regra: preço, dias e nome de prédio aqui são exemplo, e a tela diz "exemplo", a não ser que os dados tragam "real": true.
"""
import math
import random
from PIL import Image, ImageFilter
from motor import (W, H, S, Tela, botao, caber, entre, fonte, largura, lim, mix, predios, quebrar, sai, trecho, vai)


def carimbo(m, texto, larg=700, cor=None, fundo=None):
    cor = cor or m['branco']
    f, _, tam = caber(texto, m['fonte_numero'], 96, larg - 90)
    q = Tela(larg, tam * 1.9)
    q.ret(4, 4, larg - 8, tam * 1.9 - 8, 14, (fundo or m['fundo']) + (165,), cor, 7)
    q.txt(larg / 2, tam * 1.28, texto, f, cor, 'm')
    return q


def bate(q, peca, x, y, t, quando, giro=8):
    p = trecho(t, quando, .12)
    if t >= quando:
        q.colar(peca, x, y, lim(p * 3), entre(3.2, 1, vai(p)) * (1 + .03 * (1 - sai(trecho(t, quando + .12, .3)))), giro, centro=True)


class Anuncio:
    """O anúncio que envelhece. dados: rotulo, titulo, area, preco, dias [antes, na hora, depois], selo, carimbo, link.
    agenda: solta (o selo cai), dispara (os dias correm e a cor some), carimbo, link, sai."""
    X, Y, LC, AC = 110, 560, 860, 730
    PADRAO = {'solta': .25, 'dispara': .6, 'carimbo': .92}

    def __init__(self, m, dados, ag, ini, fim):
        self.m, self.d, self.ag, self.ini, self.fim = m, dados, ag, ini, fim
        self.dias = dados.get('dias') or [1, 88, 247]
        self.carimbo = carimbo(m, dados.get('carimbo') or 'SEM PROPOSTA')
        r = random.Random(5)
        self.grao = Image.frombytes('L', (430, 160), bytes(r.randrange(256) for _ in range(430 * 160))).resize(
            (self.LC * S, 320 * S), Image.NEAREST)

    def _dias(self, t):
        a, b, c = self.dias
        d = self.ag['dispara']
        if t < d:
            return entre(a, b, trecho(t, self.ini, max(.1, d - self.ini)) ** 1.7)
        return entre(b, c, 1 - (1 - trecho(t, d, .85)) ** 3)

    def _cartao(self, t, g):
        m, d, LC = self.m, self.d, self.LC

        def c(cor, forca=1.0):
            cor = mix(cor, cor, 0)
            v = sum(cor) / 3
            return mix(cor, (v * .98, v * .95, v * .86), g * forca)
        q = Tela(LC, self.AC)
        q.ret(0, 0, LC, self.AC, 24, m['cartao'], m['linha'], 2)
        ceu, chao = c(mix(m['destaque'], '#FFFFFF', .14 - .1 * g)), c(mix(m['destaque'], m['fundo'], .45 + .25 * g))
        q.ret(2, 2, LC - 4, 60, 22, ceu)
        for i in range(32):
            q.d.rectangle((2 * S, (24 + i * 9.25) * S, (LC - 2) * S, (34 + i * 9.25) * S), mix(ceu, chao, i / 31))
        predios(q, 40, 50, LC - 80, 270, c(mix(m['fundo'], '#FFFFFF', .2)), c(mix(m['acento'], m['cartao'], .55 * g)), c(m['fundo']))
        if g > 0:
            topo = q.img.crop((0, 24 * S, LC * S, 320 * S)).convert('RGB')
            gr = self.grao.crop((0, 0, LC * S, 296 * S))
            q.img.paste(Image.merge('RGB', (gr,) * 3), (0, 24 * S), topo.convert('L').point(lambda v: int(30 * g)))
        q.ret(2, 320, LC - 4, self.AC - 344, 0, m['cartao'])
        apaga = lambda cor: mix(cor, m['cinza'], .55 * g)
        q.txt(44, 378, (d.get('rotulo') or 'APARTAMENTO').upper(), fonte(m['fonte_rotulo'], 25), c(m['acento']))
        q.txt(44, 436, d.get('titulo') or '3 dormitórios', fonte(m['fonte_texto'], 42), apaga(m['branco']))
        if not d.get('real'):
            q.txt(LC - 44, 378, 'exemplo', fonte(m['fonte_rotulo'], 25), m['cinza'], 'r')
        q.txt(44, 508, d.get('preco') or 'R$ 1.150.000', fonte(m['fonte_numero'], 52), apaga(m['branco']))
        # dias
        k = trecho(t, self.ag['dispara'], .25)
        n = round(self._dias(t))
        f = fonte(m['fonte_numero'], 88)
        larg = 48 + largura(str(n), f) + 14 + largura('dias', fonte(m['fonte_titulo'], 34)) + 28
        larg = max(larg, largura('anunciado há', fonte(m['fonte_texto'], 28)) + 52)
        q.ret(44, 544, larg, 156, 14, mix(mix(m['cartao'], '#FFFFFF', .05), m['destaque'], k), mix(m['linha'], m['acento'], k), 2)
        cl = mix(m['branco'], m['no_destaque'], k)
        q.txt(70, 588, 'anunciado há', fonte(m['fonte_texto'], 28), mix(m['cinza'], cl, .3 + .5 * k))
        q.txt(66, 676, str(n), f, cl)
        q.txt(66 + largura(str(n), f) + 14, 676, 'dia' if n == 1 else 'dias', fonte(m['fonte_titulo'], 34), cl)
        # visitas por semana
        q.txt(LC - 44, 566, 'visitas por semana', fonte(m['fonte_rotulo'], 22), m['cinza'], 'r')
        total = 12
        quantas = lim(self._dias(t) / max(1, self.dias[2])) ** .62 * total
        for i in range(total):
            alt = 100 * .80 ** i * sai(lim(quantas - i))
            if quantas > i:
                q.ret(LC - 44 - (total - i) * 28, 696 - max(5, alt), 20, max(5, alt), 3, mix(c(m['acento']), m['cinza'], .4 * g))
        # selo
        if d.get('selo', 'NOVO'):
            p = trecho(t, self.ag['solta'], .55)
            if p < 1:
                s = Tela(150, 60)
                s.ret(0, 0, 146, 56, 8, m['destaque'])
                s.txt(73, 38, d.get('selo', 'NOVO'), fonte(m['fonte_numero'], 27), m['no_destaque'], 'm')
                q.colar(s, 100, 56 + 170 * p ** 2, 1 - p, giro=-26 * p, centro=True)
        return q

    def desenhar(self, q, t):
        m = self.m
        g = vai(trecho(t, self.ag['dispara'], .8))
        link = self.ag.get('link')
        desce = 64 * sai(trecho(t, link - .2, .35)) if link else 0
        treme = 0
        if t >= self.ag['carimbo'] + .1:
            p = trecho(t, self.ag['carimbo'] + .1, .25)
            treme = 7 * (1 - p) * (-1 if int(t * 30) % 2 else 1) * (p < 1)
        x, y = W / 2, self.Y + self.AC / 2 + desce + treme
        q.colar(self._cartao(t, g), x, y, giro=1.8 * g, centro=True)
        bate(q, self.carimbo, x, y - 180, t, self.ag['carimbo'])
        if link and t > link - .2:
            a, c = trecho(t, link - .2, .2), vai(trecho(t, link, .22))
            yb = self.Y - 40
            q.ret(self.X, yb, self.LC, 76, 38, mix(m['fundo'], m['cartao'], a), mix(m['fundo'], m['linha'], a), 2)
            if c > 0:
                q.ret(self.X, yb, max(76, self.LC * c), 76, 38, m['destaque'])
            q.txt(self.X + 40, yb + 48, self.d.get('link') or 'portal.com.br/imovel/apartamento', fonte(m['fonte_rotulo'], 29),
                  mix(m['fundo'], m['branco'], a * .85))
            b = trecho(t, link + .25, .12)
            if b > 0:
                s = Tela(236, 64)
                s.ret(0, 0, 236, 60, 10, m['branco'])
                s.txt(118, 40, 'Link copiado', fonte(m['fonte_titulo'], 29), m['tinta'], 'm')
                q.colar(s, self.X + self.LC - 250, yb - 62 - 8 * b, b)


class Conversa:
    """A conversa do WhatsApp. dados.mensagens: lista de {"de": "ele" ou "corretor", "texto" | "anuncio" | "arquivo", "quando": segundo}."""
    X, Y, LC, AC = 60, 560, 960, 730
    PADRAO = {}
    ELE, EU, BARRA, PAPEL = (0, 92, 75), (32, 44, 51), (31, 44, 52), (11, 20, 26)

    def __init__(self, m, dados, ag, ini, fim):
        self.m, self.d, self.ini, self.fim = m, dados, ini, fim
        self.nome = m['nome'] or 'Seu corretor'
        self.msgs = []
        y = 146
        f = fonte(m['fonte_texto'], 35)
        for i, x in enumerate(dados['mensagens']):
            b = self._balao(x, f)
            self.msgs.append((x, b, y))
            y += b.img.height / S + 16
        self.sobra = max(0, y - self.AC + 6)
        self.fim_rolagem = max((x['quando'] for x, _, _ in self.msgs), default=ini)

    def _balao(self, x, f):
        m, eu = self.m, x['de'] == 'corretor'
        cor = self.EU if eu else self.ELE
        if x.get('anuncio') or x.get('arquivo'):
            q = Tela(570, 330 if x.get('anuncio') else 292)
            q.ret(0, 0, 570, q.img.height / S, 16, cor)
            if x.get('anuncio'):
                q.ret(10, 10, 550, 166, 10, mix((60, 56, 52), (30, 30, 30), .3))
                predios(q, 40, 26, 490, 150, (74, 71, 68), (190, 176, 150), (44, 42, 42))
                q.ret(10, 176, 550, 104, 0, mix(cor, '#000000', .3))
                q.txt(30, 222, x['anuncio'], caber(x['anuncio'], m['fonte_titulo'], 30, 510)[0], m['branco'])
                q.txt(30, 260, 'portal.com.br', fonte(m['fonte_texto'], 24), mix(cor, '#FFFFFF', .6))
            else:
                q.ret(10, 10, 550, 176, 10, (246, 245, 249))
                for i, lw in enumerate((300, 470, 380)):
                    q.ret(36, 36 + i * 34, lw, 14, 7, (215, 212, 222))
                for i, lw in enumerate((300, 220)):
                    q.ret(36, 134 + i * 24, lw, 14, 4, m['destaque_no_claro'])
                q.ret(24, 204, 62, 62, 8, m['destaque'])
                q.txt(55, 243, 'PDF', fonte(m['fonte_numero'], 22), m['no_destaque'], 'm')
                q.txt(104, 234, x['arquivo'], caber(x['arquivo'], m['fonte_titulo'], 29, 440)[0], m['branco'])
                q.txt(104, 266, '1 página', fonte(m['fonte_texto'], 24), mix(cor, '#FFFFFF', .6))
            alt = q.img.height / S
        else:
            ls = quebrar(x['texto'], f, 610)
            lw = max(max(largura(a, f) for a in ls) + 56, 200)
            alt = len(ls) * 45 + 58
            q = Tela(lw, alt)
            q.ret(0, 0, lw, alt, 16, cor)
            for i, a in enumerate(ls):
                q.txt(28, 48 + i * 45, a, f, m['branco'])
        q.txt(q.img.width / S - 18, alt - 14, x.get('hora') or '14:32', fonte(m['fonte_rotulo'], 21), mix(cor, '#FFFFFF', .55), 'r')
        return q

    def desenhar(self, q, t):
        m = self.m
        p = Tela(self.LC, self.AC, self.PAPEL)
        rola = self.sobra * vai(trecho(t, self.fim_rolagem - .1, .4))
        for i, (x, b, y) in enumerate(self.msgs):
            k = trecho(t, x['quando'], .28)
            larg = b.img.width / S
            px = 24 if x['de'] == 'corretor' else self.LC - larg - 24
            ant = self.msgs[i - 1][0]['quando'] if i else self.ini
            if x['de'] == 'corretor' and max(ant + .3, x['quando'] - .75) <= t < x['quando']:
                p.ret(24, y - rola, 130, 66, 16, self.EU)
                for j in range(3):
                    p.bola(58 + j * 31, y - rola + 33, 7, mix(self.EU, '#FFFFFF', .35 + .5 * (int(t * 6) % 3 == j)))
            if k > 0:
                p.colar(b, px, y - rola + (1 - sai(k)) * 26, k)
        p.ret(0, 0, self.LC, 118, 0, self.BARRA)
        p.bola(72, 59, 37, m['destaque'])
        ini = ''.join(n[0] for n in self.nome.split()[:2]).upper()
        p.txt(72, 70, ini, fonte(m['fonte_titulo'], 30), m['no_destaque'], 'm')
        p.txt(128, 54, self.nome, fonte(m['fonte_titulo'], 34), m['branco'])
        digita = any(x['de'] == 'corretor' and x['quando'] - .75 <= t < x['quando'] for x, _, _ in self.msgs)
        p.txt(128, 92, 'digitando...' if digita else 'online', fonte(m['fonte_texto'], 26),
              mix(m['acento'], '#53BDEB', .7) if digita else (134, 150, 160))
        masc = Tela(self.LC, self.AC)
        masc.ret(0, 0, self.LC, self.AC, 30, (255, 255, 255, 255))
        p.img.putalpha(masc.img.getchannel('A'))
        q.colar(p, self.X, self.Y + (1 - sai(trecho(t, self.ini, .45))) * 40)
        q.ret(self.X, self.Y, self.LC, self.AC, 30, None, (38, 52, 60), 2) if t > self.ini + .45 else None


class Final:
    """Tela clara que sobe de baixo: pergunta, pedido, botão e o corretor."""
    def __init__(self, m, d, ini):
        self.m, self.d, self.ini = m, d, ini
        self.foto = self.logo = None
        if m.get('logo'):
            lg = Image.open(m['logo']).convert('RGBA')
            lg = lg.crop(lg.getbbox())
            k = min(300 * S / lg.width, 110 * S / lg.height)
            self.logo = lg.resize((round(lg.width * k), round(lg.height * k)), Image.LANCZOS)
        if m.get('foto'):
            from PIL import ImageOps
            im = ImageOps.fit(ImageOps.exif_transpose(Image.open(m['foto'])).convert('RGB'), (190 * S, 240 * S), centering=(.5, .3))
            masc = Tela(190, 240)
            masc.ret(0, 0, 190, 240, 18, (255, 255, 255, 255))
            im.putalpha(masc.img.getchannel('A'))
            self.foto = im

    def desenhar(self, q, t):
        m, d = self.m, self.d
        topo = H * (1 - vai(trecho(t, self.ini, .32)))
        q.ret(0, topo, W, H - topo + 2, 0, m['claro'])
        t0 = self.ini + .3
        if t < t0:
            return
        fd, y = m['claro'], 420

        def linha(txt, arq, tam, cor, y, i, linhas=2):
            f, ls, tam = caber(txt, arq, tam, 896, linhas, 26)
            a = trecho(t, t0 + i * .15, .22)
            for x in ls:
                q.txt(92, y + (1 - sai(a)) * 22, x, f, mix(fd, cor, a))
                y += tam * 1.13
            return y
        y = linha(d['pergunta'], m['fonte_titulo'], 86, m['tinta'], y, 0)
        y = linha(d['pedido'], m['fonte_titulo'], 86, m['destaque_no_claro'], y + 34, 1)
        a = trecho(t, t0 + .4, .22)
        pulsa = max(0, 1 - abs((t - t0 - 1.3) / .22)) if t > t0 else 0
        y += 4
        if a > 0:
            botao(q, m, d.get('botao') or 'Mandar no WhatsApp', 92, y, 896, 132, a, fd, pulsa)
        y += 196
        a = trecho(t, t0 + .6, .2)
        q.ret(92, y, 896 * sai(a), 2, 0, mix(fd, m['tinta'], .15))
        y += 40
        x = 92
        if self.foto:
            q.colar(self.foto, 92, y, a)
            x = 316
        yy = y + (90 if self.foto else 48)
        for i, (tx, arq, tam, cor) in enumerate(((m['nome'], 'fonte_titulo', 54, m['tinta']), (m.get('assinatura'), 'fonte_texto', 37, mix(m['tinta'], fd, .3)),
                                                 (m['frase'], 'fonte_texto', 33, m['destaque_no_claro']))):
            if tx:
                b = trecho(t, t0 + .7 + i * .15, .2)
                q.txt(x, yy + (1 - sai(b)) * 14, tx, caber(tx, m[arq], tam, 988 - x)[0], mix(fd, cor, b))
                yy += (62, 58, 0)[i]
        if self.logo:
            q.colar(self.logo, 92, (y + 280) if self.foto else yy + 10, trecho(t, t0 + 1.1, .25))


# ---------------------------------------------------------------- peças pequenas
_guardado = {}


def borrado(m, texto, tam, cor, forca=9):
    k = (texto, tam, cor, forca)
    if k not in _guardado:
        f = fonte(m['fonte_numero'], tam)
        q = Tela(largura(texto, f) + 60, tam * 1.9)
        q.txt(30, tam * 1.3, texto, f, cor)
        a = q.img.getchannel('A').filter(ImageFilter.GaussianBlur(forca * S))
        im = Image.new('RGBA', q.img.size, cor + (0,))
        im.putalpha(a)
        _guardado[k] = im
    return _guardado[k]


def mini(m, w, h, semente=1, aceso=1.0, borda=None):
    """Um anúncio pequeno: foto e duas linhas."""
    k = ('mini', w, h, semente, round(aceso, 2), borda)
    if k not in _guardado:
        q = Tela(w, h)
        q.ret(0, 0, w, h, 16, m['cartao'], borda or m['linha'], 5 if borda else 2)
        fh = h * .58
        q.ret(10, 10, w - 20, fh, 8, mix(m['cartao'], mix(m['destaque'], m['fundo'], .15), aceso))
        predios(q, 16, 14, w - 32, fh - 4, mix(m['fundo'], m['branco'], .2 * aceso + .06), mix(m['cartao'], m['acento'], .2 + .8 * aceso), m['fundo'], semente)
        q.ret(20, fh + 30, w * .62, h * .07, 6, mix(m['cartao'], m['branco'], .25 + .5 * aceso))
        q.ret(20, fh + 30 + h * .13, w * .42, h * .055, 5, mix(m['cartao'], m['branco'], .2 + .2 * aceso))
        if len(_guardado) > 400:
            _guardado.clear()
        _guardado[k] = q
    return _guardado[k]


def etiqueta(q, m, x, y, texto, cor, letra, tam=34):
    f = fonte(m['fonte_titulo'], tam)
    w = largura(texto, f) + 44
    q.ret(x - w / 2, y, w, tam * 1.85, 10, cor)
    q.txt(x, y + tam * 1.27, texto, f, letra, 'm')


def milhar(n):
    return f'{int(round(n)):,}'.replace(',', '.')


class Base:
    PADRAO = {}
    TIQUES = ()

    def __init__(self, m, dados, ag, ini, fim):
        self.m, self.d, self.ag, self.ini, self.fim = m, dados, ag, ini, fim
        self.montar()

    def montar(self):
        pass


# ---------------------------------------------------------------- as outras animações
class Barra(Base):
    """Vende / fica parado. agenda: passa (o marcador passa do ponto), pouco (cai para um preço
    baixo demais e mostra o dinheiro que se perde), volta (para na divisa). dados: comeca "parado", pontos true."""
    PADRAO = {'passa': .45, 'pouco': 9, 'volta': 9}
    X, LC, Y, DIV = 90, 900, 930, .62

    def desenhar(self, q, t):
        m, X, Y, LC = self.m, self.X, self.Y, self.LC
        parado = self.d.get('comeca') == 'parado'
        a = sai(trecho(t, self.ini, .5)) if self.ini else 1
        ja = 1 if parado else vai(trecho(t, self.ag['passa'], .55))
        v = vai(trecho(t, self.ag['volta'], .6))
        b0 = vai(trecho(t, self.ag['pouco'], .6))
        pos = entre(entre(entre(.10, .90, ja), .17, b0), self.DIV, v)
        q.ret(X, Y, LC * a, 96, 12, m['cartao'], m['linha'], 2)
        if a > .7:
            for i in range(15):
                x = X + LC * self.DIV + 10 + i * 23
                if x + 30 < X + LC:
                    q.linha([(x, Y + 88), (x + 24, Y + 8)], m['linha'], 5)
        ld = LC * self.DIV * a
        for i in range(24):
            q.d.rectangle(((X + 3 + ld * i / 24) * S, (Y + 3) * S, (X + 3 + ld * (i + 1) / 24) * S, (Y + 93) * S),
                          mix(mix(m['fundo'], m['destaque'], .55), m['destaque'], i / 23))
        f = fonte(m['fonte_titulo'], 38)
        q.txt(X, Y + 156, 'VENDE', f, m['acento'])
        q.txt(X + LC, Y + 156, 'FICA PARADO', f, m['cinza'], 'r')
        if self.d.get('pontos'):
            r = random.Random(4)
            for i in range(34):
                p = vai(trecho(t, self.ini + .1 + i * .02, .5))
                x = X + 30 + r.random() * (LC * self.DIV - 60) if i % 3 else X + LC * self.DIV + 40 + r.random() * (LC * (1 - self.DIV) - 80)
                q.bola(x, entre(Y - 330 + r.random() * 180, Y + 48, p), 8, mix(m['cinza'], m['branco'], p * (i % 3 > 0)))
        x = X + LC * pos
        some = (ja if parado else trecho(t, self.ag['passa'] + .5, .2)) * (1 - max(v, b0))
        cor = mix(mix(m['branco'], m['apagado'], some), m['acento'], v)
        q.linha([(x, Y - 100), (x, Y + 48)], cor, 6)
        q.bola(x, Y + 48, 17, m['branco'] if some < .5 else m['cinza'], m['fundo'], 5)
        etiqueta(q, m, lim(x, X + 110, X + LC - 110), Y - 168, 'o seu preço' if v > .5 or some < .5 else 'parado',
                 cor, m['tinta'] if some < .5 or v > .3 else m['branco'], 38)
        pd = trecho(t, self.ag['pouco'] + .5, .4) * (1 - v)
        if pd > 0:
            x1 = entre(x + 26, X + LC * self.DIV - 8, sai(pd))
            q.linha([(x + 26, Y + 48), (x1, Y + 48)], m['branco'], 6)
            q.poli([(x1, Y + 28), (x1 + 20, Y + 48), (x1, Y + 68)], m['branco'])
            q.txt(W / 2, Y + 268, 'dinheiro que você deixa de ganhar', fonte(m['fonte_titulo'], 48), mix(m['fundo'], m['branco'], pd), 'm')
        b = trecho(t, self.ag['volta'] + .55, .3)
        if b > 0:
            q.txt(W / 2, Y + 268 + 14 * (1 - b), 'o mais alto que ainda vende', fonte(m['fonte_titulo'], 52), mix(m['fundo'], m['branco'], b), 'm')


class Preco(Base):
    """O preço que gira e não acha resposta. agenda: para. dados: rotulo, titulo, pergunta, entre [de, até]."""
    PADRAO = {'para': .7}

    def desenhar(self, q, t):
        m, d = self.m, self.d
        c = Tela(860, 640)
        c.ret(0, 0, 860, 640, 24, m['cartao'], m['linha'], 2)
        c.ret(2, 2, 856, 60, 22, mix(m['destaque'], m['branco'], .1))
        for i in range(32):
            c.d.rectangle((2 * S, (24 + i * 9.25) * S, 858 * S, (34 + i * 9.25) * S), mix(mix(m['destaque'], m['branco'], .1), mix(m['destaque'], m['fundo'], .45), i / 31))
        predios(c, 40, 50, 780, 270, mix(m['fundo'], m['branco'], .2), m['acento'], m['fundo'])
        c.ret(2, 320, 856, 290, 0, m['cartao'])
        c.txt(44, 382, d.get('rotulo') or 'O SEU APARTAMENTO', fonte(m['fonte_texto'], 28), m['acento'])
        c.txt(44, 446, d.get('pergunta') or 'Por quanto anunciar?', fonte(m['fonte_texto'], 44), m['branco'])
        parou = t >= self.ag['para']
        if not parou:
            a, b = d.get('entre') or [820000, 1460000]
            n = random.Random(int(t * 14)).randrange(a, b, 1000)
            c.txt(44, 570, 'R$ ' + milhar(n), fonte(m['fonte_numero'], 96), m['branco'])
            c.txt(816, 382, 'exemplo', fonte(m['fonte_rotulo'], 25), m['cinza'], 'r')
        else:
            c.txt(44, 570, 'R$ ?', fonte(m['fonte_numero'], 108), m['acento'])
        z = 1 + .05 * math.sin(math.pi * trecho(t, self.ag['para'], .3))
        q.colar(c, W / 2, 900, escala=z, centro=True)


class Predio(Base):
    """As janelas acendem e cada uma vira um anúncio. agenda: acende."""
    PADRAO = {'acende': .15}
    JAN = (5, 14, 2, 16, 9)

    def desenhar(self, q, t):
        m = self.m
        x, y, w, h, cols, lins = 80, 560, 350, 730, 3, 7
        q.ret(x, y, w, h, 14, mix(m['cartao'], m['destaque'], .12), m['linha'], 3)
        cw, ch = (w - 40) / cols, (h - 40) / lins
        for i in range(cols * lins):
            n = self.JAN.index(i) if i in self.JAN else None
            k = trecho(t, self.ag['acende'] + n * .28, .15) if n is not None else 0
            q.ret(x + 20 + i % cols * cw + 14, y + 20 + i // cols * ch + 16, cw - 28, ch - 32, 6, mix(mix(m['cartao'], m['branco'], .07), m['acento'], k))
        for n, i in enumerate(self.JAN):
            p = trecho(t, self.ag['acende'] + .12 + n * .28, .5)
            if p <= 0:
                continue
            k = sai(p)
            jx, jy = x + 20 + i % cols * cw + cw / 2, y + 20 + i // cols * ch + ch / 2
            q.linha([(jx, jy), (entre(jx, 520, k), entre(jy, 626 + n * 148, k))], mix(m['fundo'], m['acento'], .45), 3)
            c = Tela(480, 132)
            c.ret(0, 0, 480, 132, 16, m['cartao'], m['linha'], 2)
            c.ret(12, 12, 150, 108, 8, mix(m['destaque'], m['fundo'], .2))
            predios(c, 16, 16, 142, 104, mix(m['fundo'], m['branco'], .22), m['acento'], m['fundo'], n + 2)
            c.colar(borrado(m, 'R$ 000.000', 40, m['branco'], 7), 155, 6)
            c.ret(186, 88, 150 + n % 3 * 40, 14, 7, m['apagado'])
            q.colar(c, entre(jx, 760, k), entre(jy, 626 + n * 148, k), lim(p * 3), entre(.2, 1, k), centro=True)


class Folha(Base):
    """O estudo que o proprietário recebe. agenda: linhas, tempo, real (a linha do preço real), carimbo1, carimbo2.
    dados: carimbos [texto, texto], titulo."""
    PADRAO = {'linhas': .1, 'tempo': .35, 'real': .7, 'carimbo1': 9, 'carimbo2': 9}
    X, Y, LC, AC = 90, 540, 900, 750

    def montar(self):
        m = self.m
        self.carimbos = [carimbo(m, c, 520, m['destaque_no_claro'], (255, 255, 255)) for c in self.d.get('carimbos') or []]

    def desenhar(self, q, t):
        m = self.m
        sobe = (1 - sai(trecho(t, self.ini, .6))) * 120
        c = Tela(self.LC, self.AC)
        c.ret(0, 0, self.LC, self.AC, 22, m['claro'])
        c.txt(48, 82, self.d.get('titulo') or 'Seu apartamento', fonte(m['fonte_titulo'], 50), m['tinta'])
        c.txt(self.LC - 48, 78, 'estudo de mercado', fonte(m['fonte_rotulo'], 30), m['destaque_no_claro'], 'r')
        c.ret(48, 112, self.LC - 96, 3, 0, mix(m['claro'], m['tinta'], .15))
        f = fonte(m['fonte_texto'], 28)
        c.txt(200, 164, 'quanto pedem', f, mix(m['claro'], m['tinta'], .65))
        c.txt(520, 164, 'há quanto tempo', f, mix(m['claro'], m['tinta'], .65))
        for i, comp in enumerate((210, 320, 130)):
            y = 190 + i * 134
            a = trecho(t, self.ag['linhas'] + i * .16, .25)
            if a <= 0:
                continue
            l = Tela(self.LC, 124)
            l.ret(48, 10, 124, 100, 10, mix(m['destaque'], m['fundo'], .2))
            predios(l, 52, 14, 116, 96, mix(m['fundo'], m['branco'], .22), m['acento'], m['fundo'], i + 2)
            l.colar(borrado(m, 'R$ 000.000', 44, m['tinta'], 8), 172, 16)
            b = sai(trecho(t, self.ag['tempo'] + i * .2, .6))
            l.ret(520, 44, max(1, comp * b), 32, 8, m['destaque_no_claro'])
            c.colar(l, 0, y + (1 - sai(a)) * 24, a)
        a = trecho(t, self.ag['real'], .35)
        if a > 0:
            l = Tela(self.LC - 72, 132)
            l.ret(0, 0, self.LC - 72, 132, 14, m['destaque'])
            l.txt(30, 79, 'Preço real do seu', fonte(m['fonte_titulo'], 40), m['no_destaque'])
            l.colar(borrado(m, 'R$ 000.000', 58, m['no_destaque'], 8), 436, 10)
            c.colar(l, self.LC / 2, 662, a, entre(1.12, 1, sai(a)), centro=True)
        q.colar(c, self.X, self.Y + sobe)
        for i, k in enumerate(self.carimbos[:2]):
            bate(q, k, W / 2 + (-90, 90)[i], self.Y + (270, 440)[i], t, self.ag[f'carimbo{i + 1}'], (7, 5)[i])


class Celular(Base):
    """O comprador rolando os anúncios do prédio. agenda: meu (o seu acende), passa (o dedo passa por ele), borra (os preços dos outros)."""
    PADRAO = {'meu': .3, 'passa': .55, 'borra': .8}

    def desenhar(self, q, t):
        m = self.m
        TX, TY, TW, TH, PASSO = 285, 545, 510, 750, 262
        meu = 4
        livre = max(.1, self.ag['meu'] - self.ini)
        r = entre(0, meu * PASSO - 235, 1 - (1 - trecho(t, self.ini, livre)) ** 2)
        k = vai(trecho(t, self.ag['passa'], .75))
        r += k * PASSO * 2
        tela = Tela(TW, TH, mix(m['fundo'], '#000000', .35))
        ac = trecho(t, self.ag['meu'], .25)
        ap = trecho(t, self.ag['passa'] + .3, .3)
        for i in range(10):
            y = 24 + i * PASSO - r
            if not -PASSO < y < TH:
                continue
            eu = i == meu
            c = mini(m, TW - 48, 240, i + 2, 1.0 if eu else 1 - .6 * ac * (1 - ap), m['acento'] if eu and ac > .5 else None)
            tela.colar(c, 24, y)
            if eu and ac > 0:
                etiqueta(tela, m, TW - 110, y + 24, 'o seu', m['acento'], m['tinta'], 32)
            b = trecho(t, self.ag['borra'] + (i % 3) * .1, .3)
            if not eu and b > 0:
                tela.ret(24, y + 156, TW - 48, 80, 14, mix(m['cartao'], m['cartao'], 1))
                tela.colar(borrado(m, 'R$ 000.000', 50, m['branco'], 8), 30, y + 148, b)
        masc = Tela(TW, TH)
        masc.ret(0, 0, TW, TH, 44, (255, 255, 255, 255))
        tela.img.putalpha(masc.img.getchannel('A'))
        q.ret(TX - 16, TY - 16, TW + 32, TH + 32, 58, mix(m['fundo'], m['branco'], .10), m['cinza'], 3)
        q.colar(tela, TX, TY)
        q.ret(TX + TW / 2 - 60, TY + 12, 120, 22, 11, mix(m['fundo'], '#000000', .5))
        if 0 < trecho(t, self.ag['passa'] - .25, 1.0) < 1:
            a = min(trecho(t, self.ag['passa'] - .25, .2), 1 - trecho(t, self.ag['passa'] + .5, .25))
            d = Tela(110, 110)
            d.bola(55, 55, 50, m['branco'] + (150,), m['branco'], 4)
            q.colar(d, TX + TW - 130, entre(TY + 520, TY + 170, k), a, centro=True)


class Coluna(Base):
    """A conta de esperar. dados: valores [[nome, número], [nome, número]], nota. agenda: conta, abre, um, dois, trava (com dados.paradas)."""
    PADRAO = {'conta': 0, 'abre': 9, 'um': 9, 'dois': 9, 'trava': 9}

    def desenhar(self, q, t):
        m, vs = self.m, self.d['valores']
        total = sum(v for _, v in vs)
        p = 1 - (1 - trecho(t, self.ag['conta'], 1.3)) ** 3
        q.txt(60, 610, 'R$', fonte(m['fonte_titulo'], 64), m['acento'])
        txt = milhar(total * p)
        f, _, _ = caber(milhar(total), m['fonte_numero'], 200, 900)
        z = 1 + .03 * math.sin(math.pi * trecho(t, self.ag['conta'] + 1.3, .25))
        n = Tela(960, 230)
        n.txt(0, 180, txt, f, m['branco'])
        q.colar(n, 60, 610, escala=z)
        q.txt(60, 1276, self.d.get('nota') or 'exemplo, conta na legenda', fonte(m['fonte_rotulo'], 30), m['cinza'])
        x, y0, alt, w = 780, 860, 390, 180
        a = sai(trecho(t, self.ag['abre'], .4))
        if a <= 0:
            return
        q.ret(x, y0 + alt * (1 - a), w, alt * a, 10, m['cartao'], m['linha'], 3)
        base = y0 + alt
        for i, (nome, v) in enumerate(vs):
            quando = self.ag[('um', 'dois')[i]]
            k = vai(trecho(t, quando, .7))
            h = alt * v / total * k
            if k > 0:
                base -= h
                q.ret(x + 4, base, w - 8, h, 6 if h > 14 else 0, m['cinza'] if i == 0 else m['destaque'])
                b = trecho(t, quando + .15, .25)
                yy = (1190, 990)[i]
                q.txt(x - 40, yy, nome, fonte(m['fonte_texto'], 36), mix(m['fundo'], m['cinza'], b), 'r')
                q.txt(x - 40, yy + 56, 'R$ ' + milhar(v), fonte(m['fonte_numero'], 50), mix(m['fundo'], m['branco'], b), 'r')


class Paradas(Base):
    """A linha com as coisas que o corretor olha. dados: paradas [nomes]. agenda: p1, p2, p3."""
    PADRAO = {'p1': .25, 'p2': .45, 'p3': .65}

    def desenhar(self, q, t):
        m = self.m
        ps = self.d.get('paradas') or ['Preço', 'Anúncio', 'Visita']
        x, y0, y1 = 220, 1250, 600
        k = vai(trecho(t, self.ini, max(.5, self.ag['p3'] - self.ini + .1)))
        q.linha([(x, y0), (x, y1)], m['linha'], 5)
        q.linha([(x, y0), (x, entre(y0, y1, k))], m['acento'], 10)
        for i, nome in enumerate(ps):
            y = 1130 - i * 225
            a = trecho(t, self.ag[f'p{i + 1}'], .3)
            q.bola(x, y, 24, m['fundo'], m['linha'], 5)
            if a > 0:
                q.bola(x, y, 46 * sai(a), m['destaque'], m['acento'], 5)
                q.txt(x, y + 17, str(i + 1), fonte(m['fonte_numero'], 48), mix(m['destaque'], m['no_destaque'], a), 'm')
                q.txt(x + 100 + 20 * (1 - sai(a)), y + 26, nome, fonte(m['fonte_titulo'], 80), mix(m['fundo'], m['branco'], a))


class Planta(Base):
    """A planta que se desenha. dados: comodo "sala" ou "cozinha", preco true (o preço da internet embaixo). agenda: acende, vira, anda."""
    PADRAO = {'acende': .45, 'vira': 9, 'anda': 9}
    COM = {'sala': (-320, -130, 70, 40), 'cozinha': (70, -130, 320, 40)}
    PAR = [((-320, -400), (320, -400)), ((320, -400), (320, 40)), ((-320, -400), (-320, 40)), ((-320, 40), (-70, 40)), ((0, 40), (320, 40)),
           ((-110, -400), (-110, -220)), ((100, -400), (100, -220)), ((-320, -220), (-230, -220)), ((-180, -220), (-60, -220)), ((-10, -220), (150, -220)),
           ((200, -220), (320, -220)), ((-320, -130), (-200, -130)), ((-110, -130), (150, -130)), ((240, -130), (320, -130)), ((70, -130), (70, -60)), ((70, 0), (70, 40))]
    ANDA = [(-35, 40), (-35, -10), (-150, -40), (-150, -60), (190, -60), (190, -175), (210, -175), (210, -310), (210, -175), (-5, -175), (-5, -310), (-5, -175), (-215, -175), (-215, -310)]

    def desenhar(self, q, t):
        m = self.m
        preco = self.d.get('preco')
        v = vai(trecho(t, self.ag['vira'], .8))
        ang, esc, cy = math.radians(-38 * v), entre(1.24 if preco else 1.36, 1.22, v), 820 if preco else 925

        def pt(p):
            x, y = p[0], p[1] + 180
            return 540 + (x * math.cos(ang) - y * math.sin(ang)) * esc, cy + (x * math.sin(ang) + y * math.cos(ang)) * esc * (1 - .42 * v)
        a = trecho(t, self.ag['acende'], .4)
        if a > 0:
            x0, y0, x1, y1 = self.COM[self.d.get('comodo') or 'sala']
            y0 = entre(y1, y0, vai(a))
            q.poli([pt(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], m['destaque'])
        for i, (p0, p1) in enumerate(self.PAR):
            k = sai(trecho(t, self.ini + i * .035, .45))
            if k > .01:
                q.linha([pt(p0), pt((entre(p0[0], p1[0], k), entre(p0[1], p1[1], k)))], m['branco'], 8 if i < 5 else 5)
        if a > 0 and self.d.get('rotulo'):
            x0, y0, x1, y1 = self.COM[self.d.get('comodo') or 'sala']
            x, y = pt(((x0 + x1) / 2, (y0 + y1) / 2))
            q.txt(x, y + 14, self.d['rotulo'], fonte(m['fonte_titulo'], 38), mix(m['destaque'], m['no_destaque'], a), 'm')
        d = trecho(t, self.ag['anda'], max(1.0, self.fim - self.ag['anda'] - .4))
        if d > 0:
            segs = list(zip(self.ANDA, self.ANDA[1:]))
            comp = [math.dist(*s) for s in segs]
            resta, pos, trilha = sum(comp) * d, self.ANDA[0], [self.ANDA[0]]
            for (s0, s1), c in zip(segs, comp):
                f = lim(resta / c)
                pos = (entre(s0[0], s1[0], f), entre(s0[1], s1[1], f))
                trilha.append(pos)
                resta -= c
                if resta <= 0:
                    break
            q.linha([pt(p) for p in trilha], m['acento'], 7)
            x, y = pt(pos)
            q.bola(x, y, 28, None, m['branco'], 4)
            q.bola(x, y, 15, m['branco'])
        if preco:
            fim = t > self.ag['acende'] + .5
            n = 742000 if fim else random.Random(int(t * 14)).randrange(520000, 990000, 1000)
            q.txt(540, 1226, 'R$ ' + milhar(n), fonte(m['fonte_numero'], 104), m['branco'], 'm')
            q.txt(540, 1282, 'exemplo', fonte(m['fonte_rotulo'], 30), m['cinza'], 'm')


class Sol(Base):
    """O sol passa e as janelas acendem."""
    def desenhar(self, q, t):
        m = self.m
        p = vai(trecho(t, self.ini, max(1.2, self.fim - self.ini)))
        ang = math.pi * (1 - (.08 + .84 * p))
        cx, cy = 540 + 420 * math.cos(ang), 1080 - 440 * math.sin(ang)
        for r, k in ((128, .10), (98, .22), (68, 1)):
            q.bola(cx, cy, r, mix(m['fundo'], (255, 200, 87), k))
        q.ret(330, 760, 420, 530, 14, mix(m['cartao'], m['destaque'], .15), m['linha'], 3)
        for i in range(20):
            c, l = i % 4, i // 4
            k = max(0, 1 - abs((c + .5) / 4 - p) * 2.6)
            q.ret(362 + c * 92, 790 + l * 98, 72, 66, 6, mix(mix(m['cartao'], m['branco'], .06), (255, 214, 130), k))


ANIMACOES = {'anuncio': Anuncio, 'conversa': Conversa, 'barra': Barra, 'preco': Preco, 'predio': Predio, 'folha': Folha, 'celular': Celular,
             'coluna': Coluna, 'paradas': Paradas, 'planta': Planta, 'sol': Sol}
