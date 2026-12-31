"""Plano de Venda · versão da Rede Xeque-Mate · gerador do PDF (marca do corretor; sem ela, a eXp; 1920x1080).
Base: gerador do Plano completo de venda. A oferta de cada corretor vem do bloco "oferta" do plano.json
(preenchido a partir do oferta.md do corretor); nada da oferta fica fixo aqui.
Uso: python3 gerador.py <pasta>   (a pasta tem regua.json, plano.json e as imagens citadas)
Saída: <pasta>/plano.html, <pasta>/plano.pdf, <pasta>/contas.txt (todos os números do deck) e <pasta>/conferencia.md.
Antes de tudo roda o conferir_estudo.py: sem fotos lidas e filtros conferidos, o PDF não sai.
Com poucos parecidos, chácara, rural ou comercial, sai no modo faixa: sem lançamento, com as ressalvas para o corretor.
Nenhum número é digitado no HTML: tudo sai das contas abaixo.
"""
import json, math, os, random, re, statistics, sys

D = os.path.abspath(sys.argv[1])
R = json.load(open(f'{D}/regua.json'))
P = json.load(open(f'{D}/plano.json'))
T = P.get('textos', {})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cobranding
import conferir_estudo
CONF = conferir_estudo.rodar(D)
if CONF['modo'] in ('reprovado', 'sem_base'):
    sys.exit(conferir_estudo.relatorio(CONF) + '\nO PDF NÃO FOI GERADO. ' + ('Faça o que falta na lista e rode de novo.' if CONF['faltas'] else 'Com menos de 3 parecidos não há faixa. Entregue ao corretor, em texto, os links achados e as ressalvas.'))
SO_FAIXA = CONF['modo'] == 'faixa'
BRUTO = SO_FAIXA and R['ficha']['tipo_estudo'] in conferir_estudo.FORA_DO_PRECO   # chácara, rural, comercial: preço pedido inteiro, sem conta por m²
AREA = R['ficha']['area']

# ============================== CONTAS ==============================
SELIC = P['juros']['selic']
TAXA_LIQ = (SELIC - 0.001) * (1 - 0.175)          # 06: CDI = Selic − 0,1 p.p.; IR 17,5%
O = P.get('oferta') or sys.exit('ERRO: plano.json sem o bloco "oferta" (vem do oferta.md do corretor).')
COM = O.get('comissao') or sys.exit('ERRO: oferta.comissao faltando (ex.: 0.06).')   # comissão do corretor
COM_TXT = f"{COM * 100:.1f}".replace('.0', '').replace('.', ',') + '%'
META = O.get('meta_contatos')                        # contatos por mês prometidos, ou ausente
RIT = P.get('ritmo')                                 # ritmo da região: {dias_medios, fila_meses, confianca, fonte}
DESC = P['preco'].get('desconto', 0.05)

def ppm(c): return c['pr'] / c['m2']
viz = R['vizinhanca']
med_viz = statistics.median(ppm(c) for c in viz)
n_regua = len(viz) if SO_FAIXA else min(10, max(5, math.ceil(len(viz) / 2)))   # poucos parecidos: usa todos
regua = sorted(viz, key=(lambda c: c['pr']) if BRUTO else ppm)[:n_regua]
rp = [ppm(c) for c in regua]
med_regua = statistics.median(rp)
q = statistics.quantiles(rp, n=4, method='inclusive')
q1, q3 = q[0], q[2]
concorre, pede = med_regua * AREA, med_viz * AREA
faixa = (min(rp) * AREA, max(rp) * AREA)
if SO_FAIXA:
    vf = [c['pr'] if BRUTO else ppm(c) * AREA for c in viz]
    qf = statistics.quantiles(vf, n=4, method='inclusive'); concorre = pede = statistics.median(vf); faixa = (min(vf), max(vf)) if BRUTO or len(vf) < 8 else (qf[0], qf[2])   # poucos preços: do menor ao maior, sem fingir precisão
if not SO_FAIXA and set(R.get('regua', [])) and [c['id'] for c in regua] != R['regua']:
    print('AVISO: régua recalculada difere da régua do estudo', [c['id'] for c in regua], R['regua'])

if SO_FAIXA and P['preco'].get('lancamento'):
    sys.exit('ERRO: este estudo só sustenta uma faixa de preço. Tire preco.lancamento do plano.json e leia as ressalvas em conferencia.md.')
if not SO_FAIXA and not P['preco'].get('lancamento'): sys.exit('ERRO: preco.lancamento faltando no plano.json.')
LANC = sum(faixa) / 2 if SO_FAIXA else P['preco']['lancamento']   # no modo faixa é só a base do custo de esperar, nunca aparece como preço sugerido
FECH = LANC * (1 - DESC)
# custo mensal do imóvel: "condominio_mensal" e "iptu_mensal" separados; o campo antigo "custo_mensal" (soma) ainda vale.
# O plano só diz que contou o que entrou na conta; o que falta aparece como "falta confirmar".
_co, _ip = P['preco'].get('condominio_mensal'), P['preco'].get('iptu_mensal')
if _co is None and _ip is None:
    _cm = P['preco'].get('custo_mensal') or 0
    _sem_iptu = 'IPTU' in (T.get('confirmar_curto') or '') + (T.get('a_confirmar') or '')
    CUSTOS = [('Condomínio e IPTU', None)] if not _cm else [('Condomínio', _cm), ('IPTU', None)] if _sem_iptu else [('Condomínio e IPTU', _cm)]
else:
    CUSTOS = [('Condomínio', _co), ('IPTU', _ip)]
CM = sum(v or 0 for _, v in CUSTOS)
CUSTOS = [(k, v) for k, v in CUSTOS if v != 0]      # zero = o imóvel não tem esse custo
_min = lambda k: k if k == 'IPTU' else k[0].lower() + k[1:]
CONTADOS = ' e '.join(_min(k) for k, v in CUSTOS if v)
FALTAM = ' e '.join(_min(k) for k, v in CUSTOS if v is None)
liq = FECH * (1 - COM); rend = liq * TAXA_LIQ; rend12 = rend + CM * 12; rendm = rend12 / 12
empate = (liq + rend + CM * 12) / (1 - COM)
alto = [c for c in viz if c.get('padrao') == 'alto']
caminho_b = statistics.median(ppm(c) for c in alto) * AREA if not SO_FAIXA and len(alto) >= 2 and P['preco'].get('caminho_b', True) else None

# preço de exemplo da página 3: número redondo mais próximo (escala log) do preço que concorre
REDONDOS = [200e3, 300e3, 400e3, 500e3, 750e3, 1e6, 1.5e6, 2e6, 2.5e6, 3e6, 4e6, 5e6, 7.5e6, 10e6]
EXEMPLO = P['preco'].get('exemplo') or min(REDONDOS, key=lambda r: abs(math.log(r / concorre)))

def parcela(preco, t):
    fin = preco * 0.8; i = (1 + t) ** (1 / 12) - 1
    return fin / 420 + fin * i
TAXAS = [dict(x, parcela=parcela(EXEMPLO, x['taxa']), renda=parcela(EXEMPLO, x['taxa']) / 0.30) for x in P['juros']['taxas']]
REF = next(x for x in TAXAS if x.get('ref'))

M = P['mercado']
DOM = M['domicilios']; PONTOS = 2000
# fatia das famílias com renda para a parcela: distribuição da renda do domicílio, PNAD 2025 (Brasil),
# interpolada em escala log; P99,9 é estimativa de cauda. Ver roteiro 8 do projeto.
PNAD = [(3861, .50), (5897, .30), (8078, .20), (12018, .10), (19702, .05), (41909, .01), (100000, .001)]
def topo(r):
    if r <= PNAD[0][0]: return PNAD[0][1]
    for (r0, s0), (r1, s1) in zip(PNAD, PNAD[1:]):
        if r <= r1:
            t = math.log(r / r0) / math.log(r1 / r0); return math.exp(math.log(s0) + t * (math.log(s1) - math.log(s0)))
    return PNAD[-1][1]
CAP = P.get('premissas', {}).get('capacidade') or topo(REF['renda'])
JOR = P.get('premissas', {}).get('jornada', [0.05, 0.10])
cap_casas = DOM * CAP; cap_pts = round(PONTOS * CAP)
jor = [cap_casas * j for j in JOR]; jor_pts = [round(cap_pts * j) for j in JOR]

