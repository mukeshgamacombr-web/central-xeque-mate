#!/usr/bin/env python3
"""Monta o Reel 9:16 a partir de um plano.json.

Uso: python3 montar.py plano.json

plano.json:
{
  "saida": "/caminho/reel.mp4",
  "planos": [
    {"arquivo": "/takes/IMG_1.MOV", "inicio": 2.7, "dur": 1.3},
    {"arquivo": "/takes/IMG_2.MOV", "inicio": 0.3, "dur": 4.5, "velocidade": 3},
    {"arquivo": "/takes/IMG_3.MOV", "inicio": 1.0, "dur": 1.3, "cartela": "/trab/rotulo_cozinha.png"}
  ],
  "enquadramento": "faixa",                                (opcional: vídeo deitado numa faixa no meio, fundo preto, texto em cima; padrão "cobre")
  "faixa_y": -150,                                         (opcional: sobe ou desce a faixa)
  "cartela_fixa": "/trab/pov.png",                       (opcional, o vídeo todo)
  "cartela_abertura": {"png": "/trab/rapido.png", "ate": 5}, (opcional, só no começo)
  "cartela_resto": "/trab/creci.png",                    (opcional, depois da abertura)
  "fala": false,          (true = mantém o som dos takes: estilo Falando)
  "musica": null          (caminho de uma trilha livre de direitos, opcional)
}
- "dur" é o tempo do take original. Com velocidade 3, 4,5 s viram 1,5 s no vídeo.
- Take de iPhone em HDR é convertido para cor normal. Horizontal (drone) é recortado no centro.
"""
import json, os, subprocess, sys, tempfile

TM = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
      'zscale=t=bt709:m=bt709:r=tv,format=yuv420p')
COBRE = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg falhou:\n' + r.stderr[-2000:])


def eh_hdr(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                        '-of', 'csv=p=0', f], capture_output=True, text=True).stdout
    return any(x in o for x in ('arib-std-b67', 'smpte2084'))


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def main():
    p = json.load(open(sys.argv[1]))
    fala = p.get('fala', False)
    tmp = tempfile.mkdtemp(prefix='reel_')
    lista = []
    for i, pl in enumerate(p['planos']):
        vel = float(pl.get('velocidade', 1))
        enq = pl.get('enquadramento', p.get('enquadramento', 'cobre'))
        caixa = 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2+' + str(int(p.get('faixa_y', 0))) + ':black,setsar=1'
        vf = (TM + ',' if eh_hdr(pl['arquivo']) else '') + (caixa if enq == 'faixa' else COBRE) + ',eq=saturation=1.05'
        vf += f',setpts=PTS/{vel},fps=30' if vel != 1 else ',fps=30'
        o = os.path.join(tmp, f'{i:03d}.mp4')
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(pl['inicio']), '-t', str(pl['dur']), '-i', pl['arquivo']]
        if pl.get('cartela'):
            cmd += ['-i', pl['cartela'], '-filter_complex', f'[0:v]{vf}[b];[b][1:v]overlay=0:0,format=yuv420p[v]', '-map', '[v]']
        else:
            cmd += ['-vf', vf + ',format=yuv420p']
        if fala and vel == 1:
            cmd += ['-map', '0:a?', '-c:a', 'aac', '-ar', '48000', '-ac', '2'] if pl.get('cartela') else ['-c:a', 'aac', '-ar', '48000', '-ac', '2']
        else:
            cmd += ['-an']
        cmd += ['-c:v', 'libx264', '-preset', 'fast', '-crf', '18', o]
        run(cmd)
        if fala and (vel != 1):  # trecho acelerado fica sem som: põe silêncio para o concat
            o2 = o.replace('.mp4', '_s.mp4')
            run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', o, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                 '-shortest', '-c:v', 'copy', '-c:a', 'aac', o2]); o = o2
        lista.append(o)
    ltxt = os.path.join(tmp, 'lista.txt')
    open(ltxt, 'w').write(''.join(f"file '{x}'\n" for x in lista))
    base = os.path.join(tmp, 'base.mp4')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', ltxt, '-c', 'copy', base])
    total = dur(base)

    ins = ['-i', base]; fc = []; cur = '0:v'; k = 1
    def ov(png, en=None):
        nonlocal cur, k
        ins.extend(['-i', png]); e = f":enable='{en}'" if en else ''
        fc.append(f'[{cur}][{k}:v]overlay=0:0{e}[o{k}]'); cur = f'o{k}'; k += 1
    if p.get('cartela_fixa'):
        ov(p['cartela_fixa'])
    if p.get('cartela_abertura'):
        ate = p['cartela_abertura'].get('ate', 5)
        ov(p['cartela_abertura']['png'], f'lt(t,{ate})')
        if p.get('cartela_resto'):
            ov(p['cartela_resto'], f'gte(t,{ate})')
    elif p.get('cartela_resto'):
        ov(p['cartela_resto'])
    fc.append(f'[{cur}]fade=t=in:st=0:d=0.3,format=yuv420p[v]')
    if fala:
        amap = ['-map', '0:a']
    elif p.get('musica'):
        ins += ['-i', p['musica']]
        fc.append(f'[{k}:a]atrim=0:{total},afade=t=out:st={max(0, total - 1.5)}:d=1.5[a]'); amap = ['-map', '[a]']
    else:
        ins += ['-f', 'lavfi', '-t', str(total), '-i', 'anullsrc=r=48000:cl=stereo']; amap = ['-map', f'{k}:a']
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]'] + amap +
        ['-shortest', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '5000k', '-maxrate', '6500k', '-bufsize', '9000k',
         '-c:a', 'aac', '-movflags', '+faststart', p['saida']])
    print(p['saida'], f'{dur(p["saida"]):.1f}s', f'{os.path.getsize(p["saida"]) / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
