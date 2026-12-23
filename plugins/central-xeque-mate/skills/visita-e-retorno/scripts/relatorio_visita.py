#!/usr/bin/env python3
"""Relatório da visita ao proprietário, em uma página. Uso: python3 relatorio_visita.py dados.json saida.pdf
Precisa de: pip install reportlab pillow

dados.json (o que não existir, deixar de fora; nada do comprador que o identifique):
{"corretor": "Ana Lima", "assinatura": "Associada à eXp Realty Brasil · CRECI 00.000-PR", "telefone": "(41) 90000-0000",
 "creci_juridico": "CRECI-J 36654-J SP · 7947 PR",
 "logo": "logo-da-marca.png (sem = eXp)", "cor": "#E4202B",
 "subtitulo": "O que o cliente achou do apartamento de vocês",
 "endereco": "Rua Exemplo 100, apto 12 · Bairro, Cidade/UF", "codigo": "NX-0000", "anunciado": "R$ 500.000",
 "cliente": "Marina" (só o primeiro nome),
 "data": "10/01/2027", "hora": "11:00", "parceiro": {"nome": "Bia Souza", "creci": "F 00000"},
 "foto": "fachada.jpg",
 "respostas": [{"notas": {"Localização": 5, "Tamanho": 4, "Planta (distribuição dos cômodos)": 4, "Acabamento": 3,
      "Estado de conservação": 3, "Áreas comuns": 2, "Valor do condomínio": 4, "Preço do imóvel": 2}}],
 "tem_condominio": true, "compraria": "Talvez", "valor": "R$ 470.000",
 "gostou": "...", "menos_gostou": "...", "mudaria": "...", "proximo_passo": "...",
 "respondida_em": "10/01/2027, às 11:20"}
Nota "Não se aplica" (ou ausente) fica fora da média. Sem condomínio, saem "Áreas comuns" e "Valor do condomínio".
"""
import io, json, os, re, sys
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
ARQ = os.path.abspath(sys.argv[1]); BASE = os.path.dirname(ARQ)
d = json.load(open(ARQ, encoding="utf-8"))

for k in ("corretor", "endereco", "data", "respostas", "proximo_passo"):
    if not d.get(k):
        sys.exit(f"Parei: falta '{k}'.")
for k in ("comprador", "nome_comprador", "cpf", "outros", "outros_imoveis"):
    if k in d or any(k in r for r in d["respostas"]):
        sys.exit(f"Parei: '{k}' não entra no relatório do proprietário.")
livre = " ".join(str(d.get(k, "")) for k in ("gostou", "menos_gostou", "mudaria", "proximo_passo"))
for nome, padrao in {"e-mail": r"[\w.+-]+@[\w-]+\.\w+", "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
                     "telefone": r"\(?\b\d{2}\)?[\s-]?9?\d{4}[\s-]?\d{4}\b"}.items():
    if re.search(padrao, livre):
        sys.exit(f"Parei: há {nome} no texto. O proprietário não recebe isso.")

fora = set() if d.get("tem_condominio", True) else {"Áreas comuns", "Valor do condomínio"}
somas = {}
for r in d["respostas"]:
    for criterio, n in r.get("notas", {}).items():
        if criterio in fora or str(n).strip() not in {"1", "2", "3", "4", "5"}:
            continue
        somas.setdefault(criterio, []).append(int(n))
if not somas:
    sys.exit("Parei: nenhuma nota de 1 a 5. Sem ficha respondida, o retorno é só mensagem.")
notas = sorted(((c, sum(v) / len(v)) for c, v in somas.items()), key=lambda x: -x[1])
num = lambda v: (f"{v:.1f}".rstrip("0").rstrip(".")).replace(".", ",")
media = f"{sum(v for _, v in notas) / len(notas):.1f}".replace(".", ",")
varias = len(d["respostas"]) > 1

