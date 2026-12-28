"""Conferidor do estudo · Rede Xeque-Mate (21/12/2026).
Confere, um por um, se os parecidos do regua.json foram abertos, tiveram as fotos lidas e passam nos filtros do estudo.
O gerador do plano chama este arquivo: estudo reprovado não vira PDF.

Uso: python3 conferir_estudo.py <pasta com regua.json>
Saída: <pasta>/conferencia.md (regra a regra, para mostrar ao corretor) e conferencia.json.
Termina com código 1 quando falta trabalho (a lista diz o que fazer).

Resultado (campo "modo"):
- preco: 5 ou mais parecidos passaram. O plano sai com lançamento sugerido.
- faixa: poucos parecidos, chácara, rural ou comercial. O plano sai com a faixa pedida e as ressalvas, sem lançamento.
- sem_base: menos de 3 parecidos. Não há faixa honesta: entregar os links e as ressalvas em texto.
Dado que não dá para saber entra como "?" (vira ressalva). Campo ausente é trabalho que falta fazer.
"""
import json, os, statistics, sys

FORA_DO_PRECO = {'chacara', 'rural', 'comercial', 'galpao'}
COM_TERRENO = {'casa', 'casa_condominio', 'chacara', 'rural', 'terreno'}
TIPOS = {'apartamento'} | COM_TERRENO | FORA_DO_PRECO
SEM_QUARTOS = {'terreno', 'comercial', 'galpao'}
ESTADOS = ['REFORMADO', 'BOM', 'ORIGINAL', 'A_REFORMAR']
PADROES = {'simples': 0, 'medio': 1, 'médio': 1, 'medio-alto': 1.5, 'médio-alto': 1.5, 'alto': 2}
OCUPACOES = {'com_moveis', 'sem_moveis'}
NAO_SEI = (None, '', '?')


def desvio(a, b):
    return abs(a / b - 1)


