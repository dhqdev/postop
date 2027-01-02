"""A IA de texto que escreve os roteiros, as ideias e as descrições de cena (OpenRouter).

Ela recebe a lista exata do que o estúdio sabe desenhar e devolve o roteiro no formato do sistema. O que
vier torto é arrumado aqui sem gastar de novo; só quando o roteiro sai mesmo fora do pedido há uma
segunda chamada.
"""

from __future__ import annotations

import json
import random
import re
from collections.abc import Callable
from datetime import date

from . import biblia
from .roteiro import (
    TEMA,
    RoteiroErro,
    conserta,
    conta_palavras,
    duracao_estimada,
    nomes,
    prontos,
    so_fala,
)

# duração pedida -> (palavras faladas, número de cenas)
TAMANHOS = {
    "curto": ((85, 125), "6 ou 7", "30 a 45 segundos"),
    "medio": ((190, 235), "10 ou 11", "1 minuto e 5 a 1 minuto e 20"),
}
Conversa = Callable[
    [str, str, int], tuple[dict | list, float, str]
]  # (system, user, max_tokens) -> (json, US$, modelo)

PERSONA = """Você escreve roteiros para o canal de TikTok "Código da Fé", que junta fé cristã e tecnologia.
Quem apresenta é o David (personagem `david`): jovem, simpático, direto, fala como quem conversa com um amigo.
Português do Brasil, frases curtas, sem gírias datadas e sem parecer pregação decorada.
O canal é conhecido por não fugir de assunto: todo vídeo parte de algo que divide opiniões ou que está acontecendo agora
na vida de quem usa celular, rede social e inteligência artificial, e leva a pessoa até o que a Bíblia diz.

REGRAS DE CONTEÚDO
- Fiel à Bíblia. Nunca invente versículo, fato, data, número, estatística ou citação. Na dúvida, fale de forma geral.
- Coragem no assunto, respeito com as pessoas: em tema polêmico mostre os dois lados com honestidade e tome posição só onde
  a Bíblia é clara. Nunca acuse nem cite pessoas, igrejas, denominações, outras religiões, partidos ou políticos. Sem pessoas vivas.
- Sem profecia sobre datas, sem promessa de cura ou de dinheiro, sem conselho médico. Assunto pesado: indique ajuda humana.
- A comparação com tecnologia tem de estar tecnicamente certa e ajudar a entender o texto.
- Não cite marcas (diga "aplicativo", "rede social", "assistente de IA")."""

