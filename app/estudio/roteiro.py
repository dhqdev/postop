"""Roteiros do canal: temas, roteiros prontos, escrita com IA (texto) e conferência antes de filmar.

Um roteiro é uma lista de cenas. Cada cena tem um cenário, uma etiqueta e o texto falado, com
"deixas" entre colchetes que dizem o que aparece na tela naquela palavra:

    [=david@50x1.5.explica; titulo:O PRIMEIRO *COMANDO*] O primeiro comando foi *falado*.

O mesmo roteiro serve para todos os visuais. No começo do arquivo, `gancho` é a frase de impacto da
abertura, `selo` é o carimbo dela e `abertura` escolhe o tipo (sem isso, o tema decide).
"""

from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import biblia

PASTA = Path(__file__).with_name("roteiros")
CATALOGO = Path(__file__).resolve().parent.parent / "static" / "estudio" / "catalogo.json"
MAX_CENAS = 14
MAX_TEXTO = 700


class RoteiroErro(ValueError):
    pass


# ------------------------------------------------------------------ temas do canal
@dataclass(frozen=True)
class Tema:
    key: str
    nome: str
    icone: str
    descricao: str
    pauta: str  # orientação para a IA
    exemplos: tuple[str, ...]
    fundos: tuple[str, ...]


TEMAS: tuple[Tema, ...] = (
    Tema(
        "polemica",
        "Polêmicas da fé digital",
        "flame",
        "Os assuntos que dividem a igreja e a internet, com os dois lados e a Bíblia aberta.",
        "Pegue UM assunto que divide opiniões entre cristãos quando fé e tecnologia se encontram. Abra com a pergunta "
        "que incomoda, mostre com honestidade o que dizem os DOIS lados, leia o que a Bíblia diz e termine com um "
        "princípio claro e uma pergunta para os comentários. Critique ideias e atitudes, nunca pessoas, igrejas, "
        "líderes, partidos ou outras religiões.",
        ("IA pode escrever a pregação?", "Dízimo por Pix vale menos?", "Cristão pode apostar em bet?"),
        ("estudio", "igreja_hoje", "rede", "celula", "biblioteca"),
    ),
    Tema(
        "atual",
        "O que está acontecendo agora",
        "radar",
        "Notícia e tendência de tecnologia da semana, vistas pela fé.",
        "Comente UM assunto atual de tecnologia, internet ou comportamento digital. Conte em uma frase o que está "
        "acontecendo (só o que estiver na fonte; sem fonte, fale da tendência geral, sem data nem número), explique "
        "por que isso mexe com a vida das pessoas e mostre o que a Bíblia ensina sobre a atitude certa. Nada de "
        "alarme, de profecia nem de torcida política.",
        ("Golpe com voz clonada", "Crianças e redes sociais", "Todo mundo conversando com IA"),
        ("estudio", "rede", "quarto_dev", "cidade", "datacenter"),
    ),
    Tema(
        "biblia_dev",
        "Bíblia explicada pra dev",
        "code",
        "Verdades da Bíblia com comparações de programação e internet.",
        "Explique UMA verdade bíblica usando uma comparação do mundo da programação ou da internet. A comparação ajuda "
        "a entender o texto, nunca muda o que ele diz; mostre também onde a comparação acaba.",
        ("Graça não é desconto", "O que é ser nova criatura (2Co 5:17)", "Fé é confiar na documentação"),
        ("estudio", "quarto_dev", "circuito", "codigo_chuva", "luz"),
    ),
    Tema(
        "parabolas",
        "Parábolas em código",
        "sprout",
        "As histórias que Jesus contou, recontadas para quem vive conectado.",
        "Reconte UMA parábola de Jesus de forma fiel, com ritmo de história, e faça a ponte com tecnologia no fim ou no "
        "meio. O personagem da parábola aparece em cena.",
        ("O filho que voltou para casa", "Os talentos enterrados", "O bom samaritano e o botão de ignorar"),
        ("campo", "estrada", "trigal", "mercado", "estudio"),
    ),
    Tema(
        "ia_fe",
        "Inteligência artificial e fé",
        "bot",
        "O que a IA faz, o que ela não faz e como usar com sabedoria.",
        "Fale de inteligência artificial com verdade técnica simples e equilíbrio cristão: nem medo, nem adoração. "
        "Termine com uma atitude prática.",
        ("A IA tem alma?", "Imagem de Deus x imagem gerada", "Posso preparar estudo bíblico com IA?"),
        ("estudio", "rede", "circuito", "laboratorio", "igreja_hoje"),
    ),
    Tema(
        "vida_digital",
        "Vida digital",
        "phone",
        "Celular, redes, comparação, descanso e pureza.",
        "Trate de um hábito digital real (tempo de tela, comparação, notificações, pornografia sem ser explícito, "
        "fofoca em grupo) com carinho, um texto bíblico e um passo prático para hoje.",
        ("O que você digita às 2 da manhã", "Silenciar também é amar", "Domínio próprio e o dedo que rola"),
        ("quarto_dev", "rede", "celula", "parque", "manha"),
    ),
    Tema(
        "herois",
        "Heróis da Bíblia hoje",
        "shield",
        "Personagens da Bíblia vistos como profissionais de hoje.",
        "Conte UMA história de um personagem bíblico como se fosse um caso de projeto, liderança ou tecnologia, sem "
        "inventar fatos: tudo o que aconteceu tem de estar no texto bíblico.",
        ("Daniel e a política da empresa", "Ester e o tempo certo", "Davi não usou a armadura dos outros"),
        ("palacio", "obras", "deserto", "batalha", "estudio"),
    ),
    Tema(
        "carreira",
        "Cristão na tecnologia",
        "briefcase",
        "Trabalho, estudo, ética e descanso para quem vive de tela.",
        "Fale de um dilema real de quem trabalha ou estuda (honestidade, pressa, excelência, demissão, comparação, "
        "descanso) e mostre como a Bíblia ajuda.",
        ("Mentiram no currículo", "Fui demitido, e agora?", "Networking ou serviço?"),
        ("escritorio", "cafeteria", "quarto_dev", "oficina", "estudio"),
    ),
    Tema(
        "historia",
        "História: fé + tecnologia",
        "clock",
        "Fatos reais em que a Bíblia e a tecnologia se encontraram.",
        "Conte UM fato histórico real, muito conhecido e verificável. Não invente nomes, datas ou números: se não tiver "
        "certeza, diga de forma geral. Sem pessoas vivas como personagem.",
        ("A Bíblia que foi à Lua", "O rolo queimado de En-Gedi", "Pascal: calculadora e fé"),
        ("gutenberg_oficina", "biblioteca", "laboratorio", "cosmos", "estudio"),
    ),
    Tema(
        "seguranca",
        "Segurança digital da alma",
        "lock",
        "Golpes, senhas e a armadura de Deus.",
        "Ensine UMA dica de segurança digital de verdade e ligue com uma verdade espiritual. A dica precisa estar "
        "correta e servir para uma pessoa comum.",
        ("Golpe do falso filho no aplicativo", "Dois fatores: fé e obras?", "Backup do coração"),
        ("datacenter", "circuito", "batalha", "quarto_dev", "estudio"),
    ),
    Tema(
        "devocional",
        "Devocional do dia",
        "sun",
        "Um versículo, uma ideia e uma oração curta.",
        "Um devocional curto e carinhoso: UM versículo, uma comparação do dia a dia digital e uma oração de uma frase "
        "no final.",
        ("Recarregue antes de chegar em 1%", "Deus não demora para carregar", "Sinal fraco, Deus presente"),
        ("manha", "campo", "noite", "quarto_dev", "estudio"),
    ),
    Tema(
        "perguntas",
        "Perguntas difíceis",
        "help",
        "O que todo mundo pergunta sobre fé e tecnologia.",
        "Responda UMA pergunta polêmica com calma e respeito. Quando cristãos sérios pensam diferente, diga isso. Não "
        "acuse igrejas, líderes, políticos nem outras religiões.",
        ("Games são pecado?", "Igreja online vale?", "Posso orar pelo celular?"),
        ("estudio", "igreja", "biblioteca", "circuito", "cafeteria"),
    ),
    Tema(
        "familia",
        "Família conectada",
        "home",
        "Pais, filhos e telas.",
        "Um conselho prático e leve para pais, casais ou filhos lidarem com telas, com um texto bíblico e sem culpar "
        "ninguém.",
        ("O jantar sem celular", "Adolescente trancado no quarto", "Avós na internet"),
        ("sala", "cozinha", "celula", "parque", "estudio"),
    ),
    Tema(
        "ferramentas",
        "Ferramentas para a igreja",
        "tool",
        "Ideias simples de tecnologia para ministérios.",
        "Ensine de forma prática como uma igreja pequena pode usar uma tecnologia simples e barata, com cuidado com os "
        "dados das pessoas. Não cite marcas.",
        ("Som ao vivo sem susto", "Planilha transparente das finanças", "Vídeo curto do culto"),
        ("igreja_hoje", "celula", "escritorio", "estudio", "igreja"),
    ),
)
TEMA = {t.key: t for t in TEMAS}
QUENTES = (
    "polemica",
    "atual",
)  # os que puxam o canal: o piloto nunca deixa dois vídeos seguidos sem um deles


