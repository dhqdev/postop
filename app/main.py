"""API + painel web do PostOp: a fábrica de vídeos do canal Código da Fé."""

from __future__ import annotations

import logging
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import quote

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import auth, canal_api, custos, migra, piloto, publicador, rede, saldo, tiktok
from . import settings_store as st
from .config import config
from .db import Episode, Job, Video, get_db, init_db, iso
from .openrouter import OpenRouter, OpenRouterError, summarize_models

STATIC = Path(__file__).parent / "static"
log = logging.getLogger("postop")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    for d in (config.media_dir, config.work_dir, config.models_dir, config.data_dir / "musicas"):
        d.mkdir(parents=True, exist_ok=True)
    init_db()
    migra.roda()
    for warning in config.insecure_defaults():
        log.warning("ATENÇÃO: %s", warning)
    yield


app = FastAPI(title="PostOp", version=config.version, lifespan=lifespan, docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
app.include_router(canal_api.router)

User = Depends(auth.require_user)


# ------------------------------------------------------------------ páginas
@app.get("/", include_in_schema=False)
def index() -> Response:
    # ?v=versão nos arquivos estáticos: depois de atualizar, o navegador baixa o painel novo
    html = (STATIC / "index.html").read_text(encoding="utf-8").replace("{{v}}", quote(config.version))
    return Response(html, media_type="text/html", headers={"Cache-Control": "no-cache"})


@app.get("/termos", include_in_schema=False)
def terms() -> FileResponse:
    return FileResponse(STATIC / "termos.html")


@app.get("/privacidade", include_in_schema=False)
def privacy() -> FileResponse:
    return FileResponse(STATIC / "privacidade.html")


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "version": config.version}


