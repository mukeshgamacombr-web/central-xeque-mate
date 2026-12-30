#!/usr/bin/env python3
"""Imóvel para investir x CDI. Uso: python3 investidor.py caso.json [saida.html]

Modos (campo "modo"):
  "pronto": compra, aluga (longo ou temporada) e vende em 5 e 10 anos.
  "planta": paga parcelas, repassa antes ou depois das chaves.
Todo percentual vem do caso.json, em fração (0.15 = 15%). O script não supõe taxa nenhuma.
Sempre 3 cenários: com menos de 3 o script para. Os campos estão em references/premissas.md.
"""
import base64, html, json, mimetypes, os, statistics, sys

def brl(v):
    return ("-" if v < 0 else "") + "R$ " + f"{abs(v):,.0f}".replace(",", ".")

def pct(v):
    return "?" if v is None else f"{v*100:.1f}".replace(".", ",") + "%"

def tir_mensal(fluxo):
    vpl = lambda t: sum(v / (1 + t) ** i for i, v in enumerate(fluxo))
    a, b = -0.99, 1.0
    if vpl(a) * vpl(b) > 0:
        return None
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if vpl(a) * vpl(m) > 0 else (a, m)
    return (a + b) / 2

def anual(m):
    return None if m is None else (1 + m) ** 12 - 1

def cdi_final(fluxo, cdi, ir):
    """Quanto o mesmo dinheiro daria no CDI: cada saída é aplicada e rende até o último mês."""
    n = len(fluxo) - 1
    tm = (1 + cdi) ** (1 / 12) - 1
    total = posto = 0
    for i, v in enumerate(fluxo):
        if v < 0:
            posto += -v
            total += -v * (1 + tm) ** (n - i)
    return posto, posto + (total - posto) * (1 - ir)

def renda_mensal(c):
    """Sobra mensal do aluguel, já com vacância e custos."""
    if c["tipo_aluguel"] == "temporada":
        bruto = c["diaria"] * 30.4 * c["ocupacao"]
        return bruto * (1 - c["taxa_plataforma"] - c["taxa_gestao"]) * (1 - c["ir_aluguel"]) - c["custo_fixo_mes"]
    ocup = (12 - c["meses_vago_ano"]) / 12
    bruto = c["aluguel"] * ocup
    custo_vago = c["custo_vago_mes"] * (1 - ocup)
    return bruto * (1 - c["taxa_gestao"]) * (1 - c["ir_aluguel"]) - custo_vago - c.get("custo_fixo_mes", 0)

def pronto(c, anos, valorizacao):
    entrada = c["preco"] * (1 + c["custos_compra"]) + c.get("mobilia", 0)
    sobra = renda_mensal(c)
    venda = c["preco"] * (1 + valorizacao) ** anos
    venda_liq = venda * (1 - c["corretagem_venda"])
    venda_liq -= max(0, venda_liq - c["preco"] * (1 + c["custos_compra"])) * c["ir_ganho"]
    fluxo = [-entrada] + [sobra] * (anos * 12)
    fluxo[-1] += venda_liq
    posto = entrada + sum(-v for v in fluxo[1:] if v < 0)
    # o aluguel que entra fica aplicado no CDI até o fim, para a comparação ser justa
    tm = (1 + c["cdi"] * (1 - c["ir_cdi"])) ** (1 / 12) - 1
    total = sum(sobra * (1 + tm) ** (anos * 12 - i) for i in range(1, anos * 12 + 1) if sobra > 0) + venda_liq
    # se o aluguel não cobre o mês, o que o cliente põe do bolso também renderia no CDI
    _, cdi = cdi_final([-entrada] + [min(0, sobra)] * (anos * 12), c["cdi"], c["ir_cdi"])
    return {"anos": anos, "valorizacao": valorizacao, "posto": posto, "lucro": total - posto,
            "tir": anual(tir_mensal(fluxo)), "lucro_cdi": cdi - posto}