N = dict(area=AREA, med_viz=med_viz, pede=pede, med_regua=med_regua, q1=q1, q3=q3, concorre=concorre, faixa=faixa,
         modo=CONF['modo'], lanc=None if SO_FAIXA else LANC, lanc_pct=LANC / concorre - 1, lanc_ppm=LANC / AREA, base_do_custo=LANC, fech=FECH, piso=q1 * AREA, caminho_b=caminho_b,
         liq=liq, rend=rend, carregar=CM * 12, rend12=rend12, rendm=rendm, empate=empate, taxa_liq=TAXA_LIQ, exemplo=EXEMPLO,
         taxas=[(x['nome'], x['taxa'], round(x['parcela']), round(x['renda'])) for x in TAXAS],
         domicilios=DOM, por_ponto=DOM / PONTOS, capacidade=CAP, cap_casas=cap_casas, jornada=jor)
open(f'{D}/contas.txt', 'w').write('\n'.join(f'{k}: {v}' for k, v in N.items()))
REFD = P['preco'].get('referencia')   # referência principal declarada no estudo (ex. o próprio prédio)
assert SO_FAIXA or REFD or 0 <= N['lanc_pct'] <= 0.021, 'lançamento fora de 0 a +2% do preço que concorre: confirme com o corretor ou declare preco.referencia'

# ============================== FORMATOS ==============================
def n0(x): return f'{round(x):,}'.replace(',', '.')
def mil(x):
    if x < 1e6: return f'R$ {round(x / 1000):,} mil'.replace(',', '.')
    v = x / 1e6; t = f'{v:.2f}'.rstrip('0').rstrip('.').replace('.', ',')
    return f'R$ {t} ' + ('milhão' if v < 2 else 'milhões')
def rs(x): return 'R$ ' + n0(x)
def pct(x, d=2): return f'{x * 100:.{d}f}%'.replace('.', ',')
def k1(x): return f'{x / 1000:.1f}'.replace('.', ',')
PAD = {'medio': 'médio', 'medio-alto': 'médio-alto', 'medio_alto': 'médio-alto'}
def pd(c): return PAD.get(c.get('padrao', ''), c.get('padrao', ''))
def a(c, t): return f'<a href="{c["href"]}">{t}</a>' if c.get('href') else t
def img(p): return 'file://' + (p if p.startswith('/') else f'{D}/{p}')

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta da skill
FONTS = P.get('fontes_dir') or next((p for p in [f'{SK}/assets/fonts', f'{D}/node_modules/@fontsource'] if os.path.isdir(p)), f'{SK}/assets/fonts')
P.setdefault('fotos', {})['logo'] = f'{SK}/scripts/exp-logo.png'   # o da eXp sai sempre
# co-branding: com "fotos.logo_corretor" (o logo do marca.md), ele sai junto com o da eXp
MEU = P['fotos'].get('logo_corretor')
if MEU:
    cobranding.dupla(MEU if MEU.startswith('/') else f'{D}/{MEU}', 200, (12, 15, 36)).save(f'{D}/logo-duplo.png')
    P['fotos']['logo'] = f'{D}/logo-duplo.png'
CSS = ''.join(f"@font-face{{font-family:{f.capitalize()};font-weight:{w};src:url(file://{FONTS}/{f}/files/{f}-latin-{w}-normal.woff2)}}"
              for f, ws in [('manrope', (400, 700, 800)), ('roboto', (400, 500, 700))] for w in ws) + """
@page{size:1920px 1080px;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{background:#0C0F24}
.s{width:1920px;height:1080px;position:relative;overflow:hidden;background:#0C0F24;color:#EEEEEE;font-family:Roboto,Arial,sans-serif;padding:128px 128px 160px;display:flex;flex-direction:column;gap:40px;break-after:page}
.s.blue{background:#506CAA;color:#fff}.hd{display:flex;flex-direction:column;gap:20px}
.eb{font:700 24px Manrope,Arial;letter-spacing:3px;text-transform:uppercase;color:#D3DAE9}.blue .eb{color:#fff}
h1{font:700 84px/1.08 Manrope,Arial;color:#fff}h2{font:700 60px/1.12 Manrope,Arial;color:#fff;width:1500px}h2.sm{font-size:52px}
h3{font:700 36px/1.2 Manrope,Arial;color:#fff}p,li{font-size:28px;line-height:1.4}ul{padding-left:32px}b{color:#fff}
a{color:inherit;text-decoration:underline;text-decoration-color:#8A8898;text-underline-offset:4px}.mut{color:#D3DAE9}
.g2,.g3,.g4,.g5,.g6{display:grid;gap:24px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:1fr 1fr 1fr}.g4{grid-template-columns:repeat(4,1fr)}.g5{grid-template-columns:repeat(5,1fr);gap:20px}.g6{grid-template-columns:repeat(6,1fr);gap:16px}
.c{background:#31303F;border:1px solid #686672;border-radius:16px;padding:40px;display:flex;flex-direction:column;gap:16px}.c.ac{background:#506CAA;border-color:#506CAA;color:#fff}.c.sm{padding:28px;gap:12px}
.lbl{font:700 24px Manrope,Arial;letter-spacing:2px;color:#D3DAE9;text-transform:uppercase}.ac .lbl{color:#fff}
.big{font-size:60px;font-weight:700;color:#fff;line-height:1.05}.mid{font-size:44px;font-weight:700;color:#fff}
.bar{display:flex;gap:40px;align-items:center;border:1px solid #686672;border-radius:16px;padding:28px 40px}.bar.ac{background:#506CAA;border-color:#506CAA}.bar .lbl{width:300px;flex:none}.bar p{flex:1;font-size:30px;color:#fff}
.tb{display:flex;flex-direction:column}.tr{display:grid;gap:16px;padding:12px 16px;border-bottom:1px solid #686672;align-items:center}.tr p{font-size:28px}
.tr.th{border-bottom:2px solid #686672;padding:10px 16px;align-items:end}.tr.th p{font-size:24px;font-weight:700;color:#D3DAE9}.tr.hl{background:#506CAA;border-bottom:none}.tr.hl p{color:#fff}.tr.sm p{font-size:26px}
.r{text-align:right}.logo{position:absolute;right:128px;top:44px;height:68px;max-width:420px;object-fit:contain}
.foot{position:absolute;left:128px;right:128px;bottom:64px;display:flex;justify-content:space-between;gap:40px;font-size:24px;color:#D3DAE9}.blue .foot{color:#fff}
.note{position:absolute;left:128px;bottom:112px;width:1664px;font-size:24px;line-height:1.4}.spacer{flex:1}"""

C = P['corretor']; I = P['imovel']
CORES = C.get('cores') or {}
RODAPE = f"{C['nome']} · {C.get('marca') or 'eXp Realty'} · Plano de Venda"
EST = RODAPE   # um rodapé só em todo o plano
FEM = I.get('genero') == 'f' or I['tipo'].split()[0].lower() in ('casa', 'chácara', 'chacara', 'cobertura', 'sala', 'loja', 'kitnet', 'fazenda', 'área')
O_SEU = 'a sua' if FEM else 'o seu'
PORTAIS = ', '.join(R.get('busca', {}).get('portais') or [P.get('portal', 'VivaReal')])
def no_ar(c): return f"{c['dias']} dias" if isinstance(c.get('dias'), (int, float)) else 'a confirmar'
VR = f"Preço pedido · {PORTAIS}, {R['data'][8:10]}/{R['data'][5:7]}/{R['data'][:4]}"
PAGES = []
def page(body, foot=RODAPE, cls='', logo=True): PAGES.append((body, foot, cls, logo))
def hd(eb, h, sm=False): return f'<div class="hd"><p class="eb">{eb}</p><h2 class="{"sm" if sm else ""}">{h}</h2></div>'
def bar(lbl, txt, ac=False): return f'<div class="bar{" ac" if ac else ""}"><p class="lbl">{lbl}</p><p>{txt}</p></div>'
def ul(items, fs=28): return f'<ul style="font-size:{fs}px">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def conta(l): return '<div class="tb">' + ''.join(f'<div class="tr" style="grid-template-columns:1.2fr 1fr"><p>{k}</p><p class="r"><b>{v}</b></p></div>' for k, v in l) + '</div>'
def kpi(lbl, val, sub, ac=False): return f'<div class="c{" ac" if ac else ""}" style="padding:36px"><p class="lbl">{lbl}</p><p class="big">{val}</p><p style="font-size:26px">{sub}</p></div>'
def card3(lbl, h, body, ac=False): return f'<div class="c{" ac" if ac else ""}"><p class="lbl">{lbl}</p><h3>{h}</h3>{body}</div>'

