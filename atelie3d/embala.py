"""Junta as fotos do ateliê num pacote leve para o palco: WebP + um mapa com o lugar de cada peça.

python embala.py <pasta_das_fotos> <pasta_3d_do_estudio> [--pintura]

--pintura: grava também a versão "pintada" (pinceladas), usada no estilo Cinema.
Pode rodar de novo quando chegarem fotos novas: só refaz o que mudou.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

QUALIDADE = {"david": 88, "remendo": 90, "pecas": 86, "elenco": 86, "cenarios": 82}


def penuge(im: Image.Image, borda: int) -> Image.Image:
    """Some com a borda reta do remendo (olhos, boca), para ele se misturar na foto de baixo."""
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    x = np.minimum(np.arange(w), np.arange(w)[::-1]) / borda
    y = np.minimum(np.arange(h), np.arange(h)[::-1]) / borda
    k = np.clip(np.minimum(x[None, :], y[:, None]), 0, 1)
    a[..., 3] *= k * k * (3 - 2 * k)
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


def _caixa(a: np.ndarray, r: int) -> np.ndarray:
    """Média numa janela (2r+1), por soma acumulada."""
    p = np.pad(a, ((r + 1, r), (r + 1, r), (0, 0)), mode="edge").cumsum(0).cumsum(1)
    n = 2 * r + 1
    return (p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]) / (n * n)


def pinta(im: Image.Image, r: int = 5) -> Image.Image:
    """Pinceladas: cada ponto assume a cor da vizinhança mais lisa em volta (filtro de Kuwahara)."""
    a = np.asarray(im.convert("RGBA"), np.float32) / 255
    alfa = a[..., 3:4]
    p = np.concatenate([a[..., :3] * alfa, alfa], axis=2).astype(np.float64)
    soma = np.zeros_like(p)
    peso = np.zeros(p.shape[:2] + (1,))
    q = r // 2 + 1
    media, media2 = _caixa(p, q), _caixa(p**2, q)
    var = (media2 - media**2)[..., :3].sum(2, keepdims=True).clip(1e-7)
    for ang in range(8):
        dy, dx = round(np.sin(ang * np.pi / 4) * q * 1.2), round(np.cos(ang * np.pi / 4) * q * 1.2)
        m = np.roll(media, (dy, dx), (0, 1))
        v = np.roll(var, (dy, dx), (0, 1))
        w = 1 / (1e-5 + v) ** 2
        soma += m * w
        peso += w
    c = soma / peso
    # um pouco de textura de pincel, sem perder o desenho
    luz = c[..., :3].mean(2, keepdims=True)
    det = p[..., :3] - _caixa(p, 1)[..., :3]
    c[..., :3] = c[..., :3] + det * 0.35 + (luz - _caixa(np.repeat(luz, 1, 2), 3)) * 0.5
    al = np.minimum(c[..., 3:4], 1).clip(0, 1)
    rgb = np.where(al > 1e-3, c[..., :3] / np.maximum(al, 1e-3), 0).clip(0, 1)
    al = np.where(alfa < 0.02, np.minimum(al, alfa * 2), al)
    return Image.fromarray((np.concatenate([rgb, al], 2) * 255).round().astype(np.uint8), "RGBA")


def trabalha(t):
    origem, destino, esc, tipo, borda, r = t
    destino = Path(destino)
    if destino.is_file() and destino.stat().st_mtime > Path(origem).stat().st_mtime:
        return
    im = Image.open(origem).convert("RGBA")
    if r:
        im = pinta(im, r)
    if esc != 1:
        im = im.resize((max(1, round(im.width * esc)), max(1, round(im.height * esc))), Image.LANCZOS)
    if borda:
        im = penuge(im, borda)
    destino.parent.mkdir(parents=True, exist_ok=True)
    if tipo == "cenarios":
        im = im.convert("RGB")
    im.save(destino, "WEBP", quality=QUALIDADE[tipo], method=6, alpha_quality=92)


def le(p):
    return json.loads(Path(p).read_text())


def main():
    fotos, saida = Path(sys.argv[1]), Path(sys.argv[2])
    pintura = "--pintura" in sys.argv
    T, mapa = [], {}
    r2 = lambda v: [round(x, 1) for x in v]  # noqa: E731

    def poe(origem, nome, esc, tipo, borda=0, r=0):
        T.append((str(origem), str(saida / f"{nome}.webp"), esc, tipo, borda, 0))
        if pintura:
            T.append((str(origem), str(saida / "pintura" / f"{nome}.webp"), esc, tipo, borda, r or 4))

    # apresentador
    d = fotos / "david"
    if (d / "base.json").is_file():
        b, c = le(d / "base.json"), le(d / "cabeca_base.json")
        m = {
            "pe": r2(b["pe"]), "pescoco": r2(b["pescoco"]), "topo": r2(b["topo"]), "pxu": b["pxu"],
            "cab": {"pescoco": r2(c["pescoco"]), "pxu": c["pxu"], "giros": c["giros"]}, "corpo": {}, "cabeca": {}, "boca": {}, "olhos": {},
        }  # fmt: skip
        for p in sorted(d.glob("*.png")):
            j = d / f"{p.stem}.json"
            if not j.is_file():
                continue
            q, (tipo, _, resto) = le(j), p.stem.partition("_")
            lugar = [q["x"], q["y"], q["w"], q["h"], *(r2(q["mao"]) if "mao" in q else [])]
            if tipo in ("cabeca", "boca", "olhos"):
                m[tipo][resto] = lugar
                poe(p, f"david/{p.stem}", 1, "remendo" if tipo != "cabeca" else "david", 0 if tipo == "cabeca" else 9)
            else:
                m["corpo"][p.stem] = lugar
                poe(p, f"david/{p.stem}", 1, "david")
        mapa["david"] = m
    # objetos
    d = fotos / "pecas"
    if d.is_dir():
        mapa["pecas"] = {}
        for p in sorted(d.glob("*.png")):
            if not (d / f"{p.stem}.json").is_file():
                continue
            q, esc = le(d / f"{p.stem}.json"), 0.72
            mapa["pecas"][p.stem] = [
                round(q["w"] * esc), round(q["h"] * esc), *r2([(q["pe"][0] - q["x"]) * esc, (q["pe"][1] - q["y"]) * esc]), round(q["pxu"] * esc, 2),
            ]  # fmt: skip
            poe(p, f"pecas/{p.stem}", esc, "pecas", r=3)
    # elenco
    d = fotos / "elenco"
    if d.is_dir():
        mapa["elenco"] = {}
        for bj in sorted(d.glob("*.base.json")):
            nome, b = bj.name.split(".")[0], le(bj)
            e = {"pe": r2(b["pe"]), "pxu": b["pxu"], "esc": b.get("esc", 1), "topo": b.get("topo", 2.2), "ficha": b.get("ficha", []), **{k: b[k] for k in ("mao", "tem") if b.get(k)}, "poses": {}, "caras": {}}
            for p in sorted(d.glob(f"{nome}.*.png")):
                _, pose, *cara = p.stem.split(".")
                q = le(d / f"{p.stem}.json")
                e["caras" if cara else "poses"][".".join([pose, *cara])] = [q["x"], q["y"], q["w"], q["h"]]
                poe(p, f"elenco/{p.stem}", 1, "remendo" if cara else "elenco", 7 if cara else 0, 3)
            if e["poses"]:
                mapa["elenco"][nome] = e
    # cenários
    d = fotos / "cenarios"
    if d.is_dir():
        mapa["cenarios"] = {}
        for p in sorted(d.glob("*.png")):
            with Image.open(p) as im:
                mapa["cenarios"][p.stem] = [im.width, im.height]
            poe(p, f"cenarios/{p.stem}", 1, "cenarios", r=6)
    saida.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(trabalha, T, chunksize=4))
    (saida / "mapa.json").write_text(json.dumps(mapa, separators=(",", ":")))
    tam = sum(f.stat().st_size for f in saida.rglob("*.webp"))
    print({k: len(v) for k, v in mapa.items()}, f"{len(T)} imagens, {tam / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
