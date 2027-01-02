"""Narração do vídeo, cena por cena.

Três origens: voz local (Kokoro, sem custo), a sua própria voz gravada no painel, ou silêncio.
A voz local roda num processo separado: quando a narração termina, a memória do modelo volta para a VM.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import uuid
import wave
from collections.abc import Callable
from pathlib import Path

import numpy as np

from . import biblia
from .roteiro import so_fala

TAXA = 24000
QUADRO_ENV = 50  # medidas de volume por segundo, usadas para mexer a boca

# Como a voz deve LER cada termo (a legenda continua com a escrita normal).
PRONUNCIA: tuple[tuple[str, str], ...] = (
    (r"ctrl\s*\+\s*z", "control zê"),
    (r"ctrl\s*\+\s*c", "control cê"),
    (r"ctrl\s*\+\s*v", "control vê"),
    (r"ctrl\s*\+\s*s", "control ésse"),
    (r"ias", "i-ás"),
    (r"ia", "i-á"),
    (r"ti", "tê í"),
    (r"api", "a pê í"),
    (r"apis", "a pê ís"),
    (r"cvv", "cê vê vê"),
    (r"188", "um, oito, oito"),
    (r"pdf", "pê dê éfe"),
    (r"sql", "ésse quê éle"),
    (r"qr\s*codes?", "quê érre côudi"),
    (r"wi-?fi", "uai fai"),
    (r"bugs", "bâguis"),
    (r"bug", "bâgui"),
    (r"commits", "comítis"),
    (r"commit", "comíti"),
    (r"burnout", "bârnáuti"),
    (r"firewall", "fáier uól"),
    (r"tik\s?tok", "tique tóque"),
    (r"stories", "istóris"),
    (r"story", "istóri"),
    (r"chatgpt", "chéti gê pê tê"),
    (r"streaming", "istrímin"),
    (r"hackers?", "ráquer"),
    (r"podcasts?", "pódi quésti"),
    (r"smartphones?", "ismárti fone"),
    (r"whatsapp", "uótzápi"),
    (r"youtube", "iutúbi"),
    (r"scroll", "iscrôu"),
    (r"spam", "ispam"),
    (r"phishing", "físhin"),
    (r"networking", "nétuórquin"),
    (r"home office", "rôume ófice"),
    (r"deadline", "dédilaini"),
    (r"mindset", "maindisséti"),
    (r"reels", "ríous"),
    (r"cache", "quésh"),
    (r"bytes", "báitis"),
    (r"byte", "báiti"),
    (r"back-?end", "bequendi"),
    (r"bluetooth", "blutúfi"),
    (r"update", "apdêiti"),
    (r"upload", "aplôudi"),
    (r"loading", "lôudin"),
    (r"hashtags?", "réchitégui"),
    (r"fake\s+news", "fêiqui níus"),
    (r"deep\s?fakes?", "dípi fêiqui"),
    (r"fakes?", "fêiqui"),
    (r"brain\s?rot", "brêin róti"),
    (r"bets", "béts"),
    (r"bet", "béti"),
    (r"feeds?", "fídi"),
    (r"online", "onláini"),
    (r"offline", "óf láini"),
    (r"gospel", "góspel"),
    (r"videogames", "vídeo guêimis"),
    (r"videogame", "vídeo guêimi"),
    (r"games", "guêimis"),
    (r"game", "guêimi"),
    (r"gamers?", "guêimer"),
    (r"likes", "láiquis"),
    (r"like", "láiqui"),
    (r"links", "línquis"),
    (r"link", "línqui"),
    (r"posts", "pôustis"),
    (r"post", "pôusti"),
    (r"prints", "príntis"),
    (r"print", "prínti"),
    (r"lives", "láivis"),
    (r"live", "láivi"),
    (r"apps", "épis"),
    (r"app", "épi"),
    (r"e-?mails", "iméius"),
    (r"e-?mail", "iméiu"),
    (r"influencers?", "influêncer"),
    (r"streamers?", "istrímer"),
    (r"selfies?", "sélfi"),
    (r"notebooks?", "nôuti búqui"),
    (r"marketing", "márquetin"),
    (r"coach", "côutchi"),
    (r"google", "gúgou"),
    (r"instagram", "instagrã"),
    (r"download", "daun lôudi"),
    (r"oxford", "óxfordi"),
    (r"cambridge", "quêimbridi"),
    (r"vs\.?", "versus"),
)
_PRON = [(re.compile(rf"(?<![\w-]){p}(?![\w-])", re.I), r) for p, r in PRONUNCIA]
_SO_MAIUSCULA = {"i-á", "i-ás", "tê í", "a pê í", "a pê ís"}  # "ia" e "ti" minúsculos são palavras comuns


class VozErro(RuntimeError):
    pass


def para_ler(texto: str) -> str:
    """Texto do roteiro → texto que a voz lê bem."""
    t = so_fala(texto)
    t = re.sub(
        r"\b((?:[123]\s?)?[A-ZÀ-Ú][a-zà-ú]+(?:\s(?:dos|de)\s[A-ZÀ-Ú][a-zà-ú]+)?)\s(\d{1,3})(?::(\d{1,3}(?:-\d{1,3})?))",
        lambda m: biblia.fala_referencia(m[0]) if biblia.referencia(m[0]) else m[0],
        t,
    )
    t = re.sub(r"R\$\s?(\d+)(?:,00)?(?!\d|,)", r"\1 reais", t)
    t = re.sub(r"R\$\s?(\d+),(\d\d)", r"\1 reais e \2 centavos", t)
    for padrao, leitura in _PRON:

        def troca(m: re.Match, leitura: str = leitura) -> str:
            if leitura in _SO_MAIUSCULA and not m[0].isupper() and not re.match(r"[A-Z]{2}s$", m[0]):
                return m[0]
            return leitura

        t = padrao.sub(troca, t)
    return t.replace("—", ", ").replace("–", ", ").replace("/", " ")


# ------------------------------------------------------------------ arquivos de som
def grava_wav(p: Path, audio: np.ndarray, taxa: int) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(taxa)
        w.writeframes(pcm.tobytes())


def le_wav(p: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(p), "rb") as w:
        if w.getsampwidth() != 2:
            raise VozErro(f"{p.name}: formato de áudio inesperado")
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        if w.getnchannels() > 1:
            a = a.reshape(-1, w.getnchannels()).mean(axis=1)
        return a, w.getframerate()


def mede(audio: np.ndarray, taxa: int) -> dict:
    """Onde a fala começa e termina, e o volume ao longo do tempo (mexe a boca do personagem)."""
    if not len(audio):
        return {"ini": 0.0, "fim": 0.0, "env": []}
    pico = float(np.max(np.abs(audio))) or 1.0
    soa = np.flatnonzero(np.abs(audio) > max(0.006, pico * 0.012))
    ini, fim = (int(soa[0]), int(soa[-1])) if len(soa) else (0, len(audio))
    passo = taxa // QUADRO_ENV
    n = max(1, len(audio) // passo)
    env = np.sqrt((audio[: n * passo].reshape(n, passo) ** 2).mean(axis=1))
    topo = float(np.percentile(env, 97)) or 1.0
    return {
        "ini": round(ini / taxa, 3),
        "fim": round(fim / taxa, 3),
        "env": [round(float(min(1.0, e / topo)), 2) for e in env],
    }


def converte_gravacao(origem: Path, destino: Path) -> dict:
    """Áudio gravado no celular ou no computador → wav limpo (tira chiado e grave, ajusta o volume)."""
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", "120", "-i", str(origem), "-vn",
         "-af", "highpass=f=80,afftdn=nr=10:nf=-32,lowpass=f=11500", "-ac", "1", "-ar", str(TAXA),
         "-c:a", "pcm_s16le", str(destino)],
        capture_output=True, text=True, timeout=180,
    )  # fmt: skip
    if r.returncode or not destino.is_file():
        raise VozErro("Não consegui ler essa gravação. Grave de novo ou envie um arquivo mp3, m4a ou wav.")
    a, taxa = le_wav(destino)
    if len(a) < taxa * 0.3 or float(np.max(np.abs(a))) < 0.01:
        destino.unlink(missing_ok=True)
        raise VozErro("A gravação ficou vazia ou muito baixa. Confira o microfone e grave de novo.")
    pico = float(np.max(np.abs(a)))
    m = mede(a, taxa)
    a = a[max(0, int((m["ini"] - 0.06) * taxa)) : int((m["fim"] + 0.12) * taxa)] * (0.9 / pico)
    grava_wav(destino, a, taxa)
    return mede(a, taxa)


# ------------------------------------------------------------------ voz local, em processo separado
def chave(texto: str, voz: str, velocidade: float) -> str:
    return hashlib.sha1(f"v1|{voz}|{velocidade:.2f}|{para_ler(texto)}".encode()).hexdigest()[:20]


def narra(
    textos: list[str],
    pasta: Path,
    voz: str,
    velocidade: float,
    andou: Callable[[int, int, str], None] = lambda *_: None,
    cancelado: Callable[[], bool] = lambda: False,
    nucleos: int = 2,
) -> list[Path]:
    """Gera um wav por texto. O que já foi narrado com a mesma voz é reaproveitado."""
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = [pasta / f"{chave(t, voz, velocidade)}.wav" for t in textos]
    faltam = [
        {"texto": para_ler(t), "arquivo": str(a)}
        for t, a in dict(zip(textos, arquivos, strict=True)).items()
        if not a.is_file()
    ]
    if faltam:
        # nome próprio: duas narrações podem andar juntas na mesma pasta
        pedido = pasta / f"pedido-{uuid.uuid4().hex[:10]}.json"
        pedido.write_text(
            json.dumps({"voz": voz, "velocidade": velocidade, "nucleos": nucleos, "falas": faltam}), "utf-8"
        )
        proc = subprocess.Popen(
            [sys.executable, "-m", "app.estudio.voz", str(pedido)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=Path(__file__).resolve().parents[2],
        )
        erro = ""
        try:
            for linha in proc.stdout:
                try:
                    d = json.loads(linha)
                except ValueError:
                    continue
                if "erro" in d:
                    erro = d["erro"]
                elif "aviso" in d:
                    andou(0, len(faltam), d["aviso"])
                else:
                    andou(int(d.get("feitas", 0)), len(faltam), "")
                if cancelado():
                    proc.terminate()
                    break
            resto = proc.stderr.read()
            proc.wait(timeout=30)
        finally:
            if proc.poll() is None:
                proc.kill()
            pedido.unlink(missing_ok=True)
        if not cancelado() and (erro or proc.returncode):
            raise VozErro(erro or f"a narração parou: {resto.strip()[-400:]}")
    return arquivos


def _processo(pedido: Path) -> None:
    diz = lambda o: print(json.dumps(o, ensure_ascii=False), flush=True)  # noqa: E731
    p = json.loads(pedido.read_text("utf-8"))
    try:
        os.environ.setdefault("OMP_NUM_THREADS", str(p.get("nucleos") or 2))
        try:
            os.nice(8)
        except OSError:
            pass
        from ..tts import Narrator

        n = Narrator(p["voz"], p["velocidade"], report=lambda m: diz({"aviso": m}))
        for i, f in enumerate(p["falas"], 1):
            audio, taxa = n.say(f["texto"])
            if not len(audio):
                raise VozErro(f"a voz não conseguiu ler: {f['texto'][:60]}")
            tmp = Path(f"{f['arquivo']}.{os.getpid()}.tmp")
            grava_wav(tmp, audio, taxa)
            tmp.replace(f["arquivo"])
            diz({"feitas": i})
    except Exception as exc:  # noqa: BLE001 — a mensagem precisa chegar ao painel
        diz({"erro": str(exc)[:500]})
        raise SystemExit(1) from exc


if __name__ == "__main__":
    _processo(Path(sys.argv[1]))
