"""Sons e músicas feitos em casa (numpy), para somar aos efeitos livres (CC0) que já vieram prontos.

Uso: python faz_sons.py <pasta_sons> <pasta_musicas>
Roda só no computador de quem desenvolve: o resultado vai pronto para app/static/estudio/ e a VM não gasta nada com isso.
"""

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
R = np.random.default_rng(11)


def t(d):
    return np.arange(int(d * SR)) / SR


def passa(x, lo=None, hi=None, ordem=6):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi:
        X *= 1 / np.sqrt(1 + (f / hi) ** ordem)
    if lo:
        X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** ordem)
    return np.fft.irfft(X, len(x))


def grava(pasta, nome, x, pico=0.6, taxa="80k"):
    x = np.asarray(x, float)
    if x.ndim == 1:
        x = x[:, None]
    x = x / max(1e-9, np.abs(x).max()) * pico
    f = min(len(x) // 4, int(0.012 * SR))
    x[-f:] *= np.linspace(1, 0, f)[:, None]
    tmp = Path(pasta) / f"{nome}.wav"
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-b:a", taxa, str(Path(pasta) / f"{nome}.mp3")],
        check=True,
    )
    tmp.unlink()


def soma(base, x, em, g=1.0):
    i = int(em * SR)
    n = min(len(x), len(base) - i)
    if n > 0:
        base[i : i + n] += x[:n] * g


def sino(f, d=1.2, brilho=0.5):
    T = t(d)
    x = np.sin(2 * np.pi * f * T) * np.exp(-T * 4.2)
    x += brilho * np.sin(2 * np.pi * f * 2.76 * T) * np.exp(-T * 9) + 0.25 * np.sin(
        2 * np.pi * f * 5.4 * T
    ) * np.exp(-T * 18)
    x[:60] *= np.linspace(0, 1, 60)
    return x


def tecla(grave=1.0):
    T = t(0.06)
    x = passa(R.normal(size=len(T)), 900, 5200) * np.exp(-T * 210)
    x += 0.5 * np.sin(2 * np.pi * 210 * grave * T) * np.exp(-T * 95)
    x += 0.35 * np.roll(passa(R.normal(size=len(T)), 2500, 9000) * np.exp(-T * 320), int(0.021 * SR))
    return x


def efeitos(p):
    b = np.zeros(int(1.25 * SR))
    em = 0.0
    while em < 1.12:
        soma(b, tecla(R.uniform(0.85, 1.2)), em, R.uniform(0.6, 1))
        em += R.uniform(0.07, 0.135)
    grava(p, "tecla", b, 0.42)
    b = np.zeros(int(0.16 * SR))
    soma(b, tecla(1.6), 0, 1)
    soma(b, tecla(2.0), 0.085, 0.6)
    grava(p, "clique", b, 0.5)
    T = t(0.2)
    f = 320 + 900 * (T / 0.2) ** 1.6
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(T / 0.2, 0, 1)) ** 0.7
    grava(p, "bolha", x, 0.5)
    b = np.zeros(int(1.1 * SR))
    soma(b, sino(1318.5, 0.9), 0)
    soma(b, sino(1760, 0.95), 0.12)
    grava(p, "notif", b, 0.45)
    b = np.zeros(int(1.5 * SR))
    for i, f0 in enumerate((783.99, 987.77, 1318.5)):
        soma(b, sino(f0, 1.2, 0.35), i * 0.09)
    grava(p, "certo", b, 0.5)
    b = np.zeros(int(0.75 * SR))
    for i, f0 in enumerate((311.1, 233.1)):
        T = t(0.32)
        q = sum(np.sin(2 * np.pi * f0 * k * T) / k for k in (1, 2, 3, 5)) * np.exp(-T * 7)
        q[:200] *= np.linspace(0, 1, 200)
        soma(b, q, i * 0.19)
    grava(p, "erro", passa(b, None, 2600), 0.5)
    T = t(1.9)
    x = np.sin(2 * np.pi * np.cumsum(34 + 62 * np.exp(-T * 9)) / SR) * np.exp(-T * 2.3)
    x += 0.35 * passa(R.normal(size=len(T)), None, 700) * np.exp(-T * 7)
    grava(p, "impacto", x, 0.8)
    T = t(1.7)
    u = T / T[-1]
    r = R.normal(size=len(T))
    x = passa(r, None, 900) * (1 - u) + passa(r, 800, 5200) * u
    x = x * u**2.2 + 0.18 * np.sin(2 * np.pi * np.cumsum(220 + 660 * u**2) / SR) * u**2.6
    x[-int(0.09 * SR) :] *= np.linspace(1, 0, int(0.09 * SR))
    grava(p, "subida", x, 0.45)
    T = t(0.62)
    u = T / T[-1]
    x = passa(R.normal(size=len(T)), 180, 2600) * np.sin(np.pi * u) ** 2.1
    grava(p, "sopro", x, 0.42)
    b = np.zeros(int(0.85 * SR))
    for i in range(9):
        T = t(0.055)
        f0 = 900 * 2 ** (R.integers(0, 14) / 12)
        q = np.sign(np.sin(2 * np.pi * f0 * T)) * np.exp(-T * 45)
        soma(b, passa(q, 300, 5200), i * 0.075, 0.6)
    grava(p, "digital", b, 0.3)

    papel(p)
    # sons de lugar (12 s, o misturador emenda sozinho)
    n = 12 * SR
    T = np.arange(n) / SR
    vent = passa(R.normal(size=n), 120, 1500, 4)
    zum = sum(
        a * np.sin(2 * np.pi * f * T + i)
        for i, (f, a) in enumerate(((120, 0.5), (240, 0.22), (360, 0.1), (57, 0.4)))
    )
    x = vent / np.abs(vent).max() * 0.6 + zum * 0.16
    grava(p, "servidor", x, 0.4, "64k")
    base = passa(R.normal(size=n), 60, 520, 4)
    base /= np.abs(base).max()
    for _ in range(5):
        c, w = R.uniform(1, 11), R.uniform(1.1, 2.2)
        carro = passa(R.normal(size=n), 90, 900, 4) * np.exp(-(((T - c) / w) ** 2))
        base += carro / np.abs(carro).max() * R.uniform(0.4, 0.8)
    grava(p, "cidade", base, 0.4, "64k")


