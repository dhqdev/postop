"""Piloto automático: enche a agenda do canal e posta na hora marcada, dentro do seu teto de gasto.

O worker chama `passo()` a cada minuto. Para cada horário que se aproxima, o piloto cria um episódio
(tema e visual em rodízio), escreve ou reaproveita um roteiro, grava com antecedência e posta no horário.
Os assuntos quentes (polêmica e atualidade) têm a maior parte da agenda, e o radar procura na web o que
está acontecendo para eles nunca ficarem velhos.
"""

from __future__ import annotations

import json
import logging
import re
import shutil
import time
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import custos, publicador, rede, saldo
from . import settings_store as st
from .config import config
from .db import Episode, Idea, Job, Product, Video, session_scope
from .estudio import roteirista
from .estudio.filme import FORMATOS, GRATIS, VISUAIS, formatos_do
from .estudio.roteiro import QUENTES, TEMAS, prontos
from .pipelines import canal

log = logging.getLogger("postop.piloto")

PADRAO: dict = {
    "ligado": False,
    "horarios": ["19:00"],
    "dias": [0, 1, 2, 3, 4, 5, 6],  # 0 = segunda
    # quantas vezes cada visual entra no rodízio (0 = não entra)
    "visuais": {k: 2 if k == "papel" else 1 for k in GRATIS} | {"ia": 0},
    "formatos": ["variado", "cabecao", "palito"],  # formatos de personagem, um por vídeo, em rodízio
    "ia_modo": "cenario",
    "roteiro": "prontos_ia",  # prontos_ia | prontos | ia
    "tamanho_roteiro": "curto",
    "aprovar": "nenhuma",  # nenhuma | radar (só o que fala de notícia) | roteiro | video
    "antecedencia_h": 6,
    "produto_cada": 4,  # 0 = nunca
    "quentes": 75,  # de cada 100 vídeos, quantos são de polêmica ou do momento
    "radar": "diario",  # diario | semanal | nao: procurar na web o que está acontecendo
}
FRESCO = timedelta(days=10)  # ideia do radar mais velha do que isso não é mais notícia
# visuais que têm a cara do tema: ganham uma ajuda no rodízio
COMBINA = {
    "polemica": ("jornal", "cartaz", "gibi"),
    "atual": ("jornal", "hacker", "cartaz"),
    "perguntas": ("gibi", "cartaz", "papel"),
    "ia_fe": ("neon", "hacker", "planta"),
    "seguranca": ("hacker", "planta", "neon"),
    "vida_digital": ("game", "neon", "papel"),
    "biblia_dev": ("giz", "hacker", "planta"),
    "parabolas": ("cordel", "vitral", "feltro"),
    "herois": ("gibi", "game", "mosaico"),
    "historia": ("cordel", "planta", "jornal"),
    "devocional": ("aquarela", "vitral", "feltro"),
    "familia": ("feltro", "aquarela", "giz"),
    "carreira": ("planta", "giz", "cartaz"),
    "ferramentas": ("giz", "planta", "papel"),
}
ESPERANDO = ("aprovar_roteiro", "aprovar_video")
ATRASO_MAX = timedelta(hours=12)  # depois disso o piloto não posta mais sozinho o que ficou para trás


# ------------------------------------------------------------------ configuração
def opcoes() -> dict:
    try:
        salvo = json.loads(st.get("piloto") or "{}")
    except ValueError:
        salvo = {}
    o = {**PADRAO, **{k: v for k, v in salvo.items() if k in PADRAO}}
    o["visuais"] = {k: int(o["visuais"].get(k, PADRAO["visuais"][k])) for k in VISUAIS}
    return o


