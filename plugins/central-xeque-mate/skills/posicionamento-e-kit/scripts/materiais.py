#!/usr/bin/env python3
"""Cartões e materiais impressos do corretor, com o arquivo de gráfica de cada um.
Uso: python3 materiais.py kit.json pasta_de_saida
Precisa de: pip install playwright qrcode pillow onnxruntime numpy pymupdf  (e um Chrome ou Chromium)

Saem: previa/<peça>.png (para olhar) e grafica/<peça>.pdf (tamanho real, com sangria; CMYK se o
pymupdf estiver instalado). O texto que entra é o texto que sai. Obrigatórios: nome, telefone, creci.
Formato do kit.json em kit-exemplo.json.
"""
import base64
import datetime
import html
import io
import json
import os
import re
import sys

import cobranding
import recorte
from kit import conferir_telefone, contraste
from PIL import Image, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "..", "fontes", "web")

# peça: (largura px, altura px, largura mm, altura mm, sangria mm)
TAMANHOS = {
    "cartao-retrato": (1063, 591, 90, 50, 3), "cartao-pergunta": (1063, 591, 90, 50, 3),
    "cartao-territorio": (1063, 591, 90, 50, 3),
    "placa": (1600, 1200, 800, 600, 5), "placa-foto": (1600, 1200, 800, 600, 5),
    "faixa-vendido": (1600, 480, 800, 240, 5),
    "folheto-imovel": (1240, 1748, 148, 210, 3), "folheto-vizinhanca": (1240, 1748, 148, 210, 3),
    "pasta": (1240, 1754, 210, 297, 3), "chaveiro": (460, 980, 46, 98, 3),
    "um-ano": (1748, 1240, 148, 105, 3), "aniversario": (1748, 1240, 148, 105, 3),
    "fim-de-ano": (1748, 1240, 148, 105, 3),
}
GRUPOS = {"cartao": ["cartao-retrato", "cartao-pergunta", "cartao-territorio"]}
COM_FOTO = {"cartao-retrato", "cartao-territorio", "placa-foto"}


def uri(dados, tipo):
    return f"data:{tipo};base64," + base64.b64encode(dados).decode()


def uri_img(im, max_lado=2400):
    im = im.copy()
    im.thumbnail((max_lado, max_lado), Image.LANCZOS)
    b = io.BytesIO()
    if im.mode == "RGBA":
        im.save(b, "PNG")
        return uri(b.getvalue(), "image/png")
    im.convert("RGB").save(b, "JPEG", quality=92)
    return uri(b.getvalue(), "image/jpeg")


def fontes_css():
    css = []
    for arq in sorted(os.listdir(WEB)):
        m = re.match(r"(manrope|instrument-serif|fraunces)-latin-(\d+)-(normal|italic)\.woff2$", arq)
        if m:
            nome = {"manrope": "Man", "instrument-serif": "Ins", "fraunces": "Fra"}[m[1]]
            dados = uri(open(os.path.join(WEB, arq), "rb").read(), "font/woff2")
            css.append(f"@font-face{{font-family:'{nome}';font-weight:{m[2]};font-style:{m[3]};src:url({dados})}}")
    return "".join(css)


def A(css, conteudo="", extra=""):
    return f'<div {extra} style="position:absolute;{css}">{conteudo}</div>'


def IMG(src, css):
    return f'<img src="{src}" style="position:absolute;{css}">'


def FOTO(src, css):
    return A(f"{css};background:url({src}) center/cover")


