#!/usr/bin/env python3
"""Monta o PDF do comprador. Uso: python3 montar.py dados.json busca.pdf

dados.json:
{"comprador": "Marina", "corretor": "Bruno Souza", "assinatura": "corretor · eXp Realty",
 "whatsapp": "5541999999999", "cor": "#506CAA", "fundo": "#0C0F24", "atualizado": "22/12",
 "imoveis": [{"nome": "...", "bairro": "...", "quartos": 3, "m2": 92, "vagas": 2,
              "preco": "R$ 690 mil", "situacao": "marcada|visitado|visitar", "nota": "Visita sexta, 10h",
              "link": "https://... (obrigatório: o anúncio do imóvel)"}],
 "falta": ["Comprovante de renda"], "proximo": "Sexta, 10h: visita ao Aroeira.", "encerrada": false}
O campo "whatsapp" é o do CORRETOR (botão de falar).
"""
import html, json, re, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
zap = re.sub(r"\D", "", str(d.pop("whatsapp", "")))
for i in d.get("imoveis", []):
    u = str(i.get("link", ""))
    if not re.match(r"https://[^\s\"<>]+$", u) or "wa.me" in u or "whatsapp" in u:
        sys.exit(f"Parei: falta o link do anúncio (https) em: {i.get('nome', '?')}.")
semlink = {**d, "imoveis": [{k: v for k, v in i.items() if k != "link"} for i in d.get("imoveis", [])]}
texto = json.dumps(semlink, ensure_ascii=False)
PROIBIDO = {"e-mail": r"[\w.+-]+@[\w-]+\.\w+", "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
            "telefone": r"\(?\b\d{2}\)?[\s-]?9?\d{4}[\s-]?\d{4}\b"}
for nome, padrao in PROIBIDO.items():
    if re.search(padrao, texto):
        sys.exit(f"Parei: há {nome} nos dados. A página não leva isso.")
if len(d["comprador"].split()) > 1:
    sys.exit("Parei: use só o primeiro nome do comprador.")
for k in ("cor", "fundo"):
    if k in d and not re.fullmatch(r"#[0-9a-fA-F]{6}", d[k]):
        sys.exit(f"Parei: {k} precisa ser uma cor como #506CAA.")
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

e = lambda v: html.escape(str(v))
cor, fundo = HexColor(d.get("cor", "#506CAA")), HexColor(d.get("fundo", "#0C0F24"))
texto_ = ParagraphStyle("t", fontName="Helvetica", fontSize=13, leading=19, textColor=HexColor("#0C0F24"))
titulo = ParagraphStyle("h", parent=texto_, fontName="Helvetica-Bold", fontSize=11, textColor=cor, spaceBefore=18, spaceAfter=8)
nome = ParagraphStyle("n", parent=texto_, fontName="Helvetica-Bold", fontSize=15, spaceBefore=8)
menor = ParagraphStyle("m", parent=texto_, fontSize=11, leading=15, textColor=HexColor("#555b73"))

def topo(c, doc):
    largura, altura = A4
    c.setFillColor(fundo); c.rect(0, altura - 105, largura, 105, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica", 10)
    c.drawString(48, altura - 40, f'{d["corretor"]} · {d.get("assinatura", "")}')
    c.setFont("Helvetica-Bold", 21); c.drawString(48, altura - 74, f'{d["comprador"]}, sua busca do imóvel')
    c.setFillColor(HexColor("#777777")); c.setFont("Helvetica", 9)
    c.drawString(48, 30, f'Atualizado em {d.get("atualizado", "")}. Valores são os anunciados e podem mudar.')

f = [Spacer(1, 50)]
if d.get("encerrada"):
    f.append(Paragraph("Busca encerrada. Obrigado por confiar em mim.", texto_))
else:
    if d.get("imoveis"):
        f.append(Paragraph("SEPARADOS PARA VOCÊ", titulo))
    for i in d.get("imoveis", []):
        v = i.get("vagas")
        dados = [i.get("bairro"), i.get("quartos") and f'{i["quartos"]} quartos', i.get("m2") and f'{i["m2"]} m²',
                 v and f'{v} vaga{"s" if v != 1 else ""}', i.get("preco")]
        f += [Paragraph(e(i["nome"]), nome), Paragraph(" · ".join(e(x) for x in dados if x), menor),
              Paragraph("<b>%s</b>" % e(i.get("nota", "")), menor),
              Paragraph(f'<a href="{e(i["link"])}" color="{d.get("cor", "#506CAA")}"><u>Ver fotos e detalhes</u></a>', menor)]
    if d.get("falta"):
        f.append(Paragraph("O QUE FALTA DE VOCÊ", titulo))
        f += [Paragraph("• " + e(x), texto_) for x in d["falta"]]
    if d.get("proximo"):
        f += [Paragraph("PRÓXIMO PASSO", titulo), Paragraph(e(d["proximo"]), texto_)]
if zap:
    f += [Spacer(1, 24), Paragraph(f'<a href="https://wa.me/{zap}" color="{d.get("cor", "#506CAA")}"><b>Falar com {e(d["corretor"].split()[0])} no WhatsApp</b></a>', texto_)]
SimpleDocTemplate(sys.argv[2], pagesize=A4, leftMargin=48, rightMargin=48, topMargin=80, bottomMargin=60,
                  title=f'Sua busca · {d["comprador"]}', author=d["corretor"]).build(f, onFirstPage=topo)
print("ok:", sys.argv[2])
