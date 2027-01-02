"""Do roteiro ao arquivo mp4: voz → plano de cada cena → trilha → desenho quadro a quadro → capa.

Tudo roda na própria VM com um processo leve por vez (sem navegador e sem placa de vídeo).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from ..media import ffmpeg
from . import som, voz
from .roteiro import expande

AQUI = Path(__file__).resolve().parent
TAMANHOS = {"leve": 720, "cheio": 1080}
# chave -> (nome, explicação). Os mesmos personagens, objetos e cenários, cada visual com o seu acabamento.
LOOKS = {
    "papel": ("Papel", "Recorte de papel com sombra, como no vídeo que você mandou."),
    "gibi": ("Gibi", "Traço preto, retícula de pontinhos e balões: uma página de quadrinhos que se mexe."),
    "neon": ("Neon", "Letreiros acesos numa noite escura, com brilho em cada contorno."),
    "vitral": ("Vitral", "Vidro colorido com luz por trás, como janela de igreja antiga."),
    "cordel": ("Cordel", "Xilogravura em preto sobre papel cru, com cara de feira do Nordeste."),
    "jornal": ("Jornal", "Recortes de jornal, retícula e manchetes: ótimo para assunto do momento."),
    "giz": ("Giz na lousa", "Desenho de giz numa lousa verde, como aula de quadro."),
    "planta": ("Planta azul", "Projeto de arquiteto: linha branca, medidas e papel azul."),
    "game": ("Videogame", "Mundo de blocos e pontinhos, com placar e vidas na tela."),
    "hacker": ("Hacker", "Tela de terminal verde, com ruído de monitor antigo."),
    "mosaico": ("Mosaico", "Pedrinhas coloridas encaixadas, como nas igrejas dos primeiros séculos."),
    "aquarela": ("Aquarela", "Tinta com água no papel: manchas macias e bordas que escorrem."),
    "cartaz": ("Cartaz", "Três cores chapadas e formas grandes, como cartaz de rua."),
    "feltro": ("Feltro", "Bonecos de feltro com costura aparente, macios e coloridos."),
    "ia": ("Arte com IA", "A IA pinta os cenários de cada cena e os recortes entram por cima. Tem custo."),
}
VISUAIS = {k: nome for k, (nome, _) in LOOKS.items()}
GRATIS = tuple(k for k in VISUAIS if k != "ia")
# visuais que já existiram: vídeos gravados continuam com o nome certo; o que ainda não foi gravado troca
APOSENTADOS = {"3d": "Estúdio 3D", "cinema": "Cinema"}
NO_LUGAR = {"3d": "gibi", "cinema": "neon"}

# o jeito da animação: chave -> (nome, explicação)
FORMATOS = {
    "variado": ("De todo jeito", "Cada pessoa com o seu corpo, rosto e nariz: alta, baixa, larga, magra."),
    "cabecao": ("Cabeção", "Cabeça grande e corpo pequeno, bem de desenho animado."),
    "palito": ("Palito", "Braços e pernas de risco, como desenho de caderno."),
    "tesoura": ("Tesoura", "Figurinhas de borda branca, cortadas à mão e mexidas pose a pose."),
    "pixel": ("Pixel", "Bonecos de videogame antigo."),
    "sombra": ("Teatro de sombras", "Silhuetas com a luz por trás."),
    "classico": ("Clássico", "O corpo redondinho do primeiro vídeo, igual para todos."),
}
PASSAGENS = {
    "variadas": ("Variadas", "Cada troca de cena é de um jeito, sem repetir em seguida."),
    "pagina": ("Página", "Uma folha entra por cima da outra, como no vídeo que você mandou."),
    "corte": ("Corte seco", "Troca direta, com um empurrãozinho."),
}
CAMERAS = {
    "viva": ("Viva", "Passeia pela cena e chega perto de quem fala."),
    "parada": ("Parada", "Quase não se mexe."),
}
ABERTURAS = {
    "variadas": ("Variada", "O tema do vídeo escolhe, e a cada vídeo muda."),
    "impacto": ("Impacto", "As palavras batem na tela e tudo treme."),
    "explosao": ("Explosão", "Raios, estouro e os objetos do vídeo voando."),
    "tunel": ("Túnel", "Um mergulho de quadro em quadro até o título."),
    "plantao": ("Plantão", "Tarja de urgência, sirene e manchete."),
    "notificacoes": ("Notificações", "Um monte de avisos pula na tela, um em cima do outro."),
    "dossie": ("Dossiê", "Pasta de caso, fotos presas e carimbo."),
    "busca": ("Busca", "Alguém digita a pergunta que todo mundo faz."),
    "cortina": ("Cortina", "As cortinas se abrem com holofotes."),
    "glitch": ("Interferência", "O sinal falha e o título aparece."),
    "vidro": ("Vidro quebrado", "A tela trinca e cai em pedaços."),
    "chuva": ("Chuva de objetos", "Os objetos do vídeo despencam em volta do título."),
    "duelo": ("Duelo", "Dois lados se enfrentam, com um raio no meio."),
    "cartoes": ("Cartões", "Uma palavra por cartão, no ritmo da batida."),
    "nenhuma": ("Sem abertura", "O vídeo começa direto na primeira cena."),
}
ADERECOS = {
    "muitos": ("Muitos", "Cada coisa que é falada pula na tela como figurinha."),
    "nenhum": ("Só os do roteiro", "Aparece só o que o roteiro manda."),
}
ANIMACAO = {
    "abertura": ABERTURAS,
    "aderecos": ADERECOS,
    "formato": FORMATOS,
    "passagens": PASSAGENS,
    "camera": CAMERAS,
}


def formatos_do(look: str) -> list[str]:
    """Os formatos de personagem que combinam com o acabamento deste visual."""
    return list(FORMATOS) if look == "papel" else ["variado", "cabecao", "palito", "classico"]


def nome_visual(look: str) -> str:
    return VISUAIS.get(look) or (f"{APOSENTADOS[look]} (aposentado)" if look in APOSENTADOS else look)


def animacao(*camadas: dict) -> dict:
    """Junta as escolhas de animação; vale a primeira camada que tiver uma opção conhecida."""
    return {
        k: next((c[k] for c in camadas if c.get(k) in opcoes), next(iter(opcoes)))
        for k, opcoes in ANIMACAO.items()
    }


class FilmeErro(RuntimeError):
    pass


@dataclass
class Opcoes:
    look: str = "papel"
    tamanho: str = "cheio"  # leve = 720x1280, cheio = 1080x1920
    voz: str = "pm_alex"
    velocidade: float = 1.05
    musica: str = "codigo"
    vol_musica: float = 0.45
    vol_sons: float = 1.0
    nucleos: int = 2
    personagem: dict = field(default_factory=dict)  # a receita do seu boneco: {"receita": ..., "roupa": ...}
    produto: dict | None = None  # {nome, preco, chamada, imagem (Path)}
    perfil: str = ""
    legendas: bool = True
    extras: dict = field(default_factory=dict)  # jeito da animação: abertura, formato, passagens e câmera
    # o que a abertura usa: o tema decide o tipo, o gancho é a frase de impacto e o selo é o carimbo
    tema: str = ""
    gancho: str = ""
    selo: str = ""
    abertura: str = ""  # a do roteiro; a escolhida no painel vem em extras


def node() -> str:
    p = os.getenv("NODE_BIN") or shutil.which("node")
    if not p:
        raise FilmeErro("O programa que desenha os vídeos (Node) não está instalado neste servidor.")
    return p


def _comando(modo: str, arq: Path, *resto: str) -> list[str]:
    nice = [shutil.which("nice"), "-n", "12"] if shutil.which("nice") else []
    return [
        *nice,
        node(),
        "--expose-gc",
        "--max-old-space-size=384",
        str(AQUI / "filma.js"),
        modo,
        str(arq),
        *resto,
    ]


def _ambiente() -> dict:
    """Telas grandes em blocos próprios: o Linux as recebe de volta assim que a cena acaba (menos 400 MB no pico)."""
    return {"MALLOC_MMAP_THRESHOLD_": "262144", **os.environ}


def _linhas(proc: subprocess.Popen):
    for linha in proc.stdout:
        try:
            yield json.loads(linha)
        except ValueError:
            continue


def chama(modo: str, video: dict, pasta: Path, *resto: str, timeout: int = 180) -> dict:
    """Comandos curtos do desenhista (plano, foto): devolve a última resposta."""
    arq = pasta / f"{modo}.json"
    arq.write_text(json.dumps(video, ensure_ascii=False), "utf-8")
    r = subprocess.run(
        _comando(modo, arq, *resto), capture_output=True, text=True, timeout=timeout, env=_ambiente()
    )
    ultima: dict = {}
    for linha in r.stdout.splitlines():
        try:
            ultima = json.loads(linha)
        except ValueError:
            continue
    if r.returncode or "erro" in ultima or not ultima:
        raise FilmeErro(f"O desenho parou: {(ultima.get('erro') or r.stderr or 'sem resposta')[-700:]}")
    return ultima


def video_json(cenas: list[dict], op: Opcoes, ref: str) -> dict:
    prontas = expande(cenas, op.produto, op.perfil)
    v = {
        "look": op.look,
        "largura": TAMANHOS.get(op.tamanho, 1080),
        "personagem": op.personagem or None,
        "nucleos": op.nucleos,
        "opcoes": {**op.extras, "legendas": op.legendas},
        "tema": op.tema,
        "gancho": op.gancho,
        "selo": op.selo,
        "abertura": op.abertura,
        "fotos": {},
        "cenas": [
            {
                "ref": f"{ref}-{i}",
                "fundo": c["fundo"],
                "etiqueta": c.get("etiqueta", ""),
                "roteiro": c["texto"],
            }
            for i, c in enumerate(prontas)
        ],
    }
    if op.produto and op.produto.get("imagem"):
        v["fotos"]["produto"] = str(op.produto["imagem"])
    return v


def confere(cenas: list[dict], op: Opcoes, pasta: Path) -> dict:
    """Plano sem voz: tempos estimados e deixas que o desenho não entendeu."""
    return chama("plano", video_json(cenas, op, "confere"), pasta)


def faz(
    cenas: list[dict],
    op: Opcoes,
    pasta: Path,
    destino: Path,
    ref: str = "video",
    andou: Callable[[int, str], None] = lambda *_: None,
    log: Callable[[str], None] = lambda *_: None,
    cancelado: Callable[[], bool] = lambda: False,
    falas_minhas: dict[int, Path] | None = None,
    cache_voz: Path | None = None,
    musicas_minhas: Path | None = None,
    antes_de_filmar: Callable[[dict, dict], None] | None = None,
) -> dict:
    """Produz o vídeo. `antes_de_filmar(video, plano)` permite acrescentar imagens de IA às cenas."""
    pasta.mkdir(parents=True, exist_ok=True)
    video = video_json(cenas, op, ref)

    # 1) narração
    andou(3, "Gravando a narração")
    minhas = falas_minhas or {}
    textos = [c["roteiro"] for c in video["cenas"]]
    locais = [i for i in range(len(textos)) if i not in minhas] if op.voz != "nenhuma" else []
    wavs: dict[int, Path] = dict(minhas)
    if locais:

        def passo(feitas: int, total: int, aviso: str) -> None:
            andou(3 + int(17 * feitas / max(1, total)), aviso or f"Gravando a narração ({feitas} de {total})")

        feitos = voz.narra(
            [textos[i] for i in locais],
            cache_voz or pasta / "falas",
            op.voz,
            op.velocidade,
            passo,
            cancelado,
            op.nucleos,
        )
        if cancelado():
            return {}
        wavs.update(dict(zip(locais, feitos, strict=True)))
    for i, w in wavs.items():
        audio, taxa = voz.le_wav(w)
        video["cenas"][i]["voz"] = voz.mede(audio, taxa)

    # 2) plano: duração, sons e o que entra em cada palavra
    andou(21, "Planejando as cenas")
    plano = chama("plano", video, pasta)
    for c in plano["cenas"]:
        if c["erros"]:
            log(f"Aviso na cena {c['ref'].rsplit('-', 1)[-1]}: {'; '.join(c['erros'])}")
    video["quadros"] = sum(c["quadros"] for c in plano["cenas"])
    if antes_de_filmar:
        antes_de_filmar(video, plano)
        if cancelado():
            return {}

    # 3) trilha
    andou(48 if antes_de_filmar else 24, "Montando a trilha sonora")
    t, partes = 0.0, []
    for i, c in enumerate(plano["cenas"]):
        v = video["cenas"][i].get("voz") or {}
        partes.append({**c, "t": t, "wav": wavs.get(i), "ini": v.get("ini", 0), "fim": v.get("fim", 0)})
        t += c["quadros"] / 30
    trilha = pasta / "trilha.wav"
    info_som = som.mistura(
        partes, t, som.arquivo_musica(op.musica, musicas_minhas), trilha, op.vol_musica, op.vol_sons
    )
    log(f"Trilha pronta: {info_som}")
    if cancelado():
        return {}

    # 4) desenho
    base = 52 if antes_de_filmar else 28
    video.update(audio=str(trilha), saida=str(destino))
    info = _filma(video, pasta, lambda f, s: andou(base + int((97 - base) * f), s), log, cancelado)
    if not info:
        return {}

    # 5) capa
    andou(98, "Fazendo a capa")
    capa = destino.with_suffix(".jpg")
    na_capa = (plano.get("abertura") or {}).get("capa") or min(max(1.6, plano["cenas"][0]["dur"] - 0.6), 2.6)
    chama("foto", {**video, "audio": None}, pasta, str(capa), "0", f"{na_capa:.2f}")
    mini = destino.with_name(destino.stem + "_mini.jpg")
    ffmpeg("-i", str(capa), "-vf", "scale=360:-2", "-q:v", "4", str(mini))
    return {
        "video": destino,
        "capa": capa,
        "mini": mini,
        "dur": round(t, 2),
        "capa_ms": int(na_capa * 1000),
        "plano": plano,
        "som": info_som,
        **{k: info[k] for k in ("quadros", "segundos", "memoria") if k in info},
    }


def _filma(video: dict, pasta: Path, andou, log, cancelado) -> dict:
    arq = pasta / "filma.json"
    arq.write_text(json.dumps(video, ensure_ascii=False), "utf-8")
    proc = subprocess.Popen(
        _comando("filma", arq), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=_ambiente()
    )
    erros: list[str] = []
    leitor = threading.Thread(target=lambda: erros.append(proc.stderr.read()), daemon=True)
    leitor.start()
    info, falha, ultimo = {}, "", -1
    try:
        for d in _linhas(proc):
            if "erro" in d:
                falha = d["erro"]
            elif "aviso" in d:
                log(d["aviso"])
            elif "pronto" in d:
                info = d
            elif d.get("total"):
                f = d["feitos"] / d["total"]
                if int(f * 100) != ultimo:
                    ultimo = int(f * 100)
                    resta = (d["total"] - d["feitos"]) / max(0.1, d["fps"])
                    andou(f, f"Desenhando a cena {d['cena']} (faltam ~{_tempo(resta)})")
            if cancelado():
                proc.terminate()
                return {}
        proc.wait(timeout=60)
    finally:
        if proc.poll() is None:
            proc.kill()
        leitor.join(timeout=5)
    if not info:
        raise FilmeErro(f"O desenho parou: {(falha or ''.join(erros) or 'sem resposta').strip()[-900:]}")
    return info


def _tempo(s: float) -> str:
    return f"{int(s)}s" if s < 90 else f"{round(s / 60)} min"


def nome_arquivo(titulo: str) -> str:
    from .biblia import _sem_acento

    return re.sub(r"[^a-z0-9]+", "-", _sem_acento(titulo).lower()).strip("-")[:60] or "video"
