"""Gera o QR code da ficha de visita. Uso: python3 qr.py <link> <saida.png> [legenda]
Precisa de: pip install qrcode pillow"""
import sys, qrcode
from PIL import Image, ImageDraw, ImageFont
link, out = sys.argv[1], sys.argv[2]; leg = sys.argv[3] if len(sys.argv) > 3 else 'Sua visita: 2 minutos'
q = qrcode.QRCode(border=2, box_size=16); q.add_data(link); q.make(fit=True)
im = q.make_image(fill_color='#0C0F24', back_color='white').convert('RGB')
W, H = im.size; c = Image.new('RGB', (W, H + 90), 'white'); c.paste(im, (0, 0))
d = ImageDraw.Draw(c)
try: f = ImageFont.truetype('DejaVuSans-Bold.ttf', 34)
except OSError: f = ImageFont.load_default()
tw = d.textlength(leg, font=f); d.text(((W - tw) / 2, H + 20), leg, fill='#0C0F24', font=f)
c.save(out); print(out)
