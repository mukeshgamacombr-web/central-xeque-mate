#!/usr/bin/env python3
"""Fotos do anúncio: olhar todas, escolher e entregar prontas para o Nexus.

1) python3 fotos.py olhar <pasta das fotos> <pasta de saída>
   Lê a pasta e as subpastas. Gera folhas de miniaturas numeradas (folha-01.jpg...) e
   lista.txt com os avisos de cada foto: parecida com outra, escura, borrada, pequena.
2) python3 fotos.py montar <pasta das fotos> <escolhidas.txt> <pasta de saída> [documento.pdf ...]
   escolhidas.txt tem uma foto por linha, na ordem do anúncio: caminho | ambiente
   (destaque do imóvel: caminho | ambiente | destaque)
   Gera fotos-e-documentos.zip (01-fachada.jpg, 02-..., documentos/) e escolhidas-01.jpg.

Os avisos ajudam, mas não decidem: pessoa, placa, documento e entulho só se vê olhando as folhas.
Precisa de Pillow (pip install pillow). Foto HEIC de iPhone: pip install pillow-heif.
"""
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

EXTENSOES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
MINIMO, MAXIMO = 20, 30          # fotos por anúncio
LADO_MINIMO = 500                # limite do Nexus
LADO_MAXIMO = 2400
PESO_MAXIMO = 6 * 1024 * 1024    # limite do Nexus por foto
PESO_DOCUMENTO = 8 * 1024 * 1024
POR_FOLHA, COLUNAS = 20, 5


def abrir(caminho):
    with Image.open(caminho) as im:
        im.draft("RGB", (LADO_MAXIMO, LADO_MAXIMO))
        return ImageOps.exif_transpose(im).convert("RGB")


def tamanho_original(caminho):
    with Image.open(caminho) as im:
        return im.size


def sem_acento(texto):
    """A fonte embutida no Pillow não desenha todos os acentos."""
    return unicodedata.normalize("NFKD", texto.replace("·", "-")).encode("ascii", "ignore").decode()


def assinatura(im):
    p = list(im.convert("L").resize((9, 8), Image.LANCZOS).tobytes())
    return sum(1 << (l * 8 + c) for l in range(8) for c in range(8) if p[l * 9 + c] > p[l * 9 + c + 1])


def nitidez(im):
    cinza = ImageOps.contain(im.convert("L"), (640, 640))
    borda = cinza.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], 1, 128))
    # A moldura de 1 px não passa pelo filtro: fora da conta.
    return ImageStat.Stat(borda.crop((1, 1, borda.width - 1, borda.height - 1))).var[0]


