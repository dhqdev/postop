"""Quanto custa cada vídeo: estimativa antes de gravar, o que foi cobrado de verdade, saldo e teto do mês.

Os preços abaixo são um retrato do site do OpenRouter (dez/2026) e servem de ponto de partida. O botão
"Atualizar preços" busca os valores do dia e, depois dos primeiros usos, a média do que foi cobrado de
verdade passa a valer no lugar da tabela.
"""

from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from . import settings_store as st
from .db import Expense, Job, Video, iso, session_scope

RETRATO = "2026-12"


class OrcamentoErro(RuntimeError):
    pass


@dataclass(frozen=True)
class Modelo:
    id: str
    nome: str
    usd: float  # por imagem, ou por segundo de vídeo
    nota: str
    referencias: bool = True  # aceita imagem de referência (para manter o personagem)
    duracoes: tuple[int, ...] = ()
    resolucoes: tuple[tuple[str, float], ...] = ()  # vídeo: (resolução, US$ por segundo sem áudio)


IMAGENS: tuple[Modelo, ...] = (
    Modelo(
        "bytedance-seed/seedream-4.5", "Seedream 4.5", 0.040, "Equilíbrio: bonito, com preço fixo por imagem."
    ),
    Modelo("black-forest-labs/flux.2-klein-4b", "FLUX.2 klein", 0.014, "A mais barata. Boa para cenários."),
    Modelo("black-forest-labs/flux.2-pro", "FLUX.2 pro", 0.045, "Muito detalhe; mantém bem o personagem."),
    Modelo("google/gemini-3.1-flash-image", "Nano Banana 2", 0.067, "A melhor em repetir o seu personagem."),
    Modelo("qwen/qwen-image-3", "Qwen Image 3", 0.030, "Barata e colorida."),
)
VIDEOS: tuple[Modelo, ...] = (
    Modelo(
        "google/veo-3.1-lite",
        "Veo 3.1 Lite",
        0.03,
        "Melhor custo-benefício. Aceita a primeira imagem.",
        duracoes=(4, 6, 8),
        resolucoes=(("720p", 0.03), ("1080p", 0.05)),
    ),
    Modelo(
        "x-ai/grok-imagine-video",
        "Grok Imagine Video",
        0.05,
        "Movimento mais solto.",
        duracoes=tuple(range(1, 16)),
        resolucoes=(("480p", 0.05), ("720p", 0.07)),
    ),
    Modelo(
        "alibaba/wan-3.0",
        "Wan 3.0",
        0.05,
        "Aceita cenas mais longas.",
        duracoes=(5, 10),
        resolucoes=(("480p", 0.05), ("720p", 0.10), ("1080p", 0.20)),
    ),
)
IMAGEM = {m.id: m for m in IMAGENS}
VIDEO = {m.id: m for m in VIDEOS}
ROTEIRO_USD = 0.0016  # ~8 mil tokens lidos + 2 mil escritos no modelo de texto padrão
RADAR_USD = 0.025  # até três buscas na web mais a leitura das páginas
PROMPTS_USD = 0.0008  # descrever as cenas para a IA de imagem

# O que cada visual faz com a IA (o resto do vídeo é sempre feito por código, sem custo)
MODOS_IA = {
    "cenario": "IA só nos cenários",
    "cena": "IA desenha as cenas",
    "video": "IA em vídeo",
}

# quadros por segundo desenhados até a VM mostrar o ritmo dela (medido na máquina ARM do GitHub, com folga)
RITMO_PADRAO = {
    "papel": 9.0,
    "gibi": 11.2,
    "neon": 7.5,
    "vitral": 7.9,
    "cordel": 11.1,
    "jornal": 7.5,
    "giz": 9.6,
    "planta": 10.4,
    "game": 13.6,
    "hacker": 6.8,
    "mosaico": 6.6,
    "aquarela": 8.5,
    "cartaz": 9.5,
    "feltro": 7.4,
    "ia": 7.8,
}