FORMATO = """COMO O ROTEIRO FUNCIONA
Cada cena tem `fundo` (cenário), `etiqueta` (selo pequeno no canto, até 24 letras, ou "") e `texto`.
`texto` é o que a voz FALA, com deixas entre colchetes dizendo o que aparece quando aquela palavra é falada.
Escreva os números por extenso quando falados e marque com *asteriscos* uma ou duas palavras fortes por cena.

DEIXAS (separadas por ;)
=nome@50x1.4.pose      já está em cena, posição horizontal 0 a 100, tamanho, pose
<nome@70 ou >nome@30   entra pela esquerda ou direita;  *nome@75x1.1 surge;  ^nome@60 cai do alto;  -nome sai
%nome@75 entra girando como cartão    |nome@76,24 desce pendurado num fio (só coisas do céu: estrela, lua, nuvem)
nome.pose+cara         muda a pose e a expressão de quem já está em cena
nome.pose:objeto       segura um objeto        nome&3  quantidade
titulo:TEXTO *FORTE*   só na primeira cena, até 6 palavras: vira a ABERTURA do vídeo, com tudo explodindo na tela
verso:@Fp 4:6|oração   mostra o versículo exato (o sistema põe o texto; depois da barra, a palavra em destaque)
{Fp 4:6}               no meio da fala: a voz lê o versículo exato
b:TEXTO CURTO          faixa (cores: b branca, y amarela, v vermelha, g verde, a azul, r roxa)
!:TEXTO                selo de impacto, 1 ou 2 palavras
codigo:arquivo.py|linha um / linha dois          terminal:$ comando / resposta
chat:Você: pergunta / IA: resposta               busca:pergunta|resultado / resultado
versus:LADO A / item / item|LADO B / item / item
lista:ITEM UM/ITEM DOIS/ITEM TRÊS   e depois item+ na hora em que cada um é falado
erro:TÍTULO|detalhe    ok:TÍTULO|detalhe    barra:Rótulo|80    conta:365|rótulo    fluxo:A / B / C
frase:FRASE CURTA|     notif:Aplicativo|mensagem
fx nome                efeito na cena             siga:@   convite para seguir (só na última cena)

REGRAS DE CENA
- Primeira deixa de cada cena abre no começo do texto e já põe alguém ou algo em cena com `=`.
- `david` abre o vídeo (primeira cena com titulo:) e fecha (última cena com siga:@). Nas do meio, varie quem aparece.
- Sozinho: @50x1.4. Duas figuras: uma em @27x1.15 e outra em @74x1.1. No máximo 3 figuras e 1 quadro de texto por cena.
- Use SOMENTE nomes das listas. Varie os cenários e use cenas visuais, não só o apresentador falando.
- Os MASCOTES são coisas vivas, com rosto, braços e pernas. Quando o texto falar de uma delas, ponha o mascote no lugar do
  objeto e faça-o agir (o celular cansado, a Bíblia que acorda cedo, o bug fugindo). Use de 1 a 3 por vídeo; eles têm pose e cara
  como as pessoas.
- Conte com ação: quem aparece faz alguma coisa (corre, ora, aponta, cai, comemora) e muda de pose ou de cara ao longo da cena.
- Gancho na primeira frase (até 12 palavras): a pergunta que incomoda, o espanto ou a polêmica. Nada de "olá, pessoal".
- Encha de objetos: em cada cena cite e mostre pelo menos três coisas concretas da lista (celular, cadeado, moedas, lupa...).
- Pelo menos um versículo com verso:@ ou {ref}, com referência que você tem certeza que existe."""


def _listas() -> str:
    c = {k: " ".join(nomes(k)) for k in ("fundos", "grupos", "coisas", "poses", "caras", "fx")}
    vivos = [n for n in nomes("gente") if n.startswith("mascote_")]
    pessoas = " ".join(n for n in nomes("gente") if n not in vivos)
    return (
        f"CENÁRIOS (fundo): {c['fundos']}\nPESSOAS: {pessoas}\nMASCOTES: {' '.join(vivos)}\nGRUPOS: {c['grupos']}\n"
        f"OBJETOS E BICHOS: {c['coisas']}\n"
        f"POSES: {c['poses']}\nCARAS: {c['caras']}\nEFEITOS (fx): {c['fx']}"
    )


def _exemplo(tema: str) -> str:
    """Um roteiro pronto do mesmo tema (ou de qualquer tema) como modelo de qualidade."""
    lista = [r for r in prontos() if r["tema"] == tema] or list(prontos())
    r = random.choice(lista)
    modelo = {
        k: r[k] for k in ("titulo", "gancho", "selo", "abertura", "legenda", "hashtags", "cenas") if r.get(k)
    }
    return json.dumps(modelo, ensure_ascii=False)