# ------------------------------------------------------------------ roteiros prontos
def le_arquivo(texto: str, slug: str = "") -> dict:
    """Lê o formato simples dos arquivos em roteiros/*.txt."""
    r: dict = {
        "slug": slug,
        "titulo": "",
        "tema": "",
        "musica": "",
        "gancho": "",
        "selo": "",
        "abertura": "",
        "legenda": "",
        "hashtags": "",
        "cenas": [],
    }
    cena: dict | None = None
    for linha in texto.splitlines():
        if linha.startswith("# "):
            p = [x.strip() for x in linha[2:].split("|")]
            cena = {"fundo": p[0], "etiqueta": p[1] if len(p) > 1 else "", "texto": ""}
            r["cenas"].append(cena)
        elif cena is None:
            k, _, v = linha.partition(":")
            if k.strip() in r and v:
                r[k.strip()] = v.strip()
        elif linha.strip():
            cena["texto"] = f"{cena['texto']} {linha.strip()}".strip()
    return r


@lru_cache(maxsize=1)
def prontos() -> tuple[dict, ...]:
    return tuple(le_arquivo(p.read_text(encoding="utf-8"), p.stem) for p in sorted(PASTA.glob("*.txt")))


def pronto(slug: str) -> dict | None:
    r = next((x for x in prontos() if x["slug"] == slug), None)
    return json.loads(json.dumps(r)) if r else None