def salva(dados: dict) -> dict:
    """Confere e guarda. Levanta ValueError com uma frase clara quando algo não serve."""
    o = {**opcoes(), **{k: v for k, v in dados.items() if k in PADRAO}}
    o["ligado"] = bool(o["ligado"])
    horas = sorted({_hora(h) for h in o["horarios"] if str(h).strip()})
    if o["ligado"] and not horas:
        raise ValueError("Escolha pelo menos um horário.")
    if len(horas) > 6:
        raise ValueError("No máximo 6 vídeos por dia.")
    o["horarios"] = horas
    o["dias"] = sorted({int(d) for d in o["dias"] if 0 <= int(d) <= 6})
    if o["ligado"] and not o["dias"]:
        raise ValueError("Escolha pelo menos um dia da semana.")
    o["visuais"] = {k: max(0, min(5, int(o["visuais"].get(k, 0)))) for k in VISUAIS}
    if o["ligado"] and not any(o["visuais"].values()):
        raise ValueError("Escolha pelo menos um visual.")
    o["formatos"] = [k for k in FORMATOS if k in o["formatos"]] or ["variado"]
    if o["roteiro"] not in ("prontos_ia", "prontos", "ia"):
        o["roteiro"] = PADRAO["roteiro"]
    if o["aprovar"] not in ("nenhuma", "radar", "roteiro", "video"):
        o["aprovar"] = PADRAO["aprovar"]
    if o["radar"] not in ("diario", "semanal", "nao"):
        o["radar"] = PADRAO["radar"]
    o["quentes"] = max(0, min(100, int(o["quentes"])))
    if o["tamanho_roteiro"] not in ("curto", "medio"):
        o["tamanho_roteiro"] = "curto"
    if o["ia_modo"] not in custos.MODOS_IA:
        o["ia_modo"] = "cenario"
    o["antecedencia_h"] = max(1, min(48, int(o["antecedencia_h"])))
    o["produto_cada"] = max(0, min(20, int(o["produto_cada"])))
    st.set_many({"piloto": json.dumps(o)})
    return o


def _hora(h: str) -> str:
    m = re.fullmatch(r"\s*(\d{1,2})[:h]?(\d{2})?\s*", str(h))
    if not m or int(m[1]) > 23 or int(m[2] or 0) > 59:
        raise ValueError(f"Horário inválido: {h}. Use, por exemplo, 19:00.")
    return f"{int(m[1]):02d}:{int(m[2] or 0):02d}"


def temas_ligados() -> list[str]:
    try:
        fora = set(json.loads(st.get("temas_off") or "[]"))
    except ValueError:
        fora = set()
    return [t.key for t in TEMAS if t.key not in fora]


# ------------------------------------------------------------------ agenda
def proximos(o: dict, agora: datetime, quantos: int = 12) -> list[datetime]:
    """Os próximos horários da agenda (em UTC)."""
    tz, saida = custos.fuso(), []
    hoje = agora.astimezone(tz).date()
    if not o["dias"] or not o["horarios"]:
        return []
    for d in range(0, 60):
        dia: date = hoje + timedelta(days=d)
        if dia.weekday() not in o["dias"]:
            continue
        for h in o["horarios"]:
            hh, mm = map(int, h.split(":"))
            quando = datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=tz).astimezone(timezone.utc)
            if quando > agora:
                saida.append(quando)
                if len(saida) >= quantos:
                    return saida
    return saida


def silencio(quando: datetime) -> tuple[int, int] | None:
    """O período de silêncio que contém este momento: (hora de início, hora de fim)."""
    m = re.fullmatch(
        r"\s*(\d{1,2})\s*(?:h|:00)?\s*(?:-|a|às|até)\s*(\d{1,2})\s*(?:h|:00)?\s*", st.get("quiet_hours") or ""
    )
    if not m:
        return None
    a, b = int(m[1]) % 24, int(m[2]) % 24
    h = quando.astimezone(custos.fuso()).hour
    dentro = a <= h < b if a < b else (h >= a or h < b)
    return (a, b) if dentro and a != b else None


def hora_de_gravar(slot: datetime, antecedencia_h: int) -> datetime:
    """Quando começar: a antecedência pedida ou, se cair no silêncio, um pouco antes dele."""
    inicio = slot - timedelta(hours=antecedencia_h)
    s = silencio(inicio)
    if not s:
        return inicio
    local = inicio.astimezone(custos.fuso())
    comeco = local.replace(hour=s[0], minute=0, second=0, microsecond=0)
    if comeco > local:
        comeco -= timedelta(days=1)
    return (comeco - timedelta(minutes=45)).astimezone(timezone.utc)


