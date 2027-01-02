"""Configurações editáveis pela tela "Configurações" (guardadas no Postgres).

Campos secretos (API keys, tokens, client secret) são criptografados com
uma chave derivada de SECRET_KEY. Se você trocar SECRET_KEY, precisará salvar
esses campos de novo.
"""

from __future__ import annotations

import base64
import hashlib
from dataclasses import dataclass

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.orm import Session

from .config import config
from .db import Setting, session_scope


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    default: str = ""
    secret: bool = False
    group: str = "geral"
    help: str = ""
    kind: str = "text"  # text | password | select | textarea | number
    options: tuple[str, ...] = ()


FIELDS: tuple[Field, ...] = (
    # --- Canal ---
    Field("channel_name", "Nome do canal", "Código da Fé", group="canal"),
    Field(
        "channel_handle",
        "@ do TikTok",
        "@codigodafe",
        group="canal",
        help="Aparece no convite para seguir, no fim de cada vídeo.",
    ),
    Field(
        "timezone",
        "Fuso horário",
        "America/Sao_Paulo",
        group="canal",
        help="Usado nos horários do piloto automático e nos gráficos de custo.",
    ),
    Field(
        "links_on",
        "Página pública de links (/links)",
        "nao",
        group="canal",
        kind="select",
        options=("nao", "sim"),
        help="Uma página simples com os seus produtos ativos, para colocar na bio do TikTok. Só os produtos aparecem.",
    ),
    # --- OpenRouter ---
    Field(
        "openrouter_api_key",
        "OpenRouter API key",
        secret=True,
        group="openrouter",
        kind="password",
        help="Crie em https://openrouter.ai/keys. Fica criptografada no banco.",
    ),
    Field(
        "openrouter_gestao_key",
        "Chave de gestão (só para ver o saldo)",
        secret=True,
        group="openrouter",
        kind="password",
        help="Opcional. O OpenRouter só mostra o saldo da conta para uma chave de gestão (Settings > Management Keys). "
        "Ela não gasta nada; o painel usa apenas para ler o saldo.",
    ),
    Field(
        "text_model",
        "Modelo de texto (roteiros e ideias)",
        "google/gemini-2.5-flash-lite",
        group="openrouter",
        help="Barato (US$ 0,10/0,40 por milhão de tokens): um roteiro sai por cerca de R$ 0,01.",
    ),
    Field(
        "text_fallback_model",
        "Modelo de texto reserva",
        "openrouter/free",
        group="openrouter",
        help="Usado se o principal falhar. 'openrouter/free' sorteia um modelo grátis (50 pedidos/dia sem créditos).",
    ),
    Field(
        "image_model",
        "Modelo de imagem (visual Arte com IA)",
        "bytedance-seed/seedream-4.5",
        group="openrouter",
        help="Os preços de cada um estão na aba Custos.",
    ),
    Field(
        "video_model",
        "Modelo de vídeo (Arte com IA em movimento)",
        "google/veo-3.1-lite",
        group="openrouter",
        help="Cobrado por segundo. A narração e a trilha são sempre do sistema, sem custo.",
    ),
    Field(
        "arte",
        "Estilo da arte com IA",
        "livro",
        group="openrouter",
        kind="select",
        options=("livro", "recorte", "anime", "oleo", "retro", "vetor"),
        help="Como a IA pinta as cenas. Dá para trocar em cada vídeo.",
    ),
    # --- Custos ---
    Field(
        "budget_brl",
        "Teto de gasto por mês (R$)",
        "50",
        group="custos",
        kind="number",
        help="Quando o mês chega nesse valor, nada mais é gerado com IA. 0 = sem teto.",
    ),
    Field(
        "credito_usd",
        "Créditos que você comprou (US$)",
        "0",
        group="custos",
        kind="number",
        help="Opcional. Sem a chave de gestão, o saldo é calculado: isto menos o que a sua chave já gastou.",
    ),
    Field(
        "saldo_minimo_brl",
        "Avisar quando o saldo ficar abaixo de (R$)",
        "5",
        group="custos",
        kind="number",
    ),
    Field("usd_brl", "Cotação do dólar (R$)", "5.73", group="custos", kind="number"),
    Field(
        "usd_taxas",
        "Taxas sobre o dólar (%)",
        "9",
        group="custos",
        kind="number",
        help="IOF do cartão internacional (3,5%) mais a taxa do OpenRouter na compra de créditos (5,5%).",
    ),
    # --- Gravação ---
    Field(
        "video_size",
        "Tamanho do vídeo",
        "cheio",
        group="gravacao",
        kind="select",
        options=("cheio", "leve"),
        help="cheio = 1080x1920. leve = 720x1280, grava em cerca de metade do tempo.",
    ),
    Field(
        "abertura",
        "Abertura dos vídeos",
        "variadas",
        group="gravacao",
        kind="select",
        options=(
            "variadas",
            "impacto",
            "explosao",
            "tunel",
            "plantao",
            "notificacoes",
            "dossie",
            "busca",
            "cortina",
            "glitch",
            "vidro",
            "chuva",
            "duelo",
            "cartoes",
            "nenhuma",
        ),
        help="Os dois primeiros segundos, feitos para segurar o dedo. Variada = muda a cada vídeo, conforme o tema.",
    ),
    Field(
        "aderecos",
        "Objetos pulando na tela",
        "muitos",
        group="gravacao",
        kind="select",
        options=("muitos", "nenhum"),
        help="Muitos = cada coisa falada aparece como figurinha. Nenhum = só o que o roteiro manda.",
    ),
    Field(
        "formato",
        "Formato dos personagens",
        "variado",
        group="gravacao",
        kind="select",
        options=("variado", "cabecao", "palito", "tesoura", "pixel", "sombra", "classico"),
        help="O padrão dos vídeos novos. Tesoura, pixel e sombra só existem no visual Papel.",
    ),
    Field(
        "passagens",
        "Passagens entre cenas",
        "variadas",
        group="gravacao",
        kind="select",
        options=("variadas", "pagina", "corte"),
    ),
    Field("camera", "Câmera", "viva", group="gravacao", kind="select", options=("viva", "parada")),
    Field(
        "voice",
        "Voz do canal",
        "pm_alex",
        group="gravacao",
        kind="select",
        options=("pm_alex", "pm_santa", "pf_dora"),
        help="Vozes locais, sem custo. Você também pode gravar com a sua voz em cada vídeo.",
    ),
    Field("voice_speed", "Velocidade da voz", "1.05", group="gravacao", kind="number"),
    Field(
        "render_cores",
        "Núcleos usados para gravar",
        "1",
        group="gravacao",
        kind="select",
        options=("1", "2"),
        help="1 deixa a VM livre para os seus outros sistemas. 2 grava mais rápido.",
    ),
    Field(
        "quiet_hours",
        "Horário de silêncio",
        "",
        group="gravacao",
        help="Horas em que a VM não grava, por exemplo 09-18. Vazio = grava quando precisar.",
    ),
    Field(
        "keep_days",
        "Apagar vídeos antigos depois de (dias)",
        "0",
        group="gravacao",
        kind="number",
        help="Só apaga vídeos já postados. 0 = nunca apaga.",
    ),
    # --- TikTok ---
    Field(
        "publisher",
        "Como publicar",
        "auto",
        group="tiktok",
        kind="select",
        options=("auto", "upload_post", "rascunho", "direto", "nao"),
        help="auto = usa o melhor caminho que você já conectou. upload_post = posta sozinho e em público, pelo serviço "
        "pago Upload-Post. rascunho = chega no app do TikTok e você toca em publicar. direto = posta sozinho pela API "
        "oficial (o TikTok só libera posts públicos para apps auditados). nao = só guarda o vídeo aqui.",
    ),
    Field(
        "auto_post",
        "Postar todo vídeo sozinho",
        "sim",
        group="tiktok",
        kind="select",
        options=("sim", "nao"),
        help="sim = vídeo que fica pronto já segue para o TikTok. Em cada vídeo dá para marcar um horário ou só guardar.",
    ),
    Field("tiktok_client_key", "TikTok Client Key", group="tiktok"),
    Field("tiktok_client_secret", "TikTok Client Secret", secret=True, group="tiktok", kind="password"),
    Field(
        "tiktok_default_privacy",
        "Quem vê o post direto",
        "SELF_ONLY",
        group="tiktok",
        kind="select",
        options=("SELF_ONLY", "MUTUAL_FOLLOW_FRIENDS", "FOLLOWER_OF_CREATOR", "PUBLIC_TO_EVERYONE"),
        help="Só vale para o caminho 'direto'. Enquanto o app não for aprovado pelo TikTok, só SELF_ONLY funciona "
        "(e a conta do TikTok precisa estar privada). Pelo Upload-Post o vídeo sai sempre público.",
    ),
    Field(
        "upload_post_key",
        "Upload-Post API key",
        secret=True,
        group="tiktok",
        kind="password",
        help="Opcional. Serviço de terceiros, pago, que publica no TikTok com um app já aprovado.",
    ),
    Field(
        "upload_post_user",
        "Upload-Post: nome do perfil",
        group="tiktok",
        help="O perfil criado lá dentro, com o seu TikTok conectado.",
    ),
)

