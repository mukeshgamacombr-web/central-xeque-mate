#!/usr/bin/env python3
"""Imóvel para investir x CDI. Uso: python3 investidor.py caso.json [saida.html]

Modos (campo "modo"):
  "pronto": compra, aluga (longo ou temporada) e vende em 5 e 10 anos.
  "planta": paga parcelas, repassa antes ou depois das chaves.
Todo percentual vem do caso.json, em fração (0.15 = 15%). O script não supõe taxa nenhuma.
"""
import html, json, sys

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
    _, cdi = cdi_final([-entrada] + [0] * (anos * 12), c["cdi"], c["ir_cdi"])
    return {"anos": anos, "valorizacao": valorizacao, "posto": posto, "lucro": total - posto,
            "tir": anual(tir_mensal(fluxo)), "lucro_cdi": cdi - entrada}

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
            for v in c["valorizacoes"]:
                r = pronto(c, anos, v)
                linhas.append([f"{anos} anos", pct(v), brl(r["posto"]), brl(r["lucro"]), pct(r["tir"]), brl(r["lucro_cdi"])])
            notas.append(f"Em {anos} anos, empata com o CDI se o imóvel valorizar {pct(valorizacao_para_empatar(c, anos))} ao ano.")
    return cab, linhas, notas

def main():
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    cab, linhas, notas = calcular(c)
    print(" | ".join(cab))
    for l in linhas:
        print(" | ".join(str(x) for x in l))
    print("\n".join(notas))
    if len(sys.argv) > 2:
        e = lambda s: html.escape(str(s))
        cor = c.get("cores", {})
        escuro, destaque = e(cor.get("escuro", "#0C0F24")), e(cor.get("destaque", "#506CAA"))
        t = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in l) + "</tr>" for l in linhas)
        fontes = "".join(f"<li>{e(f)}</li>" for f in c.get("fontes", []))
        pag = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{e(c['titulo'])}</title>
<style>@page{{size:A4 landscape;margin:12mm}}body{{font:13px/1.45 system-ui,sans-serif;color:{escuro};max-width:900px;margin:0 auto}}
header{{background:{escuro};color:#fff;padding:18px;border-radius:10px;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
table{{width:100%;border-collapse:collapse;margin:14px 0}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:right}}th{{border-bottom:2px solid {destaque}}}small{{color:#666}}</style></head>
<body><header><h1>{e(c['titulo'])}</h1>{e(c.get('corretor',''))} · {e(c.get('data',''))}</header>
<table><tr>{''.join(f'<th>{e(x)}</th>' for x in cab)}</tr>{t}</table>
<ul>{''.join(f'<li>{e(n)}</li>' for n in notas)}</ul><h3>De onde vêm os números</h3><ul>{fontes}</ul>
<small>Simulação com as premissas acima. Não é promessa de ganho nem recomendação de investimento. Imposto: confirmar com o contador.</small></body></html>"""
        open(sys.argv[2], "w", encoding="utf-8").write(pag)

if __name__ == "__main__":
    main()
