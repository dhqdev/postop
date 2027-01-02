"""Rotas do canal: temas, ideias, radar, roteiros, episódios, produtos, custos, saldo, piloto, personagem e links."""

from __future__ import annotations

import html
import json
import os
import re
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import auth, custos, piloto, publicador, saldo, tiktok
from . import settings_store as st
from .config import config
from .db import Episode, Idea, Job, Product, Video, get_db, iso
from .estudio import roteirista, som, voz
from .estudio.filme import ANIMACAO, GRATIS, LOOKS, VISUAIS, formatos_do
from .estudio.roteiro import QUENTES, TEMA, TEMAS, RoteiroErro, conserta, expande, pronto, prontos, so_fala
from .openrouter import OpenRouterError
from .pipelines import canal
from .tts import public_voices

router = APIRouter()
User = Depends(auth.require_user)
IMAGENS = {".jpg", ".jpeg", ".png", ".webp"}
AUDIOS = {".mp3", ".m4a", ".wav", ".aac", ".ogg", ".webm", ".mp4", ".opus"}


def _erro(exc: Exception) -> HTTPException:
    return HTTPException(400, str(exc))


# ------------------------------------------------------------------ tudo que o painel precisa ao abrir
@router.get("/api/canal")
def dados_do_canal(db: Session = Depends(get_db), _: str = User) -> dict:
    ligados = set(piloto.temas_ligados())
    usados = {x for (x,) in db.execute(select(Episode.slug).where(Episode.slug != ""))}
    ideias = dict(
        db.execute(select(Idea.theme, func.count()).where(Idea.status == "nova").group_by(Idea.theme)).all()
    )
    tamanho = st.get("video_size", db)
    return {
        "nome": st.get("channel_name", db),
        "perfil": st.get("channel_handle", db),
        "temas": [
            {
                "key": t.key,
                "nome": t.nome,
                "icone": t.icone,
                "descricao": t.descricao,
                "exemplos": list(t.exemplos),
                "ligado": t.key in ligados,
                "quente": t.key in QUENTES,
                "prontos": sum(r["tema"] == t.key for r in prontos()),
                "livres": sum(r["tema"] == t.key and r["slug"] not in usados for r in prontos()),
                "ideias": ideias.get(t.key, 0),
            }
            for t in TEMAS
        ],
        "visuais": [
            {
                "key": k,
                "nome": nome,
                "descricao": descricao,
                "gratis": k in GRATIS,
                "formatos": formatos_do(k),
                "estimativa": custos.estimativa(db, k, 7, 40, tamanho),
            }
            for k, (nome, descricao) in LOOKS.items()
        ],
        "artes": [
            {"key": k, "nome": nome, "descricao": descricao}
            for k, (nome, descricao, _prompt) in roteirista.ARTES.items()
        ],
        "animacao": {
            k: [{"key": q, "nome": n, "descricao": d} for q, (n, d) in v.items()] for k, v in ANIMACAO.items()
        },
        "vozes": public_voices(),
        "musicas": _musicas(),
        "modos_ia": custos.MODOS_IA,
        "tamanho": tamanho,
        "voz": st.get("voice", db),
        "openrouter": bool(st.get("openrouter_api_key", db)),
        **_postagem(),
        "parados": len(piloto.parados(db)),
        "personagem": _personagem(),
        "links": f"{config.public_url}/links" if st.get("links_on", db) == "sim" else "",
    }


def _postagem() -> dict:
    """Por onde os vídeos saem, se saem sozinhos e o que ainda falta ligar."""
    agora = publicador.caminho()
    return {
        "publisher": agora,
        "publisher_escolha": st.get("publisher"),
        "auto_post": publicador.todo_video(),
        "falta_para_postar": publicador.pronto_para(agora),
    }


@router.get("/api/inicio")
def inicio(db: Session = Depends(get_db), _: str = User) -> dict:
    agora = datetime.now(timezone.utc)
    o = piloto.opcoes()
    esperando = (
        db.execute(select(Episode).where(Episode.status.in_(piloto.ESPERANDO)).order_by(Episode.id))
        .scalars()
        .all()
    )
    com_erro = (
        db.execute(select(Episode).where(Episode.status == "erro").order_by(Episode.id.desc()).limit(3))
        .scalars()
        .all()
    )
    ultimos = list(db.execute(select(Video).order_by(Video.id.desc()).limit(6)).scalars())
    fila = (
        db.execute(select(Job).where(Job.status.in_(["queued", "running"])).order_by(Job.id).limit(6))
        .scalars()
        .all()
    )
    from .main import job_dict, videos_com_custo

    desde = datetime.now(custos.fuso()).replace(hour=0, minute=0, second=0, microsecond=0)
    return {
        "piloto": o["ligado"],
        "proximos": _agenda(db, o, agora, 4),
        "esperando": [episodio_dict(e) for e in esperando],
        "erros": [episodio_dict(e) for e in com_erro],
        "videos": videos_com_custo(db, ultimos),
        "fila": [job_dict(j) for j in fila],
        "total_videos": db.execute(select(func.count()).select_from(Video)).scalar() or 0,
        "postados": db.execute(
            select(func.count()).select_from(Video).where(Video.tiktok_status.in_(["published", "inbox"]))
        ).scalar()
        or 0,
        "parados": len(piloto.parados(db)),
        "hoje_brl": round(custos.reais(custos.gasto_desde(db, desde)), 2),
        "mes_brl": round(custos.reais(custos.gasto_mes(db)), 2),
        "teto_brl": custos.teto_brl(),
        "saldo": saldo.mostra(db),
        "quentes": [ideia_dict(i) for i in piloto.achados(db, 4)],
        "maquina": maquina(),
        "tiktok": tiktok.status(),
        **_postagem(),
        "openrouter": bool(st.get("openrouter_api_key", db)),
    }