# ------------------------------------------------------------------ dólar
def dolar() -> float:
    """R$ que cada US$ 1 custa de verdade: cotação + IOF do cartão + taxa do OpenRouter."""
    return numero("usd_brl", 5.73) * (1 + numero("usd_taxas", 9.0) / 100)


def numero(chave: str, padrao: float) -> float:
    try:
        return float(str(st.get(chave) or padrao).replace(",", "."))
    except ValueError:
        return padrao


def reais(usd: float) -> float:
    return round(usd * dolar(), 4)


# ------------------------------------------------------------------ preços
def _guardados() -> dict:
    try:
        return json.loads(st.get("precos") or "{}")
    except ValueError:
        return {}


def _media_real(db: Session, *filtro) -> float | None:
    """Média por unidade das últimas cobranças de verdade (a partir de 3)."""
    linhas = db.execute(
        select(Expense.usd, Expense.units)
        .where(Expense.usd > 0, *filtro)
        .order_by(Expense.id.desc())
        .limit(24)
    ).all()
    unidades = sum(u or 0 for _, u in linhas)
    return sum(v for v, _ in linhas) / unidades if len(linhas) >= 3 and unidades else None


def preco_imagem(db: Session, modelo: str) -> tuple[float, str]:
    """(US$ por imagem, de onde veio o número)"""
    if real := _media_real(db, Expense.model == modelo):
        return real, "média do que já foi cobrado"
    vivo = _guardados().get("imagens", {}).get(modelo)
    if vivo:
        return float(vivo), "preço do dia no OpenRouter"
    m = IMAGEM.get(modelo)
    return (m.usd, f"tabela de {RETRATO}") if m else (0.07, "modelo fora da tabela: valor alto por segurança")


def preco_video(db: Session, modelo: str, resolucao: str = "720p") -> tuple[float, str]:
    if real := _media_real(db, Expense.model == f"{modelo}@{resolucao}"):
        return real, "média do que já foi cobrado"
    vivo = _guardados().get("videos", {}).get(modelo, {})
    if vivo.get(resolucao):
        return float(vivo[resolucao]), "preço do dia no OpenRouter"
    m = VIDEO.get(modelo)
    if m:
        tabela = dict(m.resolucoes)
        return tabela.get(resolucao, max(tabela.values())), f"tabela de {RETRATO}"
    return 0.12, "modelo fora da tabela: valor alto por segurança"


def segundos_cobrados(modelo: str, dur: float) -> int:
    """A IA de vídeo só vende durações fixas: escolhe a menor que cobre a cena (o resto vai e volta)."""
    m = VIDEO.get(modelo)
    opcoes = m.duracoes if m and m.duracoes else (4, 6, 8)
    # uma cena longa usa ida e volta do mesmo trecho, então metade da duração já resolve
    return next((d for d in opcoes if d >= min(dur, 6) - 0.4), opcoes[-1])


# ------------------------------------------------------------------ estimativa
def estimativa(
    db: Session,
    look: str,
    cenas: int,
    segundos: float,
    tamanho: str = "cheio",
    ia_modo: str = "cenario",
    modelo_imagem: str = "",
    modelo_video: str = "",
    resolucao: str = "720p",
    roteiro_ia: bool = False,
) -> dict:
    """Custo em US$ e R$ e tempo de VM para um vídeo com esse visual."""
    itens: list[dict] = []
    if roteiro_ia:
        real = _media_real(db, Expense.kind == "roteiro", Expense.note == "Roteiro")
        itens.append(
            _item("Roteiro escrito pela IA", 1, real or ROTEIRO_USD, "média real" if real else "estimativa")
        )
    if look == "ia":
        modelo_imagem = modelo_imagem or st.get("image_model")
        modelo_video = modelo_video or st.get("video_model")
        usd, fonte = preco_imagem(db, modelo_imagem)
        itens.append(_item("Descrição das cenas", 1, PROMPTS_USD, "estimativa"))
        itens.append(_item(f"Imagens ({_nome(IMAGEM, modelo_imagem)})", cenas, usd, fonte))
        if ia_modo == "video":
            meio = max(1, cenas - 2)
            s = segundos_cobrados(modelo_video, segundos / max(1, cenas))
            por_s, fonte = preco_video(db, modelo_video, resolucao)
            itens.append(
                _item(f"Vídeo ({_nome(VIDEO, modelo_video)}, {meio} cenas de {s} s)", meio * s, por_s, fonte)
            )
    usd = sum(i["usd"] for i in itens)
    return {
        "usd": round(usd, 4),
        "brl": round(reais(usd), 2),
        "dolar": round(dolar(), 2),
        "itens": itens,
        "minutos_vm": tempo_vm(look, tamanho, segundos),
        "gratis": usd == 0,
    }


