#!/usr/bin/env python3
"""Traduz uma proposta de compra em números que o proprietário entende.

Uso: python3 traduzir.py proposta.json
Saída: texto com o quadro da proposta (para o Dossiê e para a ligação).

proposta.json (exemplo em proposta-exemplo.json):
{
  "anunciado": 540000,          # preço no anúncio hoje
  "decisao": 500000,            # preço de decisão combinado com o proprietário (piso)
  "comissao": 0.05,             # da oferta.md do corretor
  "selic": 0.1375,              # Selic do dia (conferir antes)
  "custo_mes": 1200,            # condomínio + IPTU + luz/água mínimos por mês, pagos pelo proprietário
  "fila_meses": 7.5,            # do ## Estudo (ritmo), quanto tempo falta em média para vender
  "provavel": 515000,           # o do meio da faixa do ## Estudo: o preço que a região paga hoje
  "propostas": [
    {"nome": "Proposta 1", "valor": 470000,
     "sinal": 20000, "dias_escritura": 60,
     "forma": "financiado", "entrada": 94000, "fgts": 0,
     "permuta": 0, "parcelas": [], "condicoes": ["venda sujeita a aprovação do crédito"]}
  ]
}
"""
import json, sys

def brl(v):
    s = f"{abs(v):,.0f}".replace(",", ".")
    return ("-R$ " if v < 0 else "R$ ") + s

def pct(v):
    return f"{v*100:.1f}".replace(".", ",") + "%"

def meses_txt(m):
    return (f"{m:.1f}".replace(".", ",")).replace(",0", "") + " meses"

def main(caminho):
    d = json.load(open(caminho, encoding="utf-8"))
    com = d["comissao"]; selic = d["selic"]
    taxa = (selic - 0.001) * (1 - 0.175)          # rende líquido por ano (mesma conta da calculadora do plano)
    cm = d.get("custo_mes", 0); fila = d.get("fila_meses")
    anun = d["anunciado"]; dec = d.get("decisao")
    prov = d.get("provavel")
    alvo, alvo_txt = (prov, "pelo preço que a região paga hoje") if prov else (anun, "pelo anúncio (sem estudo: conta otimista)")
    out = []
    for p in d["propostas"]:
        v = p["valor"]
        liq = v * (1 - com)
        # dinheiro que não entra na escritura (parcelas do comprador, permuta)
        parc = sum(x["valor"] for x in p.get("parcelas", []))
        perm = p.get("permuta", 0)
        dinheiro_escritura = v - parc - perm
        out.append(f"## {p.get('nome','Proposta')} · {brl(v)}")
        out.append(f"- Abaixo do anúncio: {brl(anun - v)} ({pct((anun - v)/anun)}).")
        if dec:
            dif = v - dec
            if dif >= 0:
                out.append(f"- Acima do preço de decisão em {brl(dif)}.")
            else:
                out.append(f"- Abaixo do preço de decisão em {brl(-dif)} ({pct(-dif/dec)}).")
        out.append(f"- Fica no bolso (depois da comissão de {pct(com)}): {brl(liq)}.")
        if parc or perm:
            out.append(f"- Dinheiro na escritura: {brl(dinheiro_escritura)}. "
                       f"Fica para depois: {brl(parc)} em parcelas, {brl(perm)} em permuta.")
        if p.get("sinal"):
            out.append(f"- Sinal: {brl(p['sinal'])} ({pct(p['sinal']/v)}). Escritura em {p.get('dias_escritura','?')} dias.")
        forma = p.get("forma", "?")
        risco = {"a vista": "baixo", "à vista": "baixo", "financiado": "médio (depende do banco aprovar)",
                 "fgts": "médio (depende da Caixa liberar)", "permuta": "alto (precisa avaliar o outro imóvel)",
                 "parcelado direto": "alto (o proprietário vira o banco)"}.get(forma.lower(), "conferir")
        out.append(f"- Forma: {forma}. Risco de não fechar: {risco}.")
        for c in p.get("condicoes", []):
            out.append(f"- Condição: {c}.")
        if fila:
            # esperar fila_meses para vender pelo anunciado
            ganho_esperar = alvo * (1 - com) - liq - cm * fila - liq * taxa * fila / 12
            empate = (liq + liq * taxa * fila / 12 + cm * fila) / (1 - com)
            out.append(f"- Se recusar e esperar ~{meses_txt(fila)} (o normal da região) para vender {alvo_txt}: "
                       f"{'ganha' if ganho_esperar >= 0 else 'perde'} {brl(abs(ganho_esperar))} "
                       f"(já contando {brl(cm*fila)} de custo do imóvel parado e {brl(liq*taxa*fila/12)} que o dinheiro renderia).")
            out.append(f"- Para valer a pena esperar, teria que vender por pelo menos {brl(empate)} daqui a ~{meses_txt(fila)}.")
        out.append("")
    out.append(f"Premissas: Selic {selic*100:.2f}%".replace(".", ",") + f", rendimento líquido {pct(taxa)} ao ano (CDB 100% do CDI menos IR de 17,5%), "
               f"custo do imóvel parado {brl(cm)} por mês.")
    print("\n".join(out))

if __name__ == "__main__":
    main(sys.argv[1])