class Materiais:
    def __init__(self, d):
        self.d = d
        e = lambda k, v="": html.escape(str(d.get(k) or v))
        self.nome, self.fone, self.creci = e("nome"), e("telefone"), e("creci")
        self.primeiro = html.escape(str(d.get("primeiro_nome") or d["nome"].split()[0]))
        self.titulo = e("titulo", "Corretor de Imóveis")
        p = self.nome.split()  # nome comprido: nas peças entra o primeiro e o último
        self.curto = html.escape(str(d.get("nome_curto") or "")) or (f"{p[0]} {p[-1]}" if len(self.nome) > 22 and len(p) > 2 else self.nome)
        self.email, self.insta = e("email"), e("instagram")
        self.regiao, self.cidade = e("bairros"), e("cidade")
        self.legal = f"{self.titulo} · CRECI {self.creci}"
        m = d.get("marca", {})
        self.escuro = m.get("escuro", "#0C0F24")
        self.cor = m.get("destaque", "#506CAA")
        self.claro = m.get("suave", "#D3DAE9")
        self.papel = m.get("papel", "#F4F2EE")
        self.F = "Fra" if m.get("serifa") == "fraunces" else "Ins"
        self.logo_escuro_fundo = m.get("logo_claro") or d.get("logo_claro")  # para fundo escuro
        self.logo_claro_fundo = m.get("logo") or d.get("logo")
        self.tem_marca = any(p and os.path.exists(p) for p in (self.logo_claro_fundo, self.logo_escuro_fundo))
        self.cor_texto = self.cor if contraste(self.cor, self.papel) >= 2.5 else self.escuro  # destaque claro some no papel
        self._foto = None

    # ---- ajudas
    def sobre(self, fundo):
        return "#FFFFFF" if contraste("#FFFFFF", fundo) >= 3 else self.escuro

    def logo(self, fundo, alt, css, larg=420):
        """Logo da eXp; com marca própria, a dele junto (co-branding)."""
        escuro = contraste("#FFFFFF", fundo) >= 3
        proprio = (self.logo_escuro_fundo if escuro else self.logo_claro_fundo) or self.logo_claro_fundo or self.logo_escuro_fundo
        if self.tem_marca and proprio and os.path.exists(proprio):
            im = cobranding.dupla(proprio, alt * 3, fundo)
            alt = min(alt, round(larg * im.height / im.width))  # marca larga: encolhe para não bater no resto
            return A(css, f'<img src="{uri_img(im)}" style="height:{alt}px;display:block">')
        padrao = not self.d.get("marca", {}).get("destaque")
        if escuro or not padrao:
            im = cobranding.dupla(None, alt * 3, fundo)
        else:
            im = Image.open(os.path.join(AQUI, "azul.png")).convert("RGBA")
        return A(css, f'<img src="{uri_img(im)}" style="height:{alt}px;display:block">')

    def foto(self):
        if self._foto is None:
            p = self.d.get("foto")
            if not p or not os.path.exists(p):
                sys.exit("falta a foto do corretor (campo 'foto')")
            im = recorte.recortar(p)
            if im.height > im.width * 1.35:  # corpo inteiro: fica do joelho para cima
                im = im.crop((0, 0, im.width, int(im.width * 1.35)))
                im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
            self._foto = (uri_img(im), im.width / im.height)
        return self._foto

    def retrato(self, caixa_larg, caixa_alt, alinhar="right"):
        src, prop = self.foto()
        alt = min(caixa_alt, caixa_larg / prop)
        lado = "right:0" if alinhar == "right" else f"left:{(caixa_larg - alt * prop) / 2:.0f}px"
        return IMG(src, f"{lado};bottom:0;height:{alt:.0f}px")

    def qr(self, cor, css, link=None):
        import qrcode
        import qrcode.image.svg
        fone = re.sub(r"\D", "", self.d["telefone"])
        link = link or "https://wa.me/" + (fone if fone.startswith("55") and len(fone) > 11 else "55" + fone)
        q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        q.add_data(link)
        q.make()
        m = q.get_matrix()
        d = "".join(f"M{x} {y}h1v1h-1z" for y, l in enumerate(m) for x, v in enumerate(l) if v)
        return A(css, f'<svg viewBox="0 0 {len(m)} {len(m)}" width="100%" height="100%" shape-rendering="crispEdges"><path d="{d}" fill="{cor}"/></svg>')

    def contatos(self, cor, apagado, css):
        linhas = "<br>".join(x for x in (self.fone, self.email, self.insta) if x)
        return A(f"{css};color:{cor};font:500 27px/1.65 Man", f'{linhas}<br><span style="color:{apagado}">{self.legal}</span>')

    def frase(self, chave, padrao):
        return html.escape(str(self.d.get("textos", {}).get(chave) or padrao))

    # ---- cartões
    def cartao_retrato(self):
        branco = self.sobre(self.escuro)
        frente = (A("inset:0;background:#E7E5E1")
                  + A("right:0;top:0;width:540px;height:591px;overflow:hidden",
                      self.retrato(540, 551))
                  + self.logo("#E7E5E1", 56, "left:70px;top:64px")
                  + A(f"left:66px;top:214px;color:{self.escuro};font:400 122px/.9 {self.F};letter-spacing:-2px",
                      self.nome_em_duas(), 'data-max="560"')
                  + A(f"left:72px;bottom:52px;color:{self.escuro};font:600 31px/1.4 Man", f"{self.titulo}<br>CRECI {self.creci}"))
        frase = self.frase("cartao_retrato", "Se você vender o seu imóvel comigo, toda semana eu te conto como está a venda.")
        verso = (A(f"inset:0;background:{self.escuro}")
                 + A(f"left:70px;top:70px;width:560px;color:{branco};font:400 58px/1.02 {self.F}", frase, 'data-alt="260"')
                 + self.contatos(branco, "#8C93AD", "left:72px;bottom:58px")
                 + self.qr(branco, "right:70px;top:74px;width:230px;height:230px")
                 + self.logo(self.escuro, 66, "right:70px;bottom:66px"))
        return [frente, verso]

    def nome_em_duas(self):
        p = self.curto.split()
        return p[0] + (f"<br><i>{' '.join(p[1:])}</i>" if len(p) > 1 else "")

    def cartao_pergunta(self):
        branco = self.sobre(self.escuro)
        frente = (A(f"inset:0;background:{self.escuro}")
                  + A(f"left:76px;top:88px;color:{branco};font:400 126px/.98 {self.F};letter-spacing:-1.5px",
                      f'Quanto vale<br>o seu imóvel<br><i style="color:{self.claro}">hoje?</i>')
                  + self.logo(self.escuro, 66, "right:72px;bottom:70px"))
        longa = len(self.regiao) > 30 and self.d.get("territorio_curto")
        regiao = html.escape(self.d["territorio_curto"]) if longa else self.regiao
        onde = f"IMÓVEIS EM {regiao.upper()}" if regiao else (f"IMÓVEIS EM {self.cidade.upper()}" if self.cidade else "")
        if self.d.get("linha_territorio"):
            onde = html.escape(self.d["linha_territorio"]).upper()
        verso = (A(f"inset:0;background:{self.papel}")
                 + A(f"left:70px;top:66px;color:{self.escuro};font:400 76px/1 {self.F};white-space:nowrap", self.curto, 'data-max="640"')
                 + A(f"left:72px;top:156px;color:{self.cor_texto};font:600 20px Man;letter-spacing:5px;white-space:nowrap", onde, 'data-max="640"')
                 + A(f"left:72px;top:222px;width:600px;color:{self.escuro};font:500 27px/1.45 Man", "Eu faço um estudo de mercado e te explico.")
                 + self.contatos(self.escuro, "#6B6F85", "left:72px;bottom:58px")
                 + self.qr(self.escuro, "right:72px;bottom:104px;width:236px;height:236px")
                 + A(f"right:72px;bottom:60px;width:236px;text-align:center;color:{self.escuro};font:600 19px Man", "Me chama no WhatsApp")
                 + self.logo(self.papel, 56, "right:72px;top:70px"))
        return [frente, verso]

    def cartao_territorio(self):
        grande = self.d.get("territorio_curto") or self.d.get("bairros") or self.d.get("cidade")
        if not grande:
            sys.exit("cartão de território: falta 'territorio_curto' (ex.: Zona Sul) no kit.json")
        p = html.escape(grande).split()
        meio = (len(p) + 1) // 2
        grande = " ".join(p[:meio]) + (f"<br><i>{' '.join(p[meio:])}.</i>" if p[meio:] else ".")
        na = self.sobre(self.cor)
        frente = (A(f"inset:0;background:{self.cor}")
                  + A(f"left:70px;top:64px;color:{na};font:600 20px Man;letter-spacing:8px", self.cidade.upper())
                  + A(f"left:56px;top:122px;color:{na};font:300 246px/.86 Fra;letter-spacing:-9px;white-space:nowrap", grande, 'data-max="610"')
                  + self.logo(self.cor, 62, "right:70px;top:58px")
                  + A(f"right:70px;bottom:62px;color:{na};text-align:right;font:500 30px/1.4 Man;white-space:nowrap",
                      f'{self.curto}<br><span style="font-size:20px">{self.titulo}<br>CRECI {self.creci}</span>', 'data-max="330"'))
        regiao = self.regiao if len(self.regiao) <= 30 else p and " ".join(p)
        onde = f"IMÓVEIS EM {regiao.upper()}" if regiao else ""
        verso = (A("inset:0;background:#FFFFFF")
                 + A(f"left:0;top:0;width:390px;height:591px;background:{self.claro};overflow:hidden", self.retrato(390, 557, alinhar="center"))
                 + A(f"left:452px;top:66px;color:{self.escuro};font:300 62px/1 Fra;letter-spacing:-1px;white-space:nowrap", self.curto, 'data-max="550"')
                 + A(f"left:454px;top:148px;color:{self.cor_texto};font:600 19px Man;letter-spacing:4px;white-space:nowrap", onde, 'data-max="550"')
                 + self.contatos(self.escuro, "#6B6F85", "left:454px;bottom:56px")
                 + self.qr(self.escuro, "right:62px;top:212px;width:150px;height:150px")
                 + self.logo("#FFFFFF", 52, "left:454px;top:248px"))
        return [frente, verso]

    # ---- rua
    def _link(self):
        link = self.d.get("link_imovel")
        return link, ("Fotos e preço" if link else "Me chama no WhatsApp")

    def placa(self):
        link, leg = self._link()
        return [A(f"inset:0;background:{self.escuro}")
                + A(f"left:90px;top:40px;color:{self.sobre(self.escuro)};font:400 330px/1.1 {self.F};letter-spacing:-6px", "À <i>venda</i>")
                + A(f"left:0;top:470px;width:1600px;height:730px;background:{self.papel}")
                + A(f"left:90px;top:535px;color:{self.escuro};font:800 158px/1 Man;letter-spacing:-6px;white-space:nowrap", self.fone, 'data-max="1420"')
                + A(f"left:92px;top:740px;color:{self.escuro};font:700 78px/1.1 Man;white-space:nowrap", self.curto, 'data-max="1050"')
                + A(f"left:92px;top:840px;color:{self.escuro};font:600 40px Man", self.legal)
                + self.logo(self.papel, 150, "left:90px;bottom:70px")
                + self.qr(self.escuro, "right:90px;top:760px;width:280px;height:280px", link)
                + A(f"right:60px;bottom:70px;width:340px;text-align:center;color:{self.escuro};font:700 30px Man", leg)]

    def placa_foto(self):
        link, leg = self._link()
        return [A(f"inset:0;background:{self.papel}")
                + A(f"right:0;top:0;width:640px;height:1200px;background:{self.claro};overflow:hidden", self.retrato(640, 1080, alinhar="center"))
                + A(f"left:80px;top:60px;color:{self.escuro};font:400 270px/1 {self.F};letter-spacing:-5px", f'À <i style="color:{self.cor_texto}">venda</i>')
                + A(f"left:84px;top:480px;color:{self.escuro};font:800 92px/1 Man;letter-spacing:-3px;white-space:nowrap", self.fone, 'data-max="840"')
                + A(f"left:86px;top:620px;color:{self.escuro};font:700 70px Man;white-space:nowrap", self.curto, 'data-max="840"')
                + A(f"left:86px;top:715px;color:{self.escuro};font:600 34px Man", self.legal)
                + self.logo(self.papel, 140, "left:84px;bottom:80px", 530)
                + self.qr(self.escuro, "left:690px;bottom:110px;width:220px;height:220px", link)
                + A(f"left:650px;bottom:60px;width:300px;text-align:center;color:{self.escuro};font:700 24px Man", leg)]

    def faixa_vendido(self):
        na = self.sobre(self.cor)
        return [A(f"inset:0;background:{self.cor}")
                + A(f"left:80px;top:0;color:{na};font:400 italic 330px/1.25 {self.F};white-space:nowrap", "Vendido.", 'data-max="1080"')
                + A(f"right:60px;top:120px;color:{na};text-align:right;font:600 46px/1.45 Man;white-space:nowrap",
                    f'{self.curto}<br><span style="font-size:34px">CRECI {self.creci}<br>{self.titulo}</span>', 'data-max="360"')
                + self.logo(self.cor, 76, "right:80px;bottom:36px", 360)]

    # ---- folhetos
    def folheto_imovel(self):
        im = self.d.get("imovel")
        if not im:
            sys.exit("folheto do imóvel: falta o bloco 'imovel' no kit.json")
        e = lambda k: html.escape(str(im.get(k) or ""))
        fotos = [uri_img(ImageOps.exif_transpose(Image.open(p)).convert("RGB")) for p in im.get("fotos", [])[:3]]
        if not fotos:
            sys.exit("folheto do imóvel: 'imovel.fotos' precisa de pelo menos 1 foto")
        branco = self.sobre(self.escuro)
        dados = "".join(f'<div><b style="font:800 46px Man;display:block">{html.escape(a)}</b>{html.escape(b)}</div>' for a, b in im.get("dados", [])[:4])
        pequenas = "".join(FOTO(f, f"left:{80 + i * 360}px;top:1292px;width:340px;height:200px") for i, f in enumerate(fotos[1:]))
        return [A(f"inset:0;background:{self.papel}") + FOTO(fotos[0], "left:0;top:0;width:1240px;height:780px")
                + A(f"left:80px;top:830px;color:{self.cor_texto};font:700 26px Man;letter-spacing:6px;white-space:nowrap", e("local").upper(), 'data-max="1080"')
                + A(f"left:76px;top:880px;width:1100px;color:{self.escuro};font:400 100px/1 {self.F}", e("titulo"), 'data-alt="210"')
                + A(f"left:80px;top:1116px;width:1080px;display:flex;justify-content:space-between;color:{self.escuro};font:500 26px/1.3 Man;border-top:3px solid {self.claro};border-bottom:3px solid {self.claro};padding:24px 0", dados)
                + pequenas
                + A(f"left:830px;top:1296px;color:{self.escuro};font:800 50px/1.1 Man;white-space:nowrap", e("preco"), 'data-max="340"')
                + A(f"left:830px;top:1380px;width:340px;color:{self.escuro};font:500 28px/1.4 Man", e("observacao"), 'data-alt="120"')
                + A(f"left:0;bottom:0;width:1240px;height:240px;background:{self.escuro}")
                + A(f"left:80px;bottom:44px;color:{branco};font:700 40px/1.35 Man;white-space:nowrap",
                    f'{self.curto} · {self.fone}<br><span style="font:500 26px Man">{self.legal}</span><br><span style="font:700 30px Man">Quer visitar? Me chama no WhatsApp.</span>', 'data-max="660"')
                + self.qr(branco, "right:320px;bottom:54px;width:130px;height:130px", im.get("link"))
                + self.logo(self.escuro, 62, "right:60px;bottom:88px", 230)]

    def folheto_vizinhanca(self):
        branco = self.sobre(self.escuro)
        return [A(f"inset:0;background:{self.escuro}")
                + A(f"left:90px;top:110px;color:{self.claro};font:700 30px Man;letter-spacing:6px", "PARA OS VIZINHOS")
                + A(f"left:84px;top:220px;width:1080px;color:{branco};font:400 180px/.98 {self.F};letter-spacing:-3px",
                    f'{self.frase("vizinhos_titulo", "Acabei de anunciar um imóvel")} <i style="color:{self.claro}">{self.frase("vizinhos_destaque", "aqui no bairro.")}</i>')
                + A(f"left:90px;top:1010px;width:980px;color:{branco};font:400 44px/1.45 Man",
                    "Quer saber por quanto dá para vender o seu hoje? Eu faço um estudo de mercado com imóveis parecidos e te explico. Me chama no WhatsApp e eu começo o estudo do seu imóvel.")
                + A("left:90px;bottom:90px;width:300px;height:300px;background:#FFFFFF;border-radius:20px")
                + self.qr(self.escuro, "left:120px;bottom:120px;width:240px;height:240px")
                + A(f"left:440px;bottom:100px;color:{branco};font:700 46px/1.5 Man;white-space:nowrap",
                    f'{self.curto}<br>{self.fone}<br><span style="font:500 28px Man">{self.titulo}<br>CRECI {self.creci}</span>', 'data-max="430"')
                + self.logo(self.escuro, 80, "right:80px;bottom:100px", 270)]

    # ---- cliente
    def pasta(self):
        branco = self.sobre(self.escuro)
        contato = " · ".join(x for x in (self.fone, self.email) if x)
        return [A(f"inset:0;background:{self.papel}") + A(f"left:0;bottom:0;width:1240px;height:520px;background:{self.escuro}")
                + self.logo(self.papel, 130, "left:100px;top:100px")
                + A(f"left:92px;top:450px;width:1060px;color:{self.escuro};font:400 190px/.98 {self.F};letter-spacing:-3px",
                    f'Os documentos do <i style="color:{self.cor_texto}">seu imóvel.</i>')
                + A(f"left:100px;bottom:120px;color:{branco};font:700 48px/1.6 Man",
                    f'{self.curto}<br><span style="font:500 34px Man">{self.legal}<br>{contato}</span>')]

    def chaveiro(self):
        branco = self.sobre(self.escuro)
        return [A(f"inset:0;background:{self.escuro}")
                + A("left:190px;top:80px;width:80px;height:80px;border-radius:50%;border:3px dashed #9A9A9A")
                + A(f"left:40px;top:300px;width:380px;text-align:center;color:{branco};font:400 118px/1 {self.F}",
                    f'Seu novo <i style="color:{self.claro}">imóvel.</i>')
                + A("left:0;width:460px;bottom:210px;display:flex;justify-content:center",
                    self.logo(self.escuro, 70, "position:static").replace("position:absolute;", ""))
                + A(f"left:0;width:460px;bottom:70px;text-align:center;color:{branco};font:600 30px/1.6 Man", f"{self.primeiro}<br>{self.fone}")]

    def um_ano(self):
        anos = int(self.d.get("anos_da_compra") or 1)
        tempo = "1 ano" if anos == 1 else f"{anos} anos"
        tipo = self.frase("tipo_do_imovel", "imóvel")
        return [A(f"inset:0;background:{self.claro}")
                + A(f"left:140px;top:170px;width:1460px;color:{self.escuro};font:400 190px/1.02 {self.F}",
                    f'Faz {tempo} que você comprou <i style="color:{self.cor_texto}">seu {tipo}.</i>', 'data-alt="420"')
                + A(f"left:150px;top:690px;width:1180px;color:{self.escuro};font:500 48px/1.5 Man",
                    f"Lembrei de você hoje. Como está o {tipo}? Se precisar de alguém para algum reparo, me chama que eu te indico.")
                + A(f"left:150px;bottom:130px;color:{self.escuro};font:400 italic 72px {self.F}", f"Um abraço, {self.primeiro}")
                + self.logo(self.claro, 90, "right:100px;bottom:100px")]

    def aniversario(self):
        return [A(f"inset:0;background:{self.papel}")
                + A(f"left:140px;top:150px;color:{self.escuro};font:400 italic 330px/1.05 {self.F};letter-spacing:-8px", "Parabéns.")
                + A(f"left:152px;top:600px;width:1150px;color:{self.escuro};font:400 76px/1.25 {self.F}", "Muita saúde e um ano muito bom para você.")
                + A(f"left:152px;bottom:130px;color:{self.cor_texto};font:600 48px Man", f"Um abraço, {self.primeiro}")
                + self.logo(self.papel, 100, "right:130px;bottom:120px")]

    def fim_de_ano(self):
        hoje = datetime.date.today()
        ano = int(self.d.get("ano_que_vem") or (hoje.year + 1 if hoje.month > 6 else hoje.year))
        branco = self.sobre(self.escuro)
        return [A(f"inset:0;background:{self.escuro}")
                + A(f"left:0;width:1748px;top:220px;text-align:center;color:{branco};font:400 250px/1 {self.F};letter-spacing:-5px", f'Boas <i style="color:{self.claro}">festas.</i>')
                + A(f"left:274px;width:1200px;top:590px;text-align:center;color:{branco};font:400 52px/1.55 Man", f"Agradeço pela confiança neste ano.<br>Um ótimo {ano} para você e sua família.")
                + A(f"left:0;width:1748px;top:850px;text-align:center;color:{self.claro};font:400 italic 76px {self.F}", self.primeiro)
                + A("left:0;width:1748px;bottom:100px;display:flex;justify-content:center",
                    self.logo(self.escuro, 90, "position:static").replace("position:absolute;", ""))]