def _item(nome: str, qtd: float, unit: float, fonte: str) -> dict:
    return {
        "nome": nome,
        "qtd": qtd,
        "unit_usd": round(unit, 5),
        "usd": round(qtd * unit, 5),
        "brl": reais(qtd * unit),
        "fonte": fonte,
    }


def _nome(tabela: dict, chave: str) -> str:
    return tabela[chave].nome if chave in tabela else chave.split("/")[-1]


def tempo_vm(look: str, tamanho: str, segundos: float) -> float:
    """Minutos que a VM leva para gravar: narração + desenho no ritmo que ela já mostrou."""
    fps = ritmo().get(f"{look}:{tamanho}") or RITMO_PADRAO.get(look, 9.0) * (2.1 if tamanho == "leve" else 1)
    return round((segundos * 30 / max(1.0, fps) + segundos * 0.9 + 25) / 60, 1)


def ritmo() -> dict:
    try:
        return json.loads(st.get("ritmo") or "{}")
    except ValueError:
        return {}


def anota_ritmo(look: str, tamanho: str, quadros: int, segundos: float) -> None:
    """Aprende a velocidade desta máquina (média móvel)."""
    if quadros < 100 or segundos <= 0:
        return
    r, k = ritmo(), f"{look}:{tamanho}"
    novo = quadros / segundos
    r[k] = round(novo if k not in r else r[k] * 0.6 + novo * 0.4, 2)
    st.set_many({"ritmo": json.dumps(r)})


# ------------------------------------------------------------------ gastos
def registra(
    kind: str,
    model: str,
    usd: float,
    units: float = 1.0,
    look: str = "",
    job_id: int | None = None,
    episode_id: int | None = None,
    note: str = "",
) -> int:
    """Anota um gasto (e soma no trabalho da fila, se houver). Devolve o número da anotação."""
    with session_scope() as s:
        gasto = Expense(
            kind=kind,
            model=model[:120],
            usd=float(usd or 0),
            units=float(units or 0),
            look=look,
            job_id=job_id,
            episode_id=episode_id,
            note=note[:300],
        )
        s.add(gasto)
        s.flush()
        if job_id and usd:  # a soma é feita no banco: duas imagens pagas ao mesmo tempo não se atropelam
            total = func.coalesce(Job.cost_usd, 0.0) + float(usd)
            s.execute(update(Job).where(Job.id == job_id).values(cost_usd=total))
        return gasto.id


def fuso() -> ZoneInfo:
    try:
        return ZoneInfo(st.get("timezone") or "America/Sao_Paulo")
    except Exception:  # noqa: BLE001 - fuso digitado errado não pode derrubar o painel
        return ZoneInfo("America/Sao_Paulo")


def inicio_do_mes(agora: datetime | None = None, voltar: int = 0) -> datetime:
    local = (agora or datetime.now(timezone.utc)).astimezone(fuso())
    ano, mes = local.year, local.month - voltar
    while mes < 1:
        ano, mes = ano - 1, mes + 12
    return datetime(ano, mes, 1, tzinfo=fuso()).astimezone(timezone.utc)


def gasto_mes(db: Session, agora: datetime | None = None) -> float:
    q = select(func.coalesce(func.sum(Expense.usd), 0.0)).where(Expense.created_at >= inicio_do_mes(agora))
    return float(db.execute(q).scalar() or 0.0)


