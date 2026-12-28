#!/usr/bin/env python3
"""Gera a autorização de venda (Word + PDF) no visual aprovado (molde aprovado).

Uso: python3 gerar_autorizacao.py dados.json saida_sem_extensao [--logo caminho.png] [--logo-corretor caminho.png]
O texto das cláusulas vem do dados.json (preenchido pela skill a partir do modelo do corretor
ou do references/modelo-base.md). Este script só faz o visual: caixas dos dados, cláusulas
numeradas com recuo, tabela de compromissos, rodapé com rubricas e página, [A CONFIRMAR] em amarelo.
**texto** vira negrito. Precisa de python-docx e, para o PDF, LibreOffice (soffice).
"""
import json, re, sys, subprocess, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FONTE = 'TeX Gyre Bonum'  # a do molde aprovado; sem ela instalada o Word troca por outra serifada (o PDF é o que vai para assinatura)
NAVY = RGBColor(0x0C, 0x0F, 0x24)
AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(AQUI, '..', 'assets', 'exp-logo-azul.png')

def runs(p, texto, size=9.5, bold=False):
    """Escreve texto com **negrito** e [A CONFIRMAR]/[...] em amarelo (também dentro do negrito)."""
    for bloco in re.split(r'(\*\*.+?\*\*)', texto):
        if not bloco: continue
        b = bold
        if bloco.startswith('**') and bloco.endswith('**'): bloco, b = bloco[2:-2], True
        for parte in re.split(r'(\[[^\]]*\])', bloco):
            if not parte: continue
            r = p.add_run(parte); r.bold = b; r.font.size = Pt(size); r.font.name = FONTE
            if parte.startswith('[') and parte.endswith(']'): r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p

def par(d, texto='', size=9.5, bold=False, align=None, before=0, after=4, indent=None):
    p = d.add_paragraph(); f = p.paragraph_format
    f.space_before, f.space_after = Pt(before), Pt(after)
    if align: p.alignment = align
    if indent: f.left_indent = Cm(indent)
    runs(p, texto, size, bold); return p

def bordas(tabela, cor='808080'):
    tbl = tabela._tbl; pr = tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for lado in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{lado}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), cor)
        b.append(e)
    pr.append(b)

def fundo(cel, cor):
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), cor)
    cel._tc.get_or_add_tcPr().append(sh)

def caixa(d, linhas):
    """linhas = lista de listas de 'Rótulo: valor'; cada lista vira uma faixa da caixa (tabelas coladas)."""
    for l in linhas:
        t = d.add_table(rows=1, cols=len(l)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; bordas(t)
        for j, txt in enumerate(l):
            c = t.rows[0].cells[j]; c.paragraphs[0].paragraph_format.space_after = Pt(1)
            rot, _, val = txt.partition(': ')
            runs(c.paragraphs[0], f'{rot}: **{val}**' if val else txt, 9)
    par(d, '', after=2)

def clausula(d, num, texto):
    p = d.add_paragraph(); f = p.paragraph_format
    f.left_indent = Cm(1.0); f.first_line_indent = Cm(-1.0); f.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(num + '\t'); r.bold = True; r.font.size = Pt(9.5); r.font.name = FONTE
    f.tab_stops.add_tab_stop(Cm(1.0))
    runs(p, texto)

def tabela(d, cols, linhas):
    t = d.add_table(rows=1 + len(linhas), cols=len(cols)); bordas(t)
    for j, c in enumerate(cols):
        cel = t.rows[0].cells[j]; fundo(cel, 'EEEEEE'); runs(cel.paragraphs[0], c, 9, True)
    for i, l in enumerate(linhas, 1):
        for j, v in enumerate(l): runs(t.rows[i].cells[j].paragraphs[0], v, 9)
    par(d, '', after=2)

def rodape(sec):
    p = sec.footer.paragraphs[0]; p.paragraph_format.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run('Rubricas: ________  ________\tPágina '); r.font.size = Pt(8); r.font.name = FONTE
    for kind, txt in (('PAGE', None), (None, ' de '), ('NUMPAGES', None)):
        if kind:
            run = p.add_run(); run.font.size = Pt(8)
            for t, v in (('begin', None), ('instr', kind), ('end', None)):
                if t == 'instr':
                    e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = v
                else:
                    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), t)
                run._r.append(e)
        else:
            r = p.add_run(txt); r.font.size = Pt(8); r.font.name = FONTE

