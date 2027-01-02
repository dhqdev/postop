"""O saldo do OpenRouter, com o que a sua chave deixa ver.

Do mais certo para o menos certo:
1. conta: créditos comprados menos o que já foi gasto (o OpenRouter só mostra isso para uma chave de gestão);
2. informado: o que você disse que comprou menos o que esta chave já gastou (aproximado);
3. chave: quanto ainda cabe no limite que você pôs na chave.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy.orm import Session

from . import custos, rede
from . import settings_store as st
from .openrouter import OpenRouter, OpenRouterError

VALE = timedelta(minutes=5)


def _guardado() -> dict:
    try:
        return json.loads(st.get("saldo") or "{}")
    except ValueError:
        return {}


def _marca(*chaves: str) -> str:
    """Muda quando as chaves mudam, sem guardar nada delas."""
    return hashlib.sha256("|".join(("postop-saldo", *chaves)).encode()).hexdigest()[:16]


def _n(v) -> float | None:
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def consulta(agora_mesmo: bool = False) -> dict:
    """Pergunta ao OpenRouter e guarda a resposta por cinco minutos."""
    chave, gestao = st.get("openrouter_api_key"), st.get("openrouter_gestao_key")
    if not chave:
        return {}
    velho, marca, agora = _guardado(), _marca(chave, gestao), datetime.now(timezone.utc)
    if velho.get("marca") == marca and not agora_mesmo:
        try:
            if agora - datetime.fromisoformat(velho["quando"]) < VALE:
                return velho
        except (KeyError, ValueError):
            pass
    novo: dict = {"marca": marca, "quando": agora.isoformat(), "erro": "", "chave": None, "conta": None}
    try:
        d = OpenRouter(chave, timeout=20).key_info()
        novo["chave"] = {
            "nome": str(d.get("label") or "")[:60],
            "uso": _n(d.get("usage")) or 0.0,
            "hoje": _n(d.get("usage_daily")),
            "semana": _n(d.get("usage_weekly")),
            "mes": _n(d.get("usage_monthly")),
            "limite": _n(d.get("limit")),
            "resta": _n(d.get("limit_remaining")),
            "renova": str(d.get("limit_reset") or ""),
            "gratis": bool(d.get("is_free_tier")),
        }
    except (OpenRouterError, httpx.HTTPError) as exc:
        novo["erro"] = rede.explica(exc)[:400]
    # a chave comum quase nunca pode ver o saldo da conta: depois da primeira recusa, só a de gestão pergunta
    recusada = velho.get("marca") == marca and velho.get("so_gestao")
    for k in dict.fromkeys(x for x in (gestao, "" if recusada else chave) if x):
        try:
            d = OpenRouter(k, timeout=20).credits()
            creditos, usado = _n(d.get("total_credits")), _n(d.get("total_usage"))
            if creditos is not None and usado is not None:
                novo["conta"] = {"creditos": creditos, "usado": usado}
                break
        except OpenRouterError as exc:
            if k == gestao:
                novo["erro_gestao"] = str(exc)[:300]
            elif exc.status in (401, 403, 404):
                novo["so_gestao"] = True
        except httpx.HTTPError:
            break
    if recusada:
        novo["so_gestao"] = True
    st.set_many({"saldo": json.dumps(novo)})
    return novo


def mostra(db: Session) -> dict:
    """O que as telas usam, sem ir à internet: saldo em reais, de onde veio o número e para quantos vídeos dá."""
    chave = st.get("openrouter_api_key", db)
    d = _guardado()
    if not chave or d.get("marca") != _marca(chave, st.get("openrouter_gestao_key", db)):
        d = {}
    da_chave, conta = d.get("chave") or {}, d.get("conta")
    comprado = custos.numero("credito_usd", 0.0)
    usd, fonte = None, ""
    if conta:
        usd, fonte = conta["creditos"] - conta["usado"], "conta"
    elif comprado > 0 and da_chave:
        usd, fonte = comprado - da_chave["uso"], "informado"
    elif da_chave.get("resta") is not None:
        usd, fonte = da_chave["resta"], "chave"
    minimo = custos.numero("saldo_minimo_brl", 5.0)
    em_reais = lambda v: None if v is None else round(custos.reais(v), 2)  # noqa: E731
    saida = {
        "tem_chave": bool(chave),
        "quando": d.get("quando", ""),
        "erro": d.get("erro", ""),
        "erro_gestao": d.get("erro_gestao", ""),
        "fonte": fonte,
        "usd": None if usd is None else round(usd, 4),
        "brl": em_reais(usd),
        "pouco": usd is not None and custos.reais(usd) < minimo,
        "minimo_brl": minimo,
        "gratis": bool(da_chave.get("gratis")),
        "chave": {
            "nome": da_chave.get("nome", ""),
            "uso_brl": em_reais(da_chave.get("uso")),
            "hoje_brl": em_reais(da_chave.get("hoje")),
            "semana_brl": em_reais(da_chave.get("semana")),
            "mes_brl": em_reais(da_chave.get("mes")),
            "limite_brl": em_reais(da_chave.get("limite")),
            "resta_brl": em_reais(da_chave.get("resta")),
            "renova": da_chave.get("renova", ""),
        }
        if da_chave
        else None,
        "conta": {"creditos_brl": em_reais(conta["creditos"]), "usado_brl": em_reais(conta["usado"])}
        if conta
        else None,
    }
    if usd is not None:
        com_ia = custos.estimativa(db, "ia", 7, 40, roteiro_ia=True)["usd"]
        so_texto = custos.estimativa(db, "papel", 7, 40, roteiro_ia=True)["usd"]
        sobra = max(0.0, usd)
        saida["da_para"] = {
            "com_imagem_ia": int(sobra / com_ia) if com_ia else 0,
            "com_roteiro_ia": int(sobra / so_texto) if so_texto else 0,
        }
    return saida


def acabou(db: Session, usd: float) -> bool:
    """O saldo conhecido não cobre este gasto? Sem saber o saldo, a resposta é não (quem barra é o OpenRouter)."""
    tem = mostra(db)["usd"]
    return usd > 0 and tem is not None and tem < usd