def escreve(
    conversa: Conversa,
    tema: str,
    assunto: str = "",
    angulo: str = "",
    referencia: str = "",
    tamanho: str = "curto",
    produto: dict | None = None,
    evitar: list[str] | None = None,
    fato: dict | None = None,
) -> tuple[dict, list[str], float, str]:
    """Escreve um roteiro novo. Devolve (roteiro, avisos, US$ gastos, modelo).

    `fato`: o que o radar achou na web: {fato, fonte, data, gancho}. É a única coisa atual que o texto pode afirmar.
    """
    t = TEMA.get(tema)
    if t is None:
        raise RoteiroErro("Tema desconhecido.")
    (menos, mais), cenas, tempo = TAMANHOS.get(tamanho, TAMANHOS["curto"])
    sistema = f"{PERSONA}\n\n{FORMATO}\n\n{_listas()}"
    pedido = [
        f"TEMA: {t.nome}. {t.pauta}",
        f"ASSUNTO: {assunto or 'escolha um assunto forte dentro do tema, por exemplo no estilo de: ' + '; '.join(t.exemplos)}",
        f"ÂNGULO: {angulo}" if angulo else "",
        f"VERSÍCULO PEDIDO: {referencia}" if referencia else "",
        _pedido_fato(fato),
        f"TAMANHO: {tempo}, ou seja, de {menos} a {mais} palavras FALADAS no total, em {cenas} cenas.",
        _pedido_produto(produto),
        f"NÃO REPITA estes vídeos que já existem: {'; '.join(evitar[:40])}" if evitar else "",
        f"EXEMPLO DE QUALIDADE (não copie o assunto):\n{_exemplo(tema)}",
        'Responda SÓ com JSON: {"titulo": "até 60 letras", "gancho": "a frase da abertura, até 7 palavras, que faz parar de '
        'rolar a tela", "selo": "carimbo de 1 ou 2 palavras, ex.: POLÊMICA, ALERTA", "abertura": "um destes: '
        f"{' '.join(nomes('aberturas'))}"
        '", "legenda": "1 ou 2 frases e uma pergunta para comentar", "hashtags": "#codigodafe e mais 4 ou 5", '
        '"cenas": [{"fundo": "", "etiqueta": "", "texto": ""}]}',
    ]
    resposta, usd, modelo = conversa(
        sistema, "\n\n".join(p for p in pedido if p), 6000 if tamanho == "medio" else 4000
    )
    roteiro, avisos = conserta(_formato(resposta))
    problemas = _problemas(roteiro, menos, mais, avisos)
    if problemas:
        volta = (
            f"Este roteiro saiu com problemas: {'; '.join(problemas)}.\nCorrija só isso, mantendo o resto, e devolva o JSON "
            "completo no mesmo formato.\n\n"
            + json.dumps(
                {
                    k: roteiro[k]
                    for k in ("titulo", "gancho", "selo", "abertura", "legenda", "hashtags", "cenas")
                },
                ensure_ascii=False,
            )
        )
        try:
            resposta, extra, modelo = conversa(sistema, volta, 6000)
            usd += extra
            novo, novos_avisos = conserta(_formato(resposta))
            if len(_problemas(novo, menos, mais, novos_avisos)) <= len(problemas):
                roteiro, avisos = novo, novos_avisos
        except (RoteiroErro, RuntimeError):
            pass  # fica com a primeira versão, que já foi arrumada
    roteiro["tema"] = tema
    roteiro["hashtags"] = _hashtags(roteiro.get("hashtags", ""))
    if fato and fato.get("fonte"):  # quem quiser conferir sabe de onde saiu
        roteiro["legenda"] = f"{roteiro.get('legenda', '')} Fonte: {fato['fonte']}.".strip()
    if produto and not any("produto:" in c["texto"] for c in roteiro["cenas"]):
        roteiro["cenas"] = com_produto(roteiro["cenas"], produto)
    return roteiro, avisos, usd, modelo


def _formato(r: dict | list) -> dict:
    if isinstance(r, list):
        r = {"cenas": r}
    if isinstance(r.get("roteiro"), dict):
        r = r["roteiro"]
    return r