# ------------------------------------------------------------------ músicas
def papel(p):
    """Folha rasgando e folha amassada: estalinhos de fibra em cima de um chiado que muda de tom."""
    r = np.random.default_rng(23)

    def estalos(d, quantos, curva, lo, hi):
        b = np.zeros(int(d * SR))
        for q in np.sort(r.random(quantos)):
            n = int(r.uniform(0.0015, 0.011) * SR)
            g = r.standard_normal(n) * np.exp(-np.linspace(0, 6, n)) * r.uniform(0.25, 1) ** 2
            soma(b, g, q * (d - 0.02), curva(q))
        return passa(b, lo, hi)

    # rasgo: começa devagar, acelera e solta
    d = 0.62
    T = t(d)
    forca = lambda q: 0.35 + 1.1 * np.sin(np.pi * min(1, q * 1.12)) ** 0.7  # noqa: E731
    chiado = passa(r.standard_normal(len(T)), 1700, 7800) * np.interp(
        T, [0, 0.06, 0.34, 0.5, d], [0, 0.55, 1, 0.7, 0]
    )
    chiado *= 0.72 + 0.28 * np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(T, [0, d], [70, 210])) / SR))
    grava(p, "rasgo", 0.34 * chiado / np.abs(chiado).max() + estalos(d, 260, forca, 900, 9000), 0.5)
    # amassa: várias apertadas, cada uma com a sua rajada de estalos
    d = 0.78
    b = np.zeros(int(d * SR))
    for em, dur, g in ((0.0, 0.2, 0.8), (0.14, 0.24, 1.0), (0.33, 0.2, 0.75), (0.47, 0.18, 0.5)):
        x = estalos(dur, 110, lambda q: np.exp(-3.2 * q) + 0.15, 500, 6500)
        soma(b, x / np.abs(x).max(), em, g)
    grava(p, "amassa", b, 0.5)


def reverbera(x, seg=2.2, molhado=0.28):
    n = int(seg * SR)
    e = np.exp(-np.arange(n) / SR * (5.2 / seg))
    out = np.zeros((len(x), 2))
    for c in (0, 1):
        ir = passa(np.random.default_rng(40 + c).normal(size=n) * e, 180, 4200, 4)
        ir /= np.sqrt((ir**2).sum())
        m = len(x) + n
        w = np.fft.irfft(np.fft.rfft(x[:, c], m) * np.fft.rfft(ir, m), m)[: len(x)]
        out[:, c] = x[:, c] * (1 - molhado) + w * molhado
    return out


def nota(m):
    return 440 * 2 ** ((m - 69) / 12)