# encolhe o texto que não cabe (data-max = largura, data-alt = altura) e estica até a sangria o que encosta na borda
AJUSTE = """([W,H,B]) => {
  for (const e of document.querySelectorAll('[data-max],[data-alt]')) {
    const mw = +e.dataset.max || 1e9, mh = +e.dataset.alt || 1e9;
    const todos = [e, ...e.querySelectorAll('span')];
    let n = 0;
    while ((e.scrollWidth > mw || e.scrollHeight > mh) && n++ < 90)
      for (const t of todos) t.style.fontSize = (parseFloat(getComputedStyle(t).fontSize) * .97) + 'px';
  }
  if (!B) return;
  for (const e of document.querySelector('#arte').children) {
    const fundo = e.tagName === 'DIV' && ((e.style.background || '') !== '' || e.style.overflow === 'hidden');
    if (!fundo) continue;
    let x = e.offsetLeft, y = e.offsetTop, w = e.offsetWidth, h = e.offsetHeight;
    if (x <= 0) { w += B + x; x = -B; }
    if (y <= 0) { h += B + y; y = -B; }
    if (x + w >= W) w = W + B - x;
    if (y + h >= H) h = H + B - y;
    Object.assign(e.style, {inset: 'auto', left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px'});
  }
}"""


def chrome(pw):
    exe = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium",
                            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if os.path.exists(p)), None)
    try:
        return pw.chromium.launch()
    except Exception:
        if not exe:
            sys.exit("falta o navegador: rode  python3 -m playwright install chromium")
        return pw.chromium.launch(executable_path=exe)