# ------------------------------------------------------------------ escolhas
def escolhe_visual(o: dict, usados: list[str], tema: str = "") -> str:
    """Rodízio por peso: entra quem está mais atrasado, com preferência para os que têm a cara do tema.

    `usados`: do mais novo para o mais antigo. O visual do último vídeo só se repete se for o único.
    """
    pesos = {k: v for k, v in o["visuais"].items() if v > 0} or {"papel": 1}
    if len(pesos) > 1 and usados:
        pesos.pop(usados[0], None)
    total, n = sum(pesos.values()), len(usados) + 1
    cara = COMBINA.get(tema, ())
    return max(
        pesos, key=lambda k: (pesos[k] / total * n - usados.count(k) + (0.75 if k in cara else 0), pesos[k])
    )


def escolhe_formato(o: dict, usados: list[str], visual: str = "papel") -> str:
    """O formato ligado que não aparece há mais tempo e que existe neste visual. `usados`: do mais novo para o mais antigo."""
    servem = [f for f in o["formatos"] if f in formatos_do(visual)] or ["variado"]
    return max(servem, key=lambda f: usados.index(f) if f in usados else len(usados))


def vez_de_quente(o: dict, usados: list[str]) -> bool:
    """O próximo vídeo é de assunto quente? Segue a parte pedida, olhando os últimos vinte."""
    parte, ultimos = o["quentes"] / 100, usados[:19]
    quentes, n = sum(t in QUENTES for t in ultimos), len(ultimos) + 1
    return parte > 0 and parte * n - quentes >= (1 - parte) * n - (len(ultimos) - quentes)


def escolhe_tema(ligados: list[str], usados: list[str]) -> list[str]:
    """Do tema mais esquecido para o mais recente."""
    ultimo = {t: i for i, t in enumerate(usados)}  # usados: do mais novo para o mais antigo
    return sorted(ligados, key=lambda t: -ultimo.get(t, 10_000))


def _proximo_produto(s: Session, o: dict) -> Product | None:
    if not o["produto_cada"]:
        return None
    ultimos = (
        s.execute(
            select(Episode.product_id).where(Episode.origin == "piloto").order_by(Episode.id.desc()).limit(60)
        )
        .scalars()
        .all()
    )
    sem = next((i for i, p in enumerate(ultimos) if p), len(ultimos))
    if sem < o["produto_cada"] - 1:
        return None
    ativos = s.execute(select(Product).where(Product.active.is_(True)).order_by(Product.id)).scalars().all()
    if not ativos:
        return None
    # o produto divulgado há mais tempo
    vistos = {p: i for i, p in enumerate(x for x in ultimos if x)}
    return max(ativos, key=lambda p: vistos.get(p.id, 10_000))


def achados(s: Session, quantos: int, temas: list[str] | None = None) -> list[Idea]:
    """Os assuntos que o radar achou nos últimos dias e ainda não viraram vídeo, do mais quente para o mais frio."""
    q = select(Idea).where(
        Idea.source == "radar", Idea.status == "nova", Idea.created_at >= datetime.now(timezone.utc) - FRESCO
    )
    if temas is not None:
        q = q.where(Idea.theme.in_(temas))
    return sorted(s.execute(q).scalars(), key=lambda i: (-int((i.extra or {}).get("calor") or 3), -i.id))[
        :quantos
    ]


def _pauta(s: Session, o: dict) -> dict | None:
    """Tema + de onde vem o roteiro. None quando acabou tudo o que dá para usar."""
    eps = s.execute(select(Episode.theme, Episode.slug).order_by(Episode.id.desc()).limit(400)).all()
    usados, gastos = [t for t, _ in eps if t], {x for _, x in eps if x}
    temas = escolhe_tema(temas_ligados(), usados)
    pode_escrever = o["roteiro"] != "prontos" and bool(st.get("openrouter_api_key", s))
    usa_prontos = o["roteiro"] != "ia" or not pode_escrever
    quente = vez_de_quente(o, usados)
    if quente and pode_escrever and (noticia := achados(s, 1, temas)):
        return {"tema": noticia[0].theme, "ideia": noticia[0]}
    grupos = [[t for t in temas if (t in QUENTES) == q] for q in (quente, not quente)]
    for grupo in grupos:
        for t in grupo if usa_prontos else []:
            livre = next((r["slug"] for r in prontos() if r["tema"] == t and r["slug"] not in gastos), "")
            if livre:
                return {"tema": t, "slug": livre}
        if pode_escrever and grupo:
            novas = s.execute(
                select(Idea)
                .where(Idea.status == "nova", Idea.source != "radar", Idea.theme.in_(grupo))
                .order_by(Idea.id)
            ).scalars()
            por_tema = {i.theme: i for i in reversed(novas.all())}
            t = next((t for t in grupo if t in por_tema), None)
            return {"tema": t, "ideia": por_tema[t]} if t else {"tema": grupo[0]}
    return None


