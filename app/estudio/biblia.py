"""Texto da Bíblia para os vídeos: o roteiro diz só a referência e o versículo entra exato.

Tradução: Bíblia Portuguesa Mundial (eBible.org), em domínio público.
"""

from __future__ import annotations

import gzip
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

ARQUIVO = Path(__file__).with_name("biblia.json.gz")
TRADUCAO = "Bíblia Portuguesa Mundial"

# código, nome, abreviações aceitas
_LIVROS = """GEN|Gênesis|gn gen
EXO|Êxodo|ex exo
LEV|Levítico|lv lev
NUM|Números|nm num
DEU|Deuteronômio|dt deut
JOS|Josué|js jos
JDG|Juízes|jz juiz
RUT|Rute|rt
1SA|1 Samuel|1sm 1sam
2SA|2 Samuel|2sm 2sam
1KI|1 Reis|1rs 1re
2KI|2 Reis|2rs 2re
1CH|1 Crônicas|1cr 1cro
2CH|2 Crônicas|2cr 2cro
EZR|Esdras|ed esd
NEH|Neemias|ne nee
EST|Ester|et est
JOB|Jó|jo_ jó
PSA|Salmos|sl sal salmo
PRO|Provérbios|pv prov proverbio
ECC|Eclesiastes|ec ecl
SNG|Cantares|ct cantico canticos cant
ISA|Isaías|is isa
JER|Jeremias|jr jer
LAM|Lamentações|lm lam
EZK|Ezequiel|ez eze
DAN|Daniel|dn dan
HOS|Oseias|os ose
JOL|Joel|jl
AMO|Amós|am
OBA|Obadias|ob
JON|Jonas|jn jon
MIC|Miqueias|mq miq
NAM|Naum|na
HAB|Habacuque|hc hab
ZEP|Sofonias|sf sof
HAG|Ageu|ag
ZEC|Zacarias|zc zac
MAL|Malaquias|ml mal
MAT|Mateus|mt mat
MRK|Marcos|mc mar
LUK|Lucas|lc luc
JHN|João|jo joa
ACT|Atos|at atos_dos_apostolos
ROM|Romanos|rm rom
1CO|1 Coríntios|1co 1cor
2CO|2 Coríntios|2co 2cor
GAL|Gálatas|gl gal
EPH|Efésios|ef
PHP|Filipenses|fp fl fil
COL|Colossenses|cl col
1TH|1 Tessalonicenses|1ts 1tes
2TH|2 Tessalonicenses|2ts 2tes
1TI|1 Timóteo|1tm 1tim
2TI|2 Timóteo|2tm 2tim
TIT|Tito|tt
PHM|Filemom|fm filemon
HEB|Hebreus|hb heb
JAS|Tiago|tg
1PE|1 Pedro|1pe 1ped
2PE|2 Pedro|2pe 2ped
1JN|1 João|1jo
2JN|2 João|2jo
3JN|3 João|3jo
JUD|Judas|jd
REV|Apocalipse|ap apoc"""

NOMES: dict[str, str] = {}
_BUSCA: dict[str, str] = {}