# ============================== 0 · ABERTURA ==============================
CSS += '.s.tight{gap:28px}.kc{padding:28px;gap:12px}.kc .big{font-size:52px}.kc p{font-size:26px}.bar.sl{padding:20px 36px}.bar.sl p{font-size:28px}'
CAPA = P['fotos'].get('capa')   # a reunião costuma ser antes da captação: sem foto, a capa ocupa a largura toda
CW = 960 if CAPA else 1560
PAGES.append(((f'<img src="{img(CAPA)}" style="position:absolute;left:1152px;top:0;width:768px;height:1080px;object-fit:cover">' if CAPA else '') +
 f'''<img src="{img(P['fotos']['logo'])}" style="position:absolute;left:128px;top:72px;height:80px;max-width:520px;object-fit:contain"><div class="spacer"></div>
<p class="eb" style="width:{CW}px">Plano de venda · {P['data']}</p><h1 style="width:{CW}px">{P['proprietario']}, este é o plano para vender {O_SEU} {I['tipo']} {I['onde']}.</h1>
<div style="width:160px;height:6px;background:#506CAA"></div><div style="display:flex;flex-direction:column;gap:8px;width:{CW}px">
<p style="font-size:30px;font-weight:700;color:#fff">{I['titulo']}</p><p class="mut">{I['linha']}</p></div>''',
 f"{C['nome']} · {C.get('marca', '')} · eXp Realty · {C['creci']}".replace(' ·  ·', ' ·'), 'capa', False))

# "O que você me contou": só quando já houve conversa antes do plano (nem sempre há: muitas vezes o plano vai na 1ª reunião)
if T.get('contou'):
    ct = ''.join(f'<div class="c{" ac" if j == 0 else ""}" style="padding:32px;gap:10px"><p class="lbl">{k}</p><p style="font-size:30px;color:#fff">{v}</p></div>' for j, (k, v) in enumerate(T['contou'][:4]))
    page(hd('Antes de tudo', T.get('contou_titulo', 'O que você me contou.')) + f'<div class="g2">{ct}</div>')

resp = [('01', 'Como está o mercado hoje.', f"Quantas famílias de {M['municipio']} podem comprar o seu."),
        ('02', 'Por quanto vender.', ('A faixa que os parecidos pedem hoje' if SO_FAIXA else 'O preço para disputar com os parecidos') + ', e quanto custa esperar.'),
        ('03', 'Como ele vai ser encontrado.', 'Onde ele aparece, e quando.'),
        ('04', 'Por que vão querer comprar.', 'Como eu preparo o imóvel e a visita.')]
page(hd('O que este plano responde', f"4 respostas sobre {O_SEU} {I['tipo']} {I['onde']}.") + '<div style="display:flex;flex-direction:column;gap:28px">' +
     ''.join(f'<div style="display:flex;gap:40px;align-items:baseline"><p class="big" style="width:120px">{n}</p><div><h3>{h}</h3><p class="mut">{t}</p></div></div>' for n, h, t in resp) +
     '</div><p style="font-size:30px;color:#fff">No fim, você decide: começamos, não começamos, ou marcamos o dia de decidir.</p>')

