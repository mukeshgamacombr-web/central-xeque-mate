#!/usr/bin/env python3
"""Baixa ruas e lugares de um bairro no mapa aberto Overture Maps.
Uso: python3 baixar_mapa.py xmin ymin xmax ymax pasta   (precisa de: pip install pyarrow shapely)
Grava segment.json (ruas) e place.json (lugares com endereço). Crédito obrigatório: Overture Maps e OpenStreetMap."""
import json, os, sys, shapely.wkb, pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs

VERSAO = "2026-12-16.0"  # conferir a mais nova em s3://overturemaps-us-west-2/release/

def main(x0, y0, x1, y1, pasta):
    extra = {}
    if os.environ.get("HTTPS_PROXY"):
        extra["proxy_options"] = os.environ["HTTPS_PROXY"]
        ca = os.path.expanduser("~/.ccr/ca-bundle.crt")
        if os.path.exists(ca):
            extra["tls_ca_file_path"] = ca
    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2", **extra)
    os.makedirs(pasta, exist_ok=True)
    for tema, tipo, colunas in [("transportation", "segment", ["names", "class", "geometry"]),
                                ("places", "place", ["names", "basic_category", "addresses", "confidence", "geometry"])]:
        d = ds.dataset(f"overturemaps-us-west-2/release/{VERSAO}/theme={tema}/type={tipo}/", filesystem=s3, format="parquet")
        f = ((pc.field("bbox", "xmin") < x1) & (pc.field("bbox", "xmax") > x0)
             & (pc.field("bbox", "ymin") < y1) & (pc.field("bbox", "ymax") > y0))
        linhas = d.to_table(columns=colunas, filter=f).to_pylist()
        for r in linhas:
            r["geometry"] = shapely.wkb.loads(r["geometry"]).__geo_interface__
        json.dump(linhas, open(os.path.join(pasta, tipo + ".json"), "w"))
        print(tipo, len(linhas))

if __name__ == "__main__":
    main(*map(float, sys.argv[1:5]), sys.argv[5])
