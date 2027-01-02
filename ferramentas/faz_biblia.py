"""Converte a Bíblia Portuguesa Mundial (domínio público, eBible.org) para o arquivo que a plataforma lê.

Uso: python faz_biblia.py por-bpm.usfx.xml ../app/estudio/biblia.json.gz
Fonte: https://github.com/seven1m/open-bibles (por-bpm.usfx.xml)
"""

import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET

LIVROS = (
    "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL "
    "AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB "
    "JAS 1PE 2PE 1JN 2JN 3JN JUD REV"
).split()
PULA = {"f", "x", "h", "toc", "id", "ide", "s", "d", "rem", "cl", "ms", "r", "sp", "qa"}


def le(arquivo):
    versos, estado = {}, {"livro": None, "cap": None, "ver": None, "pula": 0, "buf": []}

    def fecha():
        e = estado
        if e["livro"] in LIVROS and e["cap"] and e["ver"] and e["buf"]:
            texto = re.sub(r"\s+", " ", "".join(e["buf"])).strip()
            texto = re.sub(r"\s+([,.;:!?”’])", r"\1", texto)
            texto = re.sub(r"([“‘])\s+", r"\1", texto)
            if texto:
                k = (e["livro"], e["cap"], e["ver"])
                versos[k] = f"{versos.get(k, '')} {texto}".strip()
        e["buf"] = []

    def anda(n):
        e = estado
        if n.tag == "book":
            fecha()
            e.update(livro=n.get("id"), cap=None, ver=None)
        elif n.tag == "c":
            fecha()
            e.update(cap=int(n.get("id")), ver=None)
        elif n.tag == "v":
            fecha()
            e["ver"] = n.get("id")
        elif n.tag == "ve":
            fecha()
            e["ver"] = None
        e["pula"] += n.tag in PULA
        if n.text and e["ver"] and not e["pula"]:
            e["buf"].append(n.text)
        for q in n:
            anda(q)
        e["pula"] -= n.tag in PULA
        if n.tag in ("p", "q", "b") and e["ver"]:
            e["buf"].append(" ")
        if n.tail and e["ver"] and not e["pula"]:
            e["buf"].append(n.tail)

    sys.setrecursionlimit(20000)
    anda(ET.parse(arquivo).getroot())
    fecha()
    return versos


if __name__ == "__main__":
    versos, saida = le(sys.argv[1]), {}
    for livro in LIVROS:
        caps = {}
        for (li, c, v), t in versos.items():
            if li == livro:
                for n in range(int(v.split("-")[0]), int(v.split("-")[-1]) + 1):
                    caps.setdefault(c, {})[n] = t if n == int(v.split("-")[0]) else ""
        saida[livro] = [
            [caps[c].get(v, "") for v in range(1, max(caps[c]) + 1)] for c in range(1, max(caps) + 1)
        ]
    with gzip.GzipFile(sys.argv[2], "wb", 9, mtime=0) as f:
        f.write(json.dumps(saida, ensure_ascii=False, separators=(",", ":")).encode())
    print(len(saida), "livros,", sum(len(c) for li in saida.values() for c in li), "versículos")