def maquina() -> dict:
    """Como a VM está agora (o container enxerga a memória e a carga da máquina inteira)."""
    r: dict = {"cpus": os.cpu_count() or 1}
    try:
        r["carga"] = round(min(1.0, os.getloadavg()[0] / r["cpus"]) * 100)
        mem = {
            k: int(v.split()[0])
            for k, v in (x.split(":", 1) for x in Path("/proc/meminfo").read_text().splitlines() if ":" in x)
        }
        r["ram_total_gb"] = round(mem["MemTotal"] / 1048576, 1)
        r["ram_livre_gb"] = round(mem["MemAvailable"] / 1048576, 1)
        r["ram_pct"] = round(100 * (1 - mem["MemAvailable"] / mem["MemTotal"]))
    except (OSError, KeyError, ValueError):
        pass
    try:
        d = shutil.disk_usage(config.data_dir)
        r["disco_livre_gb"] = round(d.free / 1e9)
        r["disco_pct"] = round(100 * d.used / d.total)
    except OSError:
        pass
    return r


# ------------------------------------------------------------------ temas e ideias
class TemasIn(BaseModel):
    desligados: list[str]


@router.put("/api/temas")
def guarda_temas(data: TemasIn, _: str = User) -> dict:
    fora = [k for k in data.desligados if k in TEMA]
    if len(fora) >= len(TEMAS):
        raise HTTPException(400, "Deixe pelo menos um tema ligado.")
    st.set_many({"temas_off": json.dumps(fora)})
    return {"ligados": piloto.temas_ligados()}


def ideia_dict(i: Idea) -> dict:
    return {
        "id": i.id,
        "tema": i.theme,
        "titulo": i.title,
        "angulo": i.angle,
        "referencia": i.reference,
        "status": i.status,
        "origem": i.source,
        "criada": iso(i.created_at),
        "extra": i.extra or {},  # do radar: fato, gancho, fonte, url, data e calor
    }


class IdeiaIn(BaseModel):
    tema: str
    titulo: str = Field(min_length=3, max_length=300)
    angulo: str = Field("", max_length=2000)
    referencia: str = Field("", max_length=80)


@router.get("/api/ideias")
def lista_ideias(db: Session = Depends(get_db), _: str = User) -> list[dict]:
    return [
        ideia_dict(i)
        for i in db.execute(select(Idea).order_by(Idea.status, Idea.id.desc()).limit(400)).scalars()
    ]


@router.post("/api/ideias")
def nova_ideia(data: IdeiaIn, db: Session = Depends(get_db), _: str = User) -> dict:
    if data.tema not in TEMA:
        raise HTTPException(400, "Tema desconhecido.")
    i = Idea(
        theme=data.tema,
        title=data.titulo.strip(),
        angle=data.angulo.strip(),
        reference=data.referencia.strip(),
    )
    db.add(i)
    db.commit()
    return ideia_dict(i)


class GerarIdeiasIn(BaseModel):
    tema: str
    quantas: int = Field(8, ge=1, le=15)


@router.post("/api/ideias/gerar")
def gera_ideias(data: GerarIdeiasIn, db: Session = Depends(get_db), _: str = User) -> dict:
    evitar = canal.titulos_feitos(db) + [
        t for (t,) in db.execute(select(Idea.title).order_by(Idea.id.desc()).limit(60))
    ]
    evitar += [r["titulo"] for r in prontos() if r["tema"] == data.tema]
    try:
        custos.confere_orcamento(db, 0.001)
        lista, usd, _modelo = roteirista.ideias(
            canal.conversa(nota="Ideias"), data.tema, data.quantas, evitar
        )
    except (RoteiroErro, OpenRouterError, canal.CanalErro, custos.OrcamentoErro) as exc:
        raise _erro(exc) from exc
    novas = [
        Idea(theme=data.tema, title=i["titulo"], angle=i["angulo"], reference=i["referencia"], source="ia")
        for i in lista
    ]
    db.add_all(novas)
    db.commit()
    return {"ideias": [ideia_dict(i) for i in novas], "brl": custos.reais(usd)}


@router.delete("/api/ideias/{ideia_id}")
def apaga_ideia(ideia_id: int, db: Session = Depends(get_db), _: str = User) -> dict:
    i = db.get(Idea, ideia_id)
    if i:
        db.delete(i)
        db.commit()
    return {"ok": True}


# ------------------------------------------------------------------ radar: o que está acontecendo agora
@router.get("/api/radar")
def ve_radar(db: Session = Depends(get_db), _: str = User) -> dict:
    trabalho = (
        db.execute(
            select(Job.id).where(Job.kind == "radar", Job.status.in_(["queued", "running"])).order_by(Job.id)
        )
        .scalars()
        .first()
    )
    return {
        **piloto.estado_radar(),
        "ideias": [ideia_dict(i) for i in piloto.achados(db, 40)],
        "job_id": trabalho,
        "modo": piloto.opcoes()["radar"],
        "previsto_brl": round(custos.reais(custos.RADAR_USD), 2),
        "openrouter": bool(st.get("openrouter_api_key", db)),
    }


@router.post("/api/radar")
def procura_agora(db: Session = Depends(get_db), _: str = User) -> dict:
    """Procura na web agora mesmo. A busca roda na fila e as ideias aparecem quando termina."""
    if not st.get("openrouter_api_key", db):
        raise HTTPException(
            400, "O radar procura na web pelo OpenRouter: coloque a sua chave em Configurações."
        )
    try:
        custos.confere_orcamento(db, custos.RADAR_USD)
    except custos.OrcamentoErro as exc:
        raise _erro(exc) from exc
    piloto.pede_radar(db)
    db.commit()
    return ve_radar(db, _)


