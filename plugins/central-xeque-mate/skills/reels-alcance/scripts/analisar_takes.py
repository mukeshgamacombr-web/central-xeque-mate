#!/usr/bin/env python3
"""Analisa uma pasta de takes de imóvel (celular e drone).

Uso: python3 analisar_takes.py PASTA_DOS_TAKES PASTA_DE_TRABALHO

Gera em PASTA_DE_TRABALHO:
  takes.json      dados de cada take (duração, formato, HDR, som, movimento, melhor trecho)
  folha_NN.jpg    folhas de quadros (3 por take, com o nome) para o Claude olhar e classificar
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

EXT = ('.mov', '.mp4', '.m4v')


def probe(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', f],
                         capture_output=True, text=True).stdout
    j = json.loads(out)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    tem_audio = any(s['codec_type'] == 'audio' for s in j['streams'])
    w, h = int(v['width']), int(v['height'])
    rot = 0
    for sd in v.get('side_data_list', []) or []:
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    if abs(rot) in (90, 270):
        w, h = h, w
    hdr = v.get('color_transfer') in ('arib-std-b67', 'smpte2084')
    return dict(duracao=float(j['format']['duration']), largura=w, altura=h,
                vertical=h > w, hdr=hdr, tem_audio=tem_audio, fps=v.get('r_frame_rate'))


def volume(f):
    p = subprocess.run(['ffmpeg', '-nostdin', '-i', f, '-vn', '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    for l in p.splitlines():
        if 'mean_volume' in l:
            return float(l.split(':')[1].split()[0])
    return None


def quadros_cinza(f, fps=15):
    p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vf', f'fps={fps},scale=48:48,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(-1, 48 * 48).astype(float)


def melhor_trecho(fr, L, fps=15):
    """Janela de L segundos com movimento mais suave, sem tranco e não escura."""
    if len(fr) < 3:
        return 0.0, 0.0
    d = np.abs(np.diff(fr, axis=0)).mean(1)
    jit = np.abs(np.diff(d))
    br = fr.mean(1)
    n = int(L * fps)
    melhor = None
    for s in range(int(0.3 * fps), len(d) - n - int(0.2 * fps)):
        sc = jit[s:s + n - 1].mean() * 2 + abs(d[s:s + n].mean() - 4) * 0.5 + max(0, 60 - br[s:s + n].mean()) * 0.2
        if melhor is None or sc < melhor[0]:
            melhor = (sc, s)
    if melhor is None:
        return 0.0, float(d.mean())
    return round(melhor[1] / fps, 2), float(d.mean())


def still(f, t, out):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1',
                    '-vf', 'scale=-2:300', out])


def main():
    src, work = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(work, 'quadros'), exist_ok=True)
    arqs = sorted(os.path.join(src, a) for a in os.listdir(src) if a.lower().endswith(EXT))
    takes = []
    for f in arqs:
        nome = os.path.splitext(os.path.basename(f))[0]
        info = probe(f)
        info['arquivo'] = f
        info['nome'] = nome
        info['volume_medio_db'] = volume(f) if info['tem_audio'] else None
        # acima de -30 dB costuma ter gente falando perto do celular; confirmar ouvindo/transcrevendo
        info['provavel_fala'] = info['volume_medio_db'] is not None and info['volume_medio_db'] > -30
        fr = quadros_cinza(f)
        info['melhor_inicio_1_3s'], info['movimento'] = melhor_trecho(fr, 1.3)
        info['quadros'] = []
        for p in (0.1, 0.5, 0.9):
            out = os.path.join(work, 'quadros', f'{nome}_{int(p * 100)}.jpg')
            still(f, info['duracao'] * p, out)
            if os.path.exists(out):
                info['quadros'].append(out)
        takes.append(info)
        print(nome, f"{info['duracao']:.1f}s", 'vertical' if info['vertical'] else 'horizontal',
              'HDR' if info['hdr'] else '', 'fala?' if info['provavel_fala'] else '', file=sys.stderr)
    json.dump(takes, open(os.path.join(work, 'takes.json'), 'w'), indent=1, ensure_ascii=False)
    # folhas de quadros: 8 takes por folha
    for k in range(0, len(takes), 8):
        rows = []
        for t in takes[k:k + 8]:
            ims = [Image.open(q) for q in t['quadros']]
            ims = [i.resize((int(i.width * 200 / i.height), 200)) for i in ims]
            w = 170 + sum(i.width + 8 for i in ims)
            r = Image.new('RGB', (w, 206), 'black')
            dr = ImageDraw.Draw(r)
            dr.text((6, 90), t['nome'], fill='yellow')
            dr.text((6, 106), f"{t['duracao']:.1f}s", fill='yellow')
            x = 170
            for i in ims:
                r.paste(i, (x, 3)); x += i.width + 8
            rows.append(r)
        W = max(r.width for r in rows)
        S = Image.new('RGB', (W, sum(r.height for r in rows)), 'black')
        y = 0
        for r in rows:
            S.paste(r, (0, y)); y += r.height
        S.save(os.path.join(work, f'folha_{k // 8 + 1:02d}.jpg'), quality=80)
    print(os.path.join(work, 'takes.json'))


if __name__ == '__main__':
    main()