def conferir(R):
    """Devolve {modo, faltas[], ressalvas[], regras[[regra, passou, total, detalhe]], itens{id: {...}}}."""
    faltas, ressalvas, itens = [], [], {}
    F, viz, B = R.get('ficha') or {}, R.get('vizinhanca') or [], R.get('busca') or {}

    # ---------- o imóvel ----------
    tipo = F.get('tipo_estudo')
    if tipo not in TIPOS:
        faltas.append(f'Imóvel: preencher ficha.tipo_estudo com um destes: {", ".join(sorted(TIPOS))}.')
    fora_preco, terra = tipo in FORA_DO_PRECO, tipo in COM_TERRENO
    if not num(F.get('area')):
        faltas.append('Imóvel: falta a área. Sem ela não existe conta.')
        return fim('reprovado', faltas, ressalvas, [], itens)
    campos = ['ocupacao_estudo', 'estado', 'padrao'] + ([] if tipo in SEM_QUARTOS else ['quartos']) + (['terreno'] if terra and tipo != 'terreno' else [])
    if tipo == 'terreno':
        campos = []
    for c in campos:
        if c not in F:
            faltas.append(f'Imóvel: falta ficha.{c} (use "?" só depois de procurar).')
        elif F[c] in NAO_SEI:
            ressalvas.append(f'Não sei {NOME[c]} do imóvel, então essa comparação ficou de fora.')
    if 'fotos_lidas' not in F:
        faltas.append('Imóvel: falta ficha.fotos_lidas (quantas fotos dele você leu; 0 se não há).')
    elif not F['fotos_lidas']:
        if not F.get('fotos_pedidas'):
            faltas.append('Imóvel: não há fotos dele. Peça uma vez ao corretor e marque ficha.fotos_pedidas: true.')
        ressalvas.append('Não vi fotos do imóvel. A qualidade dele foi comparada só pelo que o corretor contou.')

    # ---------- cada parecido ----------
    ids = [str(c.get('id')) for c in viz]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        faltas.append(f'O anúncio {i} aparece duas vezes na lista.')
    links = [c.get('href') for c in viz if c.get('href')]
    if len(set(links)) < len(links):
        faltas.append('Há dois parecidos com o mesmo link.')
    frases = [str(c.get('evidencia', '')).strip().lower() for c in viz]
    # cada amostra mostrada leva foto e link (mesmo prédio também entra nos slides e no PDF)
    for c in (R.get('mesmo_predio') or []):
        if str(c.get('id')) not in ids and not str(c.get('href', '')).startswith('http'):
            faltas.append(f'Mesmo prédio ({c.get("id", "sem id")}): falta o link do anúncio.')
    bons = [c['pr'] / c['m2'] for c in viz if num(c.get('pr')) and num(c.get('m2'))]
    med = statistics.median(bons) if bons else None
    conta = {}

    def marca(regra, ok, c, nota=''):
        r = conta.setdefault(regra, [0, 0, []]); r[1] += 1
        if ok: r[0] += 1
        else: r[2].append(f'{c.get("local") or c.get("id")}{": " + nota if nota else ""}')

    for c in viz:
        q = f'{c.get("local", "sem endereço")} ({c.get("id", "sem id")})'
        it = itens[str(c.get('id'))] = {'afrouxou': [], 'aproximado': [], 'a_confirmar': []}
        lido = isinstance(c.get('fotos_lidas'), int) and c['fotos_lidas'] > 0
        ev = str(c.get('evidencia', '')).strip()
        marca('Anúncio aberto, com link', str(c.get('href', '')).startswith('http'), c)
        if not str(c.get('href', '')).startswith('http'): faltas.append(f'{q}: falta o link do anúncio.')
        if not (num(c.get('m2')) and num(c.get('pr'))): faltas.append(f'{q}: falta área ou preço.'); continue
        marca('Fotos lidas', lido, c)
        if not lido: faltas.append(f'{q}: as fotos não foram lidas. Leia, ou tire da lista.')
        elif len(ev) < 25 or frases.count(ev.lower()) > 1:
            faltas.append(f'{q}: escreva em "evidencia" o que você viu nas fotos deste imóvel (uma frase, diferente das outras).')

        # qualidade parecida (estado, padrão, com ou sem móveis)
        if tipo != 'terreno':
            for k in ('estado', 'padrao', 'ocupacao'):
                if k not in c: faltas.append(f'{q}: falta {NOME[k]}.')
                elif c[k] in NAO_SEI or c[k] == 'INDEFINIDO': it['a_confirmar'].append(NOME[k])
            if c.get('estado') in ESTADOS and F.get('estado') in ESTADOS:
                d = abs(ESTADOS.index(c['estado']) - ESTADOS.index(F['estado']))
                marca('Estado de conservação parecido', d <= 1, c, c['estado'].lower().replace('_', ' '))
                if d == 2: it['afrouxou'].append('estado')
                elif d > 2: it['aproximado'].append('estado de conservação diferente')
            elif c.get('estado') not in ESTADOS + ['INDEFINIDO', '?', None]: faltas.append(f'{q}: estado "{c["estado"]}" não existe. Use {", ".join(ESTADOS)} ou "?".')
            if c.get('padrao') in PADROES and F.get('padrao') in PADROES:
                ok = abs(PADROES[c['padrao']] - PADROES[F['padrao']]) <= 1
                marca('Padrão de acabamento parecido', ok, c, c['padrao'])
                if not ok: it['aproximado'].append('padrão de acabamento diferente')
            elif c.get('padrao') not in list(PADROES) + ['?', None]: faltas.append(f'{q}: padrão "{c["padrao"]}" não existe. Use simples, medio, alto ou "?".')
            if c.get('ocupacao') in OCUPACOES and F.get('ocupacao_estudo') in OCUPACOES:
                ok = c['ocupacao'] == F['ocupacao_estudo']
                marca('Vendido com ou sem móveis, igual', ok, c)
                if not ok: it['aproximado'].append('um é vendido com móveis e o outro não')
            elif c.get('ocupacao') not in list(OCUPACOES) + ['?', None]: faltas.append(f'{q}: ocupacao "{c["ocupacao"]}" não existe. Use com_moveis, sem_moveis ou "?".')

            # quartos: nunca afrouxa no estudo com preço
            if tipo in SEM_QUARTOS: pass
            elif 'quartos' not in c: faltas.append(f'{q}: falta o número de quartos.')
            elif not num(c['quartos']): it['a_confirmar'].append('quartos')
            elif num(F.get('quartos')):
                d = abs(c['quartos'] - F['quartos'])
                marca('Mesmo número de quartos', d == 0, c, f'{c["quartos"]} quartos')
                if d: it['aproximado'].append(f'{c["quartos"]} quartos, contra {F["quartos"]}')
                if d > 1: it['longe'] = True

        # tamanho
        lim = .30 if tipo == 'terreno' else .10
        d = desvio(c['m2'], F['area'])
        marca(f'Área até {lim * 100:.0f}% diferente', d <= lim + .005, c, f'{c["m2"]:g} m²')
        if d > lim + .005:
            if d <= .205: it['afrouxou'].append('área até 20%')
            else: it['aproximado'].append(f'{c["m2"]:g} m², contra {F["area"]:g} m²')
            if d > .5: it['longe'] = True
        if terra and tipo != 'terreno':
            if 'terreno' not in c: faltas.append(f'{q}: falta a área do terreno ("?" se o anúncio não diz).')
            elif not num(c['terreno']): it['a_confirmar'].append('terreno')
            elif num(F.get('terreno')):
                d = desvio(c['terreno'], F['terreno'])
                marca('Terreno até 25% diferente', d <= .255, c, f'{c["terreno"]:g} m²')
                if d > .255: it['aproximado'].append(f'terreno de {c["terreno"]:g} m², contra {F["terreno"]:g} m²')

        # vagas e condomínio: só quando os dois lados são conhecidos
        if not fora_preco and num(c.get('vagas')) and num(F.get('vagas')):
            d = abs(c['vagas'] - F['vagas'])
            marca('Mesmo número de vagas', d == 0, c, f'{c["vagas"]} vagas')
            if d == 1: it['afrouxou'].append('vagas')
            elif d > 1: it['aproximado'].append('vagas diferentes')
        if tipo in ('apartamento', 'casa_condominio') and num(c.get('co')) and num(F.get('condominio')):
            d = desvio(c['co'], F['condominio'])
            marca('Condomínio até 35% diferente', d <= .355, c, f'R$ {c["co"]:g}')
            if .355 < d <= .505: it['afrouxou'].append('condomínio')
            elif d > .505: it['aproximado'].append('condomínio bem diferente')

        # tempo no ar e preço baixo demais
        if 'dias' not in c: faltas.append(f'{q}: falta há quantos dias está no ar ("?" se o portal não mostra).')
        elif not isinstance(c['dias'], (int, float)): it['a_confirmar'].append('dias no ar')
        else:
            marca('No ar há até 180 dias', c['dias'] <= 180, c, f'{c["dias"]:g} dias')
            if c['dias'] > 180: faltas.append(f'{q}: está no ar há {c["dias"]:g} dias. Passe para referencias_paradas.')
        if med and len(bons) >= 3 and not fora_preco:
            barato = c['pr'] / c['m2'] < .7 * med
            marca('Preço baixo demais explicado', not barato or bool(c.get('barato_conferido')), c)
            if barato and not c.get('barato_conferido'):
                faltas.append(f'{q}: o preço por m² está mais de 30% abaixo dos outros. Releia a descrição e as fotos; se ficar, explique em "barato_conferido", senão tire.')
            elif barato: ressalvas.append(f'{c.get("local")} pede bem menos que os outros: {c["barato_conferido"]}')

        if it.get('longe'):
            faltas.append(f'{q}: é diferente demais do imóvel ({"; ".join(it["aproximado"])}). Tire da lista.')

    # ---------- quantos passaram ----------
    aprov = [c for c in viz if not itens[str(c.get('id'))]['aproximado']]
    aprox = [c for c in viz if itens[str(c.get('id'))]['aproximado']]
    chave = {'quartos', 'terreno', 'estado de conservação', 'padrão de acabamento'}
    duvida = [c for c in aprov if chave & set(itens[str(c.get('id'))]['a_confirmar'])]
    if len(viz) < 3: modo = 'sem_base'
    elif fora_preco or len(aprov) < 5 or len(duvida) * 2 > len(aprov): modo = 'faixa'
    else: modo = 'preco'
    if modo == 'preco' and aprox:
        faltas.append(f'Já há {len(aprov)} parecidos aprovados. Tire os que fogem do filtro: ' + ', '.join(str(c.get('local') or c.get('id')) for c in aprox) + '.')
    soltos = [c for c in viz if itens[str(c.get('id'))]['afrouxou']]
    if len(viz) - len(soltos) >= 10 and soltos:
        faltas.append('Já há 10 parecidos no filtro normal. Tire os que entraram com o filtro aberto: ' + ', '.join(str(c.get('local') or c.get('id')) for c in soltos) + '.')

    # ---------- a busca foi até onde dava? ----------
    portais, bairros = B.get('portais') or [], B.get('bairros') or []
    if not portais or not bairros: faltas.append('Busca: preencher busca.portais e busca.bairros com o que foi pesquisado de verdade.')
    if len(viz) < 10:
        if len(bairros) < 2 and not B.get('motivo_um_bairro'): faltas.append('Busca: há menos de 10 parecidos. Procure também nos bairros ou cidades vizinhas (ou explique em busca.motivo_um_bairro).')
        if len(portais) < 2 and not B.get('motivo_um_portal'): faltas.append('Busca: há menos de 10 parecidos. Procure também em outro portal (ou explique em busca.motivo_um_portal).')
        ressalvas.append(f'Achei só {len(viz)} parecidos. O ideal é ter de 10 a 20.')
        for k in ('motivo_um_bairro', 'motivo_um_portal'):
            if B.get(k): ressalvas.append(str(B[k]))

    fn = R.get('funil') or {}
    if num(fn.get('candidatos_fotos')) and fn['candidatos_fotos'] < len(viz): faltas.append('Busca: o funil diz que menos anúncios tiveram fotos vistas do que os parecidos da lista. Corrija a contagem.')

    # ---------- ressalvas para o corretor ----------
    if fora_preco: ressalvas.insert(0, 'Chácara, área rural e imóvel comercial variam muito. Isto é uma leitura do mercado, não uma avaliação.')
    for c in viz:
        it, onde = itens[str(c.get('id'))], c.get('local') or c.get('id')
        if it['aproximado']: ressalvas.append(f'{onde} é só aproximado: {"; ".join(it["aproximado"])}.')
        if it['a_confirmar']: ressalvas.append(f'{onde}: falta confirmar {", ".join(it["a_confirmar"])}.')
    abertos = sorted({a for i in itens.values() for a in i['afrouxou']})
    if abertos: ressalvas.append(f'Abri o filtro para achar mais parecidos: {", ".join(abertos)}.')
    tel = sum(1 for c in viz if c.get('conferido_em'))
    if viz and tel < len(viz):
        ressalvas.append(f'{tel} de {len(viz)} parecidos foram conferidos por telefone. Os preços são os pedidos no anúncio: ligar antes da reunião mostra quem já vendeu e quem aceita menos.')
    regras = [[k, v[0], v[1], '; '.join(v[2])] for k, v in conta.items()]
    return fim('reprovado' if faltas else modo, faltas, ressalvas, regras, itens, len(aprov), tel)


