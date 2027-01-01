"""Visual "3D com IA": cria uma imagem (ou um vídeo curto) por cena no OpenRouter e entrega para o desenho.

- cenario: a IA faz só o lugar; o seu personagem 3D, os objetos e os textos entram por cima (o mais barato e estável);
- cena: a IA desenha a cena inteira, com o seu personagem como referência; você apresenta a abertura e o fim;
- video: como "cena", e cada cena do meio ganha movimento feito por IA.

Tudo o que já foi pago fica guardado: gravar de novo o mesmo roteiro não cobra outra vez.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageOps

from ..custos import segundos_cobrados
from ..media import ffmpeg
from .roteirista import descreve_cenas

PECAS = Path(__file__).resolve().parent.parent / "static" / "estudio" / "3d"
QPS = 24  # quadros por segundo usados dos vídeos de IA
PARALELO = 3  # pedidos ao mesmo tempo (quem trabalha é o servidor da IA, não a VM)


def prepara(
    ia,
    conversa,
    cenas: list[dict],
    video: dict,
    plano: dict,
    *,
    modo: str,
    modelo_imagem: str,
    modelo_video: str,
    resolucao: str,
    guarda: Path,
    pasta: Path,
    roupa: str,
    gasto: Callable[[str, str, float, float, str], None],
    andou: Callable[[int, str], None],
    log: Callable[[str], None],
    cancelado: Callable[[], bool],
) -> None:
    """Preenche video["cenas"][i] com imagem/quadros."""
    guarda.mkdir(parents=True, exist_ok=True)
    n = len(cenas)
    com_gente = [modo != "cenario" and 0 < i < n - 1 for i in range(n)]
    textos = _descricoes(conversa, cenas, com_gente, modo, guarda, andou)
    feitas: dict[int, Path] = {}

    def uma(i: int) -> tuple[int, Path]:
        refs = _referencias(cenas[i].get("texto", ""), roupa, pasta) if com_gente[i] else []
        prompt = textos[i]["imagem"]
        nome = guarda / f"img_{_marca(modelo_imagem, prompt, [r.name for r in refs])}"
        if pronta := next((p for p in guarda.glob(nome.name + ".*")), None):
            return i, pronta
        arq, usd = ia.imagem(modelo_imagem, prompt, nome, refs or None)
        gasto("imagem", modelo_imagem, usd, 1, f"Cena {i + 1}")
        return i, arq

    with ThreadPoolExecutor(PARALELO) as fila:
        tarefas = [fila.submit(uma, i) for i in range(n)]
        try:
            for t in as_completed(tarefas):
                i, arq = t.result()
                feitas[i] = arq
                andou(
                    24 + int(14 * len(feitas) / n), f"A IA está desenhando os cenários ({len(feitas)} de {n})"
                )
                if cancelado():
                    break
        finally:
            for t in tarefas:
                t.cancel()
    if cancelado():
        return
    for i, arq in feitas.items():
        video["cenas"][i]["imagem"] = str(_enquadra(arq, pasta / f"ia_{i}.jpg", video.get("largura", 1080)))
        video["cenas"][i]["soFundo"] = com_gente[i]

    if modo != "video":
        return
    meio = [i for i in range(n) if com_gente[i]]
    for k, i in enumerate(meio):
        dur = plano["cenas"][i]["dur"]
        s = segundos_cobrados(modelo_video, dur)
        nome = (
            guarda / f"vid_{_marca(modelo_video, resolucao, s, feitas[i].name, textos[i]['movimento'])}.mp4"
        )
        if not nome.is_file():
            rotulo = f"A IA está animando a cena {k + 1} de {len(meio)}"
            andou(38 + int(9 * k / len(meio)), rotulo)
            base = _enquadra(feitas[i], pasta / f"base_{i}.jpg", 720)
            arq, usd = ia.video(
                modelo_video,
                f"{textos[i]['movimento']}. Keep the same characters and style. No text.",
                nome,
                base,
                s,
                resolucao,
                andou=lambda p, k=k, r=rotulo: andou(38 + int(9 * k / len(meio)), f"{r} ({p})"),
                cancelado=cancelado,
            )
            gasto("video", f"{modelo_video}@{resolucao}", usd, s, f"Cena {i + 1}")
            if arq is None or cancelado():
                return
        quadros = pasta / f"q_{i}"
        quadros.mkdir(parents=True, exist_ok=True)
        ffmpeg(
            "-i", str(nome), "-an", "-vf",
            f"fps={QPS},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280", "-q:v", "3", str(quadros / "%04d.jpg"),
        )  # fmt: skip
        total = len(list(quadros.glob("*.jpg")))
        if total:
            video["cenas"][i]["quadrosIA"] = {"pasta": str(quadros), "n": total, "qps": QPS}
        log(f"Cena {i + 1}: {total} quadros de vídeo da IA")


def _marca(*partes) -> str:
    return hashlib.sha1(json.dumps(partes, sort_keys=True).encode()).hexdigest()[:14]


def _descricoes(conversa, cenas, com_gente, modo, guarda: Path, andou) -> list[dict]:
    """As descrições ficam guardadas junto com as imagens, para uma nova gravação reaproveitar tudo."""
    arq = guarda / f"cenas_{_marca([[c.get('fundo'), c.get('texto')] for c in cenas], modo)}.json"
    if arq.is_file():
        return json.loads(arq.read_text("utf-8"))
    andou(22, "Descrevendo as cenas para a IA")
    textos, _, _ = descreve_cenas(conversa, cenas, com_gente)
    arq.write_text(json.dumps(textos, ensure_ascii=False), "utf-8")
    return textos


def _referencias(texto: str, roupa: str, pasta: Path) -> list[Path]:
    """As fotos dos personagens da cena (o seu e até dois do elenco), em fundo claro."""
    nomes = re.findall(r"[=<>^_*~|%]([a-z_][a-z0-9_]*)", " ".join(re.findall(r"\[([^\]]*)\]", texto)))
    fotos: list[Path] = []
    if "david" in nomes:
        for r in (roupa, "terno"):
            p = PECAS / "david" / f"ref_{r}.jpg"
            if p.is_file():
                fotos.append(p)
                break
    for nome in dict.fromkeys(nomes):
        p = PECAS / "elenco" / f"{nome}.parado.webp"
        if nome != "david" and p.is_file() and len(fotos) < 3:
            saida = pasta / f"ref_{nome}.jpg"
            if not saida.is_file():
                im = Image.open(p).convert("RGBA")
                tela = Image.new("RGBA", (max(im.width, im.height) + 80,) * 2, "#EDEBF7")
                tela.alpha_composite(im, ((tela.width - im.width) // 2, tela.height - im.height - 40))
                tela.convert("RGB").save(saida, quality=90)
            fotos.append(saida)
    return fotos


def _enquadra(arq: Path, saida: Path, largura: int) -> Path:
    """Corta a imagem em 9:16 no tamanho certo, com uma sobra para o movimento da câmera."""
    l = round(largura * 1.12)  # noqa: E741
    with Image.open(arq) as im:
        ImageOps.fit(im.convert("RGB"), (l, round(l * 16 / 9)), Image.LANCZOS).save(saida, quality=92)
    return saida
