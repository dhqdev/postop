"""Trilha do vídeo: junta as falas, a música (que abaixa quando alguém fala), o som do lugar e os efeitos."""

from __future__ import annotations

import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

from .voz import le_wav

SR = 48000
RAIZ = Path(__file__).resolve().parent.parent / "static" / "estudio"
SONS, MUSICAS = RAIZ / "sons", RAIZ / "musicas"
ALVO_LUFS = -14.0  # volume comum em celular; mais alto que isso as redes abaixam

MUSICA_NOME = {
    "codigo": "Código (eletrônica leve)",
    "lofi": "Lofi (calma para estudar)",
    "profundo": "Profundo (reflexão)",
    "leve": "Leve e alegre",
    "piano": "Piano suave",
    "esperanca": "Esperança",
    "heroi": "Heróica",
    "emocao": "Emoção",
    "coracao": "Coração",
    "ceu": "Céu",
    "graca": "Graça",
    "harpa": "Harpa",
    "jardim": "Jardim",
    "caminho": "Caminho",
    "sol": "Sol",
    "voo": "Voo",
    "deserto": "Deserto",
    "viola": "Viola",
    "travessa": "Travessa (brincalhona)",
}


class SomErro(RuntimeError):
    pass


def musicas(extra: Path | None = None) -> list[dict]:
    """Músicas do canal e as que você enviou."""
    lista = [
        {"key": p.stem, "nome": MUSICA_NOME.get(p.stem, p.stem.capitalize()), "sua": False}
        for p in sorted(
            MUSICAS.glob("*.mp3"),
            key=lambda p: list(MUSICA_NOME).index(p.stem) if p.stem in MUSICA_NOME else 99,
        )
    ]
    if extra and extra.is_dir():
        for p in sorted(extra.iterdir()):
            if p.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg", ".aac", ".flac"}:
                nome = re.sub(r"^\d+_", "", p.stem).replace("_", " ")
                lista.append({"key": f"sua:{p.name}", "nome": nome, "sua": True})
    return lista


def arquivo_musica(key: str, extra: Path | None = None) -> Path | None:
    if not key or key == "nenhuma":
        return None
    if key.startswith("sua:") and extra:
        p = extra / Path(key[4:]).name
    else:
        p = MUSICAS / f"{Path(key).name}.mp3"
    return p if p.is_file() else None


def decodifica(p: Path, filtro: str = "", limite: float = 0) -> np.ndarray:
    """Qualquer áudio → estéreo float32 em 48 kHz, formato (amostras, 2)."""
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(p), *(["-t", f"{limite:.2f}"] if limite else []),
         *(["-af", filtro] if filtro else []), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"],
        capture_output=True, timeout=300,
    )  # fmt: skip
    if r.returncode:
        raise SomErro(f"não consegui abrir {p.name}: {r.stderr.decode(errors='ignore')[-200:]}")
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).copy()


@lru_cache(maxsize=48)
def _som(nome: str) -> np.ndarray | None:
    p = SONS / f"{nome}.mp3"
    return decodifica(p) if p.is_file() else None


def _soma(alvo: np.ndarray, som: np.ndarray, t: float) -> None:
    i = int(round(t * SR))
    if i < 0:
        som, i = som[-i:], 0
    n = min(len(som), len(alvo) - i)
    if n > 0:
        alvo[i : i + n] += som[:n]


def _curva(pontos: list[tuple[float, float]], n: int) -> np.ndarray:
    """Volume ao longo do tempo, ligando os pontos (segundos, volume)."""
    t = np.arange(n, dtype=np.float32) / SR
    xs, ys = zip(*pontos, strict=True)
    return np.interp(t, xs, ys).astype(np.float32)


