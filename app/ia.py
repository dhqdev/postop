"""Imagens e vídeos com IA pelo OpenRouter (usado só no visual "Arte com IA").

Formato das chamadas conferido no SDK oficial `@openrouter/sdk` (dez/2026):
- POST /images            -> {data: [{b64_json, media_type}], usage: {cost}}
- GET  /images/models     -> {data: [...]}, e /images/models/{id}/endpoints traz o preço por imagem
- POST /videos            -> {id, status, polling_url}; GET /videos/{id} até "completed"; GET /videos/{id}/content
- GET  /videos/models     -> {data: [{pricing_skus, supported_durations, ...}]}
"""

from __future__ import annotations

import base64
import binascii
import time
from collections.abc import Callable
from pathlib import Path

import httpx

from .openrouter import BASE_URL, OpenRouterError, _cost, _headers, _raise_for

ESPERA_VIDEO = 6.0  # segundos entre consultas
LIMITE_VIDEO = 15 * 60  # desiste de um vídeo depois disso
FINAIS = {"failed", "cancelled", "canceled", "expired"}
TIPOS = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


class IAErro(OpenRouterError):
    pass


def foto_em_texto(arq: Path) -> str:
    """Imagem local como data URL, para mandar de referência."""
    tipo = TIPOS.get(arq.suffix.lower(), "image/png")
    return f"data:{tipo};base64,{base64.b64encode(arq.read_bytes()).decode()}"


