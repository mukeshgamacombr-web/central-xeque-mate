"""Co-branding: a marca do corretor sai SEMPRE junto com o logo da eXp Realty.
Sem logo do corretor, sai só o da eXp. O da eXp é sempre branco (fundo escuro) ou preto (fundo claro).
"""
import os
from PIL import Image, ImageDraw, ImageStat

EXP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-exp.png")


def _rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c[:3])


def _luz(c):
    r, g, b = _rgb(c)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def fundo_de(img, caixa):
    """Cor média do pedaço da arte onde o logo vai cair (serve para foto também)."""
    x0, y0, x1, y1 = (int(v) for v in caixa)
    pedaco = img.crop((max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1))).convert("RGB")
    return tuple(int(v) for v in ImageStat.Stat(pedaco).mean)


def _cortar(im):
    bb = im.getchannel("A").getbbox()
    return im.crop(bb) if bb else im


def _pintar(im, cor):
    nova = Image.new("RGBA", im.size, _rgb(cor) + (255,))
    nova.putalpha(im.getchannel("A"))
    return nova


def dupla(corretor, alt, fundo, tinta=None, larg_max=None):
    """[logo do corretor | logo da eXp], com o logo da eXp na altura `alt`.
    corretor: caminho, imagem ou None. fundo: cor atrás do logo. tinta: recolore o logo do corretor.
    larg_max: se a dupla passar disso, encolhe inteira."""
    preto_ou_branco = (255, 255, 255) if _luz(fundo) < 0.55 else (0, 0, 0)
    alt = max(1, int(alt))
    exp = _cortar(Image.open(EXP).convert("RGBA"))
    exp = _pintar(exp.resize((max(1, round(exp.width * alt / exp.height)), alt), Image.LANCZOS), preto_ou_branco)
    if corretor is None or corretor == "":
        junto = exp
    else:
        lg = corretor if isinstance(corretor, Image.Image) else Image.open(corretor)
        lg = _cortar(lg.convert("RGBA"))
        k = min(alt / lg.height, alt * 3 / lg.width)
        lg = lg.resize((max(1, round(lg.width * k)), max(1, round(lg.height * k))), Image.LANCZOS)
        if tinta is not None:
            lg = _pintar(lg, tinta)
        else:  # logo que sumiria no fundo sai em branco ou preto
            alfa = lg.getchannel("A").point(lambda a: 255 if a > 128 else 0)
            media = ImageStat.Stat(lg.convert("RGB"), alfa).mean if alfa.getbbox() else None
            if media and abs(_luz(media) - _luz(fundo)) < 0.25:
                lg = _pintar(lg, preto_ou_branco)
        vao, fio = max(2, round(alt * 0.3)), max(1, alt // 40)
        junto = Image.new("RGBA", (lg.width + 2 * vao + fio + exp.width, alt), (0, 0, 0, 0))
        junto.paste(lg, (0, (alt - lg.height) // 2), lg)
        ImageDraw.Draw(junto).rectangle((lg.width + vao, 0, lg.width + vao + fio - 1, alt), fill=preto_ou_branco + (140,))
        junto.paste(exp, (lg.width + 2 * vao + fio, 0), exp)
    if larg_max and junto.width > larg_max:
        k = larg_max / junto.width
        junto = junto.resize((max(1, int(larg_max)), max(1, round(junto.height * k))), Image.LANCZOS)
    return junto