def _problemas(r: dict, menos: int, mais: int, avisos: list[str]) -> list[str]:
    p, n = [], conta_palavras(r["cenas"])
    if n < menos * 0.8:
        p.append(f"está curto ({n} palavras faladas; precisa de {menos} a {mais})")
    elif n > mais * 1.25:
        p.append(f"está comprido ({n} palavras faladas; precisa de {menos} a {mais})")
    tudo = " ".join(c["texto"] for c in r["cenas"])
    if not re.search(r"verso:@|\{[^{}]+\}", tudo):
        p.append("falta um versículo com verso:@referência")
    if len(avisos) > 3:
        p.append("usou nomes que não existem nas listas: " + "; ".join(avisos[:5]))
    return p


def _hashtags(txt: str) -> str:
    vistas: list[str] = []
    for h in ["#codigodafe", *re.findall(r"#?[\wÀ-ÿ]+", txt)]:
        h = "#" + re.sub(r"[^\w]", "", biblia._sem_acento(h)).lower()
        if len(h) > 2 and h not in vistas:
            vistas.append(h)
    return " ".join(vistas[:6])


def _pedido_fato(f: dict | None) -> str:
    if not f or not f.get("fato"):
        return ""
    quando = f" ({f['data']})" if f.get("data") else ""
    return (
        f"FATO ATUAL, tirado de {f.get('fonte') or 'uma notícia'}{quando}: {str(f['fato'])[:700]}\n"
        "Use só isto como fato atual: não acrescente número, data, nome nem detalhe que não esteja aqui. Conte sem citar "
        "nomes de pessoas nem de empresas, e deixe claro o que é fato e o que é opinião."
        + (f"\nGANCHO SUGERIDO: {f['gancho']}" if f.get("gancho") else "")
    )


def _pedido_produto(p: dict | None) -> str:
    if not p:
        return ""
    return (
        f"PRODUTO DO CANAL para citar na penúltima cena, com leveza e sem exagero: {p.get('nome')} ({p.get('preco') or 'sem preço'}). "
        f"{(p.get('descricao') or '')[:500]} Nessa cena use a deixa produto:@ com o david em @27x1.15.mostra e diga que o link está "
        "na bio. Não prometa resultado e não use urgência falsa."
    )


def com_produto(cenas: list[dict], p: dict) -> list[dict]:
    """Encaixa o produto antes da despedida, com a fala que você cadastrou."""
    fala = (
        so_fala(p.get("fala") or "")
        or f"E se isso falou com você, eu preparei {p.get('nome')}. O link está na bio."
    )
    cena = {"fundo": "estudio", "etiqueta": "", "texto": f"[=david@27x1.15.mostra; produto:@] {fala}"}
    return [*cenas[:-1], cena, cenas[-1]] if len(cenas) > 1 else [*cenas, cena]


# ------------------------------------------------------------------ ideias
def ideias(
    conversa: Conversa, tema: str, quantas: int = 8, evitar: list[str] | None = None
) -> tuple[list[dict], float, str]:
    """Pauta nova para um tema: [{titulo, angulo, referencia}]."""
    t = TEMA.get(tema)
    if t is None:
        raise RoteiroErro("Tema desconhecido.")
    pedido = (
        f"TEMA: {t.nome}. {t.pauta}\n\nCrie {quantas} ideias de vídeo curto, bem diferentes entre si, com título que dá "
        f"vontade de clicar (até 60 letras, sem enganar ninguém).\nNÃO REPITA: {'; '.join((evitar or [])[:80]) or 'nada ainda'}\n\n"
        'Responda SÓ com JSON: {"ideias": [{"titulo": "", "angulo": "o caminho do vídeo em 1 ou 2 frases", '
        '"referencia": "um versículo que combina, ex.: Fp 4:6"}]}'
    )
    resposta, usd, modelo = conversa(PERSONA, pedido, 2500)
    lista = resposta.get("ideias") if isinstance(resposta, dict) else resposta
    saida, vistos = [], {x.lower() for x in evitar or []}
    for i in lista if isinstance(lista, list) else []:
        if not isinstance(i, dict) or not str(i.get("titulo") or "").strip():
            continue
        titulo = re.sub(r"\s+", " ", str(i["titulo"])).strip()[:120]
        if titulo.lower() in vistos:
            continue
        vistos.add(titulo.lower())
        saida.append(
            {
                "titulo": titulo,
                "angulo": re.sub(r"\s+", " ", str(i.get("angulo") or "")).strip()[:500],
                "referencia": biblia.referencia(str(i.get("referencia") or "")) or "",
            }
        )
    if not saida:
        raise RoteiroErro("A IA não devolveu nenhuma ideia. Tente de novo.")
    return saida[:quantas], usd, modelo


