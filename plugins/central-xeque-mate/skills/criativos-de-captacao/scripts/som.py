"""Voz, música e efeitos. Tudo é feito por conta aqui (sem banco de sons), então não há direito autoral a pagar."""
import re
import subprocess
import wave
import numpy as np

SR = 48000


def db(x):
    return 10 ** (x / 20)


def filtro(x, baixo=0, alto=0):
    """Passa só entre baixo e alto (Hz), com borda suave."""
    n = len(x)
    F = np.fft.rfft(x, 2 ** int(np.ceil(np.log2(n + 1))))
    f = np.fft.rfftfreq(2 * (len(F) - 1), 1 / SR)
    if alto:
        F *= 1 / np.sqrt(1 + (f / alto) ** 6)
    if baixo:
        F *= (f / baixo) ** 3 / np.sqrt(1 + (f / baixo) ** 6)
    return np.fft.irfft(F)[:n]


def nota(m):
    return 440 * 2 ** ((m - 69) / 12)


def tempo(d):
    return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- voz
def ler(arq):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', arq, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode or not r.stdout:
        raise SystemExit(f'não consegui abrir a voz: {arq}')
    return np.frombuffer(r.stdout, np.float32).copy()


def falas(x, silencio=.18):
    """Trechos com fala, em segundos. O corte se ajusta ao volume da gravação."""
    n = int(.02 * SR)
    r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    if not len(r) or r.max() < 1e-4:
        raise SystemExit('a gravação está muda')
    piso, alto = np.percentile(r, 10), np.percentile(r, 95)
    viva = r > max(alto * .045, min(piso * 3, alto * .15))
    ts, ini = [], None
    for i, v in enumerate(list(viva) + [False]):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            ts.append([ini * .02, i * .02])
            ini = None
    junto = []
    for a, b in ts:
        if junto and a - junto[-1][1] < silencio:
            junto[-1][1] = b
        else:
            junto.append([a, b])
    return [(max(0, a - .05), b + .08) for a, b in junto if b - a > .12]


def preparar_voz(arqs, ritmo=1.1, pausa=.38):
    """Junta as gravações, corta as pausas longas, acelera um pouco e trata. Volta a voz, os trechos com fala
    e de onde cada trecho saiu (número da gravação, começo, fim)."""
    partes, trechos, origem, t = [np.zeros(int(.12 * SR), np.float32)], [], [], .12
    for n, arq in enumerate(arqs):
        x = ler(arq)
        for a, b in falas(x):
            p = x[int(a * SR):int(b * SR)]
            origem.append((n, a, b))
            f = min(len(p) // 4, int(.015 * SR))
            p[:f] *= np.linspace(0, 1, f)
            p[-f:] *= np.linspace(1, 0, f)
            trechos.append((t, t + len(p) / SR))
            partes += [p, np.zeros(int(pausa * ritmo * SR), np.float32)]
            t = sum(map(len, partes)) / SR
    y = np.concatenate(partes)
    cad = (f'atempo={ritmo},highpass=f=80,acompressor=threshold=-26dB:ratio=3.5:attack=4:release=120:makeup=6dB,'
           'alimiter=limit=0.71:attack=2:release=60:level=false')
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', cad,
                        '-f', 'f32le', '-'], input=y.tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(float), [(a / ritmo, b / ritmo) for a, b in trechos], origem


# ---------------------------------------------------------------- efeitos
_r = np.random.default_rng(7)


def efeito(tipo):
    if tipo == 'carimbo':
        t = tempo(.6)
        return (filtro(_r.standard_normal(len(t)), 0, 2500) * np.exp(-t / .025) * .9
                + np.sin(2 * np.pi * (48 * t + 92 * .1 * (1 - np.exp(-t / .1)))) * np.exp(-t / .14)) * db(-3)
    if tipo == 'tique':
        t = tempo(.05)
        return (np.sin(2 * np.pi * 1700 * t) * np.exp(-t / .010) + _r.standard_normal(len(t)) * np.exp(-t / .003) * .4) * db(-20)
    if tipo == 'mensagem':
        t = tempo(.3)
        return (np.sin(2 * np.pi * 880 * t) * np.exp(-t / .05) + np.roll(np.sin(2 * np.pi * 1318 * t) * np.exp(-t / .07), int(.06 * SR))) * db(-17)
    if tipo == 'clique':
        t = tempo(.04)
        return filtro(_r.standard_normal(len(t)), 1800, 5000) * np.exp(-t / .004) * db(-8)
    if tipo == 'sopro':
        t = tempo(.6)
        return filtro(_r.standard_normal(len(t)), 500, 4500) * np.sin(np.pi * t / .6) ** 2 * db(-19)
    raise SystemExit(f'efeito desconhecido: {tipo}')


# ---------------------------------------------------------------- música
ACORDES = [(50, 57, 62, 65), (46, 53, 58, 62), (41, 53, 57, 60), (48, 55, 60, 64)]