def corda(m, d, bril=0.5):
    """Dedilhado macio (soma de parciais que morrem em tempos diferentes)."""
    T = t(d)
    f = nota(m)
    x = sum(
        (bril ** (k - 1))
        * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * T)
        * np.exp(-T * (1.6 + 1.5 * k))
        for k in range(1, 7)
    )
    x[:90] *= np.linspace(0, 1, 90)
    return x


def eletrico(m, d):
    """Piano elétrico: portadora com modulação leve que some rápido."""
    T = t(d)
    f = nota(m)
    x = np.sin(2 * np.pi * f * T + 1.1 * np.exp(-T * 5) * np.sin(2 * np.pi * f * 2 * T)) * np.exp(-T * 1.5)
    x += 0.12 * np.sin(2 * np.pi * f * 7 * T) * np.exp(-T * 16)
    x[:140] *= np.linspace(0, 1, 140)
    return x


def colchao(ms, d, at=0.9, corte=1500, seed=0):
    """Camada longa, tipo cordas/coral, levemente desafinada entre os lados."""
    T = t(d)
    out = np.zeros((len(T), 2))
    r = np.random.default_rng(seed)
    for m in ms:
        for c in (0, 1):
            for des in (-0.06, 0.05):
                f = nota(m + des * (1 if c else -1))
                fase = r.uniform(0, 6.28)
                w = sum(np.sin(2 * np.pi * f * k * T + fase * k) / k**1.4 for k in range(1, 9))
                out[:, c] += w
    for c in (0, 1):
        out[:, c] = passa(out[:, c], 90, corte, 4)
    e = np.clip(T / at, 0, 1) * np.clip((d - T) / at, 0, 1)
    return out * e[:, None] / max(1, len(ms))


def bumbo():
    T = t(0.32)
    return np.sin(2 * np.pi * np.cumsum(46 + 90 * np.exp(-T * 34)) / SR) * np.exp(-T * 11)


def caixa(seco=26):
    T = t(0.2)
    return passa(R.normal(size=len(T)), 700, 5200) * np.exp(-T * seco) + 0.4 * np.sin(
        2 * np.pi * 190 * T
    ) * np.exp(-T * 30)


def prato():
    T = t(0.07)
    return passa(R.normal(size=len(T)), 6500, None) * np.exp(-T * 70)


def poe(m, x, em, g=1.0, pan=0.0):
    i = int(em * SR)
    if x.ndim == 1:
        x = np.stack([x * np.sqrt(0.5 * (1 - pan)), x * np.sqrt(0.5 * (1 + pan))], 1)
    n = min(len(x), len(m) - i)
    if n > 0:
        m[i : i + n] += x[:n] * g


def musica_codigo():
    """Dedilhado digital, claro e curioso (ré maior, 96 bpm)."""
    bpm, r = 96, np.random.default_rng(3)
    q = 60 / bpm
    acordes = [(38, 57, 62, 66, 69), (45, 57, 61, 64, 69), (47, 59, 62, 66, 71), (43, 55, 59, 62, 67)]
    comp = 40
    m = np.zeros((int((comp * 4 * q + 2) * SR), 2))
    for b in range(comp):
        a = acordes[b % 4]
        t0 = b * 4 * q
        cheio = b >= 4
        poe(m, colchao([x for x in a[1:4]], 4 * q + 0.7, 0.6, 1100, b), t0, 0.11)
        poe(m, corda(a[0], 2.2, 0.35), t0, 0.34)
        if cheio:
            poe(m, corda(a[0], 1.6, 0.35), t0 + 2.5 * q, 0.24)
        ordem = [1, 3, 2, 4, 3, 2, 4, 3] if b % 2 == 0 else [2, 4, 3, 1, 4, 3, 2, 4]
        for i, k in enumerate(ordem):
            if not cheio and i % 2:
                continue
            up = 12 if (b % 8 >= 4 and i in (3, 6)) else 0
            poe(
                m,
                corda(a[k] + 12 + up, 1.3, 0.42),
                t0 + i * q / 2,
                0.15 + 0.05 * (i % 4 == 0) + r.uniform(-0.02, 0.02),
                0.5 * np.sin(i * 1.7),
            )
        if b >= 8 and not 24 <= b < 28:
            for i in range(4):
                if i in (0, 2):
                    poe(m, bumbo(), t0 + i * q, 0.42)
                else:
                    poe(m, caixa(34), t0 + i * q, 0.10)
                poe(m, prato(), t0 + (i + 0.5) * q, 0.05, 0.3)
    return reverbera(m, 1.8, 0.24)