def cmyk(caminho):
    try:
        import pymupdf
        doc = pymupdf.open(caminho)
        doc.recolor(components=4)
        doc.save(caminho + ".tmp", garbage=3, deflate=True)
        doc.close()
        os.replace(caminho + ".tmp", caminho)
        return True
    except Exception:
        return False


def pagina_html(css, faces, W, H, pxmm, sang):
    """Uma ou mais faces no tamanho real, para o PDF da gráfica."""
    b = sang * pxmm
    lm, am = (W + 2 * b) / pxmm, (H + 2 * b) / pxmm
    zoom = lm / 25.4 * 96 / (W + 2 * b)
    folhas = "".join(
        f'<div class="folha"><div {"id=" + chr(34) + "arte" + chr(34) if len(faces) == 1 else "class=" + chr(34) + "arte" + chr(34)}>{f}</div></div>' for f in faces)
    return (f"<meta charset=utf-8><style>{css}*{{margin:0;padding:0;box-sizing:border-box}}@page{{size:{lm}mm {am}mm;margin:0}}"
            f"body{{zoom:{zoom};-webkit-print-color-adjust:exact;print-color-adjust:exact}}"
            f".folha{{width:{W + 2 * b}px;height:{H + 2 * b - 0.5}px;position:relative;overflow:hidden;break-after:page}}"
            f".folha>div{{position:absolute;left:{b}px;top:{b}px;width:{W}px;height:{H}px}}</style>{folhas}"), lm, am