# ------------------------------------------------------------------ catálogo do desenho
@lru_cache(maxsize=1)
def catalogo() -> dict:
    try:
        return json.loads(CATALOGO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def nomes(tipo: str) -> list[str]:
    """Tudo que o estúdio sabe desenhar: vale para todos os visuais."""
    c = catalogo()
    if tipo == "coisas":
        return [*c.get("coisas", []), *c.get("ceu", []), *c.get("bichos", [])]
    return list(c.get(tipo, []))


# ------------------------------------------------------------------ texto
_DEIXA = re.compile(r"\[([^\]]*)\]")


def so_fala(texto: str) -> str:
    """O que a voz fala: sem deixas, sem asteriscos."""
    t = _DEIXA.sub(" ", texto)
    t = re.sub(r"[*{}]", "", t)
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"\s+([,.!?;:…])", r"\1", t).strip()


def conta_palavras(cenas: list[dict]) -> int:
    """Palavras faladas, já com os versículos de {referência} por extenso."""
    abre = lambda t: re.sub(r"\{([^{}]+)\}", lambda m: biblia.texto(m[1], 320) or m[1], t)  # noqa: E731
    return sum(len(so_fala(abre(c.get("texto", ""))).split()) for c in cenas)


def duracao_estimada(cenas: list[dict], velocidade: float = 1.05) -> float:
    """Segundos de vídeo: fala (~3,4 palavras por segundo) + respiro entre cenas (medido em vídeos prontos)."""
    return round(conta_palavras(cenas) / (3.4 * velocidade / 1.05) + 0.76 * max(1, len(cenas)) + 1.3, 1)


def _verso(m: re.Match) -> str:
    """verso:@Fp 4:13|fortalece -> verso:TEXTO EXATO com *destaque*|Filipenses 4:13"""
    ref, _, destaque = m[1].partition("|")
    certo = biblia.referencia(ref.strip())
    texto = biblia.texto(ref, 190)
    if not certo or not texto:
        return ""
    return f"verso:{destaca(texto, destaque.strip())}|{certo}"


