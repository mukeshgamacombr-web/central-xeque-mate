#!/usr/bin/env python3
"""Tira o fundo da foto do corretor, no computador, sem mandar a foto para lugar nenhum.
Uso: python3 recorte.py foto.jpg saida.png      Precisa de: pip install onnxruntime numpy pillow
Fica uma pessoa só: a maior e mais ao centro. Foto que já vem sem fundo passa direto.
"""
import os
import sys

from PIL import Image, ImageFilter, ImageOps

MODELO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modelos", "recorte-modnet.onnx")


def _uma_pessoa(a):
    """Zera o que não está ligado à maior mancha perto do meio (braço ou pé de quem passou atrás)."""
    import numpy as np
    k = max(1, max(a.shape) // 320)
    m = a[::k, ::k] > 110
    h, w = m.shape
    visto = np.zeros(m.shape, bool)
    melhor, nota = None, 0
    for y0, x0 in zip(*np.nonzero(m)):
        if visto[y0, x0]:
            continue
        pilha, mancha = [(y0, x0)], []
        visto[y0, x0] = True
        while pilha:
            y, x = pilha.pop()
            mancha.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not visto[ny, nx]:
                    visto[ny, nx] = True
                    pilha.append((ny, nx))
        cx = sum(x for _, x in mancha) / len(mancha)
        n = len(mancha) * (1.5 - abs(cx / w - 0.5) * 2)
        if n > nota:
            melhor, nota = mancha, n
    if melhor is None:
        return a
    fica = np.zeros(m.shape, "uint8")
    for y, x in melhor:
        fica[y, x] = 255
    fica = Image.fromarray(fica).filter(ImageFilter.MaxFilter(5)).resize((a.shape[1], a.shape[0]), Image.BILINEAR)
    return np.minimum(a, np.asarray(fica))


def recortar(caminho):
    """Devolve a pessoa em RGBA, cortada rente."""
    im = ImageOps.exif_transpose(Image.open(caminho))
    if "A" in im.getbands() and im.getchannel("A").getextrema()[0] < 20:
        rgba = im.convert("RGBA")
    else:
        try:
            import numpy as np
            import onnxruntime as ort
        except ImportError:
            sys.exit("recorte: falta instalar (pip install onnxruntime numpy)")
        rgb = im.convert("RGB")
        k = min(512 / min(rgb.size), 1024 / max(rgb.size))
        w, h = [max(32, round(v * k / 32) * 32) for v in rgb.size]
        x = (np.asarray(rgb.resize((w, h), Image.BILINEAR), np.float32) - 127.5) / 127.5
        s = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
        a = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
        a = Image.fromarray((a.clip(0, 1) * 255).astype("uint8")).resize(rgb.size, Image.BILINEAR)
        rgba = rgb.convert("RGBA")
        rgba.putalpha(Image.fromarray(_uma_pessoa(np.asarray(a))))
    caixa = rgba.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    if not caixa:
        sys.exit("recorte: não achei uma pessoa nesta foto")
    return rgba.crop(caixa)


if __name__ == "__main__":
    recortar(sys.argv[1]).save(sys.argv[2])
    print(sys.argv[2])
