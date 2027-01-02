"""Visual "Arte com IA": cria uma ilustração (ou um vídeo curto) por cena no OpenRouter e entrega para o desenho.

- cenario: a IA pinta só o lugar; o seu boneco, os objetos e os textos entram por cima (o mais barato e estável);
- cena: a IA desenha a cena inteira, com o seu personagem como referência; você apresenta a abertura e o fim;
- video: como "cena", e cada cena do meio ganha movimento feito por IA.

Tudo o que já foi pago fica guardado: gravar de novo o mesmo roteiro não cobra outra vez.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageOps

from ..custos import segundos_cobrados
from ..media import ffmpeg
from . import filme
from .roteirista import ARTE_PADRAO, ARTES, _em_cena, descreve_cenas
from .roteiro import nomes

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
    personagem: dict,
    arte: str,
    gasto: Callable[[str, str, float, float, str], None],
    andou: Callable[[int, str], None],
    log: Callable[[str], None],
    cancelado: Callable[[], bool],
) -> None:
    """Preenche video["cenas"][i] com imagem/quadros."""
    guarda.mkdir(parents=True, exist_ok=True)
    n = len(cenas)
    arte = arte if arte in ARTES else ARTE_PADRAO
    com_gente = [modo != "cenario" and 0 < i < n - 1 for i in range(n)]
    textos = _descricoes(conversa, cenas, com_gente, modo, arte, guarda, andou)
    fotos = _retratos([c for c, g in zip(cenas, com_gente, strict=True) if g], personagem, pasta)
    feitas: dict[int, Path] = {}

    def uma(i: int) -> tuple[int, Path]:
        quem = [q for q in _quem(cenas[i]) if q in fotos][:3] if com_gente[i] else []
        refs = [fotos[q] for q in quem]
        prompt = textos[i]["imagem"]
        # quem mudou de roupa precisa de outra imagem; o resto é reaproveitado
        boneco = personagem.get("receita", "") if "david" in quem else ""
        nome = guarda / f"img_{_marca(modelo_imagem, prompt, quem, boneco)}"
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


def _descricoes(conversa, cenas, com_gente, modo, arte, guarda: Path, andou) -> list[dict]:
    """As descrições ficam guardadas junto com as imagens, para uma nova gravação reaproveitar tudo."""
    arq = guarda / f"cenas_{_marca([[c.get('fundo'), c.get('texto')] for c in cenas], modo, arte)}.json"
    if arq.is_file():
        return json.loads(arq.read_text("utf-8"))
    andou(22, "Descrevendo as cenas para a IA")
    textos, _, _ = descreve_cenas(conversa, cenas, com_gente, arte)
    arq.write_text(json.dumps(textos, ensure_ascii=False), "utf-8")
    return textos


def _quem(cena: dict) -> list[str]:
    """Quem aparece na cena, com você primeiro."""
    gente = set(nomes("gente"))
    return sorted((n for n in _em_cena(cena.get("texto", "")) if n in gente), key=lambda n: n != "david")


def _retratos(cenas: list[dict], personagem: dict, pasta: Path) -> dict[str, Path]:
    """Uma foto de cada pessoa (você e o elenco) em fundo liso, para a IA desenhar sempre as mesmas."""
    elenco = list(dict.fromkeys(q for c in cenas for q in _quem(c)))[:16]
    if not elenco:
        return {}
    pedido = {"look": "ia", "largura": 720, "personagem": personagem, "cenas": [], "nomes": elenco}
    feitos = filme.chama("retratos", pedido, pasta, str(pasta)).get("feitos") or {}
    return {k: Path(v) for k, v in feitos.items()}


def _enquadra(arq: Path, saida: Path, largura: int) -> Path:
    """Corta a imagem em 9:16 no tamanho certo, com uma sobra para o movimento da câmera."""
    l = round(largura * 1.12)  # noqa: E741
    with Image.open(arq) as im:
        ImageOps.fit(im.convert("RGB"), (l, round(l * 16 / 9)), Image.LANCZOS).save(saida, quality=92)
    return saida