def destaca(texto: str, palavras: str) -> str:
    if palavras:
        achado = re.search(re.escape(palavras), texto, re.I)
        if achado:
            return f"{texto[: achado.start()]}*{texto[achado.start() : achado.end()]}*{texto[achado.end() :]}"
    return texto


def _limpa_bloco(t: str) -> str:
    return t.replace("[", "(").replace("]", ")")


def expande(cenas: list[dict], produto: dict | None = None, perfil: str = "") -> list[dict]:
    """Troca as marcas do roteiro pelo conteúdo de verdade: versículo, produto e @ do canal."""
    prontas = []
    for c in cenas:
        t = c.get("texto", "")

        def bloco(m: re.Match) -> str:
            partes = []
            for d in _separa(m[1]):
                d = d.strip()
                if not d:
                    continue
                if d.startswith("verso:@"):
                    d = _verso(re.match(r"verso:@(.*)", d, re.S))
                elif re.match(r"produto:\s*@?\s*$", d):
                    d = _bloco_produto(produto)
                elif re.match(r"siga:\s*@?\s*$", d):
                    d = f"siga:Siga {perfil}" if perfil else "siga:Siga o Código da Fé"
                if d:
                    partes.append(_limpa_bloco(d))
            return f"[{'; '.join(partes)}]" if partes else ""

        def versiculo(m: re.Match) -> str:
            return biblia.texto(m[1], 320) or m[1]

        t = _DEIXA.sub(bloco, t)
        t = re.sub(r"\{([^{}]+)\}", versiculo, t)
        t = t.replace("“", '"').replace("”", '"')
        prontas.append({**c, "texto": re.sub(r"\s+", " ", t).strip()})
    return prontas


def _bloco_produto(p: dict | None) -> str:
    if not p:
        return ""
    limpa = lambda x: re.sub(r"[|;\[\]/]", " ", str(x or "")).strip()  # noqa: E731
    return (
        f"produto:{limpa(p.get('nome'))}|{limpa(p.get('preco'))}|{limpa(p.get('chamada')) or 'LINK NA BIO'}"
    )


_PARECE = re.compile(
    r"^([=<>^_*~|%!-]?[a-z_]\w*(#\d)?([.@:/&!]|x\d|$)|[=<>^_*~|%!-]|(cena|passa|fx|zoom|som|fala|pose|limpa)\b)"
)


def _separa(txt: str) -> list[str]:
    """Separa as deixas por ';' sem partir a pontuação de um versículo ou frase (igual ao motor)."""
    r: list[str] = []
    for q in txt.split(";"):
        if r and re.match(r"\s*[a-z]+[xn]?:", r[-1]) and not _PARECE.match(q.strip()):
            r[-1] += ";" + q
        else:
            r.append(q)
    return r


# ------------------------------------------------------------------ conserto de nomes
_ATOR = re.compile(r"^([<>^_*~|%=-]?)([a-zà-ú][a-zà-ú0-9_]*)(.*)$", re.S)
_CORTA = {"v", "a", "g", "b", "y", "r"}
_BLOCOS = (
    "codigo terminal verso frase chat busca versus igual titulo erro ok notif barra conta fluxo grafico produto siga"
).split()


POSE_PARECIDA = {
    "falando": "fala", "sorri": "parado", "feliz": "parado", "aponta_cima": "cima", "apontacima": "cima", "senta_triste": "sentatriste",
    "apontadireita": "aponta", "apontaesquerda": "apontae", "abençoa": "abencoa", "lendo": "le", "orando": "ora", "comemora": "festa",
    "pula": "festa", "pulando": "festa", "teclando": "digita", "programa": "digita", "caminha": "anda", "andando": "anda",
    "filma": "grava", "selfie": "grava", "chorando": "chora", "pensando": "pensa", "surpreso": "susto", "assustado": "susto",
    "levanta": "cima", "maos": "mostra", "abraço": "abraca", "tchau": "acena", "ok": "joinha", "legal": "joinha", "dedo": "cima",
}  # fmt: skip