def cria(
    s: Session, o: dict, quando: datetime | None, aprovar: str | None = None, ideia: Idea | None = None
) -> Episode:
    """Monta um episódio e coloca na fila de gravação. Com `ideia`, o vídeo é sobre ela."""
    if ideia and not st.get("openrouter_api_key", s):
        raise RuntimeError(
            "Para escrever sobre este assunto, coloque a chave do OpenRouter em Configurações."
        )
    pauta = {"tema": ideia.theme, "ideia": ideia} if ideia else _pauta(s, o)
    if pauta is None:
        raise RuntimeError(
            "Acabaram os roteiros prontos. Coloque a chave do OpenRouter em Configurações para a IA escrever novos."
            if not st.get("openrouter_api_key", s)
            else "Acabaram os roteiros prontos dos temas ligados. Mude o piloto para também escrever com IA."
        )
    antes = s.execute(
        select(Episode.look, Episode.options)
        .where(Episode.origin == "piloto")
        .order_by(Episode.id.desc())
        .limit(40)
    ).all()
    visuais = [v for v, _ in antes][: sum(o["visuais"].values()) or 1]  # uma volta inteira do rodízio
    produto, ideia = _proximo_produto(s, o), pauta.get("ideia")
    visual = escolhe_visual(o, visuais, pauta["tema"])
    if visual == "ia" and (
        not st.get("openrouter_api_key", s)
        or saldo.acabou(s, custos.estimativa(s, "ia", 7, 40, ia_modo=o["ia_modo"])["usd"])
    ):  # sem chave ou sem saldo, o dia não fica sem vídeo: entra um visual que não custa nada
        visual = escolhe_visual({"visuais": {**o["visuais"], "ia": 0}}, visuais, pauta["tema"])
    jeito = {"formato": escolhe_formato(o, [(x or {}).get("formato", "") for _, x in antes], visual)}
    escrever = {"tamanho": o["tamanho_roteiro"]}
    noticia = o["aprovar"] == "radar" and not aprovar  # "só os de notícia esperam o meu ok"
    aprovar = aprovar or ("nenhuma" if o["aprovar"] == "radar" else o["aprovar"])
    if ideia:
        escrever |= {"assunto": ideia.title, "angulo": ideia.angle, "referencia": ideia.reference}
        if ideia.source == "radar":
            escrever["fato"] = ideia.extra or {}
            if noticia:
                aprovar = "video"
        ideia.status = "usada"
    ep = Episode(
        title=ideia.title
        if ideia
        else next((r["titulo"] for r in prontos() if r["slug"] == pauta.get("slug")), "Novo vídeo"),
        theme=pauta["tema"],
        look=visual,
        status="fila",
        slug=pauta.get("slug", ""),
        origin="piloto",
        product_id=produto.id if produto else None,
        idea_id=ideia.id if ideia else None,
        scheduled_for=quando,
        options={"aprovar": aprovar, "ia_modo": o["ia_modo"], "escrever": escrever, **jeito},
    )
    s.add(ep)
    s.flush()
    custos.confere_orcamento(s, canal.previsto(ep, s)["usd"])
    grava(s, ep)
    return ep


def grava(s: Session, ep: Episode) -> Job:
    """Põe o episódio na fila de gravação."""
    nome = VISUAIS.get(ep.look, ep.look)
    job = Job(kind="canal", title=f"{nome}: {ep.title}"[:300], params={"episode_id": ep.id})
    s.add(job)
    s.flush()
    ep.job_id, ep.status, ep.error = job.id, "fila", ""
    return job


# ------------------------------------------------------------------ a cada minuto
def passo(agora: datetime | None = None) -> None:
    agora = agora or datetime.now(timezone.utc)
    _posta_os_da_hora(agora)
    o = opcoes()
    if o["ligado"]:
        _tenta_de_novo(agora)
        _radar(o, agora)
        _agenda(o, agora)