# Chaves internas (não aparecem no formulário)
INTERNAL_SECRET_KEYS = {"tiktok_access_token", "tiktok_refresh_token"}
TIKTOK_KEYS = INTERNAL_SECRET_KEYS | {
    "tiktok_open_id",
    "tiktok_expires_at",
    "tiktok_refresh_expires_at",
    "tiktok_scope",
    "tiktok_display_name",
    "tiktok_avatar_url",
    "tiktok_username",
}
# Guardados em JSON pelas abas Piloto, Personagem, Temas e Custos
INTERNAL_KEYS = TIKTOK_KEYS | {
    "piloto",
    "personagem",
    "temas_off",
    "precos",
    "ritmo",
    "saldo",
    "radar",
    "migrado",
}

FIELD_MAP = {f.key: f for f in FIELDS}

# Modelos que saíram do OpenRouter -> substituto. Vale também para valores já salvos.
RETIRED_MODELS: dict[str, str] = {}
MODEL_KEYS = {"text_model", "text_fallback_model", "image_model", "video_model"}


def _fernet() -> Fernet:
    digest = hashlib.sha256(("postop-settings:" + config.secret_key).encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt(value: str) -> str:
    try:
        return _fernet().decrypt(value.encode()).decode()
    except InvalidToken:
        return ""


def _is_secret(key: str) -> bool:
    f = FIELD_MAP.get(key)
    return bool(f and f.secret) or key in INTERNAL_SECRET_KEYS


def get(key: str, db: Session | None = None) -> str:
    def _get(s: Session) -> str:
        row = s.get(Setting, key)
        if row is None or row.value == "":
            f = FIELD_MAP.get(key)
            return f.default if f else ""
        value = decrypt(row.value) if row.encrypted else row.value
        return RETIRED_MODELS.get(value, value) if key in MODEL_KEYS else value

    if db is not None:
        return _get(db)
    with session_scope() as s:
        return _get(s)


def get_many(keys: list[str] | None = None) -> dict[str, str]:
    keys = keys or [f.key for f in FIELDS]
    with session_scope() as s:
        return {k: get(k, s) for k in keys}


def set_many(values: dict[str, str], db: Session | None = None) -> None:
    def _set(s: Session) -> None:
        for key, value in values.items():
            if key not in FIELD_MAP and key not in INTERNAL_KEYS:
                continue
            value = "" if value is None else str(value)
            secret = _is_secret(key)
            row = s.get(Setting, key)
            stored = encrypt(value) if (secret and value) else value
            if row is None:
                s.add(Setting(key=key, value=stored, encrypted=secret and bool(value)))
            else:
                row.value = stored
                row.encrypted = secret and bool(value)

    if db is not None:
        _set(db)
        db.commit()
        return
    with session_scope() as s:
        _set(s)


def public_view() -> list[dict]:
    """Valores para a tela. Segredos aparecem só como 'definido' e últimos 4 caracteres."""
    values = get_many()
    out = []
    for f in FIELDS:
        v = values.get(f.key, "")
        item = {
            "key": f.key,
            "label": f.label,
            "group": f.group,
            "help": f.help,
            "kind": f.kind,
            "options": list(f.options),
            "secret": f.secret,
            "default": f.default,
        }
        if f.secret:
            item["value"] = ""
            item["is_set"] = bool(v)
            item["hint"] = (
                ("••••" + v[-4:])
                if (v and f.kind == "password" and len(v) > 8)
                else ("definido" if v else "")
            )
        else:
            item["value"] = v
        out.append(item)
    return out