def instalar_fonte():
    """Copia a TeX Gyre Bonum (licença GUST, livre) de assets/fonts para ~/.fonts se o sistema não tiver."""
    try:
        if 'Bonum' in subprocess.run(['fc-list'], capture_output=True, text=True).stdout: return
        dst = os.path.expanduser('~/.fonts'); os.makedirs(dst, exist_ok=True)
        src = os.path.join(AQUI, '..', 'assets', 'fonts')
        for f in os.listdir(src):
            if f.endswith('.otf'): open(os.path.join(dst, f), 'wb').write(open(os.path.join(src, f), 'rb').read())
        subprocess.run(['fc-cache', '-f'], capture_output=True)
    except Exception: pass

def gerar(dados, saida, logo=LOGO, logo_corretor=None):
    instalar_fonte()
    d = Document()
    st = d.styles['Normal']; st.font.name = FONTE; st.font.size = Pt(9.5)
    sec = d.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = Cm(1.6); sec.bottom_margin = Cm(1.6)
    rodape(sec)
    if os.path.exists(logo): d.add_picture(logo, width=Cm(3.0))
    if logo_corretor:
        if not os.path.exists(logo_corretor): raise SystemExit(f'logo do corretor não encontrado: {logo_corretor}')
        linha = d.paragraphs[-1] if d.paragraphs else d.add_paragraph()
        r = linha.add_run('      ')
        r = linha.add_run()
        r.add_picture(logo_corretor, height=Cm(1.3))
    if dados.get('aviso'): par(d, dados['aviso'], 9, True, WD_ALIGN_PARAGRAPH.CENTER, after=2)
    t = par(d, dados['titulo'], 13, True, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2)
    for r in t.runs: r.font.color.rgb = NAVY
    if dados.get('subtitulo'): par(d, dados['subtitulo'], 9, False, WD_ALIGN_PARAGRAPH.CENTER, after=10)
    par(d, '**CONTRATANTE(S):**', before=4)
    for c in dados['contratantes']:
        caixa(d, [[f"Nome completo: {c['nome']}"],
                  [f"Profissão: {c.get('profissao','[A CONFIRMAR]')}", f"RG: {c.get('rg','[A CONFIRMAR]')}", f"CPF: {c.get('cpf','[A CONFIRMAR]')}"],
                  [f"Estado civil e regime de bens: {c.get('estado_civil','[A CONFIRMAR]')}"],
                  [f"Endereço: {c.get('endereco','[A CONFIRMAR]')}"],
                  [f"Telefone: {c.get('telefone','[A CONFIRMAR]')}", f"E-mail: {c.get('email','[A CONFIRMAR]')}"]])
    par(d, '**CONTRATADA:**', before=4)
    par(d, dados['contratada'], 9, after=1); par(d, dados['corretor'], 9, after=8)
    im = dados['imovel']
    caixa(d, [[f"Endereço do imóvel: {im['endereco']}"], [f"Descrição do imóvel: {im['descricao']}"],
              [f"Matrícula e cartório: {im['matricula']}"], [f"Preço inicial de anúncio: {im['preco']}"]])
    if im.get('observacao'): par(d, im['observacao'], 9, after=6)
    p = par(d, dados['preambulo'], before=6); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for s in dados['secoes']:
        par(d, f"**{s['titulo']}**", 10, before=8, after=4)
        for it in s['itens']:
            if isinstance(it, dict) and 'tabela' in it: tabela(d, it['tabela']['colunas'], it['tabela']['linhas'])
            elif isinstance(it, list) and it[0] == '': par(d, it[1], indent=1.0)
            else: clausula(d, it[0], it[1])
    par(d, dados['local_data'], before=14, after=18)
    for a in dados['assinaturas']:
        par(d, '_' * 48, after=0, before=14); par(d, a, 9)
    d.save(saida + '.docx')
    out = os.path.dirname(os.path.abspath(saida)) or '.'
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', out, saida + '.docx'],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=150)
    return saida + '.docx', saida + '.pdf'

if __name__ == '__main__':
    a = sys.argv[1:]
    logo = a[a.index('--logo') + 1] if '--logo' in a else LOGO
    lc = a[a.index('--logo-corretor') + 1] if '--logo-corretor' in a else None
    print(gerar(json.load(open(a[0])), a[1], logo, lc))
