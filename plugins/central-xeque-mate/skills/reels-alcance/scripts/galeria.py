#!/usr/bin/env python3
"""Abertura "galeria do celular": tela de fotos recentes que dá zoom numa miniatura e vira o vídeo.

Uso: python3 galeria.py SAIDA.mp4 ALVO.jpg QUADRO1.jpg QUADRO2.jpg ... [--texto TEXTO.png] [--data "12 de dezembro"]
- ALVO.jpg é o quadro do take que abre o vídeo logo depois (o zoom entra nele). Vai na 5ª posição da grade.
- QUADROs: 8 a 14 quadros dos outros takes (as folhas do analisar_takes.py já geram em TRAB/quadros/).
- TEXTO.png (opcional): cartela que aparece por cima da galeria antes do zoom (ex.: modelo texto/meme).
Saída: 2 s (1,2 s parado + 0,8 s de zoom). Use como primeiro plano do plano.json (inicio 0, dur 2).
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(AQUI, '..', 'fontes')
args = sys.argv[1:]
texto = data = None
if '--texto' in args:
    i = args.index('--texto'); texto = args[i + 1]; del args[i:i + 2]
if '--data' in args:
    i = args.index('--data'); data = args[i + 1]; del args[i:i + 2]
saida, alvo, outros = args[0], args[1], args[2:]
K = 2; W, H = 1080 * K, 1920 * K
g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g)
d.text((40 * K, 150 * K), 'Recentes', font=ImageFont.truetype(os.path.join(F, 'Manrope-Bold.ttf'), 64 * K), fill='black')
fs = ImageFont.truetype(os.path.join(F, 'Manrope-SemiBold.ttf'), 30 * K)
if data:
    d.text((40 * K, 240 * K), data, font=fs, fill=(120, 120, 120))
fotos = outros[:4] + [alvo] + outros[4:14]
s = (W - 4 * K) // 3; y0 = 320 * K
for i, f in enumerate(fotos):
    im = Image.open(f).convert('RGB'); w, h = im.size; m = min(w, h)
    im = im.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m)).resize((s, s))
    x = (i % 3) * (s + 2 * K); y = y0 + (i // 3) * (s + 2 * K); g.paste(im, (x, y))
    if i == 4:
        cx, cy = x + s // 2, y + s // 2
        d.text((x + s - 110 * K, y + s - 50 * K), '0:15', font=fs, fill='white')
png = saida + '.galeria.png'; g.save(png)
ins = ['-loop', '1', '-t', '2.0', '-i', png]
fc = (f"[0:v]zoompan=z='if(lt(on,36),1,min(3.2,1+(on-36)*0.12))':x='{cx}-(iw/zoom)/2':y='{cy}-(ih/zoom)/2'"
      f":d=60:s=1080x1920:fps=30[z]")
if texto:
    ins += ['-i', texto]; fc += ";[z][1:v]overlay=0:0:enable='lt(t,1.2)',format=yuv420p[v]"
else:
    fc += ';[z]format=yuv420p[v]'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[v]', '-t', '2.0',
                '-c:v', 'libx264', '-crf', '18', saida], check=True)
os.remove(png); print(saida)
