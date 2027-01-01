"""Falhas de rede com nome: quem não respondeu e o que fazer."""

from __future__ import annotations

import httpx

QUEM = {
    "tiktokapis.com": "O TikTok",
    "tiktok.com": "O TikTok",
    "openrouter.ai": "O OpenRouter",
    "upload-post.com": "O Upload-Post",
}


def explica(exc: BaseException) -> str:
    """Texto para mostrar no painel. O que não é falha de rede sai como veio."""
    if not isinstance(exc, httpx.HTTPError):
        return str(exc)
    try:
        host = exc.request.url.host
    except RuntimeError:  # a falha veio antes de existir um pedido
        host = ""
    quem = next((n for d, n in QUEM.items() if host == d or host.endswith("." + d)), host or "O serviço")
    if isinstance(exc, httpx.TimeoutException):
        return f"{quem} demorou demais para responder. Tente de novo em alguns minutos."
    return f"{quem} não respondeu. Pode ser instabilidade dele ou a internet da VM. Tente de novo em alguns minutos."