# ------------------------------------------------------------------ roteiros
@router.get("/api/roteiros")
def lista_prontos(db: Session = Depends(get_db), _: str = User) -> list[dict]:
    usados = {x for (x,) in db.execute(select(Episode.slug).where(Episode.slug != ""))}
    return [
        {
            "slug": r["slug"],
            "titulo": r["titulo"],
            "tema": r["tema"],
            "usado": r["slug"] in usados,
            **roteirista.resumo(r),
        }
        for r in prontos()
    ]


@router.get("/api/roteiros/{slug}")
def um_pronto(slug: str, _: str = User) -> dict:
    r = pronto(slug)
    if r is None:
        raise HTTPException(404, "Roteiro não encontrado")
    return r


class EscreverIn(BaseModel):
    tema: str
    assunto: str = Field("", max_length=2000)
    angulo: str = Field("", max_length=2000)
    referencia: str = Field("", max_length=80)
    tamanho: str = Field("curto", pattern="^(curto|medio)$")
    produto_id: int | None = None
    ideia_id: int | None = None  # ideia do radar: o roteiro sai em cima do fato e da fonte dela


@router.post("/api/roteiros/escrever")
def escreve(data: EscreverIn, db: Session = Depends(get_db), _: str = User) -> dict:
    prod = db.get(Product, data.produto_id) if data.produto_id else None
    ideia = db.get(Idea, data.ideia_id) if data.ideia_id else None
    try:
        custos.confere_orcamento(db, custos.ROTEIRO_USD)
        conversa = canal.conversa(nota="Roteiro")
        r, avisos, usd, modelo = roteirista.escreve(
            conversa,
            data.tema,
            data.assunto,
            data.angulo,
            data.referencia,
            data.tamanho,
            canal.produto_dict(prod),
            canal.titulos_feitos(db),
            (ideia.extra or None) if ideia and ideia.source == "radar" else None,
        )
    except (RoteiroErro, OpenRouterError, canal.CanalErro, custos.OrcamentoErro) as exc:
        raise _erro(exc) from exc
    return {
        "roteiro": r,
        "avisos": avisos,
        "brl": custos.reais(usd),
        "modelo": modelo,
        "gastos": getattr(
            conversa, "gastos", []
        ),  # volta ao criar o vídeo, para este texto entrar na conta dele
        "resumo": roteirista.resumo(r),
    }


class ConferirIn(BaseModel):
    cenas: list[dict] = Field(max_length=20)
    produto_id: int | None = None


@router.post("/api/roteiros/conferir")
def confere(data: ConferirIn, db: Session = Depends(get_db), _: str = User) -> dict:
    """Troca versículos, produto e @ pelo conteúdo de verdade, para a prévia que roda no navegador."""
    prod = canal.produto_dict(db.get(Product, data.produto_id)) if data.produto_id else None
    try:
        r, avisos = conserta({"cenas": data.cenas}, seu=True)
    except RoteiroErro as exc:
        raise _erro(exc) from exc
    prontas = expande(r["cenas"], prod, st.get("channel_handle", db))
    return {
        "cenas": r["cenas"],
        "prontas": [
            {
                "fundo": c["fundo"],
                "etiqueta": c["etiqueta"],
                "roteiro": c["texto"],
                "fala": so_fala(c["texto"]),
            }
            for c in prontas
        ],
        "avisos": avisos,
        "resumo": roteirista.resumo(r, float(st.get("voice_speed", db) or 1.05)),
    }


# ------------------------------------------------------------------ episódios
def episodio_dict(e: Episode, completo: bool = False) -> dict:
    d = {
        "id": e.id,
        "titulo": e.title,
        "tema": e.theme,
        "visual": e.look,
        "status": e.status,
        "origem": e.origin,
        "slug": e.slug,
        "erro": e.error,
        "job_id": e.job_id,
        "video_id": e.video_id,
        "produto_id": e.product_id,
        "quando": iso(e.scheduled_for),
        "criado": iso(e.created_at),
        "cenas": len((e.script or {}).get("cenas") or []),
        "so_guardar": (e.options or {}).get("publicar") == "nao",
    }
    if completo:
        d["roteiro"] = e.script or {}
        d["opcoes"] = e.options or {}
        d["vozes"] = _vozes(e)
    return d


def _vozes(e: Episode) -> dict:
    """Cenas com a sua voz gravada, e se o texto mudou depois da gravação."""
    cenas, saida = (e.script or {}).get("cenas") or [], {}
    for i, arq in canal.vozes_gravadas(e.id, len(cenas)).items():
        nota = arq.with_suffix(".json")
        dados = json.loads(nota.read_text("utf-8")) if nota.is_file() else {}
        saida[str(i)] = {
            "dur": dados.get("dur", 0),
            "mudou": dados.get("fala") != so_fala(cenas[i].get("texto", "")),
        }
    return saida


def _pega(db: Session, eid: int) -> Episode:
    e = db.get(Episode, eid)
    if e is None:
        raise HTTPException(404, "Vídeo não encontrado")
    return e


OPCOES = {
    "voz", "velocidade", "musica", "vol_musica", "vol_sons", "tamanho", "legendas", "roupa", "ia_modo", "modelo_imagem",
    "modelo_video", "resolucao", "arte", "publicar", "aprovar", "escrever", "postar", *ANIMACAO,
}  # fmt: skip


class EpisodioIn(BaseModel):
    titulo: str | None = Field(None, max_length=300)
    tema: str | None = None
    visual: str | None = None
    roteiro: dict | None = None
    opcoes: dict | None = None
    slug: str | None = None
    produto_id: int | None = None
    ideia_id: int | None = None
    quando: datetime | None = None
    gastos: list[int] = Field(default_factory=list, max_length=50)


