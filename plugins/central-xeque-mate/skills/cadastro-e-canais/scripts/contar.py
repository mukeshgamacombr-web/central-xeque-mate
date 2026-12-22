#!/usr/bin/env python3
"""Conta os caracteres de cada texto do anúncio e procura problemas.

Uso: python3 contar.py textos.txt [--bairro "Jardim X"]
O arquivo tem cada texto depois de uma linha "=== nome ===".
Mostra: caracteres com espaços, linhas e os avisos (endereço, CEP,
[A CONFIRMAR], palavra proibida, dado dos 6 que não apareceu).
"""
import re
import sys

LIMITES = {"titulo": 60, "portal": 2000, "whatsapp": 600, "grupo": 700}
PROIBIDAS = ["imperdível", "imperdivel", "oportunidade única", "oportunidade unica",
             "sonho da casa própria", "sonho da casa propria", "excelente localização"]
ENDERECO = re.compile(r"\b(rua|r\.|av\.|avenida|alameda|al\.|travessa|tv\.|rodovia|estrada)\s+[^\n,]{2,40}?,?\s*(n[º°o]?\.?\s*)?\d{1,5}\b", re.I)
CEP = re.compile(r"\b\d{5}-?\d{3}\b")
APTO = re.compile(r"\b(apto\.?|apartamento|ap\.?|bloco|lote)\s*n?[º°]?\s*\d{1,4}\b(?!\s*(quarto|dorm|su[ií]te|vaga|banheiro|m²|m2))", re.I)
SEIS = {
    "preço": re.compile(r"R\$\s?\d"),
    "metragem": re.compile(r"\d\s?m²|\d\s?m2\b", re.I),
    "quartos/suítes": re.compile(r"quarto|suíte|suite|dormit", re.I),
    "vagas": re.compile(r"vaga", re.I),
    "condomínio": re.compile(r"condom", re.I),
}


def blocos(texto):
    partes = re.split(r"^===\s*(.+?)\s*===\s*$", texto, flags=re.M)
    if len(partes) == 1:
        return [("texto", texto.strip())]
    return [(partes[i], partes[i + 1].strip()) for i in range(1, len(partes), 2)]


def limite(nome):
    n = nome.lower()
    for chave, valor in LIMITES.items():
        if chave in n:
            return valor
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    bairro = None
    if "--bairro" in sys.argv:
        bairro = sys.argv[sys.argv.index("--bairro") + 1]
    texto = open(sys.argv[1], encoding="utf-8").read()
    problemas = 0
    for nome, corpo in blocos(texto):
        n = len(corpo)
        lim = limite(nome)
        linhas = len(corpo.splitlines())
        print(f"\n## {nome}: {n:,} caracteres com espaços · {linhas} linhas".replace(",", "."))
        avisos = []
        if lim and n > lim:
            avisos.append(f"passou do limite de {lim} ({n - lim} a mais): cortar")
        if ENDERECO.search(corpo):
            avisos.append(f"parece endereço: \"{ENDERECO.search(corpo).group(0)}\"")
        if CEP.search(corpo):
            avisos.append(f"parece CEP: {CEP.search(corpo).group(0)}")
        if APTO.search(corpo):
            avisos.append(f"número de apto/bloco/lote: \"{APTO.search(corpo).group(0)}\"")
        conf = corpo.count("[A CONFIRMAR]")
        if conf:
            avisos.append(f"{conf} [A CONFIRMAR] (não sobe no Nexus assim)")
        for p in PROIBIDAS:
            if p in corpo.lower():
                avisos.append(f"palavra proibida: {p}")
        if "titulo" not in nome.lower():
            for dado, rx in SEIS.items():
                if not rx.search(corpo):
                    avisos.append(f"não achei {dado}")
            if bairro and bairro.lower() not in corpo.lower():
                avisos.append(f"não achei o bairro {bairro}")
        for a in avisos:
            print(f"- AVISO: {a}")
        if not avisos:
            print("- ok")
        problemas += len(avisos)
    print(f"\nTotal de avisos: {problemas}")


if __name__ == "__main__":
    main()