def musica_lofi():
    """Piano elétrico com batida calma (fá maior com sétimas, 74 bpm)."""
    bpm, r = 74, np.random.default_rng(5)
    q = 60 / bpm
    ac = [
        (41, 57, 60, 64, 67),
        (40, 55, 59, 62, 67),
        (38, 57, 60, 65, 69),
        (43, 53, 57, 62, 65),
        (41, 57, 60, 64, 67),
        (45, 55, 60, 64, 67),
        (38, 53, 57, 60, 65),
        (36, 55, 58, 62, 64),
    ]
    comp = 32
    m = np.zeros((int((comp * 4 * q + 2) * SR), 2))
    mel = [76, 74, 72, 69, 72, 74, 67, 69]
    for b in range(comp):
        a = ac[b % 8]
        t0 = b * 4 * q
        for tempo, g in ((0, 0.2), (1.5, 0.12), (2.5, 0.15)):
            for j, n in enumerate(a[1:]):
                poe(
                    m, eletrico(n, 2.2), t0 + tempo * q + j * 0.012 + r.uniform(0, 0.012), g, (j - 1.5) * 0.25
                )
        poe(m, eletrico(a[0], 1.8), t0, 0.42)
        poe(m, eletrico(a[0] + 7, 1.2), t0 + 2.5 * q, 0.22)
        if b % 4 in (1, 3) or b >= 16:
            poe(m, corda(mel[(b * 3) % 8], 1.6, 0.3), t0 + 1 * q, 0.13, 0.35)
            poe(m, corda(mel[(b * 3 + 2) % 8], 1.6, 0.3), t0 + 2.67 * q, 0.10, -0.35)
        if b >= 2:
            for i, g in ((0, 0.5), (1.67, 0.26), (2.5, 0.42)):
                poe(m, bumbo(), t0 + i * q, g)
            for i in (1, 3):
                poe(m, caixa(24), t0 + i * q + 0.012, 0.15)
            for i in range(8):
                poe(m, prato(), t0 + (i / 2 + (0.09 if i % 2 else 0)) * q, 0.045 if i % 2 else 0.07, 0.25)
    m = reverbera(m, 1.4, 0.18)
    chiado = passa(R.normal(size=len(m)), 900, 5200, 4) * 0.0035
    for _ in range(int(len(m) / SR * 5)):
        i = R.integers(0, len(m) - 60)
        chiado[i : i + 40] += R.normal(size=40) * np.exp(-np.arange(40) / 8) * R.uniform(0.01, 0.05)
    for c in (0, 1):
        m[:, c] = passa(m[:, c], 40, 5600, 4) + chiado * 0.6
    return m


def musica_profundo():
    """Camadas longas, piano esparso e grave (ré menor que abre em maior, para o visual de cinema)."""
    r = np.random.default_rng(9)
    ac = [
        (38, 50, 57, 62, 65),
        (34, 53, 58, 62, 65),
        (41, 53, 57, 60, 65),
        (36, 52, 55, 60, 64),
        (38, 50, 57, 62, 65),
        (43, 50, 55, 58, 62),
        (34, 50, 53, 58, 65),
        (45, 52, 57, 61, 64),
    ]
    d = 7.0
    m = np.zeros((int((16 * d + 4) * SR), 2))
    escala = [62, 64, 65, 69, 72, 74, 77]
    for b in range(16):
        a = ac[b % 8]
        t0 = b * d
        poe(m, colchao(a[1:], d + 2.4, 2.2, 850 + 60 * min(b, 10), b), t0, 0.30)
        T = t(d + 1.5)
        poe(
            m,
            np.sin(2 * np.pi * nota(a[0]) * T) * np.clip(T / 1.2, 0, 1) * np.clip((d + 1.5 - T) / 1.6, 0, 1),
            t0,
            0.12,
        )
        for i in range(3 + b % 3):
            n = escala[r.integers(0, len(escala))]
            poe(
                m,
                eletrico(n + (12 if r.random() > 0.7 else 0), 4.5),
                t0 + 0.6 + i * d / 4 + r.uniform(0, 0.4),
                0.10,
                r.uniform(-0.5, 0.5),
            )
        if b >= 6 and b % 2 == 0:
            T = t(2.6)
            poe(m, np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-T * 6)) / SR) * np.exp(-T * 1.7), t0, 0.32)
    return reverbera(m, 3.6, 0.42)