# ============================== 1 · MERCADO (2 páginas) ==============================
random.seed(DOM); ORD = list(range(PONTOS)); random.shuffle(ORD)
CAPS, JMIN, JMAX = set(ORD[:cap_pts]), set(ORD[:jor_pts[0]]), set(ORD[:jor_pts[1]])
def dots(st, sp=8.6, r=2.8):
    w, h = 50 * sp, 40 * sp
    o = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    for i in range(PONTOS):
        x, y, f, op, rr = sp / 2 + (i % 50) * sp, sp / 2 + (i // 50) * sp, '#4A4960', 1, r
        if st == 1: f, op = ('#8FA6DA', 1) if i in CAPS else (f, .45)
        if st == 2: f, op = ('#506CAA', 1) if i in CAPS else (f, .3)
        if st == 2 and i in JMIN: f, rr = '#F2B544', r * 1.7
        o.append(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="{f}" opacity="{op}"/>')
        if st == 2 and i in JMAX - JMIN: o.append(f'<circle cx="{x}" cy="{y}" r="{r * 1.7}" fill="none" stroke="#F2B544" stroke-width="2.5"/>')
    return ''.join(o) + '</svg>'
def painel(st, big, lbl, txt, ac=False):
    return (f'<div class="c{" ac" if ac else ""}" style="padding:24px;gap:12px;align-items:flex-start"><p class="big" style="font-size:52px">{big}</p>'
            f'<p class="lbl">{lbl}</p>{dots(st)}<p style="font-size:24px">{txt}</p></div>')
def step(lbl, val, sub, ac=False): return f'<div class="c sm{" ac" if ac else ""}" style="flex:1"><p class="lbl">{lbl}</p><p class="mid">{val}</p><p style="font-size:24px">{sub}</p></div>'
arw = '<p style="font-size:44px;color:#686672;align-self:center">→</p>'
trs = ''.join(f'<div class="tr sm{" hl" if x.get("ref") else ""}" style="grid-template-columns:2.2fr 1fr 1.2fr 1fr;padding:6px 16px"><p>{x["nome"]}</p><p class="r">{pct(x["taxa"])}</p><p class="r">{rs(x["renda"])}</p><p class="r">{pct(topo(x["renda"]), 1)}</p></div>' for x in TAXAS)
page(hd('Resposta 1 · Como está o mercado hoje', f'Para financiar um imóvel de {mil(EXEMPLO)}, a família do comprador precisa ganhar {rs(REF["renda"])} por mês.', True) +
     f'''<div style="display:flex;gap:16px">{step('Preço de exemplo', mil(EXEMPLO), 'um imóvel como o seu')}{arw}{step('Entrada 20%', mil(EXEMPLO * .2), 'do bolso do comprador')}{arw}
{step('Financiado', mil(EXEMPLO * .8), 'em 35 anos')}{arw}{step('1ª parcela', rs(REF['parcela']), f"juros de {pct(REF['taxa'])} ao ano")}{arw}{step('Renda da família', rs(REF['renda']), f'{pct(CAP, 1)} das famílias', True)}</div>
<div style="display:flex;flex-direction:column;gap:12px"><p class="lbl">{P['juros'].get('taxas_titulo', 'As taxas de financiamento hoje')}</p>
<div class="tb"><div class="tr th" style="grid-template-columns:2.2fr 1fr 1.2fr 1fr"><p>Banco e taxa (ao ano, + TR)</p><p class="r">Taxa</p><p class="r">Renda exigida</p><p class="r">Famílias com essa renda</p></div>{trs}</div></div>''',
     "Preço de exemplo, não é a sugestão de preço · parcela até 30% da renda · fontes no anexo")
def fbar(lbl, big, w, txt, ac=False, w2=None):
    seg = f'<div style="position:absolute;left:0;top:0;bottom:0;width:{max(w, .6):.2f}%;background:{"#F2B544" if ac else "#506CAA"};border-radius:8px"></div>'
    if w2: seg += f'<div style="position:absolute;left:{w:.2f}%;top:0;bottom:0;width:{w2:.2f}%;background:#F2B544;opacity:.45;border-radius:0 8px 8px 0"></div>'
    return (f'<div style="display:grid;grid-template-columns:420px 1fr;gap:40px;align-items:center"><div><p class="big" style="font-size:52px">{big}</p><p class="lbl">{lbl}</p></div>'
            f'<div><div style="position:relative;height:56px;background:#31303F;border-radius:8px">{seg}</div><p style="font-size:26px;margin-top:10px">{txt}</p></div></div>')
page(hd('Resposta 1 · Como está o mercado hoje · quem pode comprar', f"Em {M['municipio']}, entre {n0(jor[0])} e {n0(jor[1])} famílias com renda para esse preço devem comprar um imóvel este ano.", True) +
     '<div style="display:flex;flex-direction:column;gap:32px">' +
     fbar('famílias na cidade', n0(DOM), 100, 'Todas as famílias da cidade.') +
     fbar(f'têm a renda · {pct(CAP, 1)}', n0(round(cap_casas, -2)), CAP * 100, f'Ganham {rs(REF["renda"])} ou mais por mês. Quem compra à vista ou dá outro imóvel de entrada soma a esses.') +
     '<div style="border-left:4px solid #506CAA;padding-left:28px;margin-left:8px">' +
     fbar('comprando neste ano', f'{n0(jor[0])} a {n0(jor[1])}', JOR[0] * 100, f'Das {n0(round(cap_casas, -2))} com renda, de {pct(JOR[0], 0)} a {pct(JOR[1], 0)} compram em um ano. Nem todas querem {M["perfil_busca"]}.', True, (JOR[1] - JOR[0]) * 100) +
     '</div></div>',
     f"{M['fonte_domicilios'].split(' · ')[0]} · renda: PNAD 2025 · {pct(JOR[0], 0)} a {pct(JOR[1], 0)} comprando: premissa · estimativa")

# ============================== 2 · POR QUANTO VENDER (até 3 páginas) ==============================
pred = R.get('mesmo_predio') or []
if pred:
    vids = set(T['predio_destaque']) if 'predio_destaque' in T else {c['id'] for c in viz}; OBS = T.get('predio_obs', {})
    def obs(c): return OBS.get(c['id']) or ('' if not isinstance(c.get('dias'), (int, float)) else 'Parado' if c['dias'] > 180 else 'Anúncio novo' if c['dias'] <= 7 else '')
    TEM_OBS = any(obs(c) for c in pred)
    gp = 'grid-template-columns:28fr 5fr 11fr 8fr 9fr' + (' 21fr' if TEM_OBS else '') + (';padding:6px 16px' if len(pred) > 7 else '')
    rows = ''.join(f'<div class="tr sm{" hl" if c["id"] in vids else ""}" style="{gp}"><p>{a(c, c["ocup"][:1].upper() + c["ocup"][1:])}</p><p class="r">{c["m2"]}</p><p class="r">{mil(c["pr"])}</p><p class="r">{n0(ppm(c))}</p><p class="r">{no_ar(c)}</p>{f"<p>{obs(c)}</p>" if TEM_OBS else ""}</div>' for c in pred)
    def ficha_predio(c):
        l = [('Como está', c['ocup'][:1].upper() + c['ocup'][1:]), ('Metragem', f"{c['m2']:g} m²")] + ([('Vagas', c['vagas'])] if isinstance(c.get('vagas'), (int, float)) else []) + \
            [('Preço pedido', rs(c['pr'])), ('Preço por m²', rs(ppm(c))), ('No ar há', no_ar(c))] + ([('Observação', obs(c))] if obs(c) else [])
        um = len(pred) == 1
        ft = f'<img src="{img(c["foto"])}" style="width:100%;height:{430 if um else 165}px;object-fit:cover;border-radius:16px">' if conferir_estudo.tem_foto(c, D) else ''
        dados = conta(l) + (f'<p>{a(c, "Abrir o anúncio")}</p>' if c.get('href') else '')
        if um: return f'<div style="display:grid;grid-template-columns:{"1fr 1.25fr" if ft else "1fr"};gap:44px">{ft}<div style="display:flex;flex-direction:column;gap:20px">{dados}</div></div>'
        return f'<div style="display:flex;flex-direction:column;gap:12px">{ft}{dados.replace('class="tr" style="', 'class="tr sm" style="padding:5px 0;') if ft else dados}</div>'
    diz = bar('O que isso diz', T['predio_diz']) if T.get('predio_diz') else ''
    if len(pred) <= 2:   # tabela de 1 ou 2 linhas deixava a página vazia
        page(hd('Resposta 2 · Por quanto vender · o mesmo prédio', T['predio_titulo'], True) + (ficha_predio(pred[0]) if len(pred) == 1 else '<div class="g2" style="gap:44px">' + ''.join(map(ficha_predio, pred)) + '</div>') + diz.replace('class="bar', 'class="bar sl'), VR, 'tight')
    else: page(hd('Resposta 2 · Por quanto vender · o mesmo prédio', T['predio_titulo'], True) + f'<div class="tb"><div class="tr th" style="{gp}"><p>Como está (clique para abrir)</p><p class="r">m²</p><p class="r">Preço</p><p class="r">R$/m²</p><p class="r">No ar há</p>{"<p>Observação</p>" if TEM_OBS else ""}</div>{rows}</div>' + diz, VR)

rr = ''; ins = False
fn = R['funil']; fn['regua'] = n_regua
TERRA = any(c.get('terreno') for c in viz)
# colunas: (largura, título, à direita?, valor do parecido, valor do seu imóvel)
COLS = [('28fr', 'Onde (clique para abrir o anúncio)', 0, lambda c: a(c, c['local']), '<b>Seu imóvel, no lançamento sugerido</b>'),
        ('13fr', 'Fica', 0, lambda c: c['nivel'][:1].upper() + c['nivel'][1:], I.get('curto', '')),
        ('7fr', 'm²', 1, lambda c: c['m2'], AREA)]
if TERRA: COLS.append(('10fr', 'Terreno', 1, lambda c: f"{n0(c['terreno'])} m²" if isinstance(c.get('terreno'), (int, float)) else 'a confirmar', f"{n0(R['ficha']['terreno'])} m²" if isinstance(R['ficha'].get('terreno'), (int, float)) else ''))
COLS.append(('12fr', 'Pedido', 1, lambda c: mil(c['pr']), mil(LANC)))
if not BRUTO: COLS += [('9fr', 'R$/m²', 1, lambda c: n0(ppm(c)), n0(LANC / AREA)), ('12fr', f'Em {AREA} m²', 1, lambda c: mil(ppm(c) * AREA), mil(LANC))]
COLS.append(('10fr', 'No ar há', 1, no_ar, ''))
gr = 'grid-template-columns:40px ' + ' '.join(x[0] for x in COLS)
RP = '3px 16px' if n_regua > 8 else '7px 16px' if n_regua > 6 else '10px 16px'
def cel(d, v): return f'<p{" class=r" if d else ""}>{v}</p>'
def lin(c, k): return f'<div class="tr sm" style="{gr};padding:{RP}"><p>{k}</p>' + ''.join(cel(x[2], x[3](c)) for x in COLS) + '</div>'
seu = f'<div class="tr sm hl" style="{gr};padding:{RP}"><p>→</p>' + ''.join(cel(x[2], x[4]) for x in COLS) + '</div>'
for k, c in enumerate(regua, 1):
    if not SO_FAIXA and not ins and ppm(c) > LANC / AREA: rr += seu; ins = True
    rr += lin(c, k)
rr += '' if ins or SO_FAIXA else seu
VI_FOTOS = 'vi as fotos de cada um'
tit_p = f'Achei {len(viz)} parecidos à venda. Eles pedem de {mil(min(c["pr"] for c in viz))} a {mil(max(c["pr"] for c in viz))}.' if SO_FAIXA else f'Os {n_regua} parecidos que disputam o comprador com o seu pedem perto de {mil(concorre)}.'
exp_p = (f'Li {fn["cartoes"]} anúncios, {VI_FOTOS} destes {len(viz)} e usei todos, porque são poucos. Nenhum é igual ao seu.' if SO_FAIXA else
         f'Li {fn["cartoes"]} anúncios, escolhi os {len(viz)} mais parecidos e mais perto e {VI_FOTOS}. Estes {n_regua} são os de menor preço por m². É com eles que o comprador vai comparar o seu.')
page(hd('Resposta 2 · Por quanto vender · os parecidos', tit_p, True) +
     f'''<div class="tb"><div class="tr th" style="{gr}"><p>#</p>{"".join(cel(x[2], x[1]) for x in COLS)}</div>{rr}</div>
<p style="font-size:26px">{exp_p}</p>''', VR)

# ---- as amostras em foto, cada uma com o link (os da conta primeiro, com o número da tabela)
na_regua = {str(c['id']): k for k, c in enumerate(regua, 1)}
todas = {str(c.get('id')): c for c in pred}
todas.update({str(c['id']): {**todas.get(str(c['id']), {}), **c} for c in viz})
todas = sorted(todas.items(), key=lambda t: (na_regua.get(t[0], 99), t[0] not in {str(c['id']) for c in viz}))
def cartao(i, c):
    k = na_regua.get(i)
    ocup = c.get('ocup') or 'Mesmo prédio'
    nome = c.get('local') or ocup[:1].upper() + ocup[1:]
    selo = f'<p style="position:absolute;left:10px;top:10px;background:#506CAA;color:#fff;border-radius:8px;padding:2px 12px;font-size:24px;font-weight:700">{k}</p>' if k else ''
    ft = (f'<img src="{img(c["foto"])}" style="width:100%;height:100%;object-fit:cover">' if conferir_estudo.tem_foto(c, D)
          else '<p style="font-size:24px;line-height:208px;text-align:center" class="mut">Foto no anúncio</p>')
    foto = f'<div style="position:relative;height:208px;border-radius:12px;overflow:hidden;background:#31303F">{ft}{selo}</div>'
    if c.get('href'): foto = f'<a href="{c["href"]}" style="display:block;text-decoration:none">{foto}</a>'
    link = a(c, 'Abrir o anúncio') if c.get('href') else ''
    return (f'<div style="display:flex;flex-direction:column;gap:4px;min-width:0">{foto}'
            f'<p style="font-size:24px;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{nome}</p>'
            f'<p style="font-size:24px">{mil(c["pr"])} · {c["m2"]:g} m²</p><p style="font-size:24px">{link}</p></div>')
_pg = math.ceil(len(todas) / 10); POR = math.ceil(len(todas) / _pg)   # divide por igual, para não sobrar 1 foto sozinha
for j in range(0, len(todas), POR):
    parte = todas[j:j + POR]
    mais = _pg > 1
    page(hd('Resposta 2 · Por quanto vender · os parecidos em foto', 'Toque na foto para abrir o anúncio.' + (f' ({j // POR + 1} de {_pg})' if mais else ''), True) +
         '<div class="g5" style="row-gap:28px">' + ''.join(cartao(*x) for x in parte) + '</div>' ,
         VR + (f' · os números de 1 a {n_regua} são os da tabela do preço' if j == 0 else ''), 'tight')

RS_ = T.get('resumo')
ESP = P['preco'].get('esperado') if P['preco'].get('mostrar_esperado') else None   # o que o proprietário espera: só se o corretor marcar
if SO_FAIXA: mk = [(concorre, 'no meio', '#fff', True)] + ([(ESP, 'o que você esperava', '#F2B544', False)] if ESP else [])
else: mk = [(pede, 'os parecidos pedem', '#9fb6e8', False), (LANC, 'lançamento', '#fff', True)] + ([(caminho_b, 'outra opção', '#D3DAE9', False)] if caminho_b else []) + ([(ESP, 'o que você esperava', '#F2B544', False)] if ESP else [])
vals = [v for v, *_ in mk] + list(faixa)
lo, hi = min(vals) * 0.96, max(vals) * 1.04
X = lambda v: (v - lo) / (hi - lo) * 100
# cada etiqueta vai para a primeira linha livre: em cima, embaixo, mais acima
OCUP = {0: [], 1: [], 2: []}; lugar = []
for v, t, cor, baixo in sorted(mk, key=lambda m: not m[3]):
    linha = next((r for r in ((1, 0, 2) if baixo else (0, 1, 2)) if all(abs(X(v) - x) >= 17 for x in OCUP[r])), 2)
    OCUP[linha].append(X(v)); lugar.append((v, t, cor, linha))
Y0 = 74 if OCUP[2] else 0 if OCUP[0] else -78      # só ocupa a altura das linhas usadas
def lab(v, t, cor, r):
    ini, alt, y = {0: (78, 40, 8), 1: (112, 34, 150), 2: (4, 114, -66)}[r]
    return (f'<div style="position:absolute;left:{X(v):.2f}%;top:{Y0 + ini}px;width:3px;height:{alt}px;background:{cor};transform:translateX(-50%)"></div>'
            f'<div style="position:absolute;left:{X(v):.2f}%;top:{Y0 + y}px;transform:translateX(-50%);text-align:center;white-space:nowrap"><p style="font-size:24px;color:{cor}">{t}</p><p style="font-size:30px;font-weight:700;color:{cor}">{mil(v)}</p></div>')
regua_svg = (f'<div style="position:relative;height:{Y0 + 228}px;flex:none;margin:0 60px">'
             f'<div style="position:absolute;left:0;right:0;top:{Y0 + 118}px;height:10px;background:#31303F;border-radius:5px"></div>'
             f'<div style="position:absolute;left:{X(faixa[0]):.2f}%;width:{X(faixa[1]) - X(faixa[0]):.2f}%;top:{Y0 + 104}px;height:38px;background:#506CAA;border-radius:8px;opacity:.85"></div>'
             + ''.join(lab(*x) for x in lugar) + '</div>')
if SO_FAIXA:
    RS_ = {'titulo': f'Hoje, o mercado pede de {mil(faixa[0])} a {mil(faixa[1])} por um parecido.',
           'cards': [['A faixa de hoje', f'{mil(faixa[0])} a {mil(faixa[1])}', 'do que pede menos ao que pede mais' if BRUTO or len(viz) < 8 else 'o meio dos preços pedidos', True],
                     ['Parecidos que achei', str(len(viz)), 'o ideal é comparar com 10 ou mais']],
           'porque': ('Um imóvel desse tipo varia muito de um para outro. ' if BRUTO else 'Há poucos parecidos à venda na região. ') + 'Por isso eu mostro uma faixa. Para chegar ao número, eu ligo para quem anuncia os parecidos e vejo o seu de perto.'}
cards = RS_['cards'] if RS_ else [['Lançamento sugerido', mil(LANC), T.get('lanc_sub', 'o preço para disputar com os parecidos'), True],
                                  ['O que você deve receber', mil(FECH), f'com até {pct(DESC, 0)} de negociação']]
cb_txt = (f'Começar em <b>{mil(caminho_b)}</b> por 30 dias, com a volta para {mil(LANC)} já combinada. '
          f'Custa cerca de {mil(rendm)} por mês de espera, para tentar {mil(caminho_b - LANC)} a mais.') if caminho_b else ''
page(hd('Resposta 2 · Por quanto vender · a decisão', RS_['titulo'] if RS_ else f'Lançar a {mil(LANC)} para receber cerca de {mil(FECH)}.') + regua_svg +
     f'<div class="g{min(len(cards), 4)}">' + ''.join(kpi(c[0], c[1], c[2], len(c) > 3 and c[3]).replace('class="c', 'class="kc c').replace(' style="padding:36px"', '') for c in cards) + '</div>' +
     ''.join(x.replace('class="bar', 'class="bar sl') for x in [bar('Por quê', RS_['porque']) if RS_ and RS_.get('porque') else '', bar('Outra opção', cb_txt) if cb_txt else '']),
     (f"Em azul, a faixa dos {n_regua} parecidos:" if not CORES.get("escuro") else f"A barra mostra a faixa dos {n_regua} parecidos:") + f" {mil(faixa[0])} a {mil(faixa[1])}" + ("" if BRUTO else f", em {AREA} m²") + (" · preços pedidos, não é avaliação" if SO_FAIXA else " · estimativa"), 'tight')

# ---- quanto tempo e quanto custa esperar (ritmo e fila da região)
custo_txt = (f'Em um ano, são <b>{mil(rend12)}</b>. Para valer a pena esperar, você teria que vender por <b>{mil(empate)}</b> daqui a um ano.')
fila_html = ''
if RIT:
    av = RIT.get('a_venda') or len(viz)
    vm = RIT.get('vendas_mes') or (av / RIT['fila_meses'] if RIT.get('fila_meses') else None)
    pos = sum(1 for c in viz if ppm(c) < LANC / AREA) + 1
    if vm:
        nv = max(1, round(vm)); sq = ''
        for i in range(1, av + (1 if SO_FAIXA else 2)):
            if i == pos and not SO_FAIXA: sq += '<div style="width:64px;height:64px;border-radius:10px;background:#fff;color:#0C0F24;display:grid;place-items:center;font:700 22px Manrope">seu</div>'
            else:
                j = i if SO_FAIXA or i < pos else i - 1
                if j > av: continue
                sq += f'<div style="width:64px;height:64px;border-radius:10px;background:{"#506CAA" if j <= nv else "#5A5970"}"></div>'
        vm_t = (f'1 a cada {round(1 / vm)} meses' if vm < 0.75 else 'cerca de 1 por mês' if vm < 1.5 else f'cerca de {round(vm)} por mês')
        fila_html = (f'<div class="c" style="gap:16px"><p class="lbl">A fila na sua região · estimativa, confiança {RIT.get("confianca", "baixa")}</p>'
                     f'<p style="font-size:32px;color:#fff;font-weight:700">Tem {av} parecidos à venda. Sai {vm_t}.</p>'
                     f'<div style="display:flex;flex-wrap:wrap;gap:12px">{sq}</div>'
                     + ('' if SO_FAIXA else f'<p>No preço sugerido, o seu fica em {pos}º lugar entre os {av + 1} pelo preço do m². Quem está na frente da fila vende primeiro.</p>') + '</div>')
conta_html = ('<div class="c" style="gap:14px"><p class="lbl">De onde vem a conta</p>' + conta([('O que o dinheiro renderia', f'{rs(rend / 12)} por mês')] + [(k, f'{rs(v)} por mês' if v else 'falta confirmar') for k, v in CUSTOS] +
              [(f'Total, sem {FALTAM}' if FALTAM else 'Total', f'{rs(rendm)} por mês')]) + '</div>')
rit_txt = f"Na sua região, um imóvel como o seu leva cerca de {RIT['dias_medios']} dias para vender." if RIT else ''
page(hd('Resposta 2 · Por quanto vender · o tempo', f'Cada mês sem vender custa cerca de {mil(rendm)}.') +
     f'<div style="display:grid;grid-template-columns:1fr 1.6fr;gap:24px"><div class="c ac" style="gap:14px"><p class="lbl">Custo de esperar</p><p class="big">{mil(rendm)} por mês</p>'
     f'<p>É o que o dinheiro da venda renderia aplicado{", mais " + " e ".join(f"o {x}" for x in CONTADOS.split(" e ")) if CM else ""}{", contando o meio da faixa" if SO_FAIXA else ""}. {custo_txt}</p>{f"<p>{rit_txt}</p>" if rit_txt else ""}</div>{fila_html or conta_html}</div>',
     f"Selic {pct(SELIC)}, {pct(TAXA_LIQ)} líquido · comissão {COM_TXT} · {(T.get('confirmar_curto') or ' · '.join(x for x in [f'{CONTADOS} {rs(CM)}/mês' if CM else '', f'{FALTAM} a confirmar' if FALTAM else ''] if x)).rstrip('. ')} · estimativa, não recomendação de investimento", 'tight')

# ============================== 3 · PRESENÇA (2 páginas) ==============================
ap = T['apresentacao']
page(hd('Resposta 3 · Como ele vai aparecer', ap['titulo']) + '<div class="g3">' + ''.join(card3(c['lbl'], c['titulo'], f'<p>{c["texto"]}</p>', j == 0) for j, c in enumerate(ap['cards'])) + '</div>' + bar('O que isso quer dizer', ap['diz']))

DIA = O.get('dia_portais', O.get('dia_anuncio', 7))        # dia em que ele entra nos portais
DPAGO = O.get('dia_anuncio_pago', O.get('dia_anuncio', 15))  # dia em que começa o anúncio pago
TL_PADRAO = [('Dia 0', 'Assinatura e documentos'), ('Dia 5', 'Fotos e vídeo prontos'), *([(f'Dia {DIA}', 'Portais e anúncio pago no ar')] if DIA == DPAGO else sorted([(f'Dia {DIA}', 'Nos portais'), (f'Dia {DPAGO}', 'Anúncio pago no ar')], key=lambda x: int(x[0][4:]))), ('Dia 30', 'Primeira leitura do mercado'), ('Toda segunda', 'Seu relatório no WhatsApp')]
tl = [tuple(x) for x in O.get('linha_do_tempo', TL_PADRAO)]
portais = 'VivaReal, ZAP, OLX, Imovelweb, Chaves na Mão e os portais da eXp' + (', e JamesEdition' if LANC >= 1e6 else '')
CANAIS = [tuple(x) for x in O.get('canais', [('Seus compradores e corretores parceiros', 0, 'quem já está procurando, e outros corretores trazendo comprador'),
                                            ('Portais', DIA, portais),
                                            ('Anúncio pago', DPAGO, 'Instagram e Facebook, para quem tem perfil de compra' + (f'; meta de {META} contatos por mês' if META else '')),
                                            ('Vizinhança e prédio', 0, '; '.join(T.get('vizinhanca', [])[:2]))])]
AX = 30
tlh = ''.join(f'<div style="position:relative;padding-top:44px"><div style="position:absolute;left:0;top:4px;width:26px;height:26px;border-radius:50%;background:#506CAA;border:5px solid #0C0F24"></div><p style="font-size:28px;font-weight:700;color:#fff">{x}</p><p style="font-size:26px">{y}</p></div>' for x, y in tl)
chh = ''.join(f'''<div style="display:grid;grid-template-columns:640px 1fr;gap:32px;align-items:center;padding:8px 0;border-bottom:1px solid #31303F">
<div><p style="font-size:28px;font-weight:700;color:#fff;line-height:1.2">{n}</p><p style="font-size:22px;line-height:1.3">{d}</p></div>
<div style="position:relative;height:30px;background:#1a1d36;border-radius:6px"><div style="position:absolute;left:{min(dd, AX) / AX * 100:.1f}%;right:0;top:0;bottom:0;background:#506CAA;border-radius:6px"></div>
<p style="position:absolute;left:{min(dd, AX) / AX * 100:.1f}%;top:-2px;margin-left:12px;font-size:22px;color:#fff">{'desde o dia ' + str(dd) if dd else 'desde a assinatura'}</p></div></div>''' for n, dd, d in CANAIS)
page(hd('Resposta 3 · Onde e quando ele aparece', f'Nos primeiros {DIA} dias, mostro para quem já está comprando. ' + (f'No dia {DIA}, ele entra nos portais e no anúncio pago.' if DIA == DPAGO else f'No dia {DIA}, ele entra nos portais. No dia {DPAGO}, no anúncio pago.'), True) +
     f'<div style="display:grid;grid-template-columns:repeat({len(tl)},1fr);gap:24px;position:relative"><div style="position:absolute;left:12px;right:0;top:16px;height:4px;background:#31303F"></div>{tlh}</div>' +
     f'<div>{chh}</div>', RODAPE, 'tight')

# ============================== 4 · PERCEPÇÃO ==============================
page(hd('Resposta 4 · Por que vão querer comprar', 'Quem compra decide na visita. Por isso eu preparo o imóvel e a visita antes.') + '<div class="g3">' +
     card3('Antes', 'O imóvel pronto', ul(T['percepcao_antes'])) +
     card3('Durante', 'A visita privada', ul(['45 minutos, um comprador por vez', 'Café, água e recepção', 'Você fora: o comprador fala o que pensa'] + ([T['visita_inicio']] if T.get('visita_inicio') else [])), True) +
     card3('Depois', 'O que o comprador achou', ul(['Nota para cada ponto do imóvel', 'O que mais e menos gostou', 'Se compraria, e quando volta', 'Em até 24 horas no seu WhatsApp'])) + '</div>' +
     '<p style="font-size:30px;color:#fff">Se a visita é ruim, a proposta vem baixa. <span class="mut">Se é boa, o comprador chega querendo pagar o que você pede.</span></p>')

# ============================== 5 · QUANDO FALAR DE PREÇO (termômetro combinado na captação) ==============================
def sinal(n, t, x): return f'<div class="c" style="padding:32px;gap:12px"><p class="big" style="font-size:52px">{n}</p><h3 style="font-size:32px">{t}</h3><p>{x}</p></div>'
normal = f"O normal aqui é vender em cerca de {RIT['dias_medios']} dias." if RIT else 'Comparo com o normal da sua região.'
page(hd('Combinado hoje', 'Quando a gente vai conversar sobre preço.') + '<div class="g3">' +
     sinal('1', 'O seu ficou acima dos parecidos', 'Todo mês eu refaço a pesquisa dos parecidos. Se o seu ficar mais de 5% acima, acende.') +
     sinal('2', 'As visitas ficaram abaixo do normal', f'Contatos e visitas abaixo do que é normal para a sua região. {normal}') +
     sinal('3', 'Os compradores falam do preço', 'Nas visitas, nas mensagens e nas propostas. Eu anoto tudo e te mostro.') + '</div>' +
     bar('O combinado', 'Se dois dos três acenderem, eu te ligo e a gente conversa com os números na mesa. Antes de falar em baixar o preço, eu mexo no anúncio, no público e na visita. Se o seu ficar mais de 10% acima dos parecidos, um sinal já basta.', True))

# ============================== 6 · QUEM CUIDA ==============================
fn = R['funil']
PROVA = O.get('prova') or []     # [[número, texto], ...] do oferta.md; sem prova, fica a prova da eXp (método validado)
expc = [('83.060', 'corretores eXp no mundo. Eles podem trazer comprador de outra cidade.'), ('440 mil', 'vendas com participação da eXp em 2025, contando comprador e vendedor.'), ('US$ 194 bi', 'em imóveis negociados em 2025. A eXp é listada na bolsa Nasdaq.')]
if PROVA:
    cards6 = ''.join(f'<div class="c sm"><p class="mid">{n}</p><p>{t}</p></div>' for n, t in PROVA[:3])
    exps = f'<p style="font-size:26px" class="mut">Por trás, a eXp Realty: {expc[0][0]} corretores no mundo e {expc[2][0]} negociados em 2025.</p>'
else:
    cards6 = ''.join(f'<div class="c sm"><p class="lbl">eXp Realty</p><p class="mid">{n}</p><p>{t}</p></div>' for n, t in expc)
    exps = f'<p style="font-size:26px" class="mut">{O.get("metodo_txt", "Este plano segue o método da Rede Xeque-Mate, usado por corretores da eXp Realty.")}</p>'
dep = f'<div class="c sm"><p style="font-size:28px;color:#fff">“{O["depoimento"][0]}”</p><p class="mut">{O["depoimento"][1]}</p></div>' if O.get('depoimento') else ''
page(hd('Quem cuida do seu imóvel', 'Sou eu que cuido do seu imóvel. A eXp dá a estrutura por trás.') + f'''<div class="c ac" style="flex-direction:row;gap:40px;align-items:center"><p class="lbl" style="width:240px;flex:none">Quem cuida</p><p style="font-size:30px"><b>{C['nome']}.</b> Para este plano li {fn['cartoes']} anúncios {T.get('busca_desc_curta', 'na região')}, abri {fn['abertos']} um a um e {'comparei com o seu, pelas fotos, os' if R['ficha'].get('fotos_lidas') else 'olhei as fotos dos'} {len(viz)} mais parecidos.</p></div>
<div class="g3">{cards6}</div>{dep}{'' if (PROVA and dep) else exps}''',
     f"Fonte: eXp World Holdings, resultados de 2025 (fev/2026) · mercado: {VR.split(' · ')[1]}")

# ============================== 7 · O QUE VOCÊ RECEBE (compromissos + o relatório de verdade) ==============================
CM_PADRAO = [('Fotos, vídeo e tour', 'até o dia 5'), *([('Portais e anúncio pago no ar', f'até o dia {DIA}')] if DIA == DPAGO else [('Portais no ar', f'até o dia {DIA}'), ('Anúncio pago no ar', f'até o dia {DPAGO}')]), ('O que achou cada comprador', 'em até 24 horas'),
             ('Relatório do imóvel', 'toda segunda'), ('Pesquisa dos parecidos refeita', 'todo mês'), ('Negociação', 'até a escritura')]
cm = [tuple(x) for x in O.get('compromissos', CM_PADRAO)]
cmr = ''.join(f'<div class="tr sm" style="grid-template-columns:1.4fr 1fr;padding:8px 0"><p>{x}</p><p class="r">{y}</p></div>' for x, y in cm)
def rl(k, v, ac=False): return f'<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #686672"><p style="font-size:24px">{k}</p><p style="font-size:26px;font-weight:700;color:{"#F2B544" if ac else "#fff"}">{v}</p></div>'
mock = (f'<div style="background:#0C0F24;border:2px solid #506CAA;border-radius:24px;padding:28px;display:flex;flex-direction:column;gap:4px">'
        f'<p class="lbl">Exemplo · relatório da semana 3</p><p style="font-size:30px;font-weight:700;color:#fff;margin:6px 0 8px">{I.get("curto", "Seu imóvel")}</p>'
        + rl('Pessoas que viram o anúncio', '2.140') + rl('Contatos', '9') + rl('Visitas', '2') + rl('Propostas', '0') + rl('Preço frente aos parecidos', 'dentro da faixa', True)
        + '<p style="font-size:22px;margin-top:10px" class="mut">Chega no seu WhatsApp, com o PDF.</p></div>')
lado = ''.join([f'<div class="c sm"><p class="lbl">Da sua parte</p>{ul(["Um anúncio só: os outros saem do ar"] + T.get("seus_extra", []) + ["Resposta a propostas em 24 h"], 24)}</div>',
                f'<div class="c sm ac"><p style="font-size:26px">{O["garantia"]}</p></div>' if O.get('garantia') else '',
                f'<div class="c sm"><p style="font-size:26px">{O["verba"]}</p></div>' if O.get('verba') else ''])
page(hd('O que você recebe', 'Isto é o que eu faço. Está escrito para você poder me cobrar.', True) +
     f'<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:24px"><div class="c" style="gap:6px"><p class="lbl">O que eu faço</p><div class="tb">{cmr}</div></div>{mock}<div style="display:flex;flex-direction:column;gap:20px">{lado}</div></div>', RODAPE, 'tight')

# ============================== 8 · O PRÓXIMO PASSO ==============================
COND = O.get('condicoes') or ([f"{O['prazo_dias']} dias de exclusividade"] if O.get('prazo_dias') else []) + [f'{COM_TXT} só na venda']
esc = [('Começamos', 'Assinamos hoje e eu começo amanhã.'), ('Não começamos', 'Sem problema. O estudo fica com você.'), ('Marcamos o dia de decidir', 'Você escolhe a data e eu te ligo nela.')]
page(hd('O próximo passo', 'Se fizer sentido, a gente assina hoje e eu começo amanhã.') +
     '<div class="g3">' + ''.join(f'<div class="c{" ac" if j == 0 else ""}" style="padding:36px;gap:12px"><h3 style="font-size:34px">{t}</h3><p>{x}</p></div>' for j, (t, x) in enumerate(esc)) + '</div>' +
     '<div class="c" style="flex-direction:row;gap:48px;padding:32px 40px">' + ''.join(f'<p style="font-size:30px;font-weight:700;color:#fff">{x}</p>' for x in COND) + '</div>' +
     (f'<div class="c sm"><p class="lbl">Nem todo imóvel entra</p><p style="font-size:26px">{O["criterios"]}</p></div>' if O.get('criterios') else ''))

# ============================== ANEXO (4 páginas) ==============================
fic = ''.join(f'<div style="display:flex;gap:24px;padding:14px 0;border-bottom:1px solid #686672"><p class="lbl" style="width:260px;letter-spacing:0;text-transform:none;font-size:26px">{k}</p><p style="flex:1">{v}</p></div>' for k, v in P['ficha'])
fotos = ''.join(f'<img src="{img(f)}" style="width:560px;height:280px;object-fit:cover;border-radius:16px">' for f in P['fotos'].get('ficha', [])[:2])
page(hd('O seu imóvel', T['ficha_titulo']) + f'<div style="display:flex;gap:48px"><div style="flex:1;display:flex;flex-direction:column">{fic}</div>' + (f'<div style="width:560px;display:flex;flex-direction:column;gap:24px">{fotos}</div>' if fotos else '') + '</div>', EST)

FL = T.get('funil', ['anúncios na busca', 'abertos um a um', 'parecidos nas fotos', 'mesma ocupação e padrão parecido', 'anunciados há até 6 meses', 'os que mais competem com o seu'])
fv = [fn['cartoes'], fn['abertos'], fn['candidatos_fotos'], fn['mobiliados_confirmados'], fn['recentes'], fn['regua']]
fh = ''.join(f'<div class="c sm{" ac" if j == 5 else ""}"><p class="big" style="font-size:52px">{v}</p><p style="font-size:24px">{t}</p></div>' for j, (v, t) in enumerate(zip(fv, FL)))
G = R['geral']; grupos = [(k, G[k]) for k in T['bairro_grupos']] if T.get('bairro_grupos') else [(k, v) for k, v in G.items() if isinstance(v, dict) and k != 'todos'][:2]
bt = ' · '.join(f'{T.get("bairro_nomes", {}).get(k, k)}: R$ {n0(v["med"])}/m² ({v["n"]} {"anúncio" if v["n"] == 1 else "anúncios"})' for k, v in grupos)
par = R.get('referencias_paradas', [])
pt = ' · '.join(a(x, f'{x["local"]}, {mil(x["pr"])}') for x in par[:7])
velhos = ('<h3 style="font-size:28px">Anunciados há mais de 6 meses</h3><p style="font-size:22px">Nenhum entrou como referência neste estudo.</p>' if not par else
          f'<h3 style="font-size:28px">1 anunciado há mais de 6 meses</h3><p style="font-size:22px">Não vendeu no preço pedido, então fica só como referência: {pt}.</p>' if len(par) == 1 else
          f'<h3 style="font-size:28px">{len(par)} anunciados há mais de 6 meses</h3><p style="font-size:22px">Não venderam no preço pedido, então ficam só como referência: {pt}.</p>')
metodo = 'os parecidos mais próximos que achei, com as fotos vistas uma a uma; ' + ('como são poucos, usei todos.' if SO_FAIXA else 'a metade de menor preço por m² fica, porque é com ela que o comprador compara.')
page(hd('Anexo · como escolhi os parecidos', f'De {fn["cartoes"]} anúncios, ' + (f'usei {n_regua} para chegar à faixa.' if SO_FAIXA else f'{n_regua} disputam o comprador com o seu.'), True) + f'''<div class="g6">{fh}</div>
<p style="font-size:24px"><b>O método:</b> {metodo} <b>O bairro</b>, só para situar: {bt}.</p>
<div class="g2"><div class="c" style="padding:28px;gap:10px">{velhos}</div>
<div class="c" style="padding:28px;gap:10px"><h3 style="font-size:28px">Os que ficaram de fora</h3><p style="font-size:24px">{T['fora']}</p></div></div>''', EST)

fl = lambda k, v: f'<div class="tr sm" style="grid-template-columns:230px 1fr;padding:7px 0;align-items:start"><p style="font-size:23px"><b>{k}</b></p><p style="font-size:23px">{v}</p></div>'
tx = '; '.join(f"{x['nome'].split(',')[0]} {pct(x['taxa'])} (renda {rs(x['renda'])})" for x in TAXAS)
fA = [('Famílias', f"{M['fonte_domicilios'].split(' · ')[0]}: {n0(DOM)} domicílios ocupados, cada um contado como uma família, e {n0(M['moradores'])} moradores em {M['municipio']}."),
      ('Quem pode comprar', f'{pct(CAP, 1)} das famílias têm renda de {rs(REF["renda"])} ou mais: renda da família no Brasil, PNAD 2025 (IBGE), conservadora para cidades de renda maior. {pct(JOR[0], 0)} a {pct(JOR[1], 0)} delas comprando em 12 meses: premissa do estudo.'),
      ('Conta do banco', f"Preço de exemplo de {mil(EXEMPLO)}, 20% de entrada, SAC em 35 anos, parcela até 30% da renda. Taxas + TR: {tx}. Fontes: {P['juros']['fonte_taxas']}.")] + \
     ([('Sem banco', M['sem_banco_detalhe'])] if M.get('sem_banco_detalhe') else [])
fB = [('Anúncios', f"{VR.split(' · ')[1]}: {T.get('busca_desc', '')}. Preços pedidos, não vendas."),
      ('Desconto', P['preco']['desconto_fonte']), ('Juros', f"Selic {pct(SELIC)} ({P['juros']['copom_txt']}); CDI com IR de 17,5%; comissão de {COM_TXT}."),
      *([('Ritmo', f"{RIT['dias_medios']} dias médios até vender" + (f"; {str(RIT['fila_meses']).replace('.', ',')} meses de fila" if RIT.get('fila_meses') else '') + f". Fonte: {RIT.get('fonte', 'estimativa do corretor')}. Confiança {RIT.get('confianca', 'baixa')}.")] if RIT else []),
      ('A confirmar', T.get('a_confirmar', 'Área, vaga, condomínio, IPTU e ano do prédio.')),
      ('Natureza', 'Estimativa de mercado, não recomendação de investimento. ' + (f"{CONF['conferidos_por_telefone']} de {len(viz)} parecidos conferidos por telefone com quem anuncia."))]
page(hd('Anexo · premissas e fontes', 'De onde vêm os números.') + '<div class="g2" style="gap:48px"><div class="tb">' + ''.join(fl(*x) for x in fA) + '</div><div class="tb">' + ''.join(fl(*x) for x in fB) + '</div></div>',
     f"{C['nome']} · eXp Realty · {C['creci']} · Plano de Venda")
pc = lambda t, x, ac=False: f'<div class="c{" ac" if ac else ""}" style="padding:36px;gap:12px"><h3 style="font-size:32px">{t}</h3><p>{x}</p></div>'
page(hd('Anexo · checklist de preparo', T.get('preparo_titulo', 'Preparo do imóvel para foto e visita.')) + '<div class="g2">' + ''.join(pc(t, x, j == 0) for j, (t, x) in enumerate(T['preparo'][:4])) + '</div>')


# ordem final: o imóvel logo depois da capa; o método dos comparativos logo depois do mercado
_ix = lambda t: next(i for i, p in enumerate(PAGES) if t in p[0])
PAGES.insert(1, PAGES.pop(_ix('<p class="eb">O seu imóvel</p>')))
_m = PAGES.pop(_ix('como escolhi os parecidos</p>'))
PAGES.insert(_ix('premissas e fontes</p>') + 1, _m)
if T.get('contou'): PAGES.insert(1, PAGES.pop(_ix('O que você me contou') if not T.get('contou_titulo') else _ix(T['contou_titulo'])))
# ============================== HTML + PDF ==============================
html = [f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Plano de venda · {P["proprietario"]}</title><style>{CSS}</style></head><body>']
for k, (body, foot, cls, logo) in enumerate(PAGES, 1):
    lg = f'<img class="logo" src="{img(P["fotos"]["logo"])}">' if logo else ''
    html.append(f'<section class="s {cls}">{lg}{body}<div class="foot"><p>{foot}</p>{"" if cls == "capa" else f"<p>{k}</p>"}</div></section>')
out = '\n'.join(html) + '</body></html>'
# Marca do corretor: com "corretor.cores" no plano.json (vindo do marca.md), troca a paleta eXp pela dele.
# Sem o bloco, fica a paleta eXp (padrão, ou quando o corretor escolhe a eXp). O desenho é escuro: fundo = "escuro" dele.
if CORES.get('escuro'):
    def _rgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    def _mist(a, b, f): return '#' + ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(_rgb(a), _rgb(b)))
    esc = CORES['escuro']; claro = CORES.get('claro_sobre_escuro') or '#FFFFFF'
    dest = CORES.get('destaque_sobre_escuro') or CORES.get('destaque') or '#506CAA'
    troca = {'#0C0F24': esc, '#31303F': _mist(esc, claro, .12), '#686672': _mist(esc, claro, .38),
             '#506CAA': dest, '#D3DAE9': _mist(dest, claro, .7), '#EEEEEE': _mist(claro, esc, .06),
             '#9FB6E8': _mist(dest, claro, .45), '#8FA6DA': _mist(dest, claro, .4), '#1A1D36': _mist(esc, claro, .06),
             '#4A4960': _mist(esc, claro, .25), '#5A5970': _mist(esc, claro, .3), '#8A8898': _mist(esc, claro, .5)}
    for de, para in troca.items():
        out = re.sub(re.escape(de), para, out, flags=re.I)
out = re.sub(r'(R|US)\$ ', r'\1$&nbsp;', out); out = re.sub(r'(\d) (mil|bi|mi|milhão|milhões)\b', r'\1&nbsp;\2', out)
open(f'{D}/plano.html', 'w').write(out)

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    exe = next((p for p in ['/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(p)), None)
    b = pw.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files']) if exe else pw.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(f'file://{D}/plano.html'); pg.wait_for_timeout(800)
    over = pg.evaluate('''() => [...document.querySelectorAll('section.s')].map((s,i)=>{const r=s.getBoundingClientRect();let m=0;
      s.querySelectorAll('*').forEach(e=>{if(e.closest('.foot')||e.closest('.note')||(s.classList.contains('capa')&&e.tagName==='IMG'))return;const b=e.getBoundingClientRect();if(b.height)m=Math.max(m,b.bottom-r.top)});
      return [i+1,Math.round(m)]}).filter(x=>x[1]>960)''')
    if os.environ.get('SHOTS'):
        os.makedirs(f'{D}/shots', exist_ok=True)
        for i, s in enumerate(pg.query_selector_all('section.s'), 1): s.screenshot(path=f'{D}/shots/p{i:02}.png')
    pg.pdf(path=f'{D}/plano.pdf', width='1920px', height='1080px', print_background=True); b.close()
print(f'{len(PAGES)} páginas · exemplo {mil(EXEMPLO)} · transbordo (página, y): {over or "nenhum"}')
print(conferir_estudo.relatorio(CONF))