# ------------------------------------------------------------------ radar: o que está acontecendo agora
RADAR = ("polemica", "atual", "ia_fe", "seguranca", "familia", "vida_digital", "carreira")


def radar(
    pesquisa: Callable[[str, str, int], tuple[dict | list, list[dict], float, str]],
    hoje: str,
    dias: int = 14,
    quantas: int = 8,
    evitar: list[str] | None = None,
) -> tuple[list[dict], float, str]:
    """Procura na web os assuntos do momento e devolve ideias com fonte. Sem fonte conferida, a ideia é jogada fora.

    `pesquisa(system, user, max_tokens)` -> (json, fontes citadas [{url, titulo}], US$, modelo).
    """
    temas = "; ".join(f"{k} = {TEMA[k].nome}" for k in RADAR)
    pedido = (
        f"Hoje é {hoje}. Pesquise na web o que foi notícia ou está sendo discutido no Brasil nos últimos {dias} dias sobre:\n"
        "1) inteligência artificial, redes sociais, celular, golpes digitais, apostas online, games, privacidade e leis da internet;\n"
        "2) debates entre cristãos sobre tecnologia, internet, redes sociais e inteligência artificial.\n\n"
        f"Escolha os {quantas} assuntos que mais dividem opiniões e que mais mexem com a vida de uma pessoa comum, bem diferentes "
        "entre si. NÃO use: boato sem fonte, crime violento, tragédia com vítimas, doença, eleição, partido, escândalo de pessoa ou "
        f"de igreja.\nNÃO REPITA: {'; '.join((evitar or [])[:60]) or 'nada ainda'}\n\nTEMAS: {temas}\n\n"
        'Depois de pesquisar, responda SÓ com JSON: {"assuntos": [{"tema": "uma das chaves", "titulo": "título do vídeo, até 60 '
        'letras, que dá vontade de assistir sem enganar", "gancho": "pergunta ou frase que incomoda, até 7 palavras", "fato": "o que '
        'aconteceu, em 1 ou 2 frases, só com o que está na fonte, sem nome de pessoa nem de empresa", "angulo": "os dois lados e o '
        'caminho do vídeo, em 1 ou 2 frases", "referencia": "versículo que combina, ex.: Ef 4:25", "fonte_url": "endereço da página que '
        'você leu", "fonte_nome": "nome do site", "fonte_data": "AAAA-MM-DD ou vazio", "calor": 4}]}. Calor vai de 1 (morno) a 5 (todo mundo falando).'
    )
    resposta, fontes, usd, modelo = pesquisa(PERSONA, pedido, 4000)
    lista = resposta.get("assuntos") if isinstance(resposta, dict) else resposta
    lidas = {_pagina(f.get("url", "")): f for f in fontes if f.get("url")}
    saida, vistos = [], {x.lower() for x in evitar or []}
    for i in lista if isinstance(lista, list) else []:
        if not isinstance(i, dict):
            continue
        texto = lambda k, n: re.sub(r"\s+", " ", str(i.get(k) or "")).strip()[:n].strip()  # noqa: B023, E731
        titulo, fato, fonte = (
            texto("titulo", 120),
            texto("fato", 700),
            lidas.get(_pagina(texto("fonte_url", 500))),
        )
        if not titulo or not fato or titulo.lower() in vistos or fonte is None:
            continue
        data = texto("fonte_data", 10)
        if not _recente(data, hoje, dias):
            continue
        vistos.add(titulo.lower())
        try:
            calor = max(1, min(5, int(i.get("calor") or 3)))
        except (TypeError, ValueError):
            calor = 3
        saida.append(
            {
                "tema": i.get("tema") if i.get("tema") in RADAR else "atual",
                "titulo": titulo,
                "angulo": texto("angulo", 500),
                "referencia": biblia.referencia(texto("referencia", 80)) or "",
                "extra": {
                    "fato": fato,
                    "gancho": texto("gancho", 90),
                    "url": fonte["url"],
                    "fonte": texto("fonte_nome", 80) or _pagina(fonte["url"]).split("/")[0],
                    "data": data if re.fullmatch(r"\d{4}-\d\d-\d\d", data) else "",
                    "calor": calor,
                },
            }
        )
    if not saida:
        raise RoteiroErro(
            "A busca não trouxe nenhum assunto novo com fonte conferida. Tente de novo mais tarde."
        )
    saida.sort(key=lambda x: -x["extra"]["calor"])
    return saida[:quantas], usd, modelo