def _tenta_de_novo(agora: datetime) -> None:
    """Uma segunda chance para o vídeo do piloto que falhou (queda de rede, IA fora do ar...)."""
    with session_scope() as s:
        for ep in s.execute(
            select(Episode).where(
                Episode.status == "erro",
                Episode.origin == "piloto",
                Episode.job_id.is_not(None),
                Episode.scheduled_for > agora,
            )
        ).scalars():
            o = dict(ep.options or {})
            if not o.get("segunda_chance"):
                ep.options = {**o, "segunda_chance": True}
                grava(s, ep)
                log.info("episódio %s: tentando de novo", ep.id)


def _posta_os_da_hora(agora: datetime) -> None:
    with session_scope() as s:
        prontos_ = (
            s.execute(
                select(Episode).where(
                    Episode.status == "pronto",
                    Episode.scheduled_for.is_not(None),
                    Episode.scheduled_for <= agora,
                )
            )
            .scalars()
            .all()
        )
        for ep in prontos_:
            if canal._utc(ep.scheduled_for) < agora - ATRASO_MAX:
                ep.scheduled_for = None  # passou do ponto: fica guardado, você decide
                continue
            if canal.posta(s, ep):
                log.info("episódio %s foi para a postagem", ep.id)
            elif not ep.error:
                ep.scheduled_for = None  # a escolha é só guardar no painel


def _agenda(o: dict, agora: datetime) -> None:
    for slot in proximos(o, agora, len(o["horarios"]) * 3):
        if agora < hora_de_gravar(slot, o["antecedencia_h"]):
            continue
        with session_scope() as s:
            ja = s.execute(select(Episode.id).where(Episode.scheduled_for == slot)).first()
            if ja:
                continue
            try:
                ep = cria(s, o, slot)
                log.info("piloto: episódio %s para %s", ep.id, slot)
            except Exception as exc:  # noqa: BLE001 - o motivo aparece no painel
                s.rollback()
                s.add(
                    Episode(
                        title="Vídeo do piloto",
                        status="erro",
                        origin="piloto",
                        scheduled_for=slot,
                        error=rede.explica(exc)[:800],
                    )
                )
                log.warning("piloto: %s", exc)


# ------------------------------------------------------------------ radar: o que está acontecendo agora
def estado_radar() -> dict:
    try:
        return json.loads(st.get("radar") or "{}")
    except ValueError:
        return {}


def pede_radar(s: Session) -> Job | None:
    """Põe a busca na fila. None quando já há uma a caminho."""
    if s.execute(select(Job.id).where(Job.kind == "radar", Job.status.in_(["queued", "running"]))).first():
        return None
    job = Job(kind="radar", title="Radar: o que está acontecendo agora", params={})
    s.add(job)
    s.flush()
    return job


def _radar(o: dict, agora: datetime) -> None:
    """Uma busca por dia (ou por semana) basta: a notícia do dia entra na agenda de amanhã."""
    if o["radar"] == "nao" or o["roteiro"] == "prontos" or not st.get("openrouter_api_key"):
        return
    e = estado_radar()
    try:
        ultima = datetime.fromisoformat(e.get("quando", ""))
    except ValueError:
        ultima = None
    folga = timedelta(hours=4) if e.get("erro") else timedelta(days=6.5 if o["radar"] == "semanal" else 0.9)
    if ultima and agora - ultima < folga:
        return
    with session_scope() as s:
        if pede_radar(s):
            log.info("radar: busca na fila")