def _aplica(e: Episode, d: EpisodioIn) -> None:
    campos = d.model_fields_set
    if "visual" in campos and d.visual:
        if d.visual not in VISUAIS:
            raise HTTPException(400, "Visual desconhecido.")
        e.look = d.visual
    if "tema" in campos and d.tema:
        if d.tema not in TEMA:
            raise HTTPException(400, "Tema desconhecido.")
        e.theme = d.tema
    if "roteiro" in campos and d.roteiro is not None:
        if d.roteiro.get("cenas"):
            try:
                e.script, _avisos = conserta(d.roteiro, seu=True)
            except RoteiroErro as exc:
                raise _erro(exc) from exc
        else:
            e.script = {}
    if "opcoes" in campos and d.opcoes is not None:
        e.options = {**(e.options or {}), **{k: v for k, v in d.opcoes.items() if k in OPCOES}}
    if "titulo" in campos and d.titulo:
        e.title = d.titulo.strip()
    elif (e.script or {}).get("titulo") and not e.title:
        e.title = e.script["titulo"][:300]
    if "slug" in campos:
        e.slug = d.slug or ""
    if "produto_id" in campos:
        e.product_id = d.produto_id
    if "ideia_id" in campos:
        e.idea_id = d.ideia_id
    if "quando" in campos:
        e.scheduled_for = d.quando.astimezone(timezone.utc) if d.quando else None


@router.get("/api/episodios")
def lista_episodios(
    status: str = "", limit: int = 100, db: Session = Depends(get_db), _: str = User
) -> list[dict]:
    q = select(Episode).order_by(Episode.id.desc()).limit(min(limit, 300))
    if status:
        q = q.where(Episode.status.in_(status.split(",")))
    return [episodio_dict(e) for e in db.execute(q).scalars()]


@router.post("/api/episodios")
def cria_episodio(data: EpisodioIn, db: Session = Depends(get_db), _: str = User) -> dict:
    e = Episode(theme=data.tema or "", status="roteiro", options={}, script={})
    _aplica(e, data)
    e.title = e.title or "Vídeo sem título"
    db.add(e)
    canal.ideia_usada(db, e.idea_id)
    db.flush()
    custos.liga_ao_episodio(db, data.gastos, e.id)
    db.commit()
    return episodio_dict(e, True)