def gerar(d, saida, pecas):
    from playwright.sync_api import sync_playwright
    m = Materiais(d)
    css = fontes_css()
    for sub in ("previa", "grafica"):
        os.makedirs(os.path.join(saida, sub), exist_ok=True)
    feitos, pulados, em_cmyk = [], [], True
    with sync_playwright() as pw:
        nav = chrome(pw)
        pg = nav.new_page()
        for nome in pecas:
            W, H, mw, mh, sang = TAMANHOS[nome]
            try:
                faces = getattr(m, nome.replace("-", "_"))()
            except SystemExit as erro:
                pulados.append(f"{nome}: {erro}")
                continue
            pxmm, prontas = W / mw, []
            for i, face in enumerate(faces):
                sufixo = ["-frente", "-verso"][i] if len(faces) > 1 else ""
                pg.set_viewport_size({"width": W, "height": H})
                pg.set_content(f"<meta charset=utf-8><style>{css}*{{margin:0;padding:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;overflow:hidden}}#arte{{position:relative;width:{W}px;height:{H}px}}</style><div id=arte>{face}</div>")
                pg.evaluate("() => document.fonts.ready")
                pg.evaluate(AJUSTE, [W, H, 0])
                pg.screenshot(path=os.path.join(saida, "previa", nome + sufixo + ".png"))
                pg.evaluate(AJUSTE, [W, H, sang * pxmm])
                prontas.append(pg.inner_html("#arte"))
            doc, lm, am = pagina_html(css, prontas, W, H, pxmm, sang)
            pg.set_content(doc)
            pg.evaluate("() => document.fonts.ready")
            pdf = os.path.join(saida, "grafica", nome + ".pdf")
            pg.pdf(path=pdf, width=f"{lm}mm", height=f"{am}mm", print_background=True, prefer_css_page_size=True)
            em_cmyk = cmyk(pdf) and em_cmyk
            feitos.append(f"{nome}: {mw / 10:g} x {mh / 10:g} cm, sangria de {sang} mm, {len(faces)} face(s)")
        nav.close()
    with open(os.path.join(saida, "grafica", "LEIA-para-a-grafica.txt"), "w", encoding="utf-8") as f:
        f.write("Arquivos em PDF, tamanho real, com a sangria já incluída. Cortar na medida abaixo.\n"
                + ("Cores em CMYK.\n" if em_cmyk else "Cores em RGB: pedir para a gráfica converter em CMYK.\n")
                + "\n".join(feitos) + "\n")
    return feitos, pulados, em_cmyk


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    for campo in ("nome", "telefone", "creci"):
        if not d.get(campo):
            sys.exit(f"falta '{campo}' no kit.json")
    erro = conferir_telefone(d["telefone"])
    if erro:
        sys.exit(erro)
    pedidas = d.get("materiais") or ["cartao", "placa", "placa-foto", "faixa-vendido", "pasta", "chaveiro",
                                     "um-ano", "aniversario", "fim-de-ano", "folheto-vizinhanca", "folheto-imovel"]
    pecas = [p for x in pedidas for p in GRUPOS.get(x, [x])]
    desconhecidas = [p for p in pecas if p not in TAMANHOS]
    if desconhecidas:
        sys.exit("não conheço: " + ", ".join(desconhecidas))
    feitos, pulados, em_cmyk = gerar(d, sys.argv[2], pecas)
    print("\n".join(feitos))
    for p in pulados:
        print("FICOU DE FORA ->", p)
    print("CMYK" if em_cmyk else "ATENÇÃO: PDF em RGB (pip install pymupdf para sair em CMYK)")


if __name__ == "__main__":
    main()