def folhas(itens, saida, prefixo, por_folha=POR_FOLHA):
    """itens = [(rótulo, imagem pequena)]"""
    larg, alt, faixa = 320, 240, 30
    fonte = ImageFont.load_default(18)
    nomes = []
    for n in range(0, len(itens), por_folha):
        parte = itens[n:n + por_folha]
        linhas = -(-len(parte) // COLUNAS)
        folha = Image.new("RGB", (larg * COLUNAS, (alt + faixa) * linhas), "white")
        d = ImageDraw.Draw(folha)
        for i, (rotulo, mini) in enumerate(parte):
            x, y = (i % COLUNAS) * larg, (i // COLUNAS) * (alt + faixa)
            folha.paste(mini, (x + (larg - mini.width) // 2, y + faixa + (alt - mini.height) // 2))
            d.text((x + 6, y + 4), sem_acento(rotulo)[:34], fill="black", font=fonte)
        nome = f"{prefixo}-{n // por_folha + 1:02d}.jpg"
        folha.save(saida / nome, quality=85)
        nomes.append(nome)
    return nomes


def miniatura(im):
    return ImageOps.contain(im, (312, 236))


def olhar(pasta, saida):
    saida.mkdir(parents=True, exist_ok=True)
    arquivos = sorted(p for p in pasta.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSOES
                      and saida.resolve() not in p.resolve().parents and not p.name.startswith("._"))
    itens, linhas, vistas, falhas = [], [], [], []
    for p in arquivos:
        rel = p.relative_to(pasta).as_posix()
        try:
            lados = tamanho_original(p)
            im = abrir(p)
        except Exception as erro:
            falhas.append(f"não abriu: {rel} ({type(erro).__name__})")
            continue
        n = len(itens) + 1
        avisos = []
        if min(lados) < LADO_MINIMO:
            avisos.append(f"pequena ({lados[0]}x{lados[1]}), o Nexus recusa")
        if ImageStat.Stat(im.convert("L")).mean[0] < 60:
            avisos.append("escura")
        if nitidez(im) < 40:
            avisos.append("parece borrada")
        a = assinatura(im)
        iguais = [m for m, b in vistas if bin(a ^ b).count("1") <= 8]
        if iguais:
            avisos.append("parecida com a " + ", ".join(map(str, iguais)))
        vistas.append((n, a))
        itens.append((f"{n} · {p.name}", miniatura(im)))
        linhas.append(f"{n} | {rel} | {'; '.join(avisos) or 'sem aviso'}")
    if not itens:
        sys.exit("Nenhuma foto encontrada nessa pasta.\n" + "\n".join(falhas))
    nomes = folhas(itens, saida, "folha")
    (saida / "lista.txt").write_text("\n".join(linhas + falhas) + "\n", encoding="utf-8")
    print("\n".join(linhas + falhas))
    print(f"\n{len(itens)} fotos em {len(nomes)} folha(s): {', '.join(nomes)}. Abra TODAS antes de escolher.")


def apelido(texto):
    return re.sub(r"[^a-z0-9]+", "-", sem_acento(texto).lower()).strip("-") or "foto"


def pronta(im):
    """JPEG sem os dados da câmera (local, data), dentro do limite do Nexus."""
    im.thumbnail((LADO_MAXIMO, LADO_MAXIMO), Image.LANCZOS)
    for qualidade in (90, 82, 74, 60):
        b = BytesIO()
        im.save(b, "JPEG", quality=qualidade)
        if b.tell() <= PESO_MAXIMO:
            break
    return b.getvalue()


def montar(pasta, lista, saida, documentos):
    escolhidas, erros = [], []
    for linha in lista.read_text(encoding="utf-8-sig").splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        campos = [c.strip() for c in linha.split("|")]
        if len(campos) < 2 or not campos[1]:
            erros.append(f"linha sem ambiente: {linha}")
            continue
        p = pasta / campos[0]
        if not p.is_file():
            erros.append(f"foto não encontrada: {campos[0]}")
        elif p in [e[0] for e in escolhidas]:
            erros.append(f"foto repetida na lista: {campos[0]}")
        elif min(tamanho_original(p)) < LADO_MINIMO:
            erros.append(f"pequena demais para o Nexus: {campos[0]}")
        else:
            escolhidas.append((p, campos[1], len(campos) > 2 and campos[2].lower() == "destaque"))
    for d in documentos:
        if not d.is_file():
            erros.append(f"documento não encontrado: {d}")
        elif d.stat().st_size > PESO_DOCUMENTO:
            erros.append(f"documento com mais de 8 MB, o Nexus recusa: {d.name}")
    if erros or not escolhidas:
        sys.exit("Nada foi montado. Corrija:\n- " + "\n- ".join(erros or ["a lista está vazia"]))

    saida.mkdir(parents=True, exist_ok=True)
    itens = []
    with zipfile.ZipFile(saida / "fotos-e-documentos.zip", "w", zipfile.ZIP_STORED) as z:
        for n, (p, ambiente, _) in enumerate(escolhidas, 1):
            im = abrir(p)
            itens.append((f"{n:02d} · {ambiente}", miniatura(im)))
            z.writestr(f"{n:02d}-{apelido(ambiente)}.jpg", pronta(im))
        for d in documentos:
            z.write(d, f"documentos/{d.name}")
    nomes = folhas(itens, saida, "escolhidas", MAXIMO)

    total = len(escolhidas)
    print(f"{total} fotos e {len(documentos)} documento(s) em fotos-e-documentos.zip. Folha: {', '.join(nomes)}")
    if total < MINIMO:
        print(f"AVISO: faltam {MINIMO - total} fotos para o mínimo de {MINIMO}.")
    if total > MAXIMO:
        print(f"AVISO: {total - MAXIMO} fotos acima do máximo de {MAXIMO}.")
    destaque = {apelido(a) for _, a, d in escolhidas if d}
    for a, q in Counter(apelido(a) for _, a, _ in escolhidas).items():
        limite = 3 if a in destaque else 2
        if q > limite:
            print(f"AVISO: {q} fotos de {a}; o limite é {limite}.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "olhar":
        olhar(Path(a[1]), Path(a[2]))
    elif len(a) >= 4 and a[0] == "montar":
        montar(Path(a[1]), Path(a[2]), Path(a[3]), [Path(d) for d in a[4:]])
    else:
        sys.exit(__doc__)