def _perto(nome: str, opcoes: list[str], corte: float = 0.78) -> str | None:
    if nome in opcoes:
        return nome
    limpo = re.sub(r"[^a-z0-9_]", "", biblia._sem_acento(nome).replace(" ", "_"))
    if limpo in opcoes:
        return limpo
    achado = difflib.get_close_matches(limpo, opcoes, 1, corte)
    return achado[0] if achado else None


def conserta(roteiro: dict, seu: bool = False) -> tuple[dict, list[str]]:
    """Arruma o que dá sem gastar IA: nomes parecidos, referências, tamanhos. Devolve (roteiro, avisos).

    `seu`: roteiro que você editou no painel. O apresentador só é colocado se não aparecer em cena nenhuma.
    """
    avisos: list[str] = []
    cenas = roteiro.get("cenas")
    if not isinstance(cenas, list) or not cenas:
        raise RoteiroErro("O roteiro veio sem cenas.")
    gente = nomes("gente") + nomes("grupos")
    coisas = nomes("coisas")
    tudo = gente + coisas
    fundos, poses, caras, fx = nomes("fundos"), nomes("poses"), nomes("caras"), nomes("fx")
    passagens = nomes("passagens")
    novas = []
    for i, c in enumerate(cenas[:MAX_CENAS]):
        if not isinstance(c, dict):
            continue
        texto = str(c.get("texto") or "").strip()[: MAX_TEXTO * 2]
        if not so_fala(texto):
            avisos.append(f"Cena {i + 1}: sem fala, retirada.")
            continue
        em_cena: set[str] = set()

        def deixa(d: str, em_cena: set[str] = em_cena, n: int = i + 1) -> str:
            d = d.strip()
            if not d:
                return ""
            if m := re.match(r"^verso:\s*(.*)$", d, re.S):
                return _conserta_verso(m[1], avisos, n)
            cab = re.match(r"^([a-z]+?)([xn])?:", d)
            if cab and (cab[1] in _BLOCOS or cab[0][:-1] in _BLOCOS or cab[1] in _CORTA or cab[1] == "lista"):
                return d
            if d in ("limpa", "item+") or d.startswith(("!:", "som ", "zoom")):
                return d
            if m := re.match(r"^fx (-?)(\S+)(.*)$", d):
                k = _perto(m[2], fx)
                return f"fx {m[1]}{k}{m[3]}" if k else ""
            if m := re.match(r"^passa\s+(\S+)$", d):
                k = _perto(m[1], passagens)
                return f"passa {k}" if k else ""
            if m := re.match(r"^cena ([^\s/*]+)(?:/([a-zà-ú]+))?(\*?)$", d):
                k, p = _perto(m[1], fundos), _perto(m[2], passagens) if m[2] else None
                return f"cena {k}{f'/{p}' if p else ''}{m[3]}" if k else ""
            if m := re.match(r"^fala\s+([\w#]+)\s*:(.+)$", d):
                k = _perto(m[1].split("#")[0], tudo)
                return f"fala {k}:{m[2]}" if k else ""
            m = _ATOR.match(d)
            if not m:
                avisos.append(f"Cena {n}: não entendi “{d[:40]}”.")
                return ""
            nome = _perto(m[2], tudo)
            if not nome:
                avisos.append(f"Cena {n}: não sei desenhar “{m[2]}”.")
                return ""
            resto = m[3]

            def pose(q: re.Match) -> str:
                if q[1] and q[1] not in poses and q[1] in caras:
                    return f"+{q[1]}"
                p = _perto(POSE_PARECIDA.get(q[1], q[1]), poses, 0.8) if q[1] else ""
                k = _perto(q[2], caras, 0.75) if q[2] else ""
                return (f".{p}" if p else "") + (f"+{k}" if k else "")

            resto = re.sub(r"\.([a-zà-ú]+\d?)(?:\+([a-zà-ú]+))?", pose, resto)
            resto = re.sub(
                r"(?<![a-zà-ú])\+([a-zà-ú]+)", lambda q: f"+{_perto(q[1], caras, 0.7) or 'feliz'}", resto
            )
            resto = re.sub(
                r":([a-zà-ú0-9_]+)", lambda q: f":{k}" if (k := _perto(q[1], coisas)) else "", resto
            )
            em_cena.add(nome)
            return f"{m[1]}{nome}{resto}"

        texto = _DEIXA.sub(lambda m: f"[{'; '.join(x for x in map(deixa, _separa(m[1])) if x)}]", texto)
        texto = re.sub(r"\[\s*\]", " ", texto)
        fundo = _perto(str(c.get("fundo") or ""), fundos)
        if not fundo:
            avisos.append(f"Cena {i + 1}: cenário “{c.get('fundo')}” não existe; usei o estúdio.")
            fundo = "estudio"
        etiqueta = str(c.get("etiqueta") or "").strip()[:26]
        novas.append({**c, "fundo": fundo, "etiqueta": etiqueta, "texto": re.sub(r"\s+", " ", texto).strip()})
    if not novas:
        raise RoteiroErro("O roteiro veio sem fala.")
    # todo vídeo tem o apresentador: no roteiro da IA ele abre e fecha; no seu, só entra se faltar no vídeo todo
    if not seu:
        for j in sorted({0, len(novas) - 1}):
            novas[j]["texto"] = com_apresentador(novas[j]["texto"])
    elif not any(_tem_apresentador(c["texto"]) for c in novas):
        novas[0]["texto"] = com_apresentador(novas[0]["texto"])
        avisos.append("Cena 1: você entra em cena, porque todo vídeo do canal tem o apresentador.")
    limpo = {**roteiro, "cenas": novas}
    for k, n in (("titulo", 120), ("legenda", 900), ("hashtags", 300), ("gancho", 90), ("selo", 18)):
        limpo[k] = re.sub(r"\s+", " ", str(roteiro.get(k) or "")).strip()[:n].strip()
    limpo["abertura"] = _perto(str(roteiro.get("abertura") or ""), nomes("aberturas")) or ""
    return limpo, avisos


