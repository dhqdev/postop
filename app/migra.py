"""Acertos no que já estava salvo quando o sistema muda. Roda ao ligar, uma vez por versão do acerto."""

from __future__ import annotations

import json
import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from . import settings_store as st
from .db import Episode, Job, session_scope
from .estudio.filme import APOSENTADOS, GRATIS, NO_LUGAR, nome_visual

log = logging.getLogger("postop.migra")
VEZ = "2"  # aumente quando entrar um acerto novo
ABERTOS = ("roteiro", "aprovar_roteiro", "fila", "erro")  # ainda vai ser gravado


def _json(chave: str) -> dict:
    try:
        d = json.loads(st.get(chave) or "{}")
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def roda() -> None:
    """O painel e o worker sobem juntos e os dois chamam isto: quem chegar depois não faz nada."""
    if st.get("migrado") == VEZ:
        return
    try:
        _acerta()
    except IntegrityError:
        log.info("o outro processo já fez os acertos")


def _acerta() -> None:
    # os visuais 3D e Cinema saíram: quem ainda não foi gravado ganha um visual novo; o gravado guarda a história
    with session_scope() as s:
        for e in s.execute(
            select(Episode).where(Episode.look.in_(APOSENTADOS), Episode.status.in_(ABERTOS))
        ).scalars():
            log.info("vídeo %s: visual %s trocado por %s", e.id, e.look, NO_LUGAR[e.look])
            e.look = NO_LUGAR[e.look]
            job = s.get(Job, e.job_id) if e.job_id else None
            if job and job.status == "queued":
                job.title = f"{nome_visual(e.look)}: {e.title}"[:300]
    valores: dict[str, str] = {}
    piloto = _json("piloto")
    if "visuais" in piloto and (set(piloto["visuais"]) & set(APOSENTADOS) or "gibi" not in piloto["visuais"]):
        antes = piloto["visuais"]
        # mantém o que você tinha escolhido para Papel e IA; os novos entram todos no rodízio
        piloto["visuais"] = {k: 2 if k == "papel" else 1 for k in GRATIS} | {"ia": int(antes.get("ia") or 0)}
        valores["piloto"] = json.dumps(piloto)
    boneco = _json("personagem")
    if "roupa3d" in boneco:
        boneco["roupa"] = boneco.pop("roupa3d")
        valores["personagem"] = json.dumps(boneco, ensure_ascii=False)
    ritmo = _json("ritmo")
    if any(k.split(":")[0] in APOSENTADOS for k in ritmo):
        valores["ritmo"] = json.dumps({k: v for k, v in ritmo.items() if k.split(":")[0] not in APOSENTADOS})
    st.set_many({**valores, "migrado": VEZ})