class IA:
    def __init__(self, api_key: str, client: httpx.Client | None = None):
        self.api_key = api_key
        self.client = client or httpx.Client(timeout=httpx.Timeout(240, connect=20))

    # ---------------------------------------------------------------- imagem
    def imagem(
        self,
        modelo: str,
        prompt: str,
        destino: Path,
        referencias: list[Path] | None = None,
        aspecto: str = "9:16",
        resolucao: str = "1K",
        semente: int | None = None,
    ) -> tuple[Path, float]:
        """Cria uma imagem e grava em `destino` (a extensão segue o que veio). Devolve (arquivo, US$)."""
        pedido: dict = {
            "model": modelo,
            "prompt": prompt,
            "aspect_ratio": aspecto,
            "resolution": resolucao,
            "n": 1,
            "output_format": "jpeg",
        }
        if semente is not None:
            pedido["seed"] = semente
        if referencias:
            pedido["input_references"] = [
                {"type": "image_url", "image_url": {"url": foto_em_texto(r)}} for r in referencias
            ]
        corpo = self._pede_imagem(modelo, pedido)
        dados = (corpo.get("data") or [{}])[0]
        bruto = self._bytes(dados)
        tipo = dados.get("media_type") or _tipo(bruto)
        ext = {"image/png": ".png", "image/webp": ".webp"}.get(tipo, ".jpg")
        saida = destino.with_suffix(ext)
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_bytes(bruto)
        return saida, _cost(corpo)

    def _pede_imagem(self, modelo: str, pedido: dict) -> dict:
        """Alguns modelos não aceitam todos os ajustes: tira os opcionais, um grupo por vez, antes de desistir."""
        for tirar in ((), ("output_format", "seed"), ("resolution",)):
            for k in tirar:
                pedido.pop(k, None)
            r = self.client.post(f"{BASE_URL}/images", headers=_headers(self.api_key), json=pedido)
            if r.status_code not in (400, 422):
                break
        _raise_for(r, f"Imagem ({modelo})")
        corpo = r.json()
        if corpo.get("error") or not corpo.get("data"):
            raise IAErro(f"Imagem ({modelo}): {corpo.get('error') or 'resposta sem imagem'}")
        return corpo

    def _bytes(self, dados: dict) -> bytes:
        if dados.get("b64_json"):
            try:
                return base64.b64decode(dados["b64_json"].split(",")[-1])
            except (binascii.Error, ValueError) as exc:
                raise IAErro("A imagem chegou corrompida.") from exc
        if dados.get("url"):
            r = self.client.get(dados["url"])
            _raise_for(r, "Baixar imagem")
            return r.content
        raise IAErro("A resposta veio sem imagem.")

    # ---------------------------------------------------------------- vídeo
    def video(
        self,
        modelo: str,
        prompt: str,
        destino: Path,
        primeira: Path | None,
        duracao: int = 6,
        resolucao: str = "720p",
        andou: Callable[[str], None] = lambda *_: None,
        cancelado: Callable[[], bool] = lambda: False,
    ) -> tuple[Path | None, float]:
        """Anima a imagem `primeira`. Sem áudio: a narração e a trilha são nossas. Devolve (arquivo, US$)."""
        pedido: dict = {
            "model": modelo,
            "prompt": prompt,
            "duration": duracao,
            "resolution": resolucao,
            "aspect_ratio": "9:16",
            "generate_audio": False,
        }
        if primeira:
            pedido["frame_images"] = [
                {
                    "type": "image_url",
                    "image_url": {"url": foto_em_texto(primeira)},
                    "frame_type": "first_frame",
                }
            ]
        r = self.client.post(f"{BASE_URL}/videos", headers=_headers(self.api_key), json=pedido)
        _raise_for(r, f"Vídeo ({modelo})")
        tarefa = r.json()
        chave, inicio = tarefa.get("id"), time.monotonic()
        if not chave:
            raise IAErro(f"Vídeo ({modelo}): {tarefa.get('error') or 'o pedido não foi aceito'}")
        while tarefa.get("status") != "completed":
            if tarefa.get("status") in FINAIS:
                raise IAErro(
                    f"Vídeo ({modelo}): {tarefa.get('error') or tarefa.get('status_detail') or tarefa['status']}"
                )
            if time.monotonic() - inicio > LIMITE_VIDEO:
                raise IAErro(f"Vídeo ({modelo}): passou de {LIMITE_VIDEO // 60} minutos e não ficou pronto.")
            if cancelado():
                return None, _cost(tarefa)
            andou(f"{int(tarefa.get('progress') or 0)}%")
            time.sleep(ESPERA_VIDEO)
            r = self.client.get(f"{BASE_URL}/videos/{chave}", headers=_headers(self.api_key))
            if r.status_code >= 500:
                continue  # instabilidade de rede do outro lado: pergunta de novo
            _raise_for(r, f"Vídeo ({modelo})")
            tarefa = r.json()
        r = self.client.get(
            f"{BASE_URL}/videos/{chave}/content", headers=_headers(self.api_key), follow_redirects=True
        )
        _raise_for(r, "Baixar vídeo")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(r.content)
        return destino, _cost(tarefa)

    # ---------------------------------------------------------------- preços
    def _lista(self, caminho: str) -> list[dict]:
        r = self.client.get(f"{BASE_URL}{caminho}", headers=_headers(self.api_key))
        _raise_for(r, "Consultar preços")
        dados = r.json().get("data", [])
        return dados if isinstance(dados, list) else [dados]

    def modelos_imagem(self) -> list[dict]:
        return self._lista("/images/models")

    def modelos_video(self) -> list[dict]:
        return self._lista("/videos/models")

    def preco_imagem(self, modelo: str) -> float | None:
        """US$ por imagem 9:16 de ~1 megapixel (o menor preço entre os fornecedores)."""
        achados = []
        for grupo in self._lista(f"/images/models/{modelo}/endpoints"):
            for e in grupo.get("endpoints") or [grupo]:
                total = 0.0
                for p in e.get("pricing") or []:
                    try:
                        v = float(p.get("cost_usd") or 0)
                    except (TypeError, ValueError):
                        continue
                    if (
                        p.get("billable") == "output_image"
                        and p.get("unit") in ("image", "request", "megapixel")
                        and not p.get("variant")
                    ):
                        total += v
                if total > 0:
                    achados.append(total)
        return min(achados) if achados else None


def _tipo(b: bytes) -> str:
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "image/webp"
    return "image/jpeg"