pdfmetrics.registerFont(TTFont("R", os.path.join(AQUI, "fontes", "Manrope-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("B", os.path.join(AQUI, "fontes", "Manrope-Bold.ttf")))
cor = d.get("cor", "#E4202B")
if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
    sys.exit("Parei: cor precisa ser como #E4202B.")
cor = HexColor(cor)
TINTA, CINZA, FUNDO = HexColor("#111111"), HexColor("#666666"), HexColor("#F3F3F3")
achar = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)

L, A = A4
M = 46
W = L - 2 * M
c = Canvas(sys.argv[2], pagesize=A4)
c.setTitle("Relatório da visita"); c.setAuthor(d["corretor"])

def txt(x, y, s, fonte="R", tam=10, cor_=TINTA, direita=False):
    c.setFont(fonte, tam); c.setFillColor(cor_)
    (c.drawRightString if direita else c.drawString)(x, y, str(s))

def par(x, y, s, largura, fonte="R", tam=10, cor_=TINTA):
    p = Paragraph(escape(str(s)), ParagraphStyle("p", fontName=fonte, fontSize=tam, leading=tam * 1.4, textColor=cor_))
    _, h = p.wrap(largura, A); p.drawOn(c, x, y - h)
    return y - h

# cabeçalho
logo = achar(d["logo"]) if d.get("logo") else os.path.join(AQUI, "logo-exp.png")
if not d.get("logo"):  # o arquivo da eXp é branco: pinta de escuro para o papel
    alfa = Image.open(logo).convert("RGBA").getchannel("A")
    logo = Image.new("RGBA", alfa.size, "#0C0F24"); logo.putalpha(alfa); logo = logo.crop(alfa.getbbox())
im = ImageReader(logo); iw, ih = im.getSize(); k = min(120 / iw, 46 / ih)
c.drawImage(im, M, A - 36 - ih * k, iw * k, ih * k, mask="auto")
txt(L - M, A - 46, d["corretor"], "B", 10, direita=True)
for i, s in enumerate(x for x in (d.get("assinatura"), d.get("telefone")) if x):
    txt(L - M, A - 60 - i * 13, s, tam=9, cor_=CINZA, direita=True)
c.setFillColor(cor); c.rect(M, A - 96, W, 3, fill=1, stroke=0)

txt(M, A - 130, "Relatório da visita", "B", 24)
txt(M, A - 149, d.get("subtitulo", "O que o cliente achou do seu imóvel"), tam=11, cor_=CINZA)

# caixa do imóvel, com a foto à direita
topo, alt_min = A - 166, 92 if d.get("foto") else 0
larg = W - (150 if d.get("foto") else 0)
linhas = [(d["endereco"], "B", 11)]
info = " · ".join(x for x in (d.get("codigo") and f"Código {d['codigo']}", d.get("anunciado") and f"Anunciado por {d['anunciado']}") if x)
if info: linhas.append((info, "R", 9.5))
cliente = str(d.get("cliente", "")).strip()
if len(cliente.split()) > 1:
    sys.exit("Parei: em 'cliente' vai só o primeiro nome.")
quando = (f"Visita de {cliente} em " if cliente else "Visita em ") + d["data"]
quando += (f", às {d['hora']}" if d.get("hora") else "")
p = d.get("parceiro")
if p and p.get("nome"):
    quando += f", em parceria com {p['nome']}" + (f" (CRECI {p['creci']})" if p.get("creci") else "")
linhas.append((quando + ".", "R", 9.5))

def caixa(desenhar):
    y = topo - 14
    for s, f, t in linhas:
        est = ParagraphStyle("p", fontName=f, fontSize=t, leading=t * 1.45, textColor=TINTA)
        pr = Paragraph(escape(s), est); _, h = pr.wrap(larg - 28, A)
        if desenhar: pr.drawOn(c, M + 14, y - h)
        y -= h + 2
    return topo - y + 12

alt = max(caixa(False), alt_min)
c.setFillColor(FUNDO); c.rect(M, topo - alt, larg, alt, fill=1, stroke=0)
caixa(True)
if d.get("foto"):
    foto = ImageOps.exif_transpose(Image.open(achar(d["foto"]))).convert("RGB")
    foto = ImageOps.fit(foto, (600, max(1, int(600 * alt / 142))))
    b = io.BytesIO(); foto.save(b, "JPEG", quality=85); b.seek(0)
    c.drawImage(ImageReader(b), L - M - 142, topo - alt, 142, alt)
y = topo - alt - 36

# três números
blocos = [(f"{media} de 5", f"média das {len(notas)} notas" + (f", {len(d['respostas'])} respostas" if varias else ""))]
if d.get("compraria"): blocos.append((d["compraria"], "se compraria o imóvel"))
if d.get("valor"): blocos.append((d["valor"], "valor que faria sentido para o cliente"))
for i, (grande, leg) in enumerate(blocos):
    x = M + i * W / 3
    t = 22
    while pdfmetrics.stringWidth(str(grande), "B", t) > W / 3 - 12 and t > 10: t -= 1
    txt(x, y, grande, "B", t)
    par(x, y - 7, leg, W / 3 - 14, tam=9, cor_=CINZA)
y -= 42
c.setStrokeColor(HexColor("#CCCCCC")); c.line(M, y, L - M, y)

y -= 24
txt(M, y, "As notas do cliente, de 1 a 5" + (" (média)" if varias else ""), "B", 11.5)
y -= 24
for criterio, n in notas:
    txt(M, y, criterio, tam=10)
    c.setFillColor(HexColor("#E8E8E8")); c.rect(M + 215, y - 1, 250, 10, fill=1, stroke=0)
    c.setFillColor(TINTA); c.rect(M + 215, y - 1, 50 * n, 10, fill=1, stroke=0)
    txt(L - M, y, num(n), "B", 10, direita=True)
    y -= 20

def bloco(x, y, titulo, texto, largura):
    txt(x, y, titulo, "B", 11.5)
    return par(x, y - 9, texto, largura)

y -= 14
pares = [(t, d.get(k)) for t, k in (("O que mais gostou", "gostou"), ("O que menos gostou", "menos_gostou")) if d.get(k)]
if pares:
    y = min(bloco(M + i * (W / 2), y, t, s, W / 2 - 16) for i, (t, s) in enumerate(pares)) - 26
for titulo, k in (("O que precisaria mudar para comprar", "mudaria"), ("Próximo passo", "proximo_passo")):
    if d.get(k):
        y = bloco(M, y, titulo, d[k], W) - 26
if y < 80:
    sys.exit("Parei: o texto não cabe em uma página. Encurte as respostas longas.")

c.setStrokeColor(HexColor("#CCCCCC")); c.line(M, 66, L - M, 66)
rodape = "Fonte: ficha de visita respondida pelo cliente" + (f" em {d['respondida_em']}" if d.get("respondida_em") else "") + \
         ". É a opinião de um visitante, não um estudo de mercado."
fim = par(M, 58, rodape, W, tam=8, cor_=CINZA)
if d.get("creci_juridico"):
    txt(M, fim - 11, "eXp Realty Brasil · " + d["creci_juridico"], tam=8, cor_=CINZA)
c.save()
print(f"ok: {sys.argv[2]} · média {media} de 5 · {len(notas)} notas")
