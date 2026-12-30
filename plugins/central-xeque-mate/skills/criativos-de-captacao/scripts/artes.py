#!/usr/bin/env python3
"""Artes paradas 4:5 (1080x1350), com os mesmos desenhos dos vídeos.

Uso: python3 artes.py artes.json PASTA_DE_SAIDA
artes.json: {"marca": {...}, "artes": [{"nome": "a1", "titulo": "...", "apoio": "...", "animacao": "anuncio", "dados": {...},
             "mostra": ["volta"], "esconde": ["carimbo"]}]}
Os desenhos são os de cenas.py, já no fim do movimento. "mostra" liga um acontecimento que só aparece a pedido
(volta, carimbo1, carimbo2, vira, anda, abre, um, dois, vendido) e "esconde" tira um que aparece sozinho.
"""
import json
import os
import sys
from PIL import Image, ImageChops
import cobranding
from cenas import ANIMACOES
from motor import H, S, W, Tela, botao, caber, fonte, paleta

ALTO, FAIXA = 1350, 150


def arte(a, m):
    if a.get('animacao') not in ANIMACOES:
        raise SystemExit(f"arte {a['nome']}: animação deve ser uma de {', '.join(ANIMACOES)}")
    if '[' in a['titulo'] + a.get('apoio', ''):
        raise SystemExit(f"arte {a['nome']}: falta preencher os colchetes")
    q = Tela(W, ALTO, m['fundo'])
    f, ls, tam = caber(a['titulo'], m['fonte_titulo'], 86, W - 150, 3, 56)
    y = 75 + tam
    for x in ls:
        q.txt(75, y, x, f, m['branco'])
        y += tam * 1.14
    topo = y - tam * .55
    f, ls, tam = caber(a['apoio'], m['fonte_texto'], 42, W - 150, 3, 32) if a.get('apoio') else (None, [], 0)
    faixa = FAIXA if m.get('nome') or m.get('com_logo') else 0   # sem assinatura nem logo, sem faixa
    base = ALTO - faixa - 40 - 108
    yy = base - 34 - (len(ls) - 1) * tam * 1.3 - tam * .25
    fim = yy - tam - 22
    for i, x in enumerate(ls):
        q.txt(75, yy + i * tam * 1.3, x, f, m['branco'])
    botao(q, m, a.get('botao') or 'Pedir meu estudo', 75, base, W - 150, 108, 1, m['fundo'])
    # o desenho mora em x 50 a 1030, y 535 a 1310 nos vídeos; aqui ele encolhe para o espaço que sobrou
    cls, dados = ANIMACOES[a['animacao']], dict(a.get('dados') or {})
    ag = {ev: 1e9 if v == 9 or ev in a.get('esconde', []) else 0 for ev, v in cls.PADRAO.items()}
    ag.update({ev: 0 for ev in a.get('mostra', [])})
    if 'mensagens' in dados:
        dados['mensagens'] = [dict(x, quando=0) for x in dados['mensagens']]
    d = Tela(W, H, m['fundo'])
    cls(m, dados, ag, 0, 50).desenhar(d, 40)
    d = d.img.crop((0, 535 * S, W * S, 1310 * S))
    fundo = Image.new('RGB', d.size, m['fundo'])
    cx = ImageChops.difference(d.convert('RGB'), fundo).getbbox()
    d = d.crop(cx)
    k = min((fim - topo) * S / d.height, (W - 130) * S / d.width, 1.05)
    if k < .5:
        raise SystemExit(f"arte {a['nome']}: texto demais, o desenho ficou pequeno. Encurtar")
    d = d.resize((round(d.width * k), round(d.height * k)), Image.LANCZOS)
    q.img.paste(d, ((W * S - d.width) // 2, round((topo + (fim - topo) / 2) * S - d.height / 2)))
    # faixa clara com quem assina
    if faixa:
        q.ret(0, ALTO - faixa, W, faixa, 0, m['claro'])
    meio = ALTO - FAIXA / 2
    if m.get('nome'):
        q.txt(75, meio + (0 if m.get('assinatura') else 14), m['nome'], fonte(m['fonte_titulo'], 42), m['tinta'])
        if m.get('assinatura'):
            q.txt(75, meio + 42, m['assinatura'], fonte(m['fonte_texto'], 28), m['tinta'])
    # sem logo, salvo pedido do corretor ("com_logo"); com pedido, o dele junto com o da eXp
    if m.get('com_logo'):
        lg = cobranding.dupla(m.get('logo'), 80 * S, m['claro'], larg_max=480 * S)
        q.img.paste(lg, (round((W - 75) * S - lg.width), round(meio * S - lg.height / 2)), lg)
    return q.img.reduce(S)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding='utf-8'))
    m = paleta(cfg.get('marca'))
    os.makedirs(sys.argv[2], exist_ok=True)
    for a in cfg['artes']:
        saida = os.path.join(sys.argv[2], a['nome'] + '.png')
        arte(a, m).save(saida)
        print(saida)
