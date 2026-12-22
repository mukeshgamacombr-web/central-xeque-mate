#!/usr/bin/env python3
"""Vídeo 9:16 de motion graphics, no tempo da voz do corretor.

python3 video.py plano.json --tempos            mostra quando cada frase começa e acaba, sem desenhar nada
python3 video.py plano.json --quadros prova.jpg 1 folha com vários momentos do vídeo, para conferir
python3 video.py plano.json                     monta o MP4
Com --curto no fim, qualquer um dos três usa só as frases do campo "curto" do plano, da mesma gravação.

Com "video" (a gravação do corretor, uma ou várias), cada cena diz a "tela":
  cheio      só o corretor, com a frase embaixo e, se quiser, "balao": {"texto": "...", "quando": "nome"}
  dividido   animação em cima, corretor embaixo ("rosto_y" sobe ou desce o recorte)
  animacao   só o desenho, a voz continua

O plano está explicado em references/animacoes.md, e os 5 prontos estão em planos/. Sem "voz", o tempo sai do tamanho de cada frase.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from PIL import Image
from motor import FPS, H, S, W, Frase, Tela, botao, caber, fonte, largura, paleta, parede, sai, trecho
from cenas import ANIMACOES, Final

FINAL = 2.8
DIVISA = 1030                                                              # onde começa o corretor na tela dividida
TONS = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
        'zscale=t=bt709:m=bt709:r=tv,format=yuv420p')                     # vídeo HDR de iPhone vira cor normal


def lista(x):
    return x if isinstance(x, list) else [x]


def textos(x):
    if isinstance(x, str):
        return [x]
    return [t for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []) for t in textos(y)]


def separar(arqs, pasta):
    """Tira os quadros das gravações, já em 1080x1920 e 30 por segundo."""
    for n, arq in enumerate(arqs):
        cor = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', arq],
                             capture_output=True, text=True).stdout
        vf = (TONS + ',' if 'arib-std-b67' in cor or 'smpte2084' in cor else '') + f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}'
        os.makedirs(f'{pasta}/{n}')
        if subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', arq, '-an', '-vf', vf, '-q:v', '2', f'{pasta}/{n}/%05d.jpg']).returncode or not os.listdir(f'{pasta}/{n}'):
            raise SystemExit(f'não consegui abrir o vídeo: {arq}')


def silabas(p):
    p = re.sub(r'\d', 'aba', p.lower())                                    # número falado é longo
    return max(1, len(re.findall(r'[aeiouáâãàéêíóôõú]+', p))) + .6


def distribuir(frases, trechos, voz=None):
    """Reparte a fala entre as frases e as palavras. Troca de frase gruda na pausa mais perto,
    e sem pausa perto, no ponto mais baixo da voz."""
    falado = [b - a for a, b in trechos]
    total = sum(falado)

    def real(s):                                                           # segundo de fala -> segundo do vídeo
        for (a, b), d in zip(trechos, falado):
            if s <= d + 1e-6:
                return a + s
            s -= d
        return trechos[-1][1]

    def baixo(r):                                                          # quanto andar para cair entre duas palavras
        if voz is None:
            return 0
        from som import SR
        n = int(.03 * SR)
        passos = [i * .02 for i in range(-22, 23)]
        fim = trechos[-1][1]
        return min((d for d in passos if .1 < r + d < fim - .1),
                   key=lambda d: float((voz[int((r + d) * SR) - n:int((r + d) * SR) + n] ** 2).mean()) * (1 + abs(d)), default=0)
    pesos = [[silabas(p) for p in f] for f in frases]
    k = total / sum(map(sum, pesos))
    cortes, ac = [0], 0
    pausas = [sum(falado[:i]) for i in range(1, len(falado))]
    for ps in pesos[:-1]:
        ac += sum(ps) * k
        perto = [p for p in pausas if abs(p - ac) < .9 and p > cortes[-1] + .3]
        if perto:
            cortes.append(min(perto, key=lambda p: abs(p - ac)))
        else:
            cortes.append(ac + baixo(real(ac)))
    cortes.append(total)
    out = []
    for ps, a, b in zip(pesos, cortes, cortes[1:]):
        s, linha = a, []
        for w in ps:
            d = (b - a) * w / sum(ps)
            linha.append((real(s + .02), real(s + d)))
            s += d
        out.append(linha)
    return out


def sem_voz(frases):
    t, out = .1, []
    for f in frases:
        linha = []
        for p in f:
            d = silabas(p) * .135
            linha.append((t, t + d))
            t += d
        out.append(linha)
        t += .45
    return out


def encurtar(plano, f):
    """O filme curto: as frases de plano["curto"]["cenas"], recortadas da mesma gravação."""
    c = plano.get('curto')
    if not c:
        raise SystemExit('o plano não tem o campo "curto"')
    quais = [n - 1 for n in c['cenas']]
    novo = dict(plano, cenas=[], _tempos=[], _cortes=[], saida='-curto'.join(os.path.splitext(plano['saida'])),
                botao_desde=c.get('botao_desde', {'cena': 2}), final=dict(plano['final'], segundos=2.3))
    voz, agora, ritmo = [], 0, plano.get('ritmo', 1.1)
    if f.voz is not None:
        from som import SR
        import numpy as np
    for n, i in enumerate(quais):
        tp = f.tempos[i]
        antes = tp[0][0] - f.tempos[i - 1][-1][1] if i else tp[0][0]
        depois = f.tempos[i + 1][0][0] - tp[-1][1] if i + 1 < len(f.tempos) else .3
        a, b = tp[0][0] - max(0, min(.12, antes / 2)), tp[-1][1] + max(0, min(.18, depois / 2))
        novo['_tempos'].append([(x - a + agora, y - a + agora) for x, y in tp])
        for x, y, arq, ox, _ in plano.get('_cortes', []):                  # os mesmos pedaços da imagem do corretor
            u, v = max(x, a), min(y, b)
            if v - u > .02:
                novo['_cortes'].append((u - a + agora, v - a + agora, arq, ox + (u - x) * ritmo, ox + (v - x) * ritmo))
        if f.voz is not None:
            som = f.voz[int(a * SR):int(b * SR)].copy()
            k = min(len(som) // 2, int(.012 * SR))
            som[:k] *= np.linspace(0, 1, k)
            som[-k:] *= np.linspace(1, 0, k)
            voz += [som, np.zeros(int(.22 * SR), som.dtype)]
            agora += (len(som) + len(voz[-1])) / SR
        else:
            agora += b - a + .22
        cena = {k: v for k, v in plano['cenas'][i].items() if k not in ('inicio', 'fim')}
        cena.update(c.get('ajustes', {}).get(str(i + 1), {}))
        if 'mensagens' in (cena.get('dados') or {}):
            cena['dados'] = dict(cena['dados'], mensagens=[dict(x, cena=n + 1) for x in cena['dados']['mensagens']])
        novo['cenas'].append(cena)
    curto = Filme(novo)
    if voz:
        curto.voz = np.concatenate(voz)
    return novo, curto


def limpar(p):
    return re.sub(r'[^\wà-úÀ-Ú]', '', p).lower()


class Filme:
    def __init__(self, plano, com_som=True):
        self.p, self.m = plano, paleta(plano.get('marca'))
        cs = plano['cenas']
        self.telas = [c.get('tela', 'animacao') for c in cs]
        for i, (c, tela) in enumerate(zip(cs, self.telas), 1):
            if tela not in ('cheio', 'dividido', 'animacao'):
                raise SystemExit(f'cena {i}: tela deve ser cheio, dividido ou animacao')
            if tela != 'animacao' and not plano.get('video'):
                raise SystemExit(f'cena {i}: a tela {tela} precisa da gravação do corretor em "video"')
            if tela != 'cheio' and not c.get('animacao'):
                raise SystemExit(f'cena {i}: falta a animação')
        palavras = [c['fala'].replace('*', '').split() for c in cs]
        self.voz = None
        if plano.get('_tempos'):
            tempos = plano['_tempos']
        elif plano.get('voz') or plano.get('video'):
            import som
            self.ritmo = plano.get('ritmo', 1.1)
            self.voz, trechos, origem = som.preparar_voz(lista(plano.get('video') or plano['voz']), self.ritmo)
            plano['_cortes'] = [(a, b) + o for (a, b), o in zip(trechos, origem)]
            tempos = distribuir(palavras, trechos, self.voz)
        else:
            tempos = sem_voz(palavras)
        for c, tp in zip(cs, tempos):                                      # acerto à mão: {"inicio": 3.1, "fim": 5.2}
            if 'inicio' in c or 'fim' in c:
                a, b = c.get('inicio', tp[0][0]), c.get('fim', tp[-1][1])
                e = (b - a) / (tp[-1][1] - tp[0][0])
                tp[:] = [(a + (x - tp[0][0]) * e, a + (y - tp[0][0]) * e) for x, y in list(tp)]
        self.tempos = tempos
        self.frases = [Frase(self.m, c['fala'], tp, acesa=not i, y=1268 if self.telas[i] == 'cheio' else None, topo=296 if self.telas[i] == 'dividido' else None) for i, (c, tp) in enumerate(zip(cs, tempos))]
        self.final_ini = tempos[-1][-1][1] + .3
        self.dur = round((self.final_ini + plano['final'].get('segundos', FINAL)) * FPS) / FPS
        self.troca = [0] + [max(tempos[i - 1][-1][1] + .05, tempos[i][0][0] - .2) for i in range(1, len(cs))] + [self.final_ini + .35]
        # cenas seguidas com a mesma animação são um objeto só, que continua na tela
        self.blocos, i = [], 0
        while i < len(cs):
            j = i
            while j + 1 < len(cs) and cs[j + 1].get('animacao') == cs[i].get('animacao') and not cs[j + 1].get('nova'):
                j += 1
            nome = cs[i].get('animacao')
            if not nome:
                i = j + 1
                continue
            if nome not in ANIMACOES:
                raise SystemExit(f'cena {i + 1}: animação deve ser uma de {", ".join(ANIMACOES)}')
            cls, dados, ag = ANIMACOES[nome], {}, {}
            ini, fim = self.troca[i], self.troca[j + 1]
            for k in range(i, j + 1):
                dados.update(cs[k].get('dados') or {})
                for ev, onde in (cs[k].get('quando') or {}).items():
                    ag[ev] = self.achar(k, onde)
            for ev, f in cls.PADRAO.items():                               # 9 = só acontece se o plano pedir
                ag.setdefault(ev, ini + (fim - ini) * f if f < 9 else 1e9)
            if 'mensagens' in dados:
                dados['mensagens'] = [dict(x, quando=self.achar(x['cena'] - 1 if 'cena' in x else i, x['quando'])) for x in dados['mensagens']]
                ant = ini
                for x in dados['mensagens']:                               # uma mensagem nunca atropela a outra
                    x['quando'] = ant = max(x['quando'], ant + (.35 if x['de'] == 'ele' else .7))
            self.blocos.append((nome, cls(self.m, dados, ag, ini, fim), ini, fim, ag, dados))
            i = j + 1
        self.final = Final(self.m, plano['final'], self.final_ini)
        self.fundo, self.ciclo = parede(self.m)
        if 'cheio' in self.telas:                                          # escurece embaixo, para a frase ler em cima do vídeo
            self.degrade = Image.new('L', (1, H))
            self.degrade.putdata([round(225 * trecho(y, 930, 330)) for y in range(H)])
            self.degrade = self.degrade.resize((W, H))
        b = plano.get('botao_desde')
        self.botao = self.achar(b['cena'] - 1, b.get('quando', 'inicio')) if b else None

    def achar(self, cena, onde):
        """'inicio', 'fim', um número (segundos depois do começo da frase) ou uma palavra da frase."""
        tp = self.tempos[cena]
        if onde == 'inicio':
            return tp[0][0]
        if onde == 'fim':
            return tp[-1][1]
        if isinstance(onde, (int, float)):
            return tp[0][0] + onde
        ps = [limpar(x) for x in self.p['cenas'][cena]['fala'].split()]
        if limpar(onde) not in ps:
            raise SystemExit(f'cena {cena + 1}: a palavra "{onde}" não está na frase')
        return tp[ps.index(limpar(onde))][0]

    def pessoa(self, t):
        """O quadro da gravação que corresponde ao segundo t do vídeo, com os mesmos cortes da voz."""
        cs, r = self.p['_cortes'], self.p.get('ritmo', 1.1)
        n = max([k for k, c in enumerate(cs) if t >= c[0]], default=0)
        a, b, arq, oa, ob = cs[n]
        s = oa + (t - a) * r
        if t > b and n + 1 < len(cs) and t > (b + cs[n + 1][0]) / 2:       # metade da pausa já é o trecho seguinte
            n += 1
            a, b, arq, oa, ob = cs[n]
            s = oa - (a - t) * r
        pasta = f"{self.p['_quadros']}/{arq}"
        q = max(1, min(len(os.listdir(pasta)), round(s * FPS) + 1))
        im = Image.open(f'{pasta}/{q:05d}.jpg').convert('RGB')
        pulos = sum(1 for x, y in zip(cs[:n], cs[1:n + 1]) if x[2] != y[2] or y[3] - x[4] > .7)
        if pulos % 2:                                                      # aproxima um pouco a cada corte, para o pulo não aparecer
            im = im.resize((W, H), Image.LANCZOS, box=(W * .035, H * .02, W * .965, H * .95))
        return im

    def objetos(self, q, t):
        for nome, obj, ini, fim, _, _ in self.blocos:
            if ini <= t < fim + .18:
                limpo = None
                a = min(1 if ini == 0 else trecho(t, ini, .2), 1 - trecho(t, fim, .18) if fim < self.final_ini else 1)
                if a < 1:
                    limpo = q.img.copy()
                obj.desenhar(q, t)
                if limpo is not None:
                    q = Tela(img=Image.blend(limpo, q.img, a))
        return q

    def balao(self, q, i, t):
        b = self.p['cenas'][i].get('balao')
        a = trecho(t, self.achar(i, b.get('quando', 'inicio')), .3) if b else 0
        if a <= 0:
            return
        f, ls, _ = caber(b['texto'], self.m['fonte_texto'], 40, 620, 3)
        w, h = max(largura(x, f) for x in ls) + 64, len(ls) * 52 + 40
        c = Tela(w, h)
        c.ret(0, 0, w, h, 24, (0, 92, 75))
        for n, x in enumerate(ls):
            c.txt(32, 60 + n * 52, x, f, (255, 255, 255))
        q.colar(c, W - 60 - w, 280 - (1 - sai(a)) * 30, a)

    def quadro(self, t):
        m = self.m
        if t < self.final_ini + .33:
            i = max(k for k in range(len(self.frases)) if t >= self.troca[k])
            tela = self.telas[i]
            if tela == 'cheio':
                im = self.pessoa(t)
                im.paste(Image.new('RGB', (W, H), m['fundo']), (0, 0), self.degrade)
                q = Tela(img=im.resize((W * S, H * S), Image.BILINEAR))
                self.balao(q, i, t)
            else:
                y = round(t * 26) % self.ciclo * S
                q = Tela(img=self.fundo.crop((0, y, W * S, y + H * S)))
                if tela == 'dividido':
                    q.img.paste(m['fundo'], (0, 480 * S, W * S, DIVISA * S))
                    c = self.objetos(Tela(W, H, m['fundo']), t).img.crop((0, 530 * S, W * S, 1312 * S))
                    k = 520 / 782
                    c = c.resize((round(W * S * k), 520 * S), Image.LANCZOS)
                    q.img.paste(c, ((W * S - c.width) // 2, 495 * S))
                    topo = int(self.p['cenas'][i].get('rosto_y', self.p.get('rosto_y', 260)))
                    p = self.pessoa(t).crop((0, topo, W, topo + H - DIVISA))
                    q.img.paste(p.resize((W * S, (H - DIVISA) * S), Image.BILINEAR), (0, DIVISA * S))
                    q.ret(0, DIVISA - 4, W, 8, 0, m['destaque'])
                else:
                    q = self.objetos(q, t)
            self.frases[i].desenhar(q, t, m['fundo'], sombra=tela == 'cheio')
            if self.botao is not None and t > self.botao and tela != 'dividido':        # na dividida ele cobriria o rosto
                botao(q, m, self.p['final'].get('botao') or 'Pedir meu estudo', 130, 1330, 820, 116, trecho(t, self.botao, .25), m['fundo'])
        else:
            q = Tela(W, H, m['claro'])
        if t >= self.final_ini:
            self.final.desenhar(q, t)
        return q.img.reduce(S)

    def eventos(self):
        ev = [(self.final_ini, 'sopro'), (self.final_ini + .75, 'clique')]
        for i, c in enumerate(self.p['cenas']):
            if c.get('balao'):
                ev.append((self.achar(i, c['balao'].get('quando', 'inicio')), 'mensagem'))
        for nome, obj, ini, fim, ag, dados in self.blocos:
            if nome == 'anuncio':
                ev.append((ag['carimbo'] + .1, 'carimbo'))
                n = ini
                while n < ag['dispara']:
                    ev.append((n, 'tique'))
                    n += .5
                ev += [(ag['dispara'] + .85 * (k / 14) ** 1.7, 'tique') for k in range(14)]
                if 'link' in ag:
                    ev.append((ag['link'] + .2, 'clique'))
            for a in ('carimbo1', 'carimbo2'):
                if ag.get(a, 1e9) < 1e8:
                    ev.append((ag[a] + .1, 'carimbo'))
            for a in ('p1', 'p2', 'p3', 'meu', 'volta', 'para', 'pouco', 'real', 'um', 'dois', 'acende', 'corrige'):
                if ag.get(a, 1e9) < 1e8:
                    ev.append((ag[a], 'clique'))
            if nome == 'conversa':
                ev += [(x['quando'], 'mensagem') for x in dados['mensagens']]
        return ev


_filme = None


def _abrir(p):
    global _filme
    _filme = Filme(p)


def _um(n):
    return _filme.quadro(n / FPS).tobytes()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        montar(tmp)


def montar(tmp):
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    plano = json.load(open(sys.argv[1], encoding='utf-8'))
    aberto = [x for x in textos([plano['cenas'], plano['final']]) if '[' in x]
    if aberto:
        raise SystemExit(f'falta preencher os colchetes: {aberto[0]}')
    if plano.get('video') or plano.get('voz'):
        for arq in lista(plano.get('video') or plano['voz']):
            if not os.path.isfile(arq):
                raise SystemExit(f'não achei a gravação: {arq}')
    f = Filme(plano)
    if '--curto' in sys.argv:
        plano, f = encurtar(plano, f)
    if '--tempos' in sys.argv:
        for i, (c, tp) in enumerate(zip(plano['cenas'], f.tempos), 1):
            print(f'{i:2d}  {tp[0][0]:5.2f} a {tp[-1][1]:5.2f}  {c["fala"]}')
        return print(f'tela final em {f.final_ini:.2f}, duração {f.dur:.1f} s')
    if plano.get('video'):
        plano['_quadros'] = os.path.join(tmp, 'quadros')
        separar(lista(plano['video']), plano['_quadros'])
    if '--quadros' in sys.argv:
        saida = sys.argv[sys.argv.index('--quadros') + 1]
        n = 18
        folha = Image.new('RGB', (6 * 366, 3 * 650), '#777777')
        for i in range(n):
            im = f.quadro((i + .5) * f.dur / n).resize((360, 640), Image.LANCZOS)
            folha.paste(im, (i % 6 * 366, i // 6 * 650))
        folha.save(saida, quality=88)
        return print(saida)
    import som
    total = round(f.dur * FPS)
    virada = next((b[2] for b in f.blocos if b[0] == 'conversa'), f.dur * .5)
    p2 = dict(plano, _tempos=f.tempos)
    wav = os.path.join(tmp, 'som.wav')
    som.mixar(wav, f.dur, f.voz, f.eventos(), virada, f.final_ini, plano.get('musica', True))
    g = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                          '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', plano['saida']], stdin=subprocess.PIPE)
    with Pool(max(1, os.cpu_count() or 1), _abrir, (p2,)) as pool:
        for n, b in enumerate(pool.imap(_um, range(total), 2)):
            g.stdin.write(b)
    g.stdin.close()
    if g.wait():
        raise SystemExit('o ffmpeg falhou ao montar o vídeo')
    print(plano['saida'], f'{f.dur:.1f} s', f'{os.path.getsize(plano["saida"]) / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