def gasto_desde(db: Session, quando: datetime) -> float:
    quando = quando.astimezone(
        timezone.utc
    )  # o SQLite guarda sem fuso: comparar em outra hora daria outro dia
    q = select(func.coalesce(func.sum(Expense.usd), 0.0)).where(Expense.created_at >= quando)
    return float(db.execute(q).scalar() or 0.0)


def _hora(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def por_video(db: Session, videos: list[Video]) -> dict[int, dict]:
    """O que cada vídeo gastou com IA, item por item, do jeito que o OpenRouter cobrou.

    O roteiro e as imagens pagas antes de o vídeo ficar pronto (até numa gravação que falhou) contam no vídeo que
    saiu delas. Gravar de novo soma só o que for novo, porque o que já foi pago é reaproveitado.
    """
    episodios = {int(e) for v in videos if (e := (v.meta or {}).get("episodio"))}
    trabalhos = {v.job_id: v.id for v in videos if v.job_id}
    contas: dict[int, list[Expense]] = {v.id: [] for v in videos}
    if not episodios and not trabalhos:
        return {}
    gravacoes: dict[int, list[Video]] = {}
    if episodios:
        for v in db.execute(
            select(Video).where(Video.meta["episodio"].as_integer().in_(episodios)).order_by(Video.id)
        ).scalars():
            gravacoes.setdefault(int(v.meta["episodio"]), []).append(v)
    gastos = select(Expense).where(
        Expense.usd > 0, or_(Expense.episode_id.in_(episodios), Expense.job_id.in_(trabalhos))
    )
    for e in db.execute(gastos.order_by(Expense.id)).scalars():
        dono = trabalhos.get(e.job_id)
        if dono is None:
            feitos = gravacoes.get(e.episode_id or 0, [])
            dono = next((v.id for v in feitos if e.job_id and v.job_id == e.job_id), None) or next(
                (v.id for v in feitos if _hora(v.created_at) >= _hora(e.created_at)), None
            )
        if dono in contas:
            contas[dono].append(e)
    return {k: _conta(linhas) for k, linhas in contas.items()}


def do_episodio(db: Session, episode_id: int) -> dict:
    """Tudo o que já foi gasto com um vídeo que ainda está sendo feito."""
    return _conta(
        db.execute(select(Expense).where(Expense.usd > 0, Expense.episode_id == episode_id)).scalars().all()
    )


def _conta(linhas: list[Expense]) -> dict:
    itens: dict[tuple, dict] = {}
    for e in linhas:
        i = itens.setdefault((e.kind, e.model), {"tipo": e.kind, "modelo": e.model, "qtd": 0.0, "usd": 0.0})
        i["qtd"] += e.units or 0
        i["usd"] += e.usd
    usd = sum(i["usd"] for i in itens.values())
    return {
        "usd": round(usd, 5),
        "brl": reais(usd),
        "itens": [
            {**i, "qtd": round(i["qtd"], 1), "usd": round(i["usd"], 5), "brl": reais(i["usd"])}
            for i in sorted(itens.values(), key=lambda x: -x["usd"])
        ],
    }


def liga_ao_episodio(db: Session, ids: list[int], episode_id: int) -> None:
    """O roteiro escrito antes de o vídeo existir passa a contar na conta dele."""
    if ids:
        db.execute(
            update(Expense)
            .where(Expense.id.in_(ids[:50]), Expense.episode_id.is_(None), Expense.job_id.is_(None))
            .values(episode_id=episode_id)
        )


def teto_brl() -> float:
    return numero("budget_brl", 50.0)


def confere_orcamento(db: Session, usd: float) -> None:
    """Barra o gasto antes de acontecer quando ele passaria do teto do mês (0 = sem teto)."""
    teto = teto_brl()
    if teto <= 0 or usd <= 0:
        return
    ja = reais(gasto_mes(db))
    if ja + reais(usd) > teto:
        raise OrcamentoErro(
            f"Este gasto (R$ {_br(reais(usd))}) passaria do seu teto de R$ {_br(teto)} por mês. Já foram R$ {_br(ja)}. "
            "Aumente o teto na aba Custos ou use um visual sem IA."
        )


def _br(v: float) -> str:
    return f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def resumo(db: Session, agora: datetime | None = None) -> dict:
    """Tudo o que a aba Custos mostra."""
    agora = agora or datetime.now(timezone.utc)
    tz, desde = fuso(), agora - timedelta(days=30)
    linhas = (
        db.execute(
            select(Expense)
            .where(Expense.created_at >= min(desde, inicio_do_mes(agora, 5)))
            .order_by(Expense.id)
        )
        .scalars()
        .all()
    )
    dias = {(agora.astimezone(tz) - timedelta(days=i)).date().isoformat(): {} for i in range(29, -1, -1)}
    meses = {inicio_do_mes(agora, i).astimezone(tz).strftime("%Y-%m"): 0.0 for i in range(5, -1, -1)}
    tipos: dict[str, float] = {}
    modelos: dict[str, dict] = {}
    hoje, mes_atual = agora.astimezone(tz).date().isoformat(), agora.astimezone(tz).strftime("%Y-%m")
    for e in linhas:
        quando = (
            e.created_at if e.created_at.tzinfo else e.created_at.replace(tzinfo=timezone.utc)
        ).astimezone(tz)
        d, m = quando.date().isoformat(), quando.strftime("%Y-%m")
        if d in dias:
            dias[d][e.kind] = dias[d].get(e.kind, 0.0) + e.usd
        if m in meses:
            meses[m] += e.usd
        if m == mes_atual:
            tipos[e.kind] = tipos.get(e.kind, 0.0) + e.usd
            x = modelos.setdefault(e.model or "sem nome", {"tipo": e.kind, "usd": 0.0, "usos": 0})
            x["usd"] += e.usd
            x["usos"] += 1
    ultimas = [
        {
            "id": e.id,
            "tipo": e.kind,
            "modelo": e.model,
            "usd": round(e.usd, 5),
            "brl": reais(e.usd),
            "nota": e.note,
            "visual": e.look,
            "episodio": e.episode_id,
            "quando": iso(e.created_at),
        }
        for e in linhas[-25:][::-1]
    ]
    videos = db.execute(select(Video).order_by(Video.id.desc()).limit(40)).scalars().all()
    contas = por_video(db, list(videos))
    feitos = [
        {
            "id": v.id,
            "titulo": v.title,
            "visual": (v.meta or {}).get("look", ""),
            "mini": f"/media/{v.thumb_path}" if v.thumb_path else "",
            "quando": iso(v.created_at),
            **(contas.get(v.id) or _conta([])),
        }
        for v in videos
    ]
    do_mes = [v for v, x in zip(feitos, videos, strict=True) if _hora(x.created_at) >= inicio_do_mes(agora)]
    mes = gasto_mes(db, agora)
    teto = teto_brl()
    return {
        "mes_usd": round(mes, 4),
        "mes_brl": round(reais(mes), 2),
        "hoje_brl": round(reais(sum(dias[hoje].values())), 4),
        "semana_brl": round(reais(gasto_desde(db, agora - timedelta(days=7))), 4),
        "total_brl": round(reais(gasto_desde(db, datetime(2020, 1, 1, tzinfo=timezone.utc))), 2),
        "videos_mes": len(do_mes),
        "media_video_brl": round(sum(v["brl"] for v in do_mes) / len(do_mes), 4) if do_mes else 0,
        "videos": feitos,
        "por_modelo": [
            {"modelo": k, "tipo": x["tipo"], "usos": x["usos"], "brl": round(reais(x["usd"]), 4)}
            for k, x in sorted(modelos.items(), key=lambda q: -q[1]["usd"])
        ],
        "teto_brl": teto,
        "usado_pct": round(min(100.0, 100 * reais(mes) / teto), 1) if teto > 0 else 0,
        "dolar": round(dolar(), 3),
        "cotacao": numero("usd_brl", 5.73),
        "taxas": numero("usd_taxas", 9.0),
        "por_tipo": {k: round(reais(v), 4) for k, v in tipos.items()},
        "dias": [{"dia": d, **{k: round(reais(x), 4) for k, x in v.items()}} for d, v in dias.items()],
        "meses": [{"mes": m, "brl": round(reais(v), 2)} for m, v in meses.items()],
        "ultimas": ultimas,
        "precos_em": _guardados().get("quando", ""),
    }


def planilha(db: Session) -> str:
    """Todos os gastos em CSV, no formato que o Excel e o Google Planilhas brasileiros abrem direto."""
    nomes = dict(db.execute(select(Video.job_id, Video.title).where(Video.job_id.is_not(None))).all())
    saida = io.StringIO()
    w = csv.writer(saida, delimiter=";")
    w.writerow(["quando", "tipo", "modelo", "quantidade", "dolar", "reais", "anotacao", "video"])
    br = lambda v, n: f"{v:.{n}f}".replace(".", ",")  # noqa: E731
    for e in db.execute(select(Expense).order_by(Expense.id.desc()).limit(20000)).scalars():
        w.writerow(
            [
                _hora(e.created_at).astimezone(fuso()).strftime("%d/%m/%Y %H:%M"),
                e.kind,
                e.model,
                br(e.units or 0, 1),
                br(e.usd, 5),
                br(reais(e.usd), 4),
                _sem_formula(e.note),
                _sem_formula(nomes.get(e.job_id) or ""),
            ]
        )
    return saida.getvalue()


def _sem_formula(txt: str) -> str:
    """Um título que começa com = ou + viraria conta na planilha."""
    return "'" + txt if txt[:1] in ("=", "+", "-", "@") else txt


# ------------------------------------------------------------------ preços do dia
def atualiza_precos(ia) -> dict:
    """Busca os preços de hoje no OpenRouter (consulta grátis) e guarda."""
    novos: dict = {"imagens": {}, "videos": {}, "quando": datetime.now(timezone.utc).isoformat()}
    conhecidas = {st.get("image_model"), *IMAGEM}
    for m in ia.modelos_imagem():
        if m["id"] in conhecidas:
            preco = ia.preco_imagem(m["id"])
            if preco:
                novos["imagens"][m["id"]] = preco
    for m in ia.modelos_video():
        if m["id"] in VIDEO or m["id"] == st.get("video_model"):
            tabela = le_skus(m.get("pricing_skus") or {})
            if tabela:
                novos["videos"][m["id"]] = tabela
    st.set_many({"precos": json.dumps(novos)})
    return novos


def le_skus(skus: dict) -> dict[str, float]:
    """Preço por segundo em cada resolução, a partir dos nomes que o OpenRouter usa (sem áudio)."""
    tabela: dict[str, float] = {}
    for nome, valor in skus.items():
        try:
            v = float(valor)
        except (TypeError, ValueError):
            continue
        n = str(nome).lower()
        if (
            v <= 0
            or not math.isfinite(v)
            or "token" in n
            or ("audio" in n and not any(x in n for x in ("no_audio", "without_audio", "silent")))
        ):
            continue
        for r in ("480p", "720p", "768p", "1080p"):
            if r in n:
                tabela[r] = min(v, tabela.get(r, v))
        if n in ("second", "per_second", "duration_seconds", "video_second"):
            for r in ("480p", "720p", "1080p"):
                tabela.setdefault(r, v)
    return tabela


def modelos_para_tela(db: Session) -> dict:
    def linha(m: Modelo, preco: tuple[float, str]) -> dict:
        d = asdict(m)
        d["resolucoes"] = [r for r, _ in m.resolucoes]
        return {**d, "usd": round(preco[0], 5), "brl": round(reais(preco[0]), 3), "fonte": preco[1]}

    return {
        "imagens": [linha(m, preco_imagem(db, m.id)) for m in IMAGENS],
        "videos": [linha(m, preco_video(db, m.id, m.resolucoes[0][0])) for m in VIDEOS],
        "modos": MODOS_IA,
    }