def procura(ctx, work, out_dir) -> list[dict]:
    """O trabalho do radar: pesquisa na web, confere as fontes e guarda como ideias."""
    agora = datetime.now(timezone.utc)
    try:
        with session_scope() as s:
            custos.confere_orcamento(s, custos.RADAR_USD)
            evitar = canal.titulos_feitos(s) + [
                t for (t,) in s.execute(select(Idea.title).order_by(Idea.id.desc()).limit(40))
            ]
            antes = custos.gasto_mes(s)
        ctx.report(15, "Procurando na web o que está acontecendo")
        hoje = agora.astimezone(custos.fuso()).date().isoformat()
        novas, _usd, modelo = roteirista.radar(canal.pesquisa(), hoje, evitar=evitar)
    except Exception as exc:
        guarda = {**estado_radar(), "quando": agora.isoformat(), "erro": rede.explica(exc)[:400]}
        st.set_many({"radar": json.dumps(guarda, ensure_ascii=False)})
        raise
    with session_scope() as s:
        for velha in s.execute(
            select(Idea).where(
                Idea.source == "radar", Idea.status == "nova", Idea.created_at < agora - FRESCO
            )
        ).scalars():
            velha.status = "vencida"
        for a in novas:
            s.add(
                Idea(
                    theme=a["tema"],
                    title=a["titulo"],
                    angle=a["angulo"],
                    reference=a["referencia"],
                    source="radar",
                    extra=a["extra"],
                )
            )
        gasto = custos.reais(custos.gasto_mes(s) - antes)
    st.set_many(
        {"radar": json.dumps({"quando": agora.isoformat(), "erro": "", "achados": len(novas), "brl": gasto})}
    )
    ctx.log(f"Radar: {len(novas)} assuntos com fonte conferida ({modelo}, R$ {gasto:.2f})")
    for a in novas:
        ctx.log(f"- {a['titulo']} ({a['extra']['fonte']})")
    return []


# ------------------------------------------------------------------ vídeos prontos que estão parados
def parados(s: Session) -> list[Episode]:
    """Prontos, sem horário e ainda não postados, menos os que você escolheu não postar."""
    prontos_ = s.execute(
        select(Episode)
        .where(Episode.status == "pronto", Episode.scheduled_for.is_(None), Episode.video_id.is_not(None))
        .order_by(Episode.id)
    ).scalars()
    return [e for e in prontos_ if (e.options or {}).get("publicar") != "nao"]


def espalha(s: Session, agora: datetime | None = None) -> int:
    """Marca um horário livre da agenda para cada vídeo pronto, um por horário. Devolve quantos marcou."""
    agora = agora or datetime.now(timezone.utc)
    o = opcoes()
    o = {**o, "dias": o["dias"] or list(range(7)), "horarios": o["horarios"] or PADRAO["horarios"]}
    fila = [e for e in parados(s) if publicador.caminho((e.options or {}).get("publicar", "")) != "nao"]
    ocupados = {
        canal._utc(q)
        for (q,) in s.execute(select(Episode.scheduled_for).where(Episode.scheduled_for > agora))
    }
    livres = [h for h in proximos(o, agora, len(fila) + len(ocupados) + 1) if h not in ocupados]
    for ep, quando in zip(fila, livres, strict=False):
        ep.scheduled_for, ep.error = quando, ""
    return min(len(fila), len(livres))


# ------------------------------------------------------------------ faxina
def faxina(agora: datetime | None = None) -> dict:
    """Apaga o que só ocupa disco: falas antigas, sobras de gravação e, se você pediu, vídeos já postados."""
    agora = agora or datetime.now(timezone.utc)
    r = {"falas": 0, "videos": 0, "sobras": 0}
    velho = time.time() - 12 * 86400
    for p in (config.data_dir / "falas").glob("*.wav"):
        if p.stat().st_mtime < velho:
            p.unlink(missing_ok=True)
            r["falas"] += 1
    # pedidos de narração que ficaram para trás quando a VM reiniciou no meio
    for p in [*(config.data_dir / "falas").glob("pedido-*.json"), *(config.data_dir / "falas").glob("*.tmp")]:
        if p.stat().st_mtime < time.time() - 86400:
            p.unlink(missing_ok=True)
            r["sobras"] += 1
    with session_scope() as s:
        rodando = {f"job_{i}" for (i,) in s.execute(select(Job.id).where(Job.status == "running"))}
        for p in config.work_dir.glob("job_*"):
            if p.name not in rodando:
                shutil.rmtree(p, ignore_errors=True)
                r["sobras"] += 1
        dias = int(st.get("keep_days", s) or 0) if (st.get("keep_days", s) or "0").isdigit() else 0
        if dias > 0:
            antigos = (
                s.execute(
                    select(Video).where(
                        Video.tiktok_status.in_(["published", "inbox"]),
                        Video.created_at < agora - timedelta(days=dias),
                        Video.file_path != "",
                    )
                )
                .scalars()
                .all()
            )
            for v in antigos:
                arq = config.media_dir / v.file_path
                if arq.is_file():
                    arq.unlink(missing_ok=True)
                    v.meta = {**(v.meta or {}), "apagado": True}
                    r["videos"] += 1
    return r