NOME = {'ocupacao_estudo': 'se é vendido com móveis', 'ocupacao': 'se é vendido com móveis', 'estado': 'estado de conservação',
        'padrao': 'padrão de acabamento', 'quartos': 'quantos quartos', 'terreno': 'a área do terreno'}


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0


def fim(modo, faltas, ressalvas, regras, itens, aprovados=0, telefone=0):
    return dict(modo=modo, faltas=faltas, ressalvas=ressalvas, regras=regras, itens=itens, aprovados=aprovados, conferidos_por_telefone=telefone)


TITULO = {'preco': 'Dá para sugerir preço', 'faixa': 'Dá para mostrar uma faixa, com ressalvas', 'sem_base': 'Faltam parecidos até para uma faixa', 'reprovado': 'Ainda falta trabalho antes do plano'}


def relatorio(c):
    o = [f'# Conferência do estudo: {TITULO[c["modo"]]}', '']
    if c['faltas']: o += ['## Falta fazer', *[f'- {x}' for x in c['faltas']], '']
    if c['regras']:
        o += ['## Regra a regra', '| Regra | Passaram | Quem não passou |', '|---|---|---|', *[f'| {r} | {p} de {t} | {d or "nenhum"} |' for r, p, t, d in c['regras']], '']
    if c.get('paradas'): o += ['## Parados, fora da conta', *[f'- {p.get("local") or p.get("id")}: R$ {p.get("pr", "?")}, {p.get("dias", "?")} dias no ar, {p.get("href", "sem link")}' for p in c['paradas']], '']
    if c['ressalvas']: o += ['## Ressalvas para o corretor', *[f'- {x}' for x in c['ressalvas']], '']
    return '\n'.join(o)