def _tem_apresentador(texto: str) -> bool:
    return bool(re.search(r"\bdavid\b", " ".join(_DEIXA.findall(texto))))


def com_apresentador(texto: str) -> str:
    """Garante o apresentador na cena; quem já estava no meio vai para o lado, para ninguém ficar atrás de ninguém."""
    if _tem_apresentador(texto):
        return texto
    primeira = _DEIXA.match(texto)
    if not primeira or "=" not in primeira[1]:
        return "[=david@50x1.5.explica] " + texto

    def lado(m: re.Match) -> str:
        onde, tam = float(m[2]), float(m[4] or 1)
        return f"{m[1]}@{72 if 38 <= onde <= 64 else m[2]}{m[3] or ''}x{min(tam, 1.15):g}"

    num = r"\d+(?:\.\d+)?"  # o ponto depois do número já é o começo da pose
    dentro = re.sub(rf"(=[a-z_0-9]+(?:#\d)?)@({num})(,-?{num})?(?:x({num}))?", lado, primeira[1])
    return f"[=david@26x1.2.fala; {dentro}]{texto[primeira.end() :]}"


def _conserta_verso(arg: str, avisos: list[str], n: int) -> str:
    """O versículo sempre sai da Bíblia do sistema; texto solto com referência também é trocado pelo exato."""
    if arg.startswith("@"):
        ref, _, destaque = arg[1:].partition("|")
    else:
        texto, _, ref = arg.rpartition("|")
        destaque = (re.search(r"\*([^*]+)\*", texto) or [None, ""])[1]
        if not biblia.referencia(ref) and biblia.referencia(texto):
            ref, destaque = texto, ref
        elif biblia.texto(ref) and _igual(texto, biblia.texto(ref)):
            return f"verso:{arg}"  # já é o texto certo (talvez um pedaço escolhido por você)
    if not biblia.texto(ref):
        avisos.append(f"Cena {n}: a referência “{ref.strip()[:40]}” não existe; versículo retirado.")
        return ""
    return f"verso:@{biblia.referencia(ref)}" + (f"|{destaque.strip()}" if destaque.strip() else "")


def _igual(a: str, b: str) -> bool:
    chave = lambda x: re.sub(r"[^a-z0-9]", "", biblia._sem_acento(x))  # noqa: E731
    return bool(chave(a)) and chave(a) in chave(b)