def planta(c, preco_venda, mes_venda):
    """c["parcelas"]: [[mês, valor], ...] do extrato ou contrato, sem reprojetar correção."""
    fluxo = [0.0] * (mes_venda + 1)
    fluxo[0] -= c.get("ja_pago", 0) + c.get("taxa_cessao", 0) + c.get("itbi", 0)
    fluxo[0] -= c.get("comissao_compra", 0) * c["valor_contrato"]
    pago = c.get("ja_pago", 0)
    for mes, valor in c["parcelas"]:
        if mes <= mes_venda:
            fluxo[mes] -= valor
            pago += valor
    saldo = c["valor_contrato"] - pago  # o comprador da revenda assume o saldo
    custo = c["valor_contrato"] + c.get("taxa_cessao", 0) + c.get("itbi", 0) + c.get("comissao_compra", 0) * c["valor_contrato"]
    corretagem = preco_venda * c["corretagem_venda"]
    imposto = max(0, preco_venda - corretagem - custo) * c["ir_ganho"]
    fluxo[mes_venda] += preco_venda - saldo - corretagem - imposto
    posto, cdi = cdi_final(fluxo, c["cdi"], c["ir_cdi"])
    return {"mes": mes_venda, "venda": preco_venda, "posto": posto, "lucro": sum(fluxo),
            "tir": anual(tir_mensal(fluxo)), "lucro_cdi": cdi - posto}

def preco_para_empatar(c, mes):
    a, b = 0.0, c["valor_contrato"] * 10
    for _ in range(100):
        m = (a + b) / 2
        r = planta(c, m, mes)
        a, b = (m, b) if r["lucro"] < r["lucro_cdi"] else (a, m)
    return b

def valorizacao_para_empatar(c, anos):
    a, b = -0.5, 1.0
    for _ in range(100):
        m = (a + b) / 2
        r = pronto(c, anos, m)
        a, b = (m, b) if r["lucro"] < r["lucro_cdi"] else (a, m)
    return b

def preparar(c):
    """Completa os cenários, confere o que não pode faltar e devolve os avisos do topo da página."""
    c, avisos = dict(c), []
    if not c.get("cdi"):
        sys.exit("falta o 'cdi' do dia no caso.json (Banco Central ou B3)")
    if c["modo"] == "planta":
        if len(set(c["precos_venda"])) < 3:
            sys.exit("precos_venda precisa de 3 preços: o de compra (parado), um do meio e o da tabela ou dos parecidos")
    else:
        if c.get("valorizacoes") is None and c.get("indice"):
            i = c["indice"]
            # índice em queda: a queda, metade dela e parado. Índice em alta: parado, metade e ele inteiro.
            c["valorizacoes"] = sorted([0, i / 2, i])
            if i < 0:
                avisos.append(f"O preço na região caiu {pct(-i)} em 12 meses. A conta mostra essa queda, metade dela e o preço parado.")
        if len(set(c.get("valorizacoes") or [])) < 3:
            sys.exit("faltam cenários: passar 3 'valorizacoes' ou o 'indice' de 12 meses, que o script monta os 3")
        if c.get("indice_de"):
            avisos.append(f"A cidade não tem índice próprio. O número usado é este: {c['indice_de']}. Ele pode ser diferente do bairro.")
        if c["tipo_aluguel"] != "temporada" and c.get("alugueis"):
            c["alugueis"] = sorted(c["alugueis"])
            c["aluguel"] = statistics.median(c["alugueis"])
            if len(c["alugueis"]) < 3:
                avisos.append(f"A conta usa só {len(c['alugueis'])} anúncio{'s' if len(c['alugueis']) > 1 else ''} de aluguel parecido. Vale confirmar com uma administradora.")
        if not c.get("ir_aluguel"):
            avisos.append("A conta está SEM o imposto do aluguel. Com o imposto, sobra menos. Confirmar com o contador antes de decidir.")
    if not c.get("ir_ganho"):
        avisos.append("A conta está SEM o imposto do ganho na venda. Confirmar com o contador.")
    if c.get("cdi_menor") is None:
        avisos.append(f"A conta usa o CDI de hoje ({pct(c['cdi'])} ao ano) no prazo todo. Se ele cair, o banco rende menos do que está aqui.")
    elif not 0 < c["cdi_menor"] < c["cdi"]:
        sys.exit("cdi_menor precisa ser maior que zero e menor que o cdi")
    return c, avisos