def _sem_acento(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def _chave(s: str) -> str:
    s = re.sub(r"^\s*(iii|ii|i)\s+", lambda m: f"{len(m[1])} ", s.strip(), flags=re.I)
    return re.sub(r"[^a-z0-9]", "", _sem_acento(s))


for _linha in _LIVROS.splitlines():
    _cod, _nome, _ab = _linha.split("|")
    NOMES[_cod] = _nome
    _BUSCA[_chave(_nome)] = _cod
    for _a in _ab.split():
        _BUSCA.setdefault(_chave(_a), _cod)
# "Jó" e "João" ficam iguais sem acento ("jo"): com acento é Jó, sem acento é João
_BUSCA["jo"] = "JHN"

_REF = re.compile(
    r"^\s*((?:[1-3]|I{1,3})?\s*[A-Za-zÀ-ú_ ]+?)\.?\s*(\d{1,3})(?:\s*[:.,]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?)?\s*$"
)


@lru_cache(maxsize=1)
def _dados() -> dict:
    with gzip.open(ARQUIVO, "rb") as f:
        return json.loads(f.read())


def le_referencia(ref: str) -> tuple[str, int, int | None, int | None] | None:
    """'Fp 4.13' -> ('PHP', 4, 13, 13); None quando não é uma referência que existe."""
    m = _REF.match(str(ref or ""))
    if not m:
        return None
    nome = m[1].strip()
    cod = "JOB" if re.fullmatch(r"j[óÓ]", nome, re.I) else _BUSCA.get(_chave(nome))
    if not cod:
        return None
    cap = int(m[2])
    livro = _dados()[cod]
    if not 1 <= cap <= len(livro):
        return None
    if m[3] is None:
        return cod, cap, None, None
    v1 = int(m[3])
    v2 = int(m[4]) if m[4] else v1
    if not 1 <= v1 <= len(livro[cap - 1]) or v2 < v1:
        return None
    return cod, cap, v1, min(v2, len(livro[cap - 1]))


def referencia(ref: str) -> str | None:
    """Escreve a referência por extenso: 'fp 4.13' -> 'Filipenses 4:13'."""
    r = le_referencia(ref)
    if not r:
        return None
    cod, cap, v1, v2 = r
    nome = "Salmo" if cod == "PSA" else NOMES[cod]
    if v1 is None:
        return f"{nome} {cap}"
    return f"{nome} {cap}:{v1}" + (f"-{v2}" if v2 and v2 != v1 else "")


def _aspas(t: str) -> str:
    """Um versículo solto pode abrir uma fala sem fechar: tira as aspas que ficaram sozinhas."""
    if t.count("“") != t.count("”") or (t.find("”") >= 0 and t.find("”") < t.find("“")):
        t = t.replace("“", "").replace("”", "")
    if t.count("‘") != t.count("’"):
        t = t.replace("‘", "")
    return re.sub(r"\s+", " ", t).strip()


def texto(ref: str, limite: int | None = None) -> str | None:
    """Texto exato da referência. `limite`: corta em fim de frase, sem mudar nenhuma palavra."""
    r = le_referencia(ref)
    if not r or r[2] is None:
        return None
    cod, cap, v1, v2 = r
    t = _aspas(" ".join(_dados()[cod][cap - 1][v1 - 1 : v2]))
    if limite and len(t) > limite:
        t = corta(t, limite)
    return re.sub(r"[,;:]$", ".", t)


def corta(t: str, limite: int) -> str:
    """Corta em pontuação forte; sem isso, em vírgula, marcando com reticências."""
    pedaco = t[: limite + 1]
    fins = [m.end() for m in re.finditer(r"[.!?]”?(?=\s|$)", pedaco)]
    if fins and fins[-1] >= limite * 0.35:
        return pedaco[: fins[-1]].strip()
    fins = [m.start() for m in re.finditer(r"[,;:](?=\s)", pedaco)]
    corte = fins[-1] if fins and fins[-1] >= limite * 0.35 else pedaco.rfind(" ")
    return pedaco[:corte].rstrip(" ,;:") + "..."


def fala_referencia(ref: str) -> str:
    """Como a voz lê: 'Filipenses 4:13' -> 'Filipenses 4, versículo 13'."""
    r = le_referencia(ref)
    if not r:
        return ref
    cod, cap, v1, v2 = r
    nome = "Salmo" if cod == "PSA" else NOMES[cod]
    nome = re.sub(r"^1 ", "Primeira " if cod not in ("1SA", "1KI", "1CH") else "Primeiro ", nome)
    nome = re.sub(r"^2 ", "Segunda " if cod not in ("2SA", "2KI", "2CH") else "Segundo ", nome)
    nome = re.sub(r"^3 ", "Terceira ", nome)
    if v1 is None:
        return f"{nome} {cap}"
    return f"{nome} {cap}, versículo{'s' if v2 != v1 else ''} {v1}" + (f" a {v2}" if v2 != v1 else "")
