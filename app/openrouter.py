"""Cliente OpenRouter: texto (roteiros e ideias), busca na web com fontes, saldo e uso da chave.

Imagens e vídeos ficam em `ia.py`. Conferido na documentação (dez/2026):
- POST /chat/completions -> usage.cost é tudo o que foi cobrado, já com as buscas feitas no servidor;
- busca na web: ferramenta de servidor `openrouter:web_search`; as páginas lidas voltam em `annotations`;
- GET /key     -> uso do dia, da semana e do mês desta chave, e o limite dela (funciona com qualquer chave);
- GET /credits -> créditos comprados e gastos da conta (o OpenRouter só responde a uma chave de gestão).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

import httpx

BASE_URL = "https://openrouter.ai/api/v1"
HEADERS_EXTRA = {"HTTP-Referer": "https://github.com/dhqdev/postop", "X-Title": "PostOp"}


class OpenRouterError(RuntimeError):
    def __init__(self, msg: str, status: int = 0):
        super().__init__(msg)
        self.status = status


@dataclass
class ChatResult:
    content: str
    model: str
    cost: float = 0.0
    fontes: list[dict] = field(default_factory=list)  # páginas que a busca leu: [{url, titulo}]


# os erros que dependem de você, ditos de um jeito que dá para resolver
EM_PORTUGUES = {
    401: "a chave do OpenRouter foi recusada. Confira a chave em Configurações",
    402: "acabou o saldo do OpenRouter ou o limite da chave. Coloque créditos em openrouter.ai/credits",
    403: "o OpenRouter bloqueou este pedido",
    429: "muitos pedidos em pouco tempo (ou o limite dos modelos grátis). Espere um pouco",
}


def _headers(api_key: str) -> dict[str, str]:
    if not api_key:
        raise OpenRouterError("Configure a API key do OpenRouter em Configurações.")
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", **HEADERS_EXTRA}


def _raise_for(resp: httpx.Response, what: str) -> None:
    if resp.status_code >= 400:
        try:
            body = resp.json()
            msg = body.get("error", {}).get("message") or json.dumps(body)[:500]
        except Exception:
            msg = resp.text[:500]
        raise OpenRouterError(
            f"{what}: {EM_PORTUGUES.get(resp.status_code) or f'HTTP {resp.status_code}'} ({msg})",
            resp.status_code,
        )


def _cost(body: dict) -> float:
    usage = body.get("usage") or {}
    try:
        return float(usage.get("cost") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _fontes(recado: dict) -> list[dict]:
    """As páginas citadas na resposta: cada anotação traz os dados soltos ou dentro de `url_citation`."""
    saida, vistas = [], set()
    for a in recado.get("annotations") or []:
        if not isinstance(a, dict) or a.get("type") != "url_citation":
            continue
        d = a.get("url_citation") if isinstance(a.get("url_citation"), dict) else a
        url = str(d.get("url") or "")
        if url.startswith(("http://", "https://")) and url not in vistas:
            vistas.add(url)
            saida.append({"url": url[:500], "titulo": str(d.get("title") or "")[:200]})
    return saida


def parse_json(text: str) -> dict | list:
    """Extrai JSON de uma resposta de LLM (aceita ```json ... ```)."""
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
        if start < 0:
            raise
        end = max(text.rfind("}"), text.rfind("]"))
        return json.loads(text[start : end + 1])


class OpenRouter:
    def __init__(self, api_key: str, timeout: float = 180.0, client: httpx.Client | None = None):
        self.api_key = api_key
        self.client = client or httpx.Client(timeout=timeout)

    # ------------------------------------------------------------------ texto
    def chat(
        self,
        model: str,
        messages: list[dict],
        json_mode: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        extra: dict | None = None,
    ) -> ChatResult:
        payload: dict = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "usage": {"include": True},
            **(extra or {}),
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        resp = self.client.post(f"{BASE_URL}/chat/completions", headers=_headers(self.api_key), json=payload)
        if resp.status_code == 400 and json_mode:
            # alguns modelos não aceitam response_format; tenta sem
            payload.pop("response_format", None)
            resp = self.client.post(
                f"{BASE_URL}/chat/completions", headers=_headers(self.api_key), json=payload
            )
        _raise_for(resp, f"Chat ({model})")
        body = resp.json()
        if body.get("error"):
            raise OpenRouterError(f"Chat ({model}): {body['error']}")
        try:
            recado = body["choices"][0]["message"]
            content = recado.get("content") or ""
        except (KeyError, IndexError) as exc:
            raise OpenRouterError(f"Resposta inesperada do modelo {model}") from exc
        return ChatResult(content, body.get("model", model), _cost(body), _fontes(recado))

    def chat_json(
        self, models: list[str], system: str, user: str, max_tokens: int = 4000
    ) -> tuple[dict | list, float, str]:
        """Tenta cada modelo até conseguir um JSON válido.

        Para economizar tokens: JSON quebrado ganha uma segunda tentativa no mesmo modelo; erro de API
        (sem crédito, limite, fora do ar) passa direto para o modelo reserva.
        """
        errors = []
        total = 0.0
        seen: set[str] = set()
        for model in [m for m in models if m]:
            if model in seen:
                continue
            seen.add(model)
            for _attempt in range(2):
                try:
                    r = self.chat(
                        model,
                        [{"role": "system", "content": system}, {"role": "user", "content": user}],
                        json_mode=True,
                        max_tokens=max_tokens,
                    )
                except OpenRouterError as exc:
                    errors.append(f"{model}: {exc}")
                    break
                total += r.cost
                try:
                    return parse_json(r.content), total, r.model
                except (json.JSONDecodeError, ValueError) as exc:
                    errors.append(f"{model}: JSON inválido ({exc})")
        raise OpenRouterError("Nenhum modelo de texto respondeu: " + " | ".join(errors)[-1500:])

    def pesquisa_json(
        self, models: list[str], system: str, user: str, max_tokens: int = 4000, resultados: int = 8
    ) -> tuple[dict | list, list[dict], float, str]:
        """Pergunta que exige busca na web. Devolve (json, páginas lidas, US$, modelo). Sem fonte nenhuma, é erro."""
        jeitos = (
            {
                "tools": [
                    {
                        "type": "openrouter:web_search",
                        "parameters": {
                            "engine": "auto",
                            "max_results": resultados,
                            "max_total_results": resultados * 3,
                        },
                    }
                ]
            },
            {
                "plugins": [{"id": "web", "max_results": resultados}]
            },  # o jeito antigo: pesquisa sempre, sem o modelo pedir
        )
        errors, total = [], 0.0
        for model in dict.fromkeys(m for m in models if m and m != "openrouter/free"):
            for extra in jeitos:
                try:
                    r = self.chat(
                        model,
                        [{"role": "system", "content": system}, {"role": "user", "content": user}],
                        temperature=0.4,
                        max_tokens=max_tokens,
                        extra=extra,
                    )
                except OpenRouterError as exc:
                    errors.append(f"{model}: {exc}")
                    if exc.status in (401, 402, 403, 429):
                        break
                    continue
                total += r.cost
                if not r.fontes:
                    errors.append(f"{model}: respondeu sem pesquisar")
                    continue
                try:
                    return parse_json(r.content), r.fontes, total, r.model
                except (json.JSONDecodeError, ValueError) as exc:
                    errors.append(f"{model}: JSON inválido ({exc})")
        erro = OpenRouterError("A busca na web não funcionou: " + " | ".join(errors)[-1200:])
        erro.gasto = total  # o que já foi cobrado antes de falhar também entra na conta
        raise erro

    # -------------------------------------------------------------- utilitários
    def key_info(self) -> dict:
        resp = self.client.get(f"{BASE_URL}/key", headers=_headers(self.api_key))
        _raise_for(resp, "Chave")
        return resp.json().get("data", {})

    def credits(self) -> dict:
        """{total_credits, total_usage} da conta, em dólar. Só funciona com uma chave de gestão."""
        resp = self.client.get(f"{BASE_URL}/credits", headers=_headers(self.api_key))
        _raise_for(resp, "Saldo")
        return resp.json().get("data", {})

    def list_models(self) -> list[dict]:
        resp = self.client.get(f"{BASE_URL}/models", headers=_headers(self.api_key))
        _raise_for(resp, "Modelos")
        return resp.json().get("data", [])


def summarize_models(models: list[dict]) -> dict[str, list[dict]]:
    """Modelos de texto ordenados pelo preço (grátis e mais baratos primeiro)."""
    text: list[dict] = []
    for m in models:
        arch = m.get("architecture") or {}
        out = arch.get("output_modalities") or ["text"]
        if "text" not in out or "image" in out:
            continue
        pricing = m.get("pricing") or {}

        def p(k: str, pricing: dict = pricing) -> float:
            try:
                return float(pricing.get(k) or 0)
            except (TypeError, ValueError):
                return 0.0

        text.append(
            {
                "id": m.get("id"),
                "name": m.get("name"),
                "context": m.get("context_length"),
                "prompt_per_m": round(p("prompt") * 1_000_000, 4),
                "completion_per_m": round(p("completion") * 1_000_000, 4),
                "free": (m.get("id") or "").endswith(":free") or (p("prompt") == 0 and p("completion") == 0),
            }
        )
    text.sort(key=lambda x: (not x["free"], x["prompt_per_m"] + x["completion_per_m"]))
    return {"text": text}