@router.get("/api/episodios/{eid}")
def um_episodio(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    return _inteiro(db, e)


@router.patch("/api/episodios/{eid}")
def muda_episodio(eid: int, data: EpisodioIn, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    if e.status in ("fila", "gravando", "postando"):
        raise HTTPException(
            400, "Este vídeo está sendo gravado ou postado agora. Espere terminar para mudar."
        )
    _aplica(e, data)
    canal.ideia_usada(db, e.idea_id)
    custos.liga_ao_episodio(db, data.gastos, e.id)
    db.commit()
    return _inteiro(db, e)


def _inteiro(db: Session, e: Episode) -> dict:
    """O vídeo com a estimativa do que falta e o que ele já gastou."""
    return {
        **episodio_dict(e, True),
        "estimativa": canal.previsto(e, db),
        "gasto": custos.do_episodio(db, e.id),
    }


@router.delete("/api/episodios/{eid}")
def apaga_episodio(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    if e.status in ("fila", "gravando", "postando"):
        raise HTTPException(400, "Cancele a gravação na Fila antes de apagar.")
    shutil.rmtree(canal.pasta_vozes(eid), ignore_errors=True)
    shutil.rmtree(config.data_dir / "ia" / f"ep_{eid}", ignore_errors=True)
    db.delete(e)
    db.commit()
    return {"ok": True}


class GravarIn(BaseModel):
    postar: bool | None = None  # vazio = o que está em Configurações (postar todo vídeo sozinho)
    quando: datetime | None = None


@router.post("/api/episodios/{eid}/gravar")
def grava_episodio(eid: int, data: GravarIn, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    if e.status in ("fila", "gravando", "postando"):
        raise HTTPException(400, "Este vídeo já está na fila.")
    if not (e.script or {}).get("cenas") and not e.slug and not st.get("openrouter_api_key", db):
        raise HTTPException(
            400,
            "Este vídeo ainda não tem roteiro. Escreva um ou coloque a chave do OpenRouter em Configurações.",
        )
    try:
        custos.confere_orcamento(db, canal.previsto(e, db)["usd"])
    except custos.OrcamentoErro as exc:
        raise _erro(exc) from exc
    if e.look == "ia" and not st.get("openrouter_api_key", db):
        raise HTTPException(400, "O visual Arte com IA precisa da chave do OpenRouter (Configurações).")
    if data.quando:
        e.scheduled_for = data.quando.astimezone(timezone.utc)
    elif e.scheduled_for and canal._utc(e.scheduled_for) < datetime.now(timezone.utc):
        e.scheduled_for = None
    postar = publicador.todo_video() if data.postar is None else data.postar
    e.options = {**(e.options or {}), "postar": postar}
    job = piloto.grava(db, e)
    db.commit()
    return {**episodio_dict(e), "job_id": job.id}


@router.post("/api/episodios/{eid}/aprovar")
def aprova_episodio(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    if e.status == "aprovar_roteiro":
        o = dict(e.options or {})
        o["aprovar"] = "nenhuma"  # aprovado o roteiro, o resto segue sozinho
        e.options = o
        piloto.grava(db, e)
    elif e.status == "aprovar_video":
        e.status = "pronto"
        agora = datetime.now(timezone.utc)
        if not e.scheduled_for or canal._utc(e.scheduled_for) <= agora:
            canal.posta(db, e)
    else:
        raise HTTPException(400, "Este vídeo não está esperando aprovação.")
    db.commit()
    return episodio_dict(e)


@router.post("/api/episodios/{eid}/copiar")
def copia_episodio(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    e = _pega(db, eid)
    novo = Episode(
        title=e.title,
        theme=e.theme,
        look=e.look,
        status="roteiro",
        script=json.loads(json.dumps(e.script or {})),
        options={
            k: v
            for k, v in (e.options or {}).items()
            if k not in ("escrever", "postar", "aprovar", "tentativas_post", "post_raiz", "segunda_chance")
            and v != "minha"
        },
        product_id=e.product_id,
    )
    db.add(novo)
    db.commit()
    return episodio_dict(novo, True)


# ------------------------------------------------------------------ a sua voz, cena por cena
@router.post("/api/episodios/{eid}/voz/{cena}")
async def grava_voz(
    eid: int, cena: int, file: UploadFile = File(...), db: Session = Depends(get_db), _: str = User
) -> dict:
    e = _pega(db, eid)
    cenas = (e.script or {}).get("cenas") or []
    if not 0 <= cena < len(cenas):
        raise HTTPException(404, "Cena não encontrada")
    pasta = canal.pasta_vozes(eid)
    pasta.mkdir(parents=True, exist_ok=True)
    bruto = pasta / f"bruto_{secrets.token_hex(4)}"
    try:
        _guarda(file, bruto, 40)
        info = voz.converte_gravacao(bruto, pasta / f"cena_{cena}.wav")
    except voz.VozErro as exc:
        raise _erro(exc) from exc
    finally:
        bruto.unlink(missing_ok=True)
    nota = {
        "dur": round(float(info.get("dur") or info.get("fim") or 0), 1),
        "fala": so_fala(cenas[cena].get("texto", "")),
    }
    (pasta / f"cena_{cena}.json").write_text(json.dumps(nota, ensure_ascii=False), "utf-8")
    return {"cena": cena, "dur": nota["dur"], "mudou": False}


@router.get("/api/episodios/{eid}/voz/{cena}")
def ouve_voz(eid: int, cena: int, _: str = User) -> FileResponse:
    arq = canal.pasta_vozes(eid) / f"cena_{cena}.wav"
    if not arq.is_file():
        raise HTTPException(404, "Ainda não há gravação nesta cena")
    return FileResponse(arq, media_type="audio/wav", headers={"Cache-Control": "no-store"})


@router.delete("/api/episodios/{eid}/voz/{cena}")
def apaga_voz(eid: int, cena: int, _: str = User) -> dict:
    for ext in (".wav", ".json"):
        (canal.pasta_vozes(eid) / f"cena_{cena}{ext}").unlink(missing_ok=True)
    return {"ok": True}


# ------------------------------------------------------------------ prévia com a narração
@router.get("/api/episodios/{eid}/falas")
def falas_prontas(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    """O áudio que já existe de cada cena, com os tempos que mexem a boca do personagem na prévia."""
    e = _pega(db, eid)
    produto = canal.produto_dict(db.get(Product, e.product_id) if e.product_id else None)
    op, _textos, arquivos = canal.falas(e, produto)
    cenas = []
    for i, arq in enumerate(arquivos):
        if arq is None:
            cenas.append(None)
            continue
        url = (
            f"/api/falas/{arq.name}"
            if arq.parent.name == "falas"
            else f"/api/episodios/{eid}/voz/{i}?v={int(arq.stat().st_mtime)}"
        )
        cenas.append({"url": url, **voz.mede(*voz.le_wav(arq))})
    trabalho = (
        db.execute(
            select(Job)
            .where(Job.kind == "narracao", Job.status.in_(["queued", "running"]))
            .order_by(Job.id.desc())
        )
        .scalars()
        .first()
    )
    return {
        "cenas": cenas,
        "voz": op.voz,
        "falta": sum(c is None for c in cenas) if op.voz != "nenhuma" else 0,
        "job_id": trabalho.id if trabalho else None,
    }


@router.post("/api/episodios/{eid}/narrar")
def pede_narracao(eid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    """Grava a narração na VM para ouvir na prévia (a gravação do vídeo reaproveita, então não é trabalho dobrado)."""
    e = _pega(db, eid)
    if not (e.script or {}).get("cenas"):
        raise HTTPException(400, "Este vídeo ainda não tem roteiro.")
    j = Job(kind="narracao", title=f"Narração: {e.title}"[:300], params={"episode_id": e.id})
    db.add(j)
    db.commit()
    return {"job_id": j.id}


@router.get("/api/falas/{nome}")
def ouve_fala(nome: str, _: str = User) -> FileResponse:
    if not re.fullmatch(r"[0-9a-f]{8,40}\.wav", nome):
        raise HTTPException(404, "Arquivo não encontrado")
    return FileResponse(
        _dentro(config.data_dir / "falas", nome),
        media_type="audio/wav",
        headers={"Cache-Control": "private, max-age=86400"},
    )


def _guarda(file: UploadFile, destino: Path, limite_mb: int) -> None:
    total = 0
    with destino.open("wb") as fh:
        while bloco := file.file.read(1 << 20):
            total += len(bloco)
            if total > limite_mb << 20:
                fh.close()
                destino.unlink(missing_ok=True)
                raise HTTPException(413, f"Arquivo grande demais (máximo {limite_mb} MB).")
            fh.write(bloco)


# ------------------------------------------------------------------ músicas
def _musicas() -> list[dict]:
    saida = []
    for m in som.musicas(config.data_dir / "musicas"):
        k = m["key"]
        url = f"/api/musicas/{k[4:]}" if k.startswith("sua:") else f"/static/estudio/musicas/{k}.mp3"
        saida.append({**m, "url": url, "sua": k.startswith("sua:")})
    return saida


@router.get("/api/musicas")
def lista_musicas(_: str = User) -> list[dict]:
    return _musicas()


@router.post("/api/musicas")
def envia_musica(file: UploadFile = File(...), _: str = User) -> list[dict]:
    nome = Path(file.filename or "musica").name
    if Path(nome).suffix.lower() not in AUDIOS - {".webm", ".mp4"}:
        raise HTTPException(400, "Envie um arquivo de áudio (mp3, m4a, wav, aac, ogg)")
    limpo = (
        re.sub(r"[^\w.-]+", "-", nome, flags=re.ASCII).strip("-.")[-80:]
        or f"musica-{secrets.token_hex(3)}.mp3"
    )
    pasta = config.data_dir / "musicas"
    pasta.mkdir(parents=True, exist_ok=True)
    _guarda(file, pasta / limpo, 30)
    return _musicas()


@router.get("/api/musicas/{nome}")
def ouve_musica(nome: str, _: str = User) -> FileResponse:
    return FileResponse(_dentro(config.data_dir / "musicas", nome))


@router.delete("/api/musicas/{nome}")
def apaga_musica(nome: str, _: str = User) -> list[dict]:
    _dentro(config.data_dir / "musicas", nome).unlink(missing_ok=True)
    return _musicas()


def _dentro(pasta: Path, nome: str) -> Path:
    alvo = (pasta / Path(nome).name).resolve()
    if not alvo.is_relative_to(pasta.resolve()) or not alvo.is_file():
        raise HTTPException(404, "Arquivo não encontrado")
    return alvo


# ------------------------------------------------------------------ produtos
class ProdutoIn(BaseModel):
    nome: str = Field(min_length=2, max_length=200)
    descricao: str = Field("", max_length=4000)
    preco: str = Field("", max_length=60)
    url: str = Field("", max_length=500)
    chamada: str = Field("LINK NA BIO", max_length=24)
    fala: str = Field("", max_length=600)
    ativo: bool = True


def produto_tela(p: Product) -> dict:
    return {
        "id": p.id,
        "nome": p.name,
        "descricao": p.description,
        "preco": p.price,
        "url": p.url,
        "chamada": p.cta,
        "fala": p.pitch,
        "ativo": p.active,
        "cliques": p.clicks,
        "imagem": f"/media/{p.image_path}" if p.image_path else "",
    }


def _endereco(url: str) -> str:
    """Só endereços de internet: completa o https:// e recusa o resto (javascript:, arquivos locais...)."""
    url = url.strip()
    if not url:
        return ""
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    try:
        partes = urlparse(url)
        ok = (
            partes.scheme.lower() in ("http", "https")
            and "." in (partes.hostname or "")
            and (partes.port or 1) > 0
        )
    except ValueError:  # porta que não é número
        ok = False
    if not ok or re.search(r"\s", url):
        raise HTTPException(400, "O link do produto não parece um endereço válido.")
    return url


def _poe_produto(p: Product, d: ProdutoIn) -> None:
    p.name, p.description, p.price, p.url = (
        d.nome.strip(),
        d.descricao.strip(),
        d.preco.strip(),
        _endereco(d.url),
    )
    p.cta, p.pitch, p.active = d.chamada.strip() or "LINK NA BIO", so_fala(d.fala), d.ativo


@router.get("/api/produtos")
def lista_produtos(db: Session = Depends(get_db), _: str = User) -> list[dict]:
    return [
        produto_tela(p)
        for p in db.execute(select(Product).order_by(Product.active.desc(), Product.id.desc())).scalars()
    ]


@router.post("/api/produtos")
def novo_produto(data: ProdutoIn, db: Session = Depends(get_db), _: str = User) -> dict:
    p = Product(name=data.nome)
    _poe_produto(p, data)
    db.add(p)
    db.commit()
    return produto_tela(p)


def _produto(db: Session, pid: int) -> Product:
    p = db.get(Product, pid)
    if p is None:
        raise HTTPException(404, "Produto não encontrado")
    return p


@router.put("/api/produtos/{pid}")
def muda_produto(pid: int, data: ProdutoIn, db: Session = Depends(get_db), _: str = User) -> dict:
    p = _produto(db, pid)
    _poe_produto(p, data)
    db.commit()
    return produto_tela(p)


@router.delete("/api/produtos/{pid}")
def apaga_produto(pid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    p = _produto(db, pid)
    if p.image_path:
        (config.media_dir / p.image_path).unlink(missing_ok=True)
    db.delete(p)
    db.commit()
    return {"ok": True}


@router.post("/api/produtos/{pid}/imagem")
def imagem_produto(
    pid: int, file: UploadFile = File(...), db: Session = Depends(get_db), _: str = User
) -> dict:
    from PIL import Image, ImageOps, UnidentifiedImageError

    p = _produto(db, pid)
    if Path(file.filename or "").suffix.lower() not in IMAGENS:
        raise HTTPException(400, "Envie uma imagem (jpg, png ou webp)")
    pasta = config.media_dir / "produtos"
    pasta.mkdir(parents=True, exist_ok=True)
    bruto = pasta / f"bruto_{secrets.token_hex(4)}"
    try:
        _guarda(file, bruto, 15)
        with Image.open(bruto) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((900, 900))
            nome = f"p{pid}_{secrets.token_hex(3)}.jpg"
            im.save(pasta / nome, quality=88)
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(400, "Não consegui abrir essa imagem.") from exc
    finally:
        bruto.unlink(missing_ok=True)
    if p.image_path:
        (config.media_dir / p.image_path).unlink(missing_ok=True)
    p.image_path = f"produtos/{nome}"
    db.commit()
    return produto_tela(p)


@router.post("/api/produtos/{pid}/fala")
def fala_produto(pid: int, db: Session = Depends(get_db), _: str = User) -> dict:
    p = _produto(db, pid)
    try:
        custos.confere_orcamento(db, 0.001)
        fala, usd, _modelo = roteirista.fala_do_produto(
            canal.conversa(nota=f"Fala do produto {p.name}"), canal.produto_dict(p)
        )
    except (RoteiroErro, OpenRouterError, canal.CanalErro, custos.OrcamentoErro) as exc:
        raise _erro(exc) from exc
    return {"fala": fala, "brl": custos.reais(usd)}


# ------------------------------------------------------------------ custos
class EstimativaIn(BaseModel):
    visual: str = "papel"
    cenas: int = Field(7, ge=1, le=20)
    segundos: float = Field(40, ge=5, le=240)
    tamanho: str = "cheio"
    ia_modo: str = "cenario"
    modelo_imagem: str = ""
    modelo_video: str = ""
    resolucao: str = "720p"
    roteiro_ia: bool = False


@router.post("/api/estimativa")
def estima(data: EstimativaIn, db: Session = Depends(get_db), _: str = User) -> dict:
    e = custos.estimativa(
        db,
        data.visual,
        data.cenas,
        data.segundos,
        data.tamanho,
        data.ia_modo,
        data.modelo_imagem,
        data.modelo_video,
        data.resolucao,
        data.roteiro_ia,
    )
    teto, mes = custos.teto_brl(), custos.reais(custos.gasto_mes(db))
    return {**e, "mes_brl": round(mes, 2), "teto_brl": teto, "cabe": teto <= 0 or mes + e["brl"] <= teto}


@router.post("/api/estimativas")
def estima_todos(data: EstimativaIn, db: Session = Depends(get_db), _: str = User) -> dict:
    """O mesmo vídeo em cada visual (e em cada modo da IA), para comparar o preço antes de escolher."""

    def uma(visual: str, modo: str) -> dict:
        return custos.estimativa(
            db,
            visual,
            data.cenas,
            data.segundos,
            data.tamanho,
            modo,
            data.modelo_imagem,
            data.modelo_video,
            data.resolucao,
            data.roteiro_ia,
        )

    teto, mes = custos.teto_brl(), custos.reais(custos.gasto_mes(db))
    return {
        "visuais": {k: uma(k, data.ia_modo) for k in VISUAIS},
        "modos": {m: uma("ia", m) for m in custos.MODOS_IA},
        "mes_brl": round(mes, 2),
        "teto_brl": teto,
    }


@router.get("/api/custos")
def ve_custos(db: Session = Depends(get_db), _: str = User) -> dict:
    tamanho = st.get("video_size", db)
    linhas = []
    for k, nome in VISUAIS.items():
        for modo, rotulo in custos.MODOS_IA.items() if k == "ia" else [("", "")]:
            e = custos.estimativa(db, k, 7, 40, tamanho, modo or "cenario", roteiro_ia=True)
            linhas.append({"visual": k, "nome": f"{nome}: {rotulo}" if rotulo else nome, **e})
    return {
        **custos.resumo(db),
        "saldo": saldo.mostra(db),
        "previsao": _previsao_mes(db, piloto.opcoes()),
        "por_visual": linhas,
        "modelos": custos.modelos_para_tela(db),
    }


@router.get("/api/custos/planilha.csv")
def baixa_planilha(db: Session = Depends(get_db), _: str = User) -> Response:
    return Response(
        "\ufeff" + custos.planilha(db),  # a marca no começo faz o Excel ler os acentos
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="postop-gastos.csv"'},
    )


@router.get("/api/saldo")
def ve_saldo(agora: bool = False, db: Session = Depends(get_db), _: str = User) -> dict:
    """O saldo do OpenRouter. Pergunta de novo se a última resposta tem mais de cinco minutos (ou se você pedir)."""
    saldo.consulta(agora)
    return saldo.mostra(db)


@router.post("/api/custos/precos")
def busca_precos(_: str = User) -> dict:
    from .ia import IA

    try:
        return custos.atualiza_precos(IA(st.get("openrouter_api_key")))
    except OpenRouterError as exc:
        raise _erro(exc) from exc


# ------------------------------------------------------------------ piloto automático
def _agenda(db: Session, o: dict, agora: datetime, quantos: int) -> list[dict]:
    """O que já está marcado e, com o piloto ligado, os horários que ele ainda vai preencher."""
    marcados = (
        db.execute(
            select(Episode)
            .where(Episode.scheduled_for.is_not(None), Episode.scheduled_for > agora)
            .order_by(Episode.scheduled_for)
            .limit(quantos)
        )
        .scalars()
        .all()
    )
    linhas = [{"quando": iso(e.scheduled_for), "episodio": episodio_dict(e)} for e in marcados]
    if o["ligado"]:
        ja = {iso(e.scheduled_for) for e in marcados}
        for h in piloto.proximos(o, agora, quantos):
            if iso(h) not in ja:
                linhas.append(
                    {
                        "quando": iso(h),
                        "episodio": None,
                        "grava_em": iso(piloto.hora_de_gravar(h, o["antecedencia_h"])),
                    }
                )
    return sorted(linhas, key=lambda x: x["quando"])[:quantos]


def _previsao_mes(db: Session, o: dict) -> dict:
    """Quanto o piloto gastaria em 30 dias do jeito que está configurado."""
    videos = len(o["horarios"]) * len(o["dias"]) * 30 / 7
    pesos = {k: v for k, v in o["visuais"].items() if v > 0} or {"papel": 1}
    total = sum(pesos.values())
    media = sum(
        p
        / total
        * custos.estimativa(
            db, k, 7, 40, st.get("video_size", db), o["ia_modo"], roteiro_ia=o["roteiro"] != "prontos"
        )["usd"]
        for k, p in pesos.items()
    )
    buscas = 0.0
    if o["roteiro"] != "prontos" and st.get("openrouter_api_key", db):
        buscas = custos.RADAR_USD * {"diario": 30, "semanal": 30 / 7}.get(o["radar"], 0)
    return {
        "videos": round(videos),
        "brl": round(custos.reais(media * videos + buscas), 2),
        "por_video": round(custos.reais(media), 2),
        "radar_brl": round(custos.reais(buscas), 2),
    }


@router.get("/api/piloto")
def ve_piloto(db: Session = Depends(get_db), _: str = User) -> dict:
    o, agora = piloto.opcoes(), datetime.now(timezone.utc)
    usados = {x for (x,) in db.execute(select(Episode.slug).where(Episode.slug != ""))}
    ligados = set(piloto.temas_ligados())
    return {
        "opcoes": o,
        "agenda": _agenda(db, o, agora, 14),
        "previsao": _previsao_mes(db, o),
        "prontos_livres": sum(r["slug"] not in usados and r["tema"] in ligados for r in prontos()),
        "ideias": db.execute(select(func.count()).select_from(Idea).where(Idea.status == "nova")).scalar()
        or 0,
        "parados": len(piloto.parados(db)),
        "radar": piloto.estado_radar(),
        "quentes": [ideia_dict(i) for i in piloto.achados(db, 6)],
        "openrouter": bool(st.get("openrouter_api_key", db)),
        **_postagem(),
        "teto_brl": custos.teto_brl(),
        "fuso": str(custos.fuso()),
        "silencio": st.get("quiet_hours", db),
    }


@router.put("/api/piloto")
def guarda_piloto(data: dict, db: Session = Depends(get_db), _: str = User) -> dict:
    try:
        piloto.salva(data)
    except (ValueError, TypeError, AttributeError) as exc:
        raise _erro(exc) from exc
    return ve_piloto(db, _)


class AgoraIn(BaseModel):
    ver_antes: bool | None = None  # vazio = o que está no piloto
    ideia_id: int | None = None


@router.post("/api/piloto/agora")
def piloto_agora(data: AgoraIn | None = None, db: Session = Depends(get_db), _: str = User) -> dict:
    """Um vídeo do piloto agora mesmo, sem esperar o horário. `ver_antes`: só posta depois do seu ok. `ideia_id`: sobre ela."""
    data = data or AgoraIn()
    ideia = db.get(Idea, data.ideia_id) if data.ideia_id else None
    if data.ideia_id and ideia is None:
        raise HTTPException(404, "Esta ideia não existe mais.")
    try:
        aprovar = None if data.ver_antes is None else "video" if data.ver_antes else "nenhuma"
        e = piloto.cria(db, piloto.opcoes(), None, aprovar, ideia)
    except (RuntimeError, custos.OrcamentoErro) as exc:
        db.rollback()
        raise _erro(exc) from exc
    db.commit()
    return episodio_dict(e)


@router.post("/api/piloto/espalhar")
def espalha_parados(db: Session = Depends(get_db), _: str = User) -> dict:
    """Marca um horário da agenda para cada vídeo pronto que ainda não foi postado."""
    falta = publicador.pronto_para(publicador.caminho())
    if falta:
        raise HTTPException(400, falta)
    quantos = piloto.espalha(db)
    db.commit()
    return {"marcados": quantos, **ve_piloto(db, _)}


# ------------------------------------------------------------------ personagem
def _personagem() -> dict:
    try:
        return json.loads(st.get("personagem") or "{}")
    except ValueError:
        return {}


class PersonagemIn(BaseModel):
    receita: str = Field("", max_length=300, pattern=r"^[\w\s:.,#/+-]*$")
    roupa: str = Field("terno", pattern="^(terno|moletom|camiseta)$")


@router.put("/api/personagem")
def guarda_personagem(data: PersonagemIn, _: str = User) -> dict:
    st.set_many({"personagem": json.dumps(data.model_dump(), ensure_ascii=False)})
    return _personagem()


# ------------------------------------------------------------------ página pública de links
PAGINA = Path(__file__).parent / "static" / "links.html"


@router.get("/links", include_in_schema=False)
def pagina_links(db: Session = Depends(get_db)) -> HTMLResponse:
    if st.get("links_on", db) != "sim":
        raise HTTPException(404, "Página não encontrada")
    e = html.escape
    itens = []
    for p in db.execute(
        select(Product).where(Product.active.is_(True), Product.url != "").order_by(Product.id.desc())
    ).scalars():
        foto = f'<img src="/links/foto/{p.id}" alt="" loading="lazy">' if p.image_path else ""
        preco = f"<b>{e(p.price)}</b>" if p.price else ""
        texto = e(p.description[:160] + ("…" if len(p.description) > 160 else ""))
        itens.append(
            f'<a class="item" href="/l/{p.id}" rel="nofollow">{foto}<span><strong>{e(p.name)}</strong><small>{texto}</small>{preco}</span></a>'
        )
    pagina = (
        PAGINA.read_text("utf-8")
        .replace("{{nome}}", e(st.get("channel_name", db)))
        .replace("{{perfil}}", e(st.get("channel_handle", db)))
        .replace("{{perfil_url}}", e("https://www.tiktok.com/" + st.get("channel_handle", db).strip()))
        .replace("{{itens}}", "".join(itens) or '<p class="vazio">Novidades em breve.</p>')
    )
    return HTMLResponse(pagina)


@router.get("/links/foto/{pid}", include_in_schema=False)
def foto_link(pid: int, db: Session = Depends(get_db)) -> FileResponse:
    p = db.get(Product, pid) if st.get("links_on", db) == "sim" else None
    if p is None or not p.active or not p.image_path:
        raise HTTPException(404, "Não encontrado")
    return FileResponse(_dentro(config.media_dir / "produtos", p.image_path))


@router.get("/l/{pid}", include_in_schema=False)
def segue_link(pid: int, db: Session = Depends(get_db)) -> RedirectResponse:
    p = db.get(Product, pid) if st.get("links_on", db) == "sim" else None
    if p is None or not p.active or not p.url:
        raise HTTPException(404, "Não encontrado")
    destino = p.url
    p.clicks = Product.clicks + 1  # somado no banco: dois cliques ao mesmo tempo contam dois
    db.commit()
    return RedirectResponse(destino, status_code=302)