def _pagina(url: str) -> str:
    """O endereço sem protocolo, www, parâmetros e barra final, para comparar o que a IA disse com o que ela leu."""
    u = re.sub(r"^https?://(www\.|m\.)?", "", str(url).strip().lower())
    return re.split(r"[?#]", u)[0].rstrip("/")


def _recente(data: str, hoje: str, dias: int) -> bool:
    """Sem data, vale a busca; com data, não pode ser velha nem do futuro."""
    try:
        quando, agora = date.fromisoformat(data), date.fromisoformat(hoje[:10])
    except ValueError:
        return True
    return -2 <= (agora - quando).days <= max(dias * 3, 30)


def fala_do_produto(conversa: Conversa, p: dict) -> tuple[str, float, str]:
    """Uma fala curta e honesta para apresentar o produto."""
    pedido = (
        f"Escreva a fala do David para apresentar este produto dentro de um vídeo: {p.get('nome')} ({p.get('preco') or 'sem preço'}).\n"
        f"Descrição: {(p.get('descricao') or '')[:800]}\n\nDe 18 a 30 palavras, natural, sem exagero, sem prometer resultado, sem urgência "
        'falsa, terminando com o link na bio. Responda SÓ com JSON: {"fala": ""}'
    )
    r, usd, modelo = conversa(PERSONA, pedido, 400)
    fala = so_fala(str((r if isinstance(r, dict) else {}).get("fala") or ""))
    if not fala:
        raise RoteiroErro("A IA não devolveu a fala. Tente de novo.")
    return fala[:400], usd, modelo


# ------------------------------------------------------------------ cenas para a IA de imagem
# o jeito do desenho, à sua escolha: chave -> (nome, explicação, instrução para a IA de imagem). Nada de 3D nem de foto.
ARTES = {
    "livro": (
        "Livro ilustrado",
        "Guache com textura de pincel, como livro infantil caprichado.",
        "storybook gouache illustration, visible brush texture, warm rich palette, soft paper grain, painterly light",
    ),
    "recorte": (
        "Recorte de papel",
        "Camadas de papel com sombra: combina com os bonecos do canal.",
        "layered cut paper collage illustration, crisp scissor edges, textured cardstock, soft drop shadows between layers",
    ),
    "anime": (
        "Cenário de anime",
        "Céu enorme, luz bonita e cenário pintado à mão.",
        "hand-painted anime background art, luminous sky, detailed scenery, clean shapes, cinematic evening light",
    ),
    "oleo": (
        "Pintura a óleo",
        "Luz e sombra fortes, como quadro antigo.",
        "classical oil painting, dramatic chiaroscuro, visible brushwork, deep shadows and golden highlights",
    ),
    "retro": (
        "Ficção retrô",
        "Cartaz de ficção científica dos anos 70.",
        "1970s retro science fiction poster illustration, airbrushed gradients, bold silhouettes, subtle film grain",
    ),
    "vetor": (
        "Ilustração moderna",
        "Formas grandes e cores chapadas, como capa de revista.",
        "modern flat editorial illustration, bold geometric shapes, limited vivid palette, subtle grain shading",
    ),
}
ARTE_PADRAO = next(iter(ARTES))
MOLDURA = "2D illustration, vertical 9:16 composition, rich in objects and detail, strong depth with foreground and background"
SEM = "No text, no letters, no numbers, no logos, no watermark, no user interface. Not photorealistic, not a photo, not a 3D render."


