#!/usr/bin/env python3
"""Custo de esperar: quanto o proprietário perde por mês mantendo o imóvel à venda num preço acima do mercado.

Mesma conta da calculadora aprovada como método padrão.
Estimativa, não previsão nem recomendação de investimento. Não inclui ganho de capital.

Uso:
  python3 custo_de_esperar.py --preco 1200000 --preco-esperado 1260000 --meses 12 \
      --comissao 6 --condominio 1500 --iptu-ano 4800 --outros 0 --aluguel 0 \
      --selic 14 --spread-cdi 0.1 --pct-cdi 100 --aplicacao cdb --valorizacao 5.59
Saída: JSON com cada número e o texto de origem das premissas.
"""
import argparse, json

def ir_regressivo(dias):
    if dias <= 180: return 0.225
    if dias <= 360: return 0.20
    if dias <= 720: return 0.175
    return 0.15

def calcular(a):
    com = a.comissao / 100
    liquido_hoje = a.preco * (1 - com)
    taxa = (a.selic - a.spread_cdi) / 100 * a.pct_cdi / 100        # a.a.
    fator = (1 + taxa) ** (a.meses / 12) - 1
    bruto = liquido_hoje * fator
    ir = 0.0 if a.aplicacao == "lci" else ir_regressivo(a.meses * 365 / 12)
    rendimento = bruto * (1 - ir)
    custos = (a.condominio + a.outros - a.aluguel) * a.meses + a.iptu_ano * a.meses / 12
    valorizacao = a.preco * ((1 + a.valorizacao / 100) ** (a.meses / 12) - 1) * (1 - com)
    custo_total = rendimento + custos - valorizacao
    bolso_hoje = liquido_hoje + rendimento
    equilibrio = (bolso_hoje + custos) / (1 - com)
    bolso_esperando = a.preco_esperado * (1 - com) - custos if a.preco_esperado else None
    val_nec = ((equilibrio / a.preco) ** (12 / a.meses) - 1) * 100
    r = lambda x: round(x) if x is not None else None
    return {
        "custo_por_mes": r(custo_total / a.meses),
        "custo_no_periodo": r(custo_total),
        "preco_de_equilibrio": r(equilibrio),
        "valorizacao_necessaria_aa_pct": round(val_nec, 1),
        "dinheiro_no_bolso_vendendo_hoje": r(bolso_hoje),
        "dinheiro_no_bolso_esperando": r(bolso_esperando),
        "diferenca_esperando": r(bolso_hoje - bolso_esperando) if bolso_esperando is not None else None,
        "partes": {"rendimento_liquido_perdido": r(rendimento), "custos_de_manter": r(custos), "valorizacao_descontada": r(-valorizacao)},
        "premissas": {"selic_aa": a.selic, "cdi_abaixo_selic_pp": a.spread_cdi, "pct_cdi": a.pct_cdi,
                       "aplicacao": a.aplicacao, "ir": ir, "valorizacao_aa": a.valorizacao, "meses": a.meses, "comissao_pct": a.comissao},
        "aviso": "Estimativa, não previsão nem recomendação de investimento. Não inclui imposto sobre ganho de capital nem o risco de não vender no prazo. Imposto: confirmar com o contador.",
    }

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--preco", type=float, required=True)
    p.add_argument("--preco-esperado", type=float, default=0)
    p.add_argument("--meses", type=float, default=12)
    p.add_argument("--comissao", type=float, default=6)
    p.add_argument("--condominio", type=float, default=0)
    p.add_argument("--iptu-ano", type=float, default=0)
    p.add_argument("--outros", type=float, default=0)
    p.add_argument("--aluguel", type=float, default=0)
    p.add_argument("--selic", type=float, required=True, help="Selic atual em % a.a. (buscar a do dia, com data)")
    p.add_argument("--spread-cdi", type=float, default=0.1)
    p.add_argument("--pct-cdi", type=float, default=100)
    p.add_argument("--aplicacao", choices=["cdb", "lci"], default="cdb")
    p.add_argument("--valorizacao", type=float, required=True, help="% a.a. (FipeZAP da cidade, com mês)")
    print(json.dumps(calcular(p.parse_args()), ensure_ascii=False, indent=2))