def comparar(c):
    """Segunda tabela: o que muda com aluguel mais baixo ou mais alto e com o CDI menor."""
    casos = [("Como na tabela de cima", c)]
    if c["modo"] != "planta":
        a = [] if c["tipo_aluguel"] == "temporada" else c.get("alugueis") or []
        if len(set(a)) > 1:
            casos = [(f"Aluguel do meio, {brl(c['aluguel'])}", c), (f"Aluguel mais baixo, {brl(a[0])}", {**c, "aluguel": a[0]}),
                     (f"Aluguel mais alto, {brl(a[-1])}", {**c, "aluguel": a[-1]})]
    if c.get("cdi_menor") is not None:
        casos.append((f"CDI menor, {pct(c['cdi_menor'])} ao ano", {**c, "cdi": c["cdi_menor"]}))
    if len(casos) == 1:
        return None
    if c["modo"] == "planta":
        cab = ["O que muda"] + [f"Preço para empatar no mês {m}" for m in c["meses_venda"]]
        return cab, [[n] + [brl(preco_para_empatar(x, m)) for m in c["meses_venda"]] for n, x in casos]
    cab = ["O que muda", "Sobra por mês", "Empata em 5 anos se valorizar", "Empata em 10 anos se valorizar"]
    return cab, [[n, brl(renda_mensal(x))] + [pct(valorizacao_para_empatar(x, a)) + " ao ano" for a in (5, 10)] for n, x in casos]

def embutir(caminho, base):
    """Foto, logo e fonte vão dentro da página, para ela abrir em qualquer celular."""
    p = caminho if os.path.isabs(caminho) else os.path.join(base, caminho)
    if not os.path.isfile(p):
        sys.exit(f"não achei o arquivo da marca: {caminho}")
    tipo = "font/" + p.rsplit(".", 1)[-1].lower() if p.lower().endswith((".ttf", ".otf", ".woff", ".woff2")) else mimetypes.guess_type(p)[0]
    return f"data:{tipo};base64," + base64.b64encode(open(p, "rb").read()).decode()

