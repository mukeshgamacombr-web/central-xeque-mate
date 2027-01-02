#!/usr/bin/env python3
"""Modelos de criativo com decoração virtual. Uso: python3 decorado.py plano.json

plano.json:
{"modelo": "como-pode-ficar" | "antes-e-depois" | "video",
 "saida": "pasta",
 "marca": {"fonte_titulo": "arquivo.ttf", "fonte_texto": "arquivo.ttf", "cor_texto": "#FFFFFF"},   (opcional)
 "itens": [...],
 "voz": "voz.wav"   (só no vídeo, opcional)}

como-pode-ficar e video: itens = [{"foto", "texto", "decorada": true|false, "foco": 0.0 a 1.0, "seg": 3}]
antes-e-depois: itens = [{"real", "decorada", "texto", "foco"}]
Travas: toda imagem decorada leva a etiqueta; toda peça precisa mostrar o imóvel como está hoje.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageOps

ETIQUETA = "Decoração virtual ilustrativa"
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "..", "fontes")


def cor(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def falha(msg):
    sys.exit("PAROU: " + msg)


plano = json.load(open(sys.argv[1], encoding="utf-8"))
base = os.path.dirname(os.path.abspath(sys.argv[1]))
modelo, itens = plano["modelo"], plano["itens"]
saida = os.path.join(base, plano.get("saida", "saida"))
os.makedirs(saida, exist_ok=True)
marca = plano.get("marca") or {}
F_TIT = marca.get("fonte_titulo") or os.path.join(FONTES, "LibreCaslonText-Regular.ttf")
F_TXT = marca.get("fonte_texto") or os.path.join(FONTES, "Manrope-SemiBold.ttf")
COR = cor(marca.get("cor_texto", "#FFFFFF"))

if modelo not in ("como-pode-ficar", "antes-e-depois", "video"):
    falha("modelo desconhecido: " + modelo)
if modelo != "antes-e-depois":
    if not any(i.get("decorada") for i in itens):
        falha("nenhuma imagem marcada como decorada")
    if not any(not i.get("decorada") for i in itens):
        falha("falta mostrar o imóvel como está hoje (um item com decorada: false)")
    if any("decorada" not in i for i in itens):
        falha("diga em cada item se a foto é decorada (true) ou real (false)")


def abrir(nome, w, h, foco=0.5):
    im = ImageOps.exif_transpose(Image.open(os.path.join(base, nome))).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(foco, 0.5))


def quebrar(d, texto, fonte, largura):
    linhas = []
    for paragrafo in texto.split("\n"):
        linha = ""
        for palavra in paragrafo.split():
            teste = (linha + " " + palavra).strip()
            if d.textlength(teste, font=fonte) <= largura or not linha:
                linha = teste
            else:
                linhas.append(linha)
                linha = palavra
        linhas.append(linha)
    return linhas


def sombra(camada, y0, y1, sai=0):
    d = ImageDraw.Draw(camada)
    for y in range(y0, y1):
        a = int(190 * min(1, (y - y0) / 160))
        if sai:  # some aos poucos embaixo, sem faixa marcada
            a = int(a * min(1, (y1 - y) / sai))
        d.line([(0, y), (camada.width, y)], fill=(15, 10, 6, a))


def etiqueta(camada, texto, x, y):
    d = ImageDraw.Draw(camada)
    f = ImageFont.truetype(F_TXT, 30)
    w = d.textlength(texto, font=f)
    d.rounded_rectangle([x, y, x + w + 36, y + 54], 8, fill=(0, 0, 0, 170))
    d.text((x + 18, y + 27), texto, font=f, fill=(255, 255, 255, 255), anchor="lm")


def escrever(camada, texto, fim, largura, x0, tam=64, limite=None):
    """Texto alinhado à esquerda que termina em y=fim."""
    d = ImageDraw.Draw(camada)
    f = ImageFont.truetype(F_TIT, tam)
    linhas = quebrar(d, texto, f, largura)
    alt = int(tam * 1.22)
    y = fim - alt * len(linhas)
    if limite and y < limite:
        falha("texto comprido demais: " + texto[:60])
    for i, linha in enumerate(linhas):
        d.text((x0, y + i * alt), linha, font=f, fill=COR + (255,), stroke_width=1, stroke_fill=(0, 0, 0, 120))


def camada_card(w, h, item, vertical):
    c = Image.new("RGBA", (w, h))
    if vertical:  # 9:16, safe zone de anúncio: nada abaixo de y=1250
        sombra(c, 700, 1600, sai=360)
        escrever(c, item.get("texto", ""), 1240, 790, 70, limite=750)
        if item.get("decorada"):
            etiqueta(c, ETIQUETA, 70, 300)
    else:
        sombra(c, h - 520, h)
        escrever(c, item.get("texto", ""), h - 90, w - 180, 90, limite=h - 480)
        if item.get("decorada"):
            etiqueta(c, ETIQUETA, 90, 90)
    return c


def salvar(im, camada, nome):
    Image.alpha_composite(im.convert("RGBA"), camada).convert("RGB").save(os.path.join(saida, nome), quality=93)


def folha(nomes):
    ims = [Image.open(os.path.join(saida, n)) for n in nomes]
    alt = 675
    ims = [i.resize((int(i.width * alt / i.height), alt)) for i in ims]
    f = Image.new("RGB", (sum(i.width for i in ims) + 8 * (len(ims) - 1), alt), "white")
    x = 0
    for i in ims:
        f.paste(i, (x, 0))
        x += i.width + 8
    f.save(os.path.join(saida, "_folha.jpg"), quality=85)


if modelo == "como-pode-ficar":
    nomes = []
    for n, item in enumerate(itens, 1):
        nomes.append(f"{n:02d}.jpg")
        salvar(abrir(item["foto"], 1080, 1350, item.get("foco", 0.5)), camada_card(1080, 1350, item, False), nomes[-1])
    folha(nomes)
elif modelo == "antes-e-depois":
    nomes = []
    for n, item in enumerate(itens, 1):
        tela = Image.new("RGB", (1080, 1350), "white")
        tela.paste(abrir(item["real"], 1080, 672, item.get("foco", 0.5)), (0, 0))
        tela.paste(abrir(item["decorada"], 1080, 672, item.get("foco", 0.5)), (0, 678))
        c = Image.new("RGBA", (1080, 1350))
        sombra(c, 1000, 1350)
        etiqueta(c, "Hoje", 40, 40)
        etiqueta(c, ETIQUETA, 40, 718)
        escrever(c, item.get("texto", ""), 1310, 1000, 40, tam=46, limite=1030)
        nomes.append(f"{n:02d}.jpg")
        salvar(tela, c, nomes[-1])
    folha(nomes)
else:
    segs = [float(i.get("seg", 3)) for i in itens]
    voz = plano.get("voz") and os.path.join(base, plano["voz"])
    if voz:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz]))
        fator = (dur + 0.6) / sum(segs)
        segs = [s * fator for s in segs]
    with tempfile.TemporaryDirectory() as tmp:
        partes, quadros = [], []
        for n, (item, seg) in enumerate(zip(itens, segs)):
            abrir(item["foto"], 2160, 3840, item.get("foco", 0.5)).save(f"{tmp}/f{n}.jpg", quality=95)
            camada_card(1080, 1920, item, True).save(f"{tmp}/c{n}.png")
            q = round(seg * 30)
            filtro = (f"[0]zoompan=z='1+0.08*on/{q}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={q}:s=2160x3840:fps=30,"
                      "scale=1080:1920[bg];[bg][1]overlay=0:0,format=yuv420p")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/f{n}.jpg", "-i", f"{tmp}/c{n}.png",
                            "-filter_complex", filtro, "-frames:v", str(q), "-c:v", "libx264", "-crf", "21", f"{tmp}/p{n}.mp4"], check=True)
            partes.append(f"file '{tmp}/p{n}.mp4'")
            nome = f"quadro-{n + 1:02d}.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(seg / 2), "-i", f"{tmp}/p{n}.mp4", "-frames:v", "1",
                            os.path.join(saida, nome)], check=True)
            quadros.append(nome)
        open(f"{tmp}/l.txt", "w").write("\n".join(partes))
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt"]
        cmd += (["-i", voz, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "160k"] if voz else [])
        cmd += ["-c:v", "copy", "-movflags", "+faststart", os.path.join(saida, "video.mp4")]
        subprocess.run(cmd, check=True)
    folha(quadros)
print("pronto:", saida)
