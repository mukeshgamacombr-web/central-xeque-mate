#!/usr/bin/env python3
"""Comprovante de visita (SÓ visita direta; fica com o corretor, nunca vai ao proprietário).
Uso: python3 comprovante_visita.py dados.json saida.pdf      Precisa de: pip install reportlab
dados.json: {"corretor": "Ana Lima", "creci": "00.000-PR", "creci_juridico": "CRECI-J 36654-J SP · 7947 PR",
 "cliente_nome_completo": "...", "cpf": "000.000.000-00", "endereco": "...", "codigo": "NX-0000",
 "data": "10/01/2027", "hora": "11:00", "respondida_em": "10/01/2027, às 11:20",
 "declaracao": "o texto exato que o cliente marcou na ficha"}
"""
import json, os, re, sys
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

if len(sys.argv) != 3:
    sys.exit(__doc__)
d = json.load(open(sys.argv[1], encoding="utf-8"))
if d.get("parceiro"):
    sys.exit("Parei: visita em parceria não tem comprovante com CPF.")
for k in ("corretor", "cliente_nome_completo", "cpf", "endereco", "data", "declaracao", "respondida_em"):
    if not d.get(k):
        sys.exit(f"Parei: falta '{k}'. Sem isso o comprovante não sai.")
if len(d["cliente_nome_completo"].split()) < 2:
    sys.exit("Parei: falta o nome completo do cliente (nome e sobrenome).")
cpf = re.sub(r"\D", "", d["cpf"])
if len(cpf) != 11:
    sys.exit("Parei: o CPF precisa ter 11 números.")
cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
AQUI = os.path.dirname(os.path.abspath(__file__))
pdfmetrics.registerFont(TTFont("R", os.path.join(AQUI, "fontes", "Manrope-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("B", os.path.join(AQUI, "fontes", "Manrope-Bold.ttf")))
pdfmetrics.registerFontFamily("R", normal="R", bold="B")
t = ParagraphStyle("t", fontName="R", fontSize=11, leading=17, textColor=HexColor("#111111"))
h = ParagraphStyle("h", parent=t, fontName="B", fontSize=20, leading=26)
m = ParagraphStyle("m", parent=t, fontSize=8, leading=12, textColor=HexColor("#666666"))
P = lambda r, v: Paragraph(f"<b>{r}:</b> {escape(str(v))}", t)
quando = d["data"] + (f", às {d['hora']}" if d.get("hora") else "")
imovel = d["endereco"] + (f" (código {d['codigo']})" if d.get("codigo") else "")
f = [Paragraph("Comprovante de visita", h), Spacer(1, 16),
     P("Cliente", d["cliente_nome_completo"]), P("CPF", cpf), Spacer(1, 10),
     P("Imóvel visitado", imovel), P("Data da visita", quando),
     P("Corretor", d["corretor"] + (f" · CRECI {d['creci']}" if d.get("creci") else "")), Spacer(1, 16),
     Paragraph("<b>Declaração marcada pelo cliente</b>", t), Paragraph(escape(d["declaracao"]), t), Spacer(1, 16),
     Paragraph(f"Registro tirado da ficha eletrônica de visita respondida em {escape(d['respondida_em'])}. "
               "Contém dados pessoais: guardar em pasta que o proprietário não acessa.", m)]
if d.get("creci_juridico"):
    f.append(Paragraph("eXp Realty Brasil · " + escape(d["creci_juridico"]), m))
SimpleDocTemplate(sys.argv[2], pagesize=A4, leftMargin=56, rightMargin=56, topMargin=56, bottomMargin=56,
                  title="Comprovante de visita", author=d["corretor"]).build(f)
print("ok:", sys.argv[2])