def pagina(c, cab, linhas, notas, avisos, extra, base):
    e = lambda s: html.escape(str(s))
    m = c.get("marca", {})
    cor = {**c.get("cores", {}), **m.get("cores", {})}
    escuro, destaque = e(cor.get("escuro", "#0C0F24")), e(cor.get("destaque", "#506CAA"))
    faces, familia = "", {}
    for uso in ("titulo", "texto"):
        arq = m.get(f"fonte_{uso}")
        familia[uso] = "system-ui,sans-serif"
        if arq:
            faces += f"@font-face{{font-family:'marca-{uso}';src:url({embutir(arq, base)});font-weight:100 900}}"
            familia[uso] = f"'marca-{uso}',system-ui,sans-serif"
    def tabela(cab, linhas):
        corpo = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in l) + "</tr>" for l in linhas)
        return f"<div class=rola><table><tr>{''.join(f'<th>{e(x)}</th>' for x in cab)}</tr>{corpo}</table></div>"
    lista = lambda itens: "<ul>" + "".join(f"<li>{e(i)}</li>" for i in itens) + "</ul>"
    foto = f'<img class=foto src="{embutir(m["foto"], base)}" alt="">' if m.get("foto") else ""
    # co-branding: o logo do corretor sai junto com o da eXp; sem o dele, só o da eXp
    meu = f'<img class=logo src="{embutir(m["logo"], base)}" alt="">' if m.get("logo") else ""
    exp = embutir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "exp-logo.png"), base)
    logo = f'<span class=marcas>{meu}<img class=logo src="{exp}" alt="eXp Realty" style="filter:brightness(0)"></span>'
    nome = m.get("nome") or c.get("corretor", "")
    linha_nome = " · ".join(e(x) for x in (nome, m.get("empresa", "eXp Realty") if nome else "") if x)  # sem CRECI: regra 22
    contato = " · ".join(e(x) for x in (m.get("telefone"), m.get("email"), m.get("instagram")) if x)
    aviso = f"<section class=aviso><b>Antes de ler a conta</b>{lista(avisos)}</section>" if avisos else ""
    frase = f"<p class=frase>{e(c['frase_cliente'])}</p>" if c.get("frase_cliente") else ""
    muda = f"<h2>E se mudar?</h2>{tabela(*extra)}" if extra else ""
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(c['titulo'])}</title>
<style>{faces}@page{{size:A4 landscape;margin:12mm}}*{{box-sizing:border-box}}
body{{font:14px/1.5 {familia['texto']};color:{escuro};background:#fff;max-width:940px;margin:0 auto;padding:16px}}
h1,h2{{font-family:{familia['titulo']};line-height:1.2}}h1{{font-size:26px;margin:0 0 6px}}h2{{font-size:18px;margin:22px 0 6px}}
header{{background:{escuro};color:#fff;padding:20px;border-radius:10px;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.frase{{font-size:18px;border-left:4px solid {destaque};padding-left:12px;margin:18px 0}}
.aviso{{background:#FFF4D6;color:#4A3500;border-radius:10px;padding:12px 16px;margin:14px 0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}.aviso ul{{margin:4px 0 0;padding-left:18px}}
.rola{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;margin:14px 0;font-variant-numeric:tabular-nums}}
td,th{{border-bottom:1px solid #ddd;padding:7px;text-align:right}}td:first-child,th:first-child{{text-align:left}}th{{border-bottom:2px solid {destaque}}}
footer{{display:flex;gap:14px;align-items:center;border-top:2px solid {destaque};margin-top:22px;padding-top:14px}}.foto{{width:64px;height:64px;border-radius:50%;object-fit:cover}}.marcas{{margin-left:auto;display:flex;gap:14px;align-items:center}}.logo{{height:34px;max-width:150px;object-fit:contain}}
small{{color:#555;display:block;margin-top:12px}}</style></head>
<body><header><h1>{e(c['titulo'])}</h1>{e(c.get('data',''))}</header>
{aviso}{frase}{tabela(cab, linhas)}{lista(notas)}{muda}<h2>De onde vêm os números</h2>{lista(c.get('fontes', []))}
<footer>{foto}<div><b>{linha_nome}</b><br>{contato}</div>{logo}</footer>
<small>Simulação com as premissas acima. Não é promessa de ganho nem recomendação de investimento. Imposto: confirmar com o contador.</small></body></html>"""

def calcular(c):
    linhas, notas = [], []
    if c["modo"] == "planta":
        cab = ["Venda no mês", "Preço de venda", "Dinheiro posto", "Lucro", "Ao ano", "No CDI"]
        for mes in c["meses_venda"]:
            for p in c["precos_venda"]:
                r = planta(c, p, mes)
                linhas.append([mes, brl(p), brl(r["posto"]), brl(r["lucro"]), pct(r["tir"]), brl(r["lucro_cdi"])])
            notas.append(f"Para empatar com o CDI no mês {mes}, vender por {brl(preco_para_empatar(c, mes))}.")
    else:
        sobra = renda_mensal(c)
        base = c["preco"] * (1 + c["custos_compra"]) + c.get("mobilia", 0)
        notas.append(f"Sobra por mês: {brl(sobra)} ({pct(sobra*12/base)} ao ano sobre o dinheiro posto).")
        cab = ["Prazo", "Valorização ao ano", "Dinheiro posto", "Lucro", "Ao ano", "No CDI"]
        for anos in (5, 10):
            for v in sorted(c["valorizacoes"]):
                r = pronto(c, anos, v)
                linhas.append([f"{anos} anos", pct(v), brl(r["posto"]), brl(r["lucro"]), pct(r["tir"]), brl(r["lucro_cdi"])])
            notas.append(f"Em {anos} anos, empata com o CDI se o imóvel valorizar {pct(valorizacao_para_empatar(c, anos))} ao ano.")
    return cab, linhas, notas

def main():
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    c, avisos = preparar(c)
    cab, linhas, notas = calcular(c)
    extra = comparar(c)
    for a in avisos:
        print("AVISO:", a)
    print(" | ".join(cab))
    for l in linhas:
        print(" | ".join(str(x) for x in l))
    print("\n".join(notas))
    if extra:
        print(" | ".join(extra[0]))
        for l in extra[1]:
            print(" | ".join(l))
    if len(sys.argv) > 2:
        base = os.path.dirname(os.path.abspath(sys.argv[1]))
        with open(sys.argv[2], "w", encoding="utf-8") as saida:
            saida.write(pagina(c, cab, linhas, notas, avisos, extra, base))

if __name__ == "__main__":
    main()