def descreve_cenas(
    conversa: Conversa, cenas: list[dict], com_gente: list[bool], arte: str = ARTE_PADRAO
) -> tuple[list[dict], float, str]:
    """Uma descrição em inglês por cena, para a IA de imagem (e o movimento, para a de vídeo)."""
    traco = ARTES.get(arte, ARTES[ARTE_PADRAO])[2]
    linhas = [
        {
            "cena": i + 1,
            "lugar": c.get("fundo", ""),
            "fala": so_fala(c.get("texto", ""))[:400],
            "personagens": _em_cena(c.get("texto", "")) if com_gente[i] else "NONE",
        }
        for i, c in enumerate(cenas)
    ]
    pedido = (
        "Write one image description per scene, in English, for a faith and technology short video. 25 to 45 words each: place, at "
        "least four concrete objects that fit the speech, action, light, camera. Keep the upper third simple.\n"
        "- When `personagens` is NONE: no person, no face, no character at all. Only the place, objects, light and atmosphere, with the "
        "center clear and a visible floor in the lower third, because a presenter is added on top later.\n"
        "- When `personagens` lists names: show only those, drawn in the same illustration style. `david` is the presenter, a cartoon "
        "paper puppet (reference image attached): call him 'the presenter' and keep his hair, beard and clothes as in the reference. "
        "Biblical people wear simple ancient clothes and are treated with reverence.\n"
        "Also write a short camera and motion direction (max 14 words). No text inside the images. No real people, no brands.\n\n"
        f"SCENES:\n{json.dumps(linhas, ensure_ascii=False)}\n\n"
        'Answer ONLY with JSON: {"cenas": [{"imagem": "", "movimento": ""}]}'
    )
    r, usd, modelo = conversa("You are an art director for illustrated short films.", pedido, 3500)
    lista = r.get("cenas") if isinstance(r, dict) else r
    lista = lista if isinstance(lista, list) else []
    saida = []
    for i, c in enumerate(cenas):
        d = lista[i] if i < len(lista) and isinstance(lista[i], dict) else {}
        base = (
            str(d.get("imagem") or "").strip()
            or f"{c.get('fundo', 'studio').replace('_', ' ')}, calm and beautiful place"
        )
        gente = "" if com_gente[i] else " Empty place, no people, no characters."
        saida.append(
            {
                "imagem": f"{base[:900]}{gente} {traco}. {MOLDURA}. {SEM}",
                "movimento": (
                    str(d.get("movimento") or "").strip() or "slow gentle push in, subtle natural movement"
                )[:160],
            }
        )
    return saida, usd, modelo


def _em_cena(texto: str) -> list[str]:
    achados = re.findall(r"[=<>^_*~|%]([a-z_][a-z0-9_]*)", " ".join(re.findall(r"\[([^\]]*)\]", texto)))
    return list(dict.fromkeys(achados))[:6]


def resumo(roteiro: dict, velocidade: float = 1.05) -> dict:
    cenas = roteiro.get("cenas") or []
    return {
        "cenas": len(cenas),
        "palavras": conta_palavras(cenas),
        "segundos": duracao_estimada(cenas, velocidade),
    }