def musica(dur, virada, final):
    """Tensa e vazia até a virada (a hora do pedido), com ritmo depois, e resolve em acorde maior na tela final."""
    N = int(dur * SR)
    L, R, bumbo = np.zeros(N), np.zeros(N), np.zeros(N)

    def por(buf, x, t, g=1.0):
        i = int(t * SR)
        if 0 <= i < N:
            x = x[:N - i]
            buf[i:i + len(x)] += x * g
    B = 60 / 90
    t = np.arange(N) / SR
    base = sum(np.sin(2 * np.pi * nota(38) * k * t + k) / k for k in range(1, 7)) + .5 * sum(np.sin(2 * np.pi * nota(45) * k * t) / k for k in range(1, 5))
    base = filtro(base, 0, 240) * np.clip(t / 1.0, 0, 1) * np.where(t < virada, 1, np.exp(-(t - virada) / .25)) * db(-24)
    L += base
    R += base
    ini = virada - np.ceil(virada / B) * B
    tb = tempo(.4)
    chute = np.sin(2 * np.pi * (42 * tb + 68 * .05 * (1 - np.exp(-tb / .05)))) * np.exp(-tb / .13)
    th = tempo(.06)
    prato = filtro(_r.standard_normal(len(th)), 7000, 0) * np.exp(-th / .012)
    for i in range(int((dur - ini) / B) + 1):
        b = ini + i * B
        if b >= final - .01:
            break
        depois = b >= virada - .01
        por(bumbo, chute, b, db(-10 if depois else -17))
        if not depois:
            continue
        ac = ACORDES[int((b - virada + .01) // (4 * B)) % 4]
        for h in (0, .5):
            n = tempo(B * .48)
            raiz = ac[0] if ac[0] < 46 else ac[0] - 12
            por(bumbo, (np.sin(2 * np.pi * nota(raiz) * n) + .3 * np.sin(4 * np.pi * nota(raiz) * n)) * np.exp(-n / .28) * np.clip(n / .005, 0, 1), b + h * B, db(-16))
        por(L, prato, b + B / 2, db(-28))
        por(R, prato, b + B / 2, db(-24))
        for k in range(2):
            f = nota(ac[1 + (i * 2 + k) % 3] + 12)
            n = tempo(.5)
            x = (np.sin(2 * np.pi * f * n) + .25 * np.sin(6 * np.pi * f * n)) * np.exp(-n / .13) * np.clip(n / .003, 0, 1)
            por((L, R)[k], x, b + k * B / 2, db(-23))
            por((R, L)[k], x, b + k * B / 2, db(-30))
            por((R, L)[k], x, b + k * B / 2 + .75 * B, db(-33))
    n = tempo(max(.1, dur - final))
    for k, mm in enumerate((41, 53, 57, 60, 65, 69)):
        x = (np.sin(2 * np.pi * nota(mm) * n) + .3 * np.sin(4 * np.pi * nota(mm) * n)) * np.exp(-n / 1.8) * np.clip(n / .01, 0, 1)
        por(L, x, final, db(-20 - k % 2 * 3))
        por(R, x, final, db(-23 + k % 2 * 3))
    return np.stack([L + bumbo, R + bumbo], 1)


def mixar(saida, dur, voz, eventos, virada, final, com_musica=True):
    N = int(dur * SR)
    m = musica(dur, virada, final) if com_musica else np.zeros((N, 2))
    e = np.zeros((N, 2))
    for t, tipo in eventos:
        i, x = int(max(0, t) * SR), efeito(tipo)
        if i < N:
            x = x[:N - i]
            e[i:i + len(x)] += x[:, None]
    mix = m * db(1) + e
    if voz is not None:
        v = np.pad(voz[:N], (0, max(0, N - len(voz))))
        v = v / np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)) * db(-19)
        bl = int(.01 * SR)
        env = np.sqrt((np.pad(v, (0, -N % bl)).reshape(-1, bl) ** 2).mean(1))
        alvo, g, at = np.clip((20 * np.log10(env + 1e-9) + 50) / 14, 0, 1), [], 0.0
        for a in alvo:
            at += (a - at) * (.3 if a > at else .03)
            g.append(at)
        g = np.interp(np.arange(N), np.arange(len(g)) * bl, g)[:, None]
        mix = v[:, None] + m * db(-4) * db(-7.5 * g) + e * db(-3.5 * g)
    f = int(.7 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    mix = mix / max(1, np.abs(mix).max() / .95)
    cru = saida + '.cru.wav'
    with wave.open(cru, 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', cru, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', cru, '-af', f'volume={-14.3 - i}dB,alimiter=limit=0.84:attack=3:release=80:level=false',
                    '-ar', str(SR), saida], check=True)
    subprocess.run(['rm', '-f', cru])
