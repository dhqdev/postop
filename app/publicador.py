"""Leva o vídeo pronto até o TikTok, pelo caminho que você escolheu em Configurações.

- rascunho: API oficial, o vídeo chega no app do TikTok e você toca em publicar;
- direto: API oficial, posta sozinho (público só depois que o TikTok audita o seu app);
- upload_post: serviço de terceiros (pago), posta sozinho em público;
- nao: só guarda o vídeo no painel.
"""

from __future__ import annotations

import time
from pathlib import Path

import httpx
from sqlalchemy.orm import Session

from . import settings_store as st
from .db import Job, Video

UPLOAD_POST = "https://api.upload-post.com/api"
CAMINHOS = ("rascunho", "direto", "upload_post", "nao")
MODO_API = {"rascunho": "inbox", "direto": "direct", "upload_post": "upload_post"}


class PublicaErro(RuntimeError):
    pass


def caminho(escolha: str = "") -> str:
    escolha = escolha or st.get("publisher") or "rascunho"
    return escolha if escolha in CAMINHOS else "rascunho"


def pronto_para(escolha: str) -> str:
    """Vazio se dá para postar por esse caminho; senão, o que está faltando."""
    if escolha == "nao":
        return ""
    if escolha == "upload_post":
        if not st.get("upload_post_key") or not st.get("upload_post_user"):
            return "Preencha a chave e o nome do perfil do Upload-Post na aba TikTok."
        return ""
    if not st.get("tiktok_access_token"):
        return "Conecte a sua conta na aba TikTok."
    return ""


def texto_do_post(v: Video) -> str:
    return "\n\n".join(x for x in (v.caption or v.title, v.hashtags) if x).strip()


def enfileira(s: Session, v: Video, escolha: str = "", episode_id: int | None = None) -> Job | None:
    """Cria o trabalho de postagem. None quando a escolha é não postar."""
    escolha = caminho(escolha)
    if escolha == "nao":
        return None
    meta = v.meta or {}
    job = Job(
        kind="tiktok_post",
        title=f"Postar: {v.title or f'vídeo #{v.id}'}"[:300],
        params={
            "video_id": v.id,
            "episode_id": episode_id,
            "mode": MODO_API[escolha],
            "privacy": "PUBLIC_TO_EVERYONE"
            if escolha == "upload_post"
            else st.get("tiktok_default_privacy", s),
            # divulgar um produto seu precisa do selo "Conteúdo promocional"
            "brand_organic": bool(meta.get("produto_id")),
        },
    )
    s.add(job)
    v.tiktok_status, v.tiktok_error = "queued", ""
    s.flush()
    return job


# ------------------------------------------------------------------ Upload-Post
def _erro(r: httpx.Response, o_que: str) -> None:
    if r.status_code < 400:
        return
    try:
        corpo = r.json()
        msg = corpo.get("message") or corpo.get("error") or corpo.get("detail") or str(corpo)[:300]
    except ValueError:
        msg = r.text[:300]
    if r.status_code in (401, 403):
        msg = f"a chave foi recusada ({msg}). Confira a chave e o plano no site do Upload-Post"
    raise PublicaErro(f"{o_que}: {msg}")


def upload_post(
    video: Path,
    titulo: str,
    *,
    chave_unica: str,
    privacidade: str = "PUBLIC_TO_EVERYONE",
    capa_ms: int = 1000,
    ia: bool = True,
    marca_propria: bool = False,
    parceria_paga: bool = False,
    sem_comentario: bool = False,
    sem_dueto: bool = False,
    sem_costura: bool = False,
    client: httpx.Client | None = None,
) -> str:
    """Envia o vídeo. Devolve o request_id para acompanhar."""
    chave, perfil = st.get("upload_post_key"), st.get("upload_post_user")
    if not chave or not perfil:
        raise PublicaErro("Preencha a chave e o nome do perfil do Upload-Post na aba TikTok.")
    dados = {
        "user": perfil,
        "platform[]": "tiktok",
        "title": titulo[:2200],
        "async_upload": "true",
        "post_mode": "DIRECT_POST",
        "privacy_level": privacidade,
        "cover_timestamp": str(max(0, int(capa_ms))),
        "is_aigc": _sim(ia),
        "brand_organic_toggle": _sim(marca_propria),
        "brand_content_toggle": _sim(parceria_paga),
        "disable_comment": _sim(sem_comentario),
        "disable_duet": _sim(sem_dueto),
        "disable_stitch": _sim(sem_costura),
    }
    c = client or httpx.Client(timeout=httpx.Timeout(60, write=900, read=300))
    try:
        with video.open("rb") as fh:
            r = c.post(
                f"{UPLOAD_POST}/upload",
                # a mesma chave em até 24 h não posta duas vezes
                headers={"Authorization": f"Apikey {chave}", "Idempotency-Key": chave_unica},
                data=dados,
                files={"video": (video.name, fh, "video/mp4")},
            )
        _erro(r, "Upload-Post")
        corpo = r.json()
    except httpx.HTTPError as exc:
        raise PublicaErro(f"Upload-Post: sem resposta ({exc.__class__.__name__}).") from exc
    finally:
        if client is None:
            c.close()
    pedido = corpo.get("request_id") or corpo.get("job_id")
    if corpo.get("success") is False or not pedido:
        raise PublicaErro(
            f"Upload-Post: {corpo.get('message') or corpo.get('error') or 'o envio não foi aceito'}"
        )
    return str(pedido)


def _sim(v: bool) -> str:
    return "true" if v else "false"


def acompanha_upload_post(
    pedido: str,
    cancelado=lambda: False,
    tentativas: int = 60,
    intervalo: float = 10.0,
    client: httpx.Client | None = None,
) -> dict:
    """Espera a confirmação. Devolve {ok, url, bruto}; ok=None quando ainda não confirmou."""
    c = client or httpx.Client(timeout=30)
    bruto: dict = {}
    try:
        for _ in range(tentativas):
            time.sleep(intervalo)
            if cancelado():
                break
            try:
                r = c.get(
                    f"{UPLOAD_POST}/uploadposts/status",
                    params={"request_id": pedido},
                    headers={"Authorization": f"Apikey {st.get('upload_post_key')}"},
                )
            except httpx.HTTPError:
                continue
            if r.status_code >= 500:
                continue
            _erro(r, "Upload-Post")
            bruto = r.json()
            res = _do_tiktok(bruto)
            if res.get("success") is True:
                return {"ok": True, "url": res.get("post_url") or res.get("url") or "", "bruto": bruto}
            if res.get("success") is False:
                raise PublicaErro(
                    f"O TikTok recusou o post: {res.get('error_message') or res.get('error') or res.get('message') or 'sem motivo'}"
                )
            if str(bruto.get("status") or "").lower() in ("completed", "finished", "done"):
                return {"ok": True, "url": "", "bruto": bruto}
        return {"ok": None, "url": "", "bruto": bruto}
    finally:
        if client is None:
            c.close()


def _do_tiktok(corpo: dict) -> dict:
    """O resultado do TikTok dentro da resposta (lista ou dicionário por rede)."""
    r = corpo.get("results")
    if isinstance(r, dict):
        return r.get("tiktok") or {}
    for item in r if isinstance(r, list) else []:
        if isinstance(item, dict) and str(item.get("platform") or "tiktok").lower() == "tiktok":
            return item
    return {}