def _laco(som: np.ndarray, dur: float, cruza: float, inicio: float = 0.0) -> np.ndarray:
    """Repete um som até a duração pedida, emendando uma ponta na outra sem estalo."""
    n = int(np.ceil(dur * SR))
    som = som[int(inicio * SR) :]
    if len(som) >= n:
        return som[:n].copy()
    c = min(int(cruza * SR), len(som) // 3)
    fora = np.zeros((n, 2), np.float32)
    sobe = np.linspace(0, 1, c, dtype=np.float32)[:, None]
    pos, primeira = 0, True
    while pos < n:
        p = som.copy()
        if not primeira:
            p[:c] *= sobe
        p[-c:] *= sobe[::-1]
        m = min(len(p), n - pos)
        fora[pos : pos + m] += p[:m]
        pos += len(som) - c
        primeira = False
    return fora


def _toque(som: np.ndarray, vol: float, vel: float, lado: float) -> np.ndarray:
    if vel and abs(vel - 1) > 0.01:
        n = int(len(som) / vel)
        x = np.linspace(0, len(som) - 1, n)
        som = np.stack([np.interp(x, np.arange(len(som)), som[:, c]) for c in (0, 1)], axis=1).astype(
            np.float32
        )
    a = (max(-1.0, min(1.0, lado)) + 1) * np.pi / 4
    return som * np.array([np.cos(a), np.sin(a)], np.float32) * (1.414 * vol)


def mistura(
    cenas: list[dict],
    dur: float,
    musica: Path | None,
    saida: Path,
    vol_musica: float = 0.45,
    vol_sons: float = 1.0,
) -> dict:
    """cenas: [{t (início no vídeo), T0, wav, ini, fim, toques, lugar, dur}] → arquivo wav pronto para o vídeo."""
    n = int(np.ceil(dur * SR))
    voz = np.zeros((n, 2), np.float32)
    falas: list[tuple[float, float]] = []
    for c in cenas:
        if not c.get("wav"):
            continue
        a, taxa = le_wav(Path(c["wav"]))
        fala = np.abs(a) > 0.02
        rms = float(np.sqrt(np.mean(a[fala] ** 2))) if fala.any() else 0.1
        a = a * min(0.17 / max(rms, 1e-3), 0.95 / max(float(np.max(np.abs(a))), 1e-3))
        x = np.arange(int(len(a) * SR / taxa)) * (taxa / SR)
        a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        t = c["t"] + c["T0"]
        _soma(voz, np.repeat(a[:, None], 2, axis=1), t)
        falas.append((t + c["ini"], t + c["fim"]))
    pasta = saida.parent
    if falas:
        # voz com presença e volume parecido do começo ao fim
        cru = pasta / "voz.f32"
        voz.astype("<f4").tofile(cru)
        voz = decodifica_cru(
            cru,
            "highpass=f=75,acompressor=threshold=-22dB:ratio=2.6:knee=5:attack=6:release=160:makeup=7dB,treble=g=1.8:f=5200",
        )
        cru.unlink(missing_ok=True)
        voz = _ajusta(voz, n)
    mix = voz
    if musica:
        som = decodifica(musica, "equalizer=f=2100:t=q:w=0.7:g=-4", limite=dur + 30)
        rms = float(np.sqrt(np.mean(som**2))) or 0.1
        som *= min(3.0, 0.13 / rms)  # todas as músicas partem do mesmo volume
        trilha = _laco(som, dur, 2.5)
        alto, baixo = vol_musica, vol_musica * 0.36
        juntas: list[list[float]] = []
        for a, z in falas:
            if juntas and a - juntas[-1][1] < 1.15:
                juntas[-1][1] = z
            else:
                juntas.append([a, z])
        pts = [(0.0, 0.0), (0.35, alto)]
        for a, z in juntas:
            p = max(pts[-1][0] + 0.01, 0.36, a - 0.32)
            pts += [(p, alto), (max(p + 0.05, a + 0.05), baixo)]
            if z < dur - 0.6:
                pts += [(max(pts[-1][0] + 0.01, z + 0.1), baixo), (max(pts[-1][0] + 0.02, z + 0.75), alto)]
        mix = mix + trilha * _curva(pts, n)[:, None]
    for c in cenas:
        for q in c.get("lugar") or []:
            som = _som(q["k"])
            t0, t1 = max(0.0, c["t"] + q["t0"]), min(dur, c["t"] + q["t1"])
            if som is None or t1 - t0 < 0.2:
                continue
            pedaco = _laco(som, t1 - t0, min(1.0, len(som) / SR * 0.2))
            f = min(0.7, (t1 - t0) / 3)
            pedaco *= (
                _curva([(0, 0), (f, 1), (t1 - t0 - f, 1), (t1 - t0, 0)], len(pedaco))[:, None]
                * (q.get("v") or 0.3)
                * vol_sons
            )
            _soma(mix, pedaco, t0)
        for q in c.get("toques") or []:
            som = _som(q["k"])
            if som is not None and c["t"] + q["t"] < dur:
                _soma(
                    mix,
                    _toque(som, (q.get("v") or 0.5) * vol_sons, q.get("vel") or 1, q.get("lado") or 0),
                    c["t"] + q["t"],
                )
    if musica or falas:
        mix *= (
            _curva([(0, 1), (max(0.1, dur - 1.5), 1), (max(0.2, dur - 0.05), 0), (dur + 1, 0)], n)[:, None]
            if musica
            else 1
        )
    cru = pasta / "mix.f32"
    mix.astype("<f4").tofile(cru)
    r = _volume_final(cru, saida)
    cru.unlink(missing_ok=True)
    return {"dur": round(dur, 2), "falas": len(falas), **r}


def _ajusta(a: np.ndarray, n: int) -> np.ndarray:
    return a[:n] if len(a) >= n else np.concatenate([a, np.zeros((n - len(a), 2), np.float32)])


def decodifica_cru(cru: Path, filtro: str) -> np.ndarray:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(cru),
         "-af", filtro, "-f", "f32le", "pipe:1"],
        capture_output=True, timeout=300,
    )  # fmt: skip
    if r.returncode:
        raise SomErro(f"falha ao tratar a voz: {r.stderr.decode(errors='ignore')[-300:]}")
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).copy()


def _volume_final(cru: Path, saida: Path) -> dict:
    """Mede o volume e ajusta para o padrão das redes, sem distorcer (duas passadas)."""
    base = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-y",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-i",
        str(cru),
    ]
    teto = "alimiter=limit=0.85:attack=3:release=90:level=disabled"
    alvo = f"loudnorm=I={ALVO_LUFS}:TP=-1.2:LRA=11"
    r = subprocess.run(
        [*base, "-af", f"{teto},{alvo}:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    medida = {}
    if m := re.search(r"\{[^{}]+\}\s*$", r.stderr.strip()):
        medida = json.loads(m[0])
    af = f"{teto},{alvo}"
    if medida and medida.get("input_i") not in (None, "-inf", "inf"):
        af += (
            f":measured_I={medida['input_i']}:measured_TP={medida['input_tp']}:measured_LRA={medida['input_lra']}"
            f":measured_thresh={medida['input_thresh']}:offset={medida['target_offset']}:linear=true"
        )
    else:  # silêncio total
        af = teto
    r = subprocess.run(
        [*base, "-loglevel", "error", "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", str(saida)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if r.returncode:
        raise SomErro(f"falha ao fechar o áudio: {r.stderr[-300:]}")
    return {"volume_medido": medida.get("input_i"), "pico_medido": medida.get("input_tp")}
