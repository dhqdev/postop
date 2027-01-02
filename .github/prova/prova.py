"""Prova da imagem: entra no painel, grava um vídeo curto em cada visual sem IA e confere o arquivo.

python3 .github/prova/prova.py [endereço do painel] [senha]

PARTE=2/3 grava só a segunda de três partes: o GitHub divide os visuais entre três máquinas.
"""

import http.cookiejar
import json
import os
import platform
import re
import sys
import time
import urllib.request

ONDE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
SENHA = sys.argv[2] if len(sys.argv) > 2 else "prova"
PARTE, DE = (int(x) for x in os.getenv("PARTE", "1/1").split("/"))
navegador = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def pede(caminho: str, dados: dict | None = None) -> bytes:
    corpo = None if dados is None else json.dumps(dados).encode()
    q = urllib.request.Request(ONDE + caminho, corpo, {"Content-Type": "application/json"})
    with navegador.open(q, timeout=60) as r:
        return r.read()


def api(caminho: str, dados: dict | None = None) -> dict:
    return json.loads(pede(caminho, dados))


def espera_painel() -> None:
    for _ in range(90):
        try:
            return print("Painel no ar:", api("/api/health"), flush=True)
        except OSError:
            time.sleep(1)
    sys.exit("O painel não respondeu em 90 segundos.")


def filmes() -> list[tuple[str, str, str, int]]:
    """Nome, visual, roteiro pronto e quantas cenas dele: o primeiro vai inteiro, os outros só a abertura e mais uma."""
    roteiros = [r["slug"] for r in api("/api/roteiros")]
    todos = [
        (v["nome"], v["key"], roteiros[i % len(roteiros)], 2 if i else 99)
        for i, v in enumerate(v for v in api("/api/canal")["visuais"] if v["gratis"])
    ]
    return todos[PARTE - 1 :: DE]


def grava(visual: str, slug: str, cenas: int) -> dict:
    r = api(f"/api/roteiros/{slug}")
    r["cenas"] = r["cenas"][:cenas]
    ep = api(
        "/api/episodios", {"titulo": f"Prova {visual}", "tema": r["tema"], "visual": visual, "roteiro": r}
    )
    inicio, dito = time.time(), ""
    job = api(f"/api/episodios/{ep['id']}/gravar", {"postar": False})["job_id"]
    while time.time() - inicio < 900:
        j = api(f"/api/jobs/{job}")
        if j["status"] == "done":
            break
        if j["status"] in ("error", "canceled"):
            sys.exit(f"{visual}: {j['error']}\n{j['log']}")
        if j["stage"] != dito:
            dito = j["stage"]
            print(f"  {time.time() - inicio:5.0f} s  {j['progress']:3.0f}%  {dito}", flush=True)
        time.sleep(2)
    else:
        sys.exit(f"{visual}: passou de 15 minutos.")
    total = time.time() - inicio
    v = next(v for v in api("/api/videos") if v["id"] == api(f"/api/episodios/{ep['id']}")["video_id"])
    arq = pede(v["url"])
    if arq[4:8] != b"ftyp" or len(arq) < 300_000 or not v["duration"] or v["duration"] < 4:
        sys.exit(f"{visual}: o arquivo do vídeo não está certo ({len(arq)} bytes, {v['duration']} s).")
    m = re.search(r"desenhado em (\d+) s, com (\d+) MB", j["log"])
    return {
        "dur": v["duration"],
        "mb": len(arq) / 1e6,
        "total": total,
        "desenho": int(m[1]),
        "memoria": int(m[2]),
    }


espera_painel()
api("/api/login", {"username": "admin", "password": SENHA})
linhas = ["| Visual | Vídeo | Tempo para gravar | Só o desenho | Quadros por segundo | Memória | Arquivo |"]
linhas.append("|---|---|---|---|---|---|---|")
for nome, visual, slug, cenas in filmes():
    print(nome, slug, flush=True)
    f = grava(visual, slug, cenas)
    linhas.append(
        f"| {nome} | {f['dur']:.1f} s | {f['total']:.0f} s | {f['desenho']} s "
        f"| {f['dur'] * 30 / max(1, f['desenho']):.1f} | {f['memoria']} MB | {f['mb']:.1f} MB |"
    )
texto = f"### Gravação em 1080p ({platform.machine()}, 1,5 núcleo e 2 GB)\n\n" + "\n".join(linhas) + "\n"
print(texto)
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
        s.write(texto)
