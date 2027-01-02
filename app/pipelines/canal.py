"""Grava um vídeo do canal: escreve o roteiro (se faltar), cria as cenas com IA (se o visual pedir) e filma."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .. import custos, publicador
from .. import settings_store as st
from ..config import config
from ..db import Episode, Idea, Product, Video, session_scope
from ..estudio import cenas_ia, filme, roteirista, voz
from ..estudio.roteiro import TEMA, duracao_estimada, expande, pronto
from ..openrouter import OpenRouter, OpenRouterError
from . import Cancelled, Ctx

# o seu personagem: o rosto e as três roupas
RECEITA = (
    "h2 #4A2E1E/topete barba:completo sob:grossa roupa:#8E9AAC:terno:ceu gravata:#7FA9D6 sapato:#5A4032 "
    "corpo:david rosto:david nariz:gota"
)
ROUPAS = {
    "terno": "roupa:#8E9AAC:terno:ceu gravata:#7FA9D6 sapato:#5A4032",
    "moletom": "roupa:#2F3550:moletom:ama calca:#5C6B8C sapato:branco",
    "camiseta": "roupa:#2B2A33:camisa:#4F6DA0 estampa:marca sapato:branco",
}


class CanalErro(RuntimeError):
    pass


def com_roupa(receita: str, roupa: str) -> str:
    """Troca só a roupa do personagem; rosto, cabelo e barba ficam."""
    rosto = [
        q
        for q in receita.split()
        if q.split(":")[0] not in ("roupa", "gravata", "calca", "estampa", "sapato")
    ]
    return " ".join([*rosto, ROUPAS[roupa]])


# ------------------------------------------------------------------ dados
def conversa(job_id: int | None = None, episode_id: int | None = None, nota: str = ""):
    """Uma função que fala com a IA de texto e anota o gasto."""
    chave = st.get("openrouter_api_key")
    if not chave:
        raise CanalErro("Para escrever com IA, coloque a chave do OpenRouter em Configurações.")
    cliente = OpenRouter(chave)
    modelos = [st.get("text_model"), st.get("text_fallback_model")]

    def fala(system: str, user: str, max_tokens: int):
        dados, usd, modelo = cliente.chat_json(modelos, system, user, max_tokens)
        gastos.append(
            custos.registra("roteiro", modelo, usd, 1, job_id=job_id, episode_id=episode_id, note=nota)
        )
        return dados, usd, modelo

    gastos: list[int] = []
    fala.gastos = gastos  # as anotações de gasto, para ligar ao vídeo que nascer deste texto
    return fala


def pesquisa(nota: str = "Radar"):
    """Uma função que procura na web pelo OpenRouter, devolve as páginas lidas e anota o gasto."""
    chave = st.get("openrouter_api_key")
    if not chave:
        raise CanalErro("O radar procura na web pelo OpenRouter: coloque a sua chave em Configurações.")
    cliente = OpenRouter(chave)

    def fala(system: str, user: str, max_tokens: int):
        try:
            dados, fontes, usd, modelo = cliente.pesquisa_json(
                [st.get("text_model"), st.get("text_fallback_model")], system, user, max_tokens
            )
        except OpenRouterError as exc:
            if gasto := getattr(exc, "gasto", 0.0):
                custos.registra("roteiro", st.get("text_model"), gasto, 1, note=f"{nota} (sem resultado)")
            raise
        custos.registra("roteiro", modelo, usd, 1, note=nota)
        return dados, fontes, usd, modelo

    return fala


def produto_dict(p: Product | None) -> dict | None:
    if p is None:
        return None
    img = config.media_dir / p.image_path if p.image_path else None
    return {
        "id": p.id,
        "nome": p.name,
        "preco": p.price,
        "chamada": p.cta or "LINK NA BIO",
        "descricao": p.description,
        "fala": p.pitch,
        "imagem": img if img and img.is_file() else None,
    }


def pasta_vozes(episode_id: int) -> Path:
    return config.data_dir / "vozes" / f"ep_{episode_id}"


def vozes_gravadas(episode_id: int, cenas: int) -> dict[int, Path]:
    p = pasta_vozes(episode_id)
    return {i: p / f"cena_{i}.wav" for i in range(cenas) if (p / f"cena_{i}.wav").is_file()}


def titulos_feitos(s) -> list[str]:
    """Os últimos títulos do canal, para a IA não repetir assunto."""
    return [
        t for (t,) in s.query(Episode.title).filter(Episode.title != "").order_by(Episode.id.desc()).limit(40)
    ]


# ------------------------------------------------------------------ roteiro
def escreve_roteiro(
    ep: Episode, produto: dict | None, job_id: int | None = None
) -> tuple[dict, list[str], float]:
    """Roteiro pronto do banco (sem custo) ou escrito pela IA."""
    pedido = (ep.options or {}).get("escrever") or {}
    if ep.slug:
        r = pronto(ep.slug)
        if r:
            if produto:
                r["cenas"] = roteirista.com_produto(r["cenas"], produto)
            return r, [], 0.0
    with session_scope() as s:
        custos.confere_orcamento(s, custos.ROTEIRO_USD)
        evitar = titulos_feitos(s)
    r, avisos, usd, _ = roteirista.escreve(
        conversa(job_id, ep.id, "Roteiro"),
        ep.theme or next(iter(TEMA)),
        assunto=pedido.get("assunto", ""),
        angulo=pedido.get("angulo", ""),
        referencia=pedido.get("referencia", ""),
        tamanho=pedido.get("tamanho", "curto"),
        produto=produto,
        evitar=evitar,
        fato=pedido.get("fato"),
    )
    return r, avisos, usd


# ------------------------------------------------------------------ gravação
def opcoes(ep: Episode, produto: dict | None) -> filme.Opcoes:
    o = ep.options or {}
    r = ep.script or {}
    personagem = json.loads(st.get("personagem") or "{}")
    if o.get("roupa") in ROUPAS and o["roupa"] != personagem.get("roupa", "terno"):
        personagem = {
            "receita": com_roupa(personagem.get("receita") or RECEITA, o["roupa"]),
            "roupa": o["roupa"],
        }
    return filme.Opcoes(
        look=ep.look if ep.look in filme.VISUAIS else "papel",
        tamanho=o.get("tamanho") or st.get("video_size"),
        voz="nenhuma" if o.get("voz") == "nenhuma" else _voz(o.get("voz")),
        velocidade=float(o.get("velocidade") or st.get("voice_speed") or 1.05),
        musica=o.get("musica") or r.get("musica") or "codigo",
        vol_musica=float(o.get("vol_musica") if o.get("vol_musica") is not None else 0.45),
        vol_sons=float(o.get("vol_sons") if o.get("vol_sons") is not None else 1.0),
        nucleos=2 if st.get("render_cores") == "2" else 1,
        personagem=personagem,
        produto=produto,
        perfil=st.get("channel_handle"),
        legendas=o.get("legendas", True) is not False,
        extras=filme.animacao(o, {k: st.get(k) for k in filme.ANIMACAO}),
        tema=ep.theme or r.get("tema") or "",
        gancho=r.get("gancho") or "",
        selo=r.get("selo") or "",
        abertura=r.get("abertura") or "",
    )


def _voz(v: str | None) -> str:
    from ..tts import VOICES

    padrao = st.get("voice")
    return v if v in VOICES else (padrao if padrao in VOICES else "pm_alex")


def _muda(episode_id: int, **campos) -> None:
    with session_scope() as s:
        ep = s.get(Episode, episode_id)
        if ep:
            for k, v in campos.items():
                setattr(ep, k, v)


def run(ctx: Ctx, work: Path, out_dir: Path) -> list[dict]:
    eid = int(ctx.params["episode_id"])
    with session_scope() as s:
        ep = s.get(Episode, eid)
        if ep is None:
            raise CanalErro("Este vídeo foi apagado do painel.")
        prod = s.get(Product, ep.product_id) if ep.product_id else None
        produto = produto_dict(prod)
        s.expunge(ep)

    # roteiro (piloto automático): escreve agora, se ainda não existe
    if not (ep.script or {}).get("cenas"):
        ctx.report(2, "Escrevendo o roteiro")
        roteiro, avisos, usd = escreve_roteiro(ep, produto, ctx.job_id)
        for a in avisos:
            ctx.log(f"Roteiro: {a}")
        ctx.log(f"Roteiro: {roteiro.get('titulo')} ({len(roteiro['cenas'])} cenas, US$ {usd:.4f})")
        ep.script, ep.title = roteiro, (roteiro.get("titulo") or ep.title)[:300]
        esperar = (ep.options or {}).get("aprovar") == "roteiro"
        _muda(
            eid, script=roteiro, title=ep.title, status="aprovar_roteiro" if esperar else "gravando", error=""
        )
        if esperar:
            ctx.log("Roteiro esperando a sua aprovação no painel.")
            return []
        if ctx.cancelled():
            raise Cancelled()
    _muda(eid, status="gravando", error="", job_id=ctx.job_id)

    cenas = ep.script["cenas"]
    op = opcoes(ep, produto)
    minhas = vozes_gravadas(eid, len(cenas)) if (ep.options or {}).get("voz") == "minha" else {}
    if minhas:
        ctx.log(f"Usando a sua voz em {len(minhas)} de {len(cenas)} cenas")
    extra = None
    if op.look == "ia":
        extra = lambda video, plano: _cenas_ia(ctx, ep, op, work, video, plano)  # noqa: E731
    nome = filme.nome_arquivo(ep.title)
    feito = filme.faz(
        cenas,
        op,
        work,
        out_dir / f"{nome}.mp4",
        ref=f"ep{eid}",
        andou=ctx.report,
        log=ctx.log,
        cancelado=ctx.cancelled,
        falas_minhas=minhas,
        cache_voz=config.data_dir / "falas",
        musicas_minhas=config.data_dir / "musicas",
        antes_de_filmar=extra,
    )
    if not feito:
        raise Cancelled()
    custos.anota_ritmo(op.look, op.tamanho, feito.get("quadros", 0), feito.get("segundos", 0))
    ctx.log(
        f"Vídeo de {feito['dur']:.0f} s desenhado em {feito.get('segundos', 0):.0f} s, com {feito.get('memoria', 0)} MB de memória"
    )
    with session_scope() as s:
        gasto = custos.do_episodio(s, eid)
    ctx.log(
        f"Gasto com IA neste vídeo até aqui: R$ {gasto['brl']:.2f}"
        if gasto["usd"]
        else "Este vídeo não gastou nada com IA"
    )
    r = ep.script
    legenda = r.get("legenda") or ep.title
    if produto:
        legenda = f"{legenda}\n{produto['nome']}: link na bio."
    return [
        {
            "file": feito["video"],
            "thumb": feito["mini"],
            "title": ep.title,
            "caption": legenda,
            "hashtags": r.get("hashtags") or "#codigodafe",
            "duration": feito["dur"],
            "meta": {
                "episodio": eid,
                "look": op.look,
                "tema": ep.theme,
                "capa": str(Path(feito["capa"]).relative_to(config.media_dir)),
                "capa_ms": feito["capa_ms"],
                "abertura": ((feito.get("plano") or {}).get("abertura") or {}).get("nome", ""),
                "produto_id": produto["id"] if produto else None,
                # selo "gerado por IA" do TikTok: voz sintética ou cenas de IA
                "ia": op.look == "ia" or len(minhas) < len(cenas),
            },
        }
    ]


# ------------------------------------------------------------------ narração antes da hora (prévia com voz)
def falas(ep: Episode, produto: dict | None) -> tuple[filme.Opcoes, list[str], list[Path | None]]:
    """Opções, textos já trocados e o áudio de cada cena que já existe (o seu ou o da voz local)."""
    op = opcoes(ep, produto)
    textos = [c["texto"] for c in expande((ep.script or {}).get("cenas") or [], produto, op.perfil)]
    minhas = vozes_gravadas(ep.id, len(textos)) if (ep.options or {}).get("voz") == "minha" else {}
    arquivos: list[Path | None] = []
    for i, t in enumerate(textos):
        arq = minhas.get(i) or config.data_dir / "falas" / f"{voz.chave(t, op.voz, op.velocidade)}.wav"
        arquivos.append(arq if arq.is_file() and (i in minhas or op.voz != "nenhuma") else None)
    return op, textos, arquivos


def narra(ctx: Ctx, work: Path, out_dir: Path) -> list[dict]:
    """Grava só a narração, para a prévia do painel. Na gravação do vídeo ela é reaproveitada."""
    with session_scope() as s:
        ep = s.get(Episode, int(ctx.params["episode_id"]))
        if ep is None:
            raise CanalErro("Este vídeo foi apagado do painel.")
        produto = produto_dict(s.get(Product, ep.product_id) if ep.product_id else None)
        s.expunge(ep)
    op, textos, arquivos = falas(ep, produto)
    faltam = [t for t, a in zip(textos, arquivos, strict=True) if a is None]
    if faltam and op.voz != "nenhuma":
        voz.narra(
            faltam,
            config.data_dir / "falas",
            op.voz,
            op.velocidade,
            lambda f, n, aviso: ctx.report(
                5 + int(90 * f / max(1, n)), aviso or f"Gravando a narração ({f} de {n})"
            ),
            ctx.cancelled,
            op.nucleos,
        )
    return []


# ------------------------------------------------------------------ cenas de IA
def _cenas_ia(ctx: Ctx, ep: Episode, op: filme.Opcoes, work: Path, video: dict, plano: dict) -> None:
    from ..ia import IA

    o = ep.options or {}
    chave = st.get("openrouter_api_key")
    if not chave:
        raise CanalErro("O visual Arte com IA precisa da chave do OpenRouter (Configurações).")
    modo = o.get("ia_modo") if o.get("ia_modo") in custos.MODOS_IA else "cenario"
    modelo_img = o.get("modelo_imagem") or st.get("image_model")
    modelo_vid = o.get("modelo_video") or st.get("video_model")
    resolucao = o.get("resolucao") or "720p"
    duracoes = [c["dur"] for c in plano["cenas"]]
    with session_scope() as s:
        est = custos.estimativa(
            s, "ia", len(duracoes), sum(duracoes), op.tamanho, modo, modelo_img, modelo_vid, resolucao
        )
        custos.confere_orcamento(s, est["usd"])
    ctx.log(f"Custo previsto da IA: US$ {est['usd']:.2f} (R$ {est['brl']:.2f})")

    def gasto(kind: str, modelo: str, usd: float, units: float, nota: str) -> None:
        custos.registra(kind, modelo, usd, units, "ia", ctx.job_id, ep.id, nota)

    cenas_ia.prepara(
        IA(chave),
        conversa(ctx.job_id, ep.id, "Descrição das cenas"),
        ep.script["cenas"],
        video,
        plano,
        modo=modo,
        modelo_imagem=modelo_img,
        modelo_video=modelo_vid,
        resolucao=resolucao,
        guarda=config.data_dir / "ia" / f"ep_{ep.id}",
        pasta=work,
        personagem=op.personagem or {"receita": RECEITA},
        arte=o.get("arte") or st.get("arte"),
        gasto=gasto,
        andou=ctx.report,
        log=ctx.log,
        cancelado=ctx.cancelled,
    )


# ------------------------------------------------------------------ depois de gravar
def terminou(episode_id: int, video_ids: list[int]) -> None:
    """Liga o vídeo ao episódio e decide o próximo passo: aprovar, esperar o horário ou postar."""
    if not video_ids:
        return
    with session_scope() as s:
        ep = s.get(Episode, episode_id)
        if ep is None:
            return
        ep.video_id, ep.error = video_ids[0], ""
        o = ep.options or {}
        if o.get("aprovar") == "video":
            ep.status = "aprovar_video"
            return
        ep.status = "pronto"
        agora = datetime.now(timezone.utc)
        if ep.scheduled_for and _utc(ep.scheduled_for) > agora:
            return  # o piloto posta na hora marcada
        liga = not publicador.pronto_para(publicador.caminho(o.get("publicar", "")))
        if ep.scheduled_for or (o.get("postar", publicador.todo_video()) and liga):
            posta(s, ep)  # sem conta conectada o vídeo só fica pronto: o painel mostra o que falta ligar


def posta(s, ep: Episode) -> bool:
    """Coloca o vídeo na fila de postagem. False quando a escolha é só guardar."""
    v = s.get(Video, ep.video_id) if ep.video_id else None
    if v is None:
        ep.status, ep.error = "erro", "O vídeo não existe mais."
        return False
    o = ep.options or {}
    escolha = publicador.caminho(o.get("publicar", ""))
    falta = publicador.pronto_para(escolha)
    if falta:
        ep.error = falta
        return False
    job = publicador.enfileira(s, v, escolha, ep.id, o.get("post_raiz"))
    if job is None:
        return False
    ep.status, ep.error = "postando", ""
    return True


def falhou(episode_id: int, erro: str, cancelado: bool = False) -> None:
    with session_scope() as s:
        ep = s.get(Episode, episode_id)
        if ep is None:
            return
        ep.status, ep.error = ("roteiro", "") if cancelado else ("erro", erro[:1500])


def ideia_usada(s, idea_id: int | None) -> None:
    i = s.get(Idea, idea_id) if idea_id else None
    if i:
        i.status = "usada"


def _utc(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def previsto(ep: Episode, s) -> dict:
    """Estimativa de custo e tempo para este episódio."""
    o = ep.options or {}
    cenas = (ep.script or {}).get("cenas") or []
    seg = duracao_estimada(cenas, float(o.get("velocidade") or 1.05)) if cenas else 40.0
    return custos.estimativa(
        s,
        ep.look,
        len(cenas) or 7,
        seg,
        o.get("tamanho") or st.get("video_size", s),
        o.get("ia_modo") or "cenario",
        o.get("modelo_imagem") or "",
        o.get("modelo_video") or "",
        o.get("resolucao") or "720p",
        roteiro_ia=not cenas and not ep.slug,
    )