def abertura(p):
    """Sons das aberturas e das passagens de cada visual: soco, vidro, interferência, carimbo, plantão e zíper."""
    r = np.random.default_rng(47)
    T = t(0.42)
    x = np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-T * 30)) / SR) * np.exp(-T * 11)
    x += 0.7 * passa(r.standard_normal(len(T)), 300, 3800) * np.exp(-T * 42)
    x += 0.35 * passa(r.standard_normal(len(T)), None, 420) * np.exp(-T * 16)
    grava(p, "soco", np.tanh(x * 1.7), 0.85)

    b = np.zeros(int(1.15 * SR))
    T = t(0.5)
    soma(b, passa(r.standard_normal(len(T)), 1900, 12000) * np.exp(-T * 15), 0, 0.5)
    for _ in range(64):
        f0, em = r.uniform(1900, 8800), 0.62 * r.random() ** 2.1
        T = t(r.uniform(0.07, 0.34))
        soma(
            b,
            np.sin(2 * np.pi * f0 * T + r.random() * 6) * np.exp(-T * r.uniform(13, 42)),
            em,
            r.uniform(0.05, 0.3) * (1 - em),
        )
    grava(p, "vidro", b, 0.5)

    b = np.zeros(int(0.62 * SR))
    em = 0.0
    while em < 0.5:
        d = float(r.choice([0.02, 0.03, 0.045, 0.07]))
        T = t(d)
        f0 = float(r.choice([90, 140, 320, 660, 1180, 2100]))
        q = (
            np.sign(np.sin(2 * np.pi * f0 * T)) * 0.6
            + np.repeat(r.standard_normal(len(T) // 24 + 1), 24)[: len(T)] * 0.5
        )
        soma(b, q, em, r.uniform(0.3, 1) * (r.random() > 0.18))
        em += d * r.uniform(1, 1.5)
    grava(p, "glitch", passa(b, 120, 6800), 0.34)

    T = t(0.5)
    x = np.sin(2 * np.pi * np.cumsum(62 + 70 * np.exp(-T * 24)) / SR) * np.exp(-T * 13)
    x += 0.5 * np.sin(2 * np.pi * 540 * T) * np.exp(-T * 60) + 0.55 * passa(
        r.standard_normal(len(T)), 500, 5200
    ) * np.exp(-T * 55)
    grava(p, "carimbo", np.tanh(x * 1.5), 0.8)

    # vinheta de plantão: quatro notas de metais com tímpano, nossa, sem imitar a de nenhuma emissora
    b = np.zeros(int(2.1 * SR))

    def metal(m, d, g):
        T = t(d)
        f0 = nota(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.4 * T))
        fase = 2 * np.pi * np.cumsum(f0) / SR
        x = sum(np.sin(fase * k) / k**1.05 for k in range(1, 9))
        return (
            passa(x, 110, 3600)
            * np.clip(T / 0.02, 0, 1)
            * np.exp(-T * 1.5)
            * np.clip((d - T) / 0.09, 0, 1)
            * g
        )

    for m, em, d in ((62, 0.0, 0.17), (62, 0.17, 0.17), (69, 0.34, 0.3), (67, 0.62, 0.17), (74, 0.8, 1.25)):
        for v, g in ((0, 1), (-12, 0.7), (-5, 0.45), (4 if m == 74 else 0, 0.35)):
            soma(b, metal(m + v, d, g), em, 0.25)
    for em, g in ((0.0, 0.8), (0.34, 0.8), (0.8, 1.3)):
        T = t(0.9)
        soma(b, np.sin(2 * np.pi * np.cumsum(58 + 60 * np.exp(-T * 20)) / SR) * np.exp(-T * 5.5), em, g * 0.9)
    grava(p, "plantao", np.tanh(b * 0.8), 0.62)

    T = t(0.72)
    f0 = np.interp(T, [0, 0.6, 0.72], [58, 190, 150])
    dente = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f0) / SR)) ** 9
    x = (
        passa(r.standard_normal(len(T)), 1500, 8200)
        * dente
        * np.interp(T, [0, 0.05, 0.6, 0.72], [0, 0.8, 1, 0])
    )
    grava(p, "ziper", x, 0.42)


if __name__ == "__main__":
    efeitos(sys.argv[1])
    abertura(sys.argv[1])
    for nome, f in (("codigo", musica_codigo), ("lofi", musica_lofi), ("profundo", musica_profundo)):
        grava(sys.argv[2], nome, f(), 0.82, "96k")
        print(nome, "pronta")