def amostras(R):
    """Os anúncios que aparecem com foto: a vizinhança e o mesmo prédio, cada um uma vez."""
    vistos = {}
    for c in (R.get('vizinhanca') or []) + (R.get('mesmo_predio') or []):
        vistos.setdefault(str(c.get('id')), c)
    return list(vistos.values())


def tem_foto(c, pasta):
    f = c.get('foto')
    if not f: return False
    f = os.path.join(pasta, f)
    if not os.path.isfile(f): return False
    with open(f, 'rb') as a:
        ini = a.read(12)
    return ini[:3] == b'\xff\xd8\xff' or ini[:8] == b'\x89PNG\r\n\x1a\n' or ini[8:12] == b'WEBP'   # imagem de verdade, não a página de bloqueio do portal


def conferir_fotos(R, pasta, c):
    lista, sem = amostras(R), []
    for a in lista:
        onde = f'{a.get("local") or a.get("ocup") or "anúncio"} ({a.get("id", "sem id")})'
        if tem_foto(a, pasta): continue
        if str(a.get('sem_foto', '')).strip(): sem.append(f'{onde}: {str(a["sem_foto"]).strip()}')
        else: c['faltas'].append(f'{onde}: falta a foto da amostra. Salve em amostras/<id>.jpg e aponte no campo "foto"; se não der para baixar nem pelo navegador, escreva o motivo em "sem_foto".')
    c['regras'].append(['Amostra com foto', sum(1 for a in lista if tem_foto(a, pasta)), len(lista), '; '.join(sem)])
    if sem: c['ressalvas'].append(f'{len(sem)} amostra(s) sem foto, só com o link: ' + '; '.join(sem) + '.')
    if c['faltas']: c['modo'] = 'reprovado'


def rodar(pasta):
    d = json.load(open(os.path.join(pasta, 'regua.json'), encoding='utf-8'))
    c = conferir(d)
    conferir_fotos(d, pasta, c)
    c['paradas'] = d.get('referencias_paradas', [])
    open(os.path.join(pasta, 'conferencia.md'), 'w', encoding='utf-8').write(relatorio(c))
    json.dump(c, open(os.path.join(pasta, 'conferencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return c


if __name__ == '__main__':
    r = rodar(os.path.abspath(sys.argv[1]))
    print(relatorio(r))
    sys.exit(1 if r['modo'] == 'reprovado' else 0)