# -------------------------------------------------------------------- login
class LoginIn(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def login(data: LoginIn, request: Request) -> JSONResponse:
    ip = auth.client_ip(request)
    if auth.too_many_failures(ip):
        raise HTTPException(429, "Muitas tentativas. Aguarde 10 minutos.")
    if not auth.check_credentials(data.username, data.password):
        auth.register_failure(ip)
        raise HTTPException(401, "Usuário ou senha inválidos")
    resp = JSONResponse({"ok": True, "user": data.username})
    resp.set_cookie(
        auth.COOKIE_NAME,
        auth.make_token(data.username),
        httponly=True,
        samesite="lax",
        secure=auth.cookie_secure(),
        max_age=config.session_days * 86400,
    )
    return resp


@app.post("/api/logout")
def logout() -> JSONResponse:
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(auth.COOKIE_NAME)
    return resp


@app.get("/api/me")
def me(user: str = User) -> dict:
    return {"user": user, "version": config.version, "public_url": config.public_url}


# ----------------------------------------------------------- configurações
class SettingsIn(BaseModel):
    values: dict[str, str] = Field(default_factory=dict)
    clear: list[str] = Field(default_factory=list)


@app.get("/api/settings")
def get_settings(_: str = User) -> dict:
    return {"fields": st.public_view(), "tiktok": tiktok.status()}


@app.put("/api/settings")
def put_settings(data: SettingsIn, _: str = User) -> dict:
    values: dict[str, str] = {}
    for key, value in data.values.items():
        f = st.FIELD_MAP.get(key)
        if f is None:
            continue
        value = (value or "").strip() if f.kind != "textarea" else (value or "")
        if f.secret and not value:
            continue  # campo secreto vazio = manter o valor atual
        values[key] = value
    for key in data.clear:
        if key in st.FIELD_MAP:
            values[key] = ""
    st.set_many(values)
    return get_settings(_)


@app.post("/api/openrouter/test")
def openrouter_test(db: Session = Depends(get_db), _: str = User) -> dict:
    """A chave funciona? Aproveita e traz o saldo e o que ela já gastou."""
    if not st.get("openrouter_api_key", db):
        raise HTTPException(400, "Coloque e salve a chave do OpenRouter primeiro.")
    if erro := saldo.consulta(agora_mesmo=True).get("erro"):
        raise HTTPException(400, erro)
    return {"ok": True, **saldo.mostra(db)}


@app.get("/api/openrouter/models")
def openrouter_models(_: str = User) -> dict:
    client = OpenRouter(st.get("openrouter_api_key"), timeout=60)
    try:
        return summarize_models(client.list_models())
    except OpenRouterError as exc:
        raise HTTPException(400, str(exc)) from exc


# --------------------------------------------------------------------- jobs
def job_dict(j: Job, with_log: bool = False) -> dict:
    d = {
        "id": j.id,
        "kind": j.kind,
        "status": j.status,
        "title": j.title,
        "stage": j.stage,
        "progress": j.progress,
        "params": {k: v for k, v in (j.params or {}).items() if not k.startswith("_")},
        "result": j.result,
        "error": j.error,
        "cost_usd": round(j.cost_usd or 0, 4),
        "cost_brl": round(custos.reais(j.cost_usd or 0), 4),
        "created_at": iso(j.created_at),
        "finished_at": iso(j.finished_at),
    }
    if with_log:
        d["log"] = j.log
    return d


def _enqueue(db: Session, kind: str, title: str, params: dict) -> dict:
    job = Job(kind=kind, title=title[:300], params=params)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job_dict(job)


@app.get("/api/jobs")
def list_jobs(limit: int = 50, kind: str = "", db: Session = Depends(get_db), _: str = User) -> list[dict]:
    stmt = select(Job).order_by(Job.id.desc()).limit(min(limit, 200))
    if kind:
        stmt = stmt.where(Job.kind == kind)
    return [job_dict(j) for j in db.execute(stmt).scalars()]


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    j = db.get(Job, job_id)
    if j is None:
        raise HTTPException(404, "Job não encontrado")
    return job_dict(j, with_log=True)


def _episode_of(db: Session, j: Job) -> Episode | None:
    eid = (j.params or {}).get("episode_id")
    return db.get(Episode, int(eid)) if eid else None


@app.post("/api/jobs/{job_id}/cancel")
def cancel_job(job_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    j = db.get(Job, job_id)
    if j is None:
        raise HTTPException(404, "Job não encontrado")
    if j.status in ("queued", "running"):
        if j.status == "queued":  # ainda não começou: devolve o vídeo para edição
            e = _episode_of(db, j)
            if e is not None:
                e.status = "roteiro" if j.kind == "canal" else "pronto"
        j.stage = "Cancelando..." if j.status == "running" else "Cancelado"
        j.status = "canceled"
        db.commit()
    return job_dict(j)


@app.post("/api/jobs/{job_id}/retry")
def retry_job(job_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    j = db.get(Job, job_id)
    if j is None:
        raise HTTPException(404, "Job não encontrado")
    params = {k: v for k, v in (j.params or {}).items() if not k.startswith("_")}
    if j.kind == "canal":
        e = _episode_of(db, j)
        if e is None:
            raise HTTPException(400, "Este vídeo foi apagado do painel")
        novo = piloto.grava(db, e)
        db.commit()
        return job_dict(novo)
    if j.kind in ("radar", "narracao"):
        return _enqueue(db, j.kind, j.title, params)
    if j.kind != "tiktok_post":
        raise HTTPException(400, "Este tipo de vídeo era do PostOp antigo e foi aposentado")
    if params.get("video_id"):
        v = db.get(Video, int(params["video_id"]))
        if v is not None:
            v.tiktok_status, v.tiktok_error = "queued", ""
    return _enqueue(db, j.kind, j.title, params)


@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    j = db.get(Job, job_id)
    if j is None:
        raise HTTPException(404, "Job não encontrado")
    if j.status == "running":
        raise HTTPException(400, "Cancele o job antes de apagar")
    db.delete(j)
    db.commit()
    return {"ok": True}


# ------------------------------------------------------------------ vídeos
def video_dict(v: Video, gasto: dict | None = None) -> dict:
    return {
        "gasto": gasto or {"usd": 0.0, "brl": 0.0, "itens": []},
        "id": v.id,
        "job_id": v.job_id,
        "kind": v.kind,
        "title": v.title,
        "caption": v.caption,
        "hashtags": v.hashtags,
        "duration": round(v.duration, 1),
        "score": v.score,
        "url": f"/media/{v.file_path}",
        "thumb": f"/media/{v.thumb_path}" if v.thumb_path else "",
        "meta": v.meta,
        "tiktok_status": v.tiktok_status,
        "tiktok_error": v.tiktok_error,
        "tiktok_publish_id": v.tiktok_publish_id,
        "created_at": iso(v.created_at),
    }


def videos_com_custo(db: Session, videos: list[Video]) -> list[dict]:
    contas = custos.por_video(db, videos)
    return [video_dict(v, contas.get(v.id)) for v in videos]


@app.get("/api/videos")
def list_videos(
    limit: int = 100, job_id: int | None = None, db: Session = Depends(get_db), _: str = User
) -> list[dict]:
    stmt = select(Video).order_by(Video.id.desc()).limit(min(limit, 500))
    if job_id:
        stmt = stmt.where(Video.job_id == job_id)
    return videos_com_custo(db, list(db.execute(stmt).scalars()))


class VideoPatch(BaseModel):
    title: str | None = None
    caption: str | None = None
    hashtags: str | None = None


@app.patch("/api/videos/{video_id}")
def patch_video(video_id: int, data: VideoPatch, db: Session = Depends(get_db), _: str = User) -> dict:
    v = db.get(Video, video_id)
    if v is None:
        raise HTTPException(404, "Vídeo não encontrado")
    for k, val in data.model_dump(exclude_none=True).items():
        setattr(v, k, val)
    db.commit()
    return videos_com_custo(db, [v])[0]


@app.delete("/api/videos/{video_id}")
def delete_video(video_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    v = db.get(Video, video_id)
    if v is None:
        raise HTTPException(404, "Vídeo não encontrado")
    for rel in (v.file_path, v.thumb_path, (v.meta or {}).get("capa")):
        if rel:
            (config.media_dir / rel).unlink(missing_ok=True)
    for e in db.execute(select(Episode).where(Episode.video_id == video_id)).scalars():
        e.video_id = None
        if e.status in ("pronto", "aprovar_video"):
            e.status = "roteiro"
    db.delete(v)
    db.commit()
    return {"ok": True}


class PostIn(BaseModel):
    mode: str = Field("", pattern="^(|direct|inbox|upload_post)$")
    privacy: str = Field(
        "", pattern="^(|SELF_ONLY|MUTUAL_FOLLOW_FRIENDS|FOLLOWER_OF_CREATOR|PUBLIC_TO_EVERYONE)$"
    )
    title: str = Field("", max_length=4000)
    disable_comment: bool = False
    disable_duet: bool = False
    disable_stitch: bool = False
    brand_organic: bool = False  # "Sua marca": conteúdo promocional do próprio negócio
    brand_content: bool = False  # "Conteúdo de marca": parceria paga com terceiros
    is_aigc: bool | None = None  # selo "gerado por IA"; vazio = o que o vídeo indica


@app.post("/api/videos/{video_id}/tiktok")
def post_video(video_id: int, data: PostIn, db: Session = Depends(get_db), _: str = User) -> dict:
    v = db.get(Video, video_id)
    if v is None:
        raise HTTPException(404, "Vídeo não encontrado")
    if (v.meta or {}).get("apagado"):
        raise HTTPException(400, "O arquivo deste vídeo já foi apagado pela limpeza automática")
    params = data.model_dump()
    params["video_id"] = video_id
    params["mode"] = params["mode"] or publicador.MODO_API.get(publicador.caminho(), "inbox")
    falta = publicador.pronto_para("upload_post" if params["mode"] == "upload_post" else "direto")
    if falta:
        raise HTTPException(400, falta)
    e = db.execute(select(Episode).where(Episode.video_id == video_id)).scalars().first()
    if e is not None:
        params["episode_id"], e.status, e.error = e.id, "postando", ""
    params["privacy"] = params["privacy"] or st.get("tiktok_default_privacy", db)
    if params["mode"] != "inbox" and params["brand_content"] and params["privacy"] == "SELF_ONLY":
        raise HTTPException(400, "Conteúdo de marca (parceria paga) não pode ser postado como 'Só eu'")
    v.tiktok_status, v.tiktok_error = "queued", ""
    db.commit()
    return _enqueue(db, "tiktok_post", f"Postar vídeo #{video_id} no TikTok", params)


@app.get("/media/{path:path}", include_in_schema=False)
def media(path: str, _: str = User) -> FileResponse:
    base = config.media_dir.resolve()
    target = (base / path).resolve()
    if not target.is_relative_to(base) or not target.is_file():
        raise HTTPException(404, "Arquivo não encontrado")
    return FileResponse(target)


@app.get("/api/stats")
def stats(db: Session = Depends(get_db), _: str = User) -> dict:
    by_status = dict(db.execute(select(Job.status, func.count()).group_by(Job.status)).all())
    total_cost = db.execute(select(func.coalesce(func.sum(Job.cost_usd), 0.0))).scalar() or 0.0
    videos = db.execute(select(func.count()).select_from(Video)).scalar() or 0
    posted = (
        db.execute(
            select(func.count()).select_from(Video).where(Video.tiktok_status.in_(["published", "inbox"]))
        ).scalar()
        or 0
    )
    espera = (
        db.execute(
            select(func.count()).select_from(Episode).where(Episode.status.in_(piloto.ESPERANDO))
        ).scalar()
        or 0
    )
    return {
        "jobs": by_status,
        "videos": videos,
        "posted": posted,
        "cost_usd": round(float(total_cost), 4),
        "espera": espera,
    }


# ------------------------------------------------------------------ TikTok
@app.get("/api/tiktok/status")
def tiktok_status(_: str = User) -> dict:
    return tiktok.status()


@app.get("/api/tiktok/connect", include_in_schema=False)
def tiktok_connect(_: str = User) -> RedirectResponse:
    state = secrets.token_urlsafe(24)
    try:
        url = tiktok.authorize_url(state)
    except tiktok.TikTokError as exc:
        return _back(str(exc))
    resp = RedirectResponse(url, status_code=302)
    resp.set_cookie(
        "tiktok_state", state, httponly=True, samesite="lax", secure=auth.cookie_secure(), max_age=900
    )
    return resp


@app.get("/api/tiktok/callback", include_in_schema=False)
def tiktok_callback(
    request: Request,
    code: str = "",
    state: str = "",
    error: str = "",
    error_description: str = "",
    _: str = User,
) -> Response:
    if error:
        return _back(f"TikTok recusou a conexão: {error} {error_description}")
    expected = request.cookies.get("tiktok_state", "")
    if not code or not state or not secrets.compare_digest(state, expected):
        return _back("Falha de segurança na conexão (state inválido). Tente conectar de novo.")
    try:
        tiktok.exchange_code(code)
    except (tiktok.TikTokError, httpx.HTTPError) as exc:
        return _back(rede.explica(exc))
    resp = RedirectResponse("/#/tiktok?ok=1", status_code=302)
    resp.delete_cookie("tiktok_state")
    return resp


def _back(msg: str) -> RedirectResponse:
    return RedirectResponse(f"/#/tiktok?erro={quote(msg[:300])}", status_code=302)


@app.post("/api/tiktok/disconnect")
def tiktok_disconnect(_: str = User) -> dict:
    tiktok.disconnect()
    return tiktok.status()


@app.get("/api/tiktok/creator")
def tiktok_creator(_: str = User) -> dict:
    try:
        return tiktok.creator_info()
    except tiktok.TikTokError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.exception_handler(httpx.HTTPError)
async def sem_rede(_: Request, exc: httpx.HTTPError) -> JSONResponse:
    """TikTok ou OpenRouter fora do ar: o painel mostra um aviso, não um erro 500."""
    return JSONResponse({"detail": rede.explica(exc)}, status_code=502)


@app.exception_handler(401)
async def unauthorized(request: Request, exc: HTTPException):
    # Navegação do navegador (conectar TikTok) sem login volta para a tela de login
    if request.url.path in ("/api/tiktok/connect", "/api/tiktok/callback"):
        return RedirectResponse("/", status_code=302)
    return JSONResponse({"detail": exc.detail}, status_code=401)
