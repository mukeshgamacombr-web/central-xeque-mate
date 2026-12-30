#!/usr/bin/env python3
"""Guia do bairro em uma página HTML. Uso: python3 montar_guia.py guia.json guia.html"""
import base64, html, json, os, sys

def main(entrada, saida):
    d = json.load(open(entrada, encoding="utf-8"))
    e = lambda s: html.escape(str(s))
    cor = d.get("cores", {})
    blocos = "".join(
        f"<section><h2>{e(b['titulo'])}</h2><ul>"
        + "".join(f"<li><span>{e(n)}</span><b>{e(v)}</b></li>" for n, v in b["itens"][:5])
        + f"</ul><small>Fonte: {e(b['fonte'])}</small></section>"
        for b in d["blocos"] if b.get("itens")
    )
    m2 = d.get("m2")
    preco = f"<div class='m2'>Preço médio do m²: <b>{e(m2['valor'])}</b><small>Fonte: {e(m2['fonte'])}</small></div>" if m2 else ""
    cor_esc, cor_dest = e(cor.get("escuro", "#0C0F24")), e(cor.get("destaque", "#506CAA"))
    c = d.get("corretor", {})

    def img(caminho, extra=""):
        dados = base64.b64encode(open(caminho, "rb").read()).decode()
        return f'<img src="data:image/png;base64,{dados}" alt="" style="height:30px;max-width:150px;object-fit:contain;{extra}">'
    # co-branding: o logo do corretor sai junto com o da eXp; sem o dele, só o da eXp
    marcas = img(os.path.join(os.path.dirname(os.path.abspath(entrada)), c["logo"])) if c.get("logo") else ""
    marcas += img(os.path.join(os.path.dirname(os.path.abspath(__file__)), "exp-logo.png"), "filter:brightness(0);margin-left:14px")
    pagina = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Guia do bairro {e(d['bairro'])}</title>
<style>@page{{size:A4;margin:12mm}}body{{font:14px/1.45 system-ui,sans-serif;max-width:760px;margin:0 auto;color:{cor_esc};padding:0 14px}}
header{{background:{cor_esc};color:#fff;padding:20px;border-radius:10px;-webkit-print-color-adjust:exact;print-color-adjust:exact}}h1{{margin:0;font-size:28px}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:16px 0}}
section{{break-inside:avoid;border-top:3px solid {cor_dest};padding-top:6px}}h2{{font-size:17px;margin:0 0 4px}}
ul{{list-style:none;margin:0;padding:0}}li{{display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid #ddd;padding:4px 0}}
small{{display:block;color:#666;font-size:11px;margin-top:4px}}.m2{{font-size:18px;margin:12px 0}}footer{{border-top:1px solid #ddd;padding:10px 0}}</style></head>
<body><header><h1>{e(d['bairro'])}</h1>{e(d['cidade'])} · conferido em {e('/'.join(reversed(d['data'].split('-'))))}</header>
<main>{blocos}</main>{preco}<footer><b>{e(c.get('nome',''))}</b> · {e(c.get('contato',''))}<div style="margin-top:10px">{marcas}</div></footer></body></html>"""
    open(saida, "w", encoding="utf-8").write(pagina)
    print("guia salvo em", saida)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
