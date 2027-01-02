"""O worker gravando e postando vídeos do canal (sem rede: IA, TikTok e Upload-Post simulados)."""

import base64
import io
import json
import shutil
import subprocess
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from app import piloto, tiktok
from app import settings_store as st
from app import worker as worker_mod
from app.config import config
from app.db import Base, Episode, Expense, Job, Product, Video, engine, session_scope
from app.estudio import filme
from app.worker import JobRunner, claim_next

tem_motor = (
    shutil.which("node")
    and shutil.which("ffmpeg")
    and (filme.AQUI / "node_modules" / "@napi-rs" / "canvas").is_dir()
)
precisa_motor = pytest.mark.skipif(not tem_motor, reason="node, ffmpeg ou npm ci em app/estudio ausentes")

CENAS = [
    {"fundo": "estudio", "etiqueta": "", "texto": "[=david@50.acena; titulo:OI] Olá, mundo *novo*!"},
    {"fundo": "sala", "etiqueta": "", "texto": "[=david@30.mostra; =notebook@72] Deus é [y:DEUS] bom."},
]
ROTEIRO = {
    "titulo": "Teste curto",
    "legenda": "Uma legenda",
    "hashtags": "#codigodafe #teste",
    "musica": "codigo",
    "cenas": CENAS,
}


@pytest.fixture(autouse=True)
def limpa():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    st.set_many({"video_size": "leve"})


def _episodio(**campos) -> int:
    base = {
        "title": "Teste curto",
        "theme": "biblia_dev",
        "look": "papel",
        "status": "fila",
        "script": ROTEIRO,
        "options": {"voz": "nenhuma"},
    }
    with session_scope() as s:
        e = Episode(**{**base, **campos})
        s.add(e)
        s.flush()
        piloto.grava(s, e)
        return e.id


def _roda() -> dict:
    job = claim_next()
    assert job is not None
    JobRunner(job).run()
    with session_scope() as s:
        j = s.get(Job, job.id)
        return {
            "id": j.id,
            "status": j.status,
            "error": j.error,
            "log": j.log or "",
            "result": j.result or {},
            "kind": j.kind,
        }


def _ep(eid: int) -> Episode:
    with session_scope() as s:
        e = s.get(Episode, eid)
        s.expunge(e)
        return e


@precisa_motor
def test_passagens_formatos_e_camera_chegam_ao_desenho(tmp_path):
    cenas = [*CENAS, {"fundo": "campo", "etiqueta": "", "texto": "[=mascote_biblia@50] Acordei cedo."}] * 2

    def passa(**extras) -> list[str]:
        d = filme.confere(cenas, filme.Opcoes(extras=filme.animacao(extras)), tmp_path)
        assert not any(c["erros"] for c in d["cenas"])
        return [c["passagem"] for c in d["cenas"]]

    variadas = passa()
    assert variadas[0] == "" and len(set(variadas[1:])) == 5  # cada troca de um jeito
    assert set(passa(passagens="pagina")[1:]) == {"desliza"}
    assert set(passa(passagens="corte", camera="parada", formato="palito")[1:]) == {"corte"}
    cenas[1] = {**cenas[1], "texto": "[passa aviao] " + cenas[1]["texto"]}
    assert passa()[1] == "aviao"


COMPARA_FORMATOS = """
const { abre } = require('./palco.js');
(async () => {
  const P = abre(), fotos = {}; P.escala(.5);
  for (const formato of JSON.parse(process.argv[1])) {
    const q = await P.prepara({ ref: 'x-3', passo: 3, look: 'papel', fundo: 'campo', etiqueta: '', op: { formato, camera: 'parada', legendas: false }, roteiro: '[=david@28x1.3.acena; =golias@74x1.2] Oi, gente, tudo bem?' });
    for (let t = 0; t < 1.2; t += 1 / 15) q.quadro(t);
    fotos[formato] = q.canvas.getContext('2d').getImageData(0, 200, 360, 260).data;
  }
  const muda = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 75) n++; return n / (a.length / 4); };
  const nomes = Object.keys(fotos), pares = {};
  nomes.forEach((a, i) => nomes.slice(i + 1).forEach(b => pares[a + '-' + b] = muda(fotos[a], fotos[b])));
  console.log(JSON.stringify(pares));
})();
"""


@precisa_motor
def test_nenhum_formato_de_personagem_e_igual_a_outro():
    r = subprocess.run(
        [filme.node(), "-e", COMPARA_FORMATOS, json.dumps(list(filme.FORMATOS))],
        cwd=filme.AQUI,
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    pares = json.loads(r.stdout)
    assert len(pares) == 21
    assert min(pares.values()) > 0.06, sorted(pares.items(), key=lambda p: p[1])[:3]


ROUPA_E_PELE = """
const P = require('./palco.js').abre(), perto = [];
const rgb = c => { const n = parseInt(P.cor(c).slice(1, 7), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
for (const [nome, rec] of Object.entries(P.GENTE)) {
  const r = P.montaGente(P.receita(rec), 1); if (r.mascara || ['pele', 'folhas'].includes(r.tipo)) continue;
  const a = rgb(r.roupa), b = rgb(r.corPele); if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 36) perto.push(nome);
}
console.log(JSON.stringify(perto));
"""

LUZ_NA_SOMBRA = """
const { abre } = require('./palco.js');
(async () => {
  const P = abre(), r = {}; P.escala(.5);
  for (const coisa of ['fogueira', 'pedra']) {
    const q = await P.prepara({ ref: 'x-3', passo: 3, look: 'papel', fundo: 'noite', etiqueta: '', op: { formato: 'sombra', camera: 'parada', legendas: false }, roteiro: `[=${coisa}@50x2] Oi, gente, tudo bem?` });
    q.quadro(1); const d = q.canvas.getContext('2d').getImageData(150, 370, 60, 70).data; let claro = 0;
    for (let i = 0; i < d.length; i += 4) claro = Math.max(claro, d[i] + d[i + 1] + d[i + 2]);
    let escuro = 765; for (let i = 0; i < d.length; i += 4) escuro = Math.min(escuro, d[i] + d[i + 1] + d[i + 2]);
    r[coisa] = [escuro, claro];
  }
  console.log(JSON.stringify(r));
})();
"""


VILAO = """
const { abre } = require('./palco.js');
(async () => {
  const P = abre(), G = P.GENTE, liso = G.hacker; P.escala(.5);
  const verdes = async () => {
    const q = await P.prepara({ ref: 'x-4', passo: 3, look: 'papel', fundo: 'noite', etiqueta: '', op: { formato: 'classico', camera: 'parada', legendas: false }, roteiro: '[=hacker@50x2.parado] Oi, gente, tudo bem?' });
    q.quadro(1); const d = q.canvas.getContext('2d').getImageData(140, 300, 80, 110).data; let n = 0;
    for (let i = 0; i < d.length; i += 4) n += d[i + 1] > 150 && d[i] < 140 && d[i + 2] < 190;
    return n;
  };
  const sem = await verdes(); G.hacker = liso.replace('marca:nao ', ''); const com = await verdes(); G.hacker = liso;
  console.log(JSON.stringify({ sem, com, escondido: !P.catalogo('papel').coisas.includes('notebook_costas_liso') }));
})();
"""


def _no_motor(codigo: str):
    r = subprocess.run(
        [filme.node(), "-e", codigo], cwd=filme.AQUI, capture_output=True, text=True, timeout=120, check=True
    )
    return json.loads(r.stdout)


@precisa_motor
def test_ninguem_tem_roupa_da_cor_da_pele():
    assert _no_motor(ROUPA_E_PELE) == []


@precisa_motor
def test_no_teatro_de_sombras_o_fogo_fica_aceso():
    r = _no_motor(LUZ_NA_SOMBRA)
    assert r["pedra"][0] < 150, r  # a pedra é só a silhueta escura
    assert r["fogueira"][1] > 500, r  # o fogo continua com a cor dele


@precisa_motor
def test_o_vilao_nao_veste_a_marca_do_canal():
    r = _no_motor(VILAO)
    assert r["sem"] == 0 and r["com"] > 40, r  # moletom liso; com a marca, o verde dela apareceria
    assert r["escondido"]  # o notebook liso é só dele: não entra na lista que a IA usa


@precisa_motor
def test_grava_do_roteiro_ao_mp4():
    eid = _episodio()
    j = _roda()
    assert j["status"] == "done", j["error"]
    e = _ep(eid)
    assert e.status == "pronto" and e.video_id and not e.error
    with session_scope() as s:
        v = s.get(Video, e.video_id)
        assert (
            v.kind == "canal"
            and v.meta["look"] == "papel"
            and v.meta["ia"] is True
            and v.hashtags == "#codigodafe #teste"
        )
        assert (
            v.duration > 3
            and (config.media_dir / v.thumb_path).is_file()
            and (config.media_dir / v.meta["capa"]).is_file()
        )
        info = json.loads(
            subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-of",
                    "json",
                    str(config.media_dir / v.file_path),
                ],
                capture_output=True,
                text=True,
            ).stdout
        )["streams"]
        assert s.query(Expense).count() == 0  # sem IA paga
    video = next(x for x in info if x["codec_type"] == "video")
    assert (video["width"], video["height"], video["codec_name"]) == (720, 1280, "h264")
    assert any(x["codec_type"] == "audio" for x in info)


class OpenRouterFalso:
    """Responde como o OpenRouter (texto, imagem e vídeo) e anota cada pedido."""

    def __init__(self, monkeypatch, tmp_path):
        from PIL import Image

        b = io.BytesIO()
        Image.new("RGB", (576, 1024), "#345678").save(b, "JPEG")
        self.imagem = base64.b64encode(b.getvalue()).decode()
        clipe = tmp_path / "clipe.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "testsrc=s=360x640:d=1:r=24",
                "-pix_fmt",
                "yuv420p",
                str(clipe),
            ],
            check=True,
        )
        self.clipe = clipe.read_bytes()
        self.pedidos: list[tuple[str, dict]] = []
        original = httpx.Client
        monkeypatch.setattr(
            httpx, "Client", lambda *a, **k: original(transport=httpx.MockTransport(self.responde))
        )
        monkeypatch.setattr("app.ia.ESPERA_VIDEO", 0)

    def feitos(self, rota: str) -> list[dict]:
        return [c for r, c in self.pedidos if r == rota]

    def responde(self, req: httpx.Request) -> httpx.Response:
        assert req.url.host == "openrouter.ai" and req.headers["authorization"] == "Bearer sk-or-teste"
        rota = req.url.path.removeprefix("/api/v1")
        corpo = json.loads(req.read() or b"{}")
        self.pedidos.append((rota if req.method == "POST" else f"GET {rota}", corpo))
        if rota == "/chat/completions":
            texto = json.dumps(
                {"cenas": [{"imagem": f"a quiet room {i}", "movimento": "slow push in"} for i in range(3)]}
            )
            return httpx.Response(
                200,
                json={
                    "model": "texto/teste",
                    "choices": [{"message": {"content": texto}}],
                    "usage": {"cost": 0.001},
                },
            )
        if rota == "/images":
            return httpx.Response(
                200,
                json={
                    "data": [{"b64_json": self.imagem, "media_type": "image/jpeg"}],
                    "usage": {"cost": 0.04},
                },
            )
        if rota == "/videos":
            return httpx.Response(200, json={"id": "v1", "status": "pending"})
        if rota == "/videos/v1":
            pronto = len(self.feitos("GET /videos/v1")) > 1
            return httpx.Response(
                200,
                json={
                    "id": "v1",
                    "status": "completed" if pronto else "in_progress",
                    "usage": {"cost": 0.12 if pronto else 0},
                },
            )
        if rota == "/videos/v1/content":
            return httpx.Response(200, content=self.clipe)
        return httpx.Response(404, json={"error": {"message": rota}})


@precisa_motor
def test_cenarios_de_ia_nao_sao_pagos_duas_vezes(monkeypatch, tmp_path):
    ia = OpenRouterFalso(monkeypatch, tmp_path)
    st.set_many({"openrouter_api_key": "sk-or-teste"})
    eid = _episodio(look="ia", options={"voz": "nenhuma", "ia_modo": "cenario"})
    j = _roda()
    assert j["status"] == "done", j["error"]
    imagens = ia.feitos("/images")
    assert len(imagens) == 2 and imagens[0]["aspect_ratio"] == "9:16" and "input_references" not in imagens[0]
    assert "no people" in imagens[0]["prompt"]
    with session_scope() as s:
        gastos = s.query(Expense).all()
        assert sum(x.usd for x in gastos if x.kind == "imagem") == pytest.approx(0.08)
        assert {x.episode_id for x in gastos} == {eid} and {x.kind for x in gastos} == {"imagem", "roteiro"}
        assert s.get(Job, j["id"]).cost_usd == pytest.approx(0.081)
        piloto.grava(s, s.get(Episode, eid))
    antes = len(ia.pedidos)
    assert _roda()["status"] == "done"
    assert len(ia.pedidos) == antes  # nenhum pedido novo: reaproveitou tudo


@precisa_motor
def test_cenas_animadas_por_ia(monkeypatch, tmp_path):
    ia = OpenRouterFalso(monkeypatch, tmp_path)
    st.set_many({"openrouter_api_key": "sk-or-teste", "video_model": "google/veo-3.1-lite"})
    _episodio(
        look="ia",
        options={"voz": "nenhuma", "ia_modo": "video"},
        script={**ROTEIRO, "cenas": [*CENAS, CENAS[0]]},
    )
    j = _roda()
    assert j["status"] == "done", j["error"]
    pedido = ia.feitos("/videos")
    assert len(pedido) == 1  # só a cena do meio
    assert (
        pedido[0]["generate_audio"] is False
        and pedido[0]["duration"] in (4, 6, 8)
        and pedido[0]["aspect_ratio"] == "9:16"
    )
    assert pedido[0]["frame_images"][0]["frame_type"] == "first_frame"
    with session_scope() as s:
        v = s.query(Expense).filter(Expense.kind == "video").one()
        assert v.usd == pytest.approx(0.12) and v.units == pedido[0]["duration"]


@precisa_motor
def test_teto_barra_as_cenas_de_ia_antes_de_pagar(monkeypatch, tmp_path):
    ia = OpenRouterFalso(monkeypatch, tmp_path)
    st.set_many({"openrouter_api_key": "sk-or-teste", "budget_brl": "0.30"})
    eid = _episodio(look="ia", options={"voz": "nenhuma", "ia_modo": "cenario"})
    assert _roda()["status"] == "error"
    assert "teto" in _ep(eid).error and not ia.pedidos


def test_roteiro_espera_aprovacao():
    eid = _episodio(script={}, slug="ctrl-z", options={"voz": "nenhuma", "aprovar": "roteiro"})
    assert _roda()["status"] == "done"
    e = _ep(eid)
    assert e.status == "aprovar_roteiro" and e.script["cenas"] and e.title == e.script["titulo"]


def _falso_filme(monkeypatch):
    """Grava num instante: só o que importa aqui é o que acontece depois."""

    def faz(cenas, op, pasta, destino, **k):
        for nome in (destino, destino.with_suffix(".jpg"), destino.with_name("mini.jpg")):
            nome.write_bytes(b"0" * 2048)
        return {
            "video": destino,
            "capa": destino.with_suffix(".jpg"),
            "mini": destino.with_name("mini.jpg"),
            "dur": 30.0,
            "capa_ms": 900,
        }

    monkeypatch.setattr(filme, "faz", faz)


def test_erro_aparece_no_episodio(monkeypatch):
    monkeypatch.setattr(filme, "faz", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("acabou a tinta")))
    eid = _episodio()
    assert _roda()["status"] == "error"
    assert _ep(eid).status == "erro" and "tinta" in _ep(eid).error


def test_piloto_da_uma_segunda_chance(monkeypatch):
    monkeypatch.setattr(filme, "faz", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("sem rede")))
    piloto.salva({"ligado": True, "horarios": ["19:00"], "antecedencia_h": 1})
    agora = datetime.now(timezone.utc)
    eid = _episodio(origin="piloto", scheduled_for=agora + timedelta(hours=9))
    _roda()
    piloto._tenta_de_novo(agora)
    assert _ep(eid).status == "fila"
    _roda()
    piloto._tenta_de_novo(agora)
    assert _ep(eid).status == "erro"  # só uma vez


def test_pronto_posta_nos_rascunhos_na_hora_marcada(monkeypatch):
    _falso_filme(monkeypatch)
    monkeypatch.setattr(worker_mod, "POLL_INTERVAL", 0)
    pedidos = []
    monkeypatch.setattr(tiktok, "publish", lambda *a, **k: pedidos.append((a, k)) or "pub_9")
    monkeypatch.setattr(tiktok, "publish_status", lambda pid: {"status": "SEND_TO_USER_INBOX"})
    st.set_many({"publisher": "rascunho", "tiktok_access_token": "tok"})
    agora = datetime.now(timezone.utc)
    eid = _episodio(scheduled_for=agora + timedelta(hours=2), origin="piloto")
    _roda()
    assert _ep(eid).status == "pronto"
    piloto._posta_os_da_hora(agora)
    assert claim_next() is None  # ainda não é a hora
    piloto._posta_os_da_hora(agora + timedelta(hours=2, minutes=1))
    assert _ep(eid).status == "postando"
    j = _roda()
    assert j["status"] == "done" and j["kind"] == "tiktok_post", j["error"]
    assert _ep(eid).status == "postado"
    assert pedidos[0][1]["cover_ms"] == 900
    with session_scope() as s:
        assert s.get(Video, _ep(eid).video_id).tiktok_status == "inbox"


def test_atrasado_demais_nao_posta_sozinho(monkeypatch):
    _falso_filme(monkeypatch)
    st.set_many({"publisher": "rascunho", "tiktok_access_token": "tok"})
    agora = datetime.now(timezone.utc)
    eid = _episodio(scheduled_for=agora + timedelta(minutes=30))
    _roda()
    piloto._posta_os_da_hora(agora + timedelta(hours=13))
    e = _ep(eid)
    assert e.status == "pronto" and e.scheduled_for is None


def test_video_com_produto_avisa_o_tiktok(monkeypatch):
    _falso_filme(monkeypatch)
    st.set_many({"publisher": "direto", "tiktok_access_token": "tok"})
    with session_scope() as s:
        p = Product(name="E-book", active=True)
        s.add(p)
        s.flush()
        pid = p.id
    eid = _episodio(product_id=pid, options={"voz": "nenhuma", "postar": True})
    _roda()
    with session_scope() as s:
        post = s.query(Job).filter(Job.kind == "tiktok_post").one()
        assert (
            post.params["brand_organic"] is True
            and post.params["episode_id"] == eid
            and post.params["mode"] == "direct"
        )
        assert "E-book" in s.get(Video, _ep(eid).video_id).caption


def test_posta_pelo_upload_post(monkeypatch):
    _falso_filme(monkeypatch)
    monkeypatch.setattr(worker_mod, "POLL_INTERVAL", 0)
    st.set_many(
        {"publisher": "upload_post", "upload_post_key": "chave-secreta", "upload_post_user": "codigodafe"}
    )
    vistos = []

    def servidor(req: httpx.Request) -> httpx.Response:
        vistos.append(req)
        if req.url.path.endswith("/upload"):
            return httpx.Response(200, json={"success": True, "request_id": "r1"})
        if len(vistos) < 3:
            return httpx.Response(200, json={"status": "in_progress"})
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "results": [
                    {
                        "platform": "tiktok",
                        "success": True,
                        "post_url": "https://www.tiktok.com/@codigodafe/video/1",
                    }
                ],
            },
        )

    original = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda *a, **k: original(transport=httpx.MockTransport(servidor)))
    eid = _episodio(options={"voz": "nenhuma", "postar": True})
    _roda()
    j = _roda()
    assert j["status"] == "done", j["error"]
    corpo = vistos[0].read()
    assert (
        vistos[0].headers["authorization"] == "Apikey chave-secreta"
        and b"codigodafe" in corpo
        and b"is_aigc" in corpo
    )
    e = _ep(eid)
    assert e.status == "postado"
    with session_scope() as s:
        v = s.get(Video, e.video_id)
        assert v.tiktok_status == "published" and v.meta["tiktok_url"].endswith("/video/1")


def test_falha_no_post_devolve_o_video(monkeypatch):
    _falso_filme(monkeypatch)
    monkeypatch.setattr(worker_mod, "POLL_INTERVAL", 0)
    monkeypatch.setattr(tiktok, "publish", lambda *a, **k: "pub_1")
    monkeypatch.setattr(
        tiktok, "publish_status", lambda pid: {"status": "FAILED", "fail_reason": "spam_risk"}
    )
    st.set_many({"publisher": "direto", "tiktok_access_token": "tok"})
    eid = _episodio(options={"voz": "nenhuma", "postar": True})
    _roda()
    assert _roda()["status"] == "error"
    e = _ep(eid)
    assert e.status == "pronto" and "spam_risk" in e.error


def _post_que_falha(monkeypatch, erros):
    """Cada tentativa de postar consome um erro da lista; quando acaba, o post dá certo."""
    _falso_filme(monkeypatch)
    monkeypatch.setattr(worker_mod, "POLL_INTERVAL", 0)
    monkeypatch.setattr(tiktok, "publish_status", lambda pid: {"status": "SEND_TO_USER_INBOX"})
    feitos = []

    def publish(*a, **k):
        feitos.append(k)
        if len(feitos) <= len(erros):
            raise erros[len(feitos) - 1]
        return f"pub_{len(feitos)}"

    monkeypatch.setattr(tiktok, "publish", publish)
    st.set_many({"publisher": "auto", "tiktok_access_token": "tok"})
    return feitos


def _da_vez(eid: int) -> None:
    """Adianta o relógio até o horário marcado deste vídeo."""
    piloto._posta_os_da_hora(piloto.canal._utc(_ep(eid).scheduled_for) + timedelta(seconds=1))


def test_todo_video_segue_sozinho_para_o_tiktok(monkeypatch):
    """Sem marcar nada: o vídeo fica pronto e já vai, pelo caminho que estiver conectado."""
    feitos = _post_que_falha(monkeypatch, [])
    eid = _episodio()
    _roda()
    assert _ep(eid).status == "postando"
    assert _roda()["status"] == "done" and _ep(eid).status == "postado"
    assert feitos[0]["mode"] == "inbox"  # sem Upload-Post, o automático usa os rascunhos
    st.set_many({"auto_post": "nao"})
    eid = _episodio()
    _roda()
    assert _ep(eid).status == "pronto" and claim_next() is None


def test_sem_tiktok_conectado_o_video_so_fica_pronto(monkeypatch):
    _falso_filme(monkeypatch)
    eid = _episodio()
    assert _roda()["status"] == "done"
    assert _ep(eid).status == "pronto" and not _ep(eid).error and claim_next() is None
    # com horário marcado por você, o motivo aparece no próprio vídeo
    eid = _episodio(scheduled_for=datetime.now(timezone.utc) + timedelta(hours=1))
    _roda()
    _da_vez(eid)
    assert _ep(eid).status == "pronto" and "Conecte" in _ep(eid).error


def test_post_que_cai_tenta_de_novo_sozinho(monkeypatch):
    feitos = _post_que_falha(monkeypatch, [httpx.ConnectError("caiu"), httpx.ReadTimeout("demorou")])
    eid = _episodio()
    _roda()
    for vez in (1, 2):
        assert _roda()["status"] == "error"
        e = _ep(eid)
        assert (
            e.status == "pronto"
            and "Tento de novo sozinho" in e.error
            and e.options["tentativas_post"] == vez
        )
        piloto._posta_os_da_hora(datetime.now(timezone.utc))
        assert claim_next() is None  # espera a hora combinada
        _da_vez(eid)
    assert _roda()["status"] == "done"
    e = _ep(eid)
    assert e.status == "postado" and e.error == "" and "tentativas_post" not in e.options and len(feitos) == 3


def test_desiste_depois_de_tres_quedas(monkeypatch):
    feitos = _post_que_falha(monkeypatch, [httpx.ConnectError("caiu")] * 9)
    eid = _episodio()
    _roda()
    for _ in range(3):
        _roda()
        _da_vez(eid)
    _roda()
    e = _ep(eid)
    assert e.status == "pronto" and e.scheduled_for is None and len(feitos) == 4


def test_erro_que_so_voce_resolve_nao_fica_insistindo(monkeypatch):
    _post_que_falha(monkeypatch, [tiktok.TikTokError("faltou permissão", "scope_not_authorized")])
    eid = _episodio()
    _roda()
    _roda()
    e = _ep(eid)
    assert e.status == "pronto" and e.scheduled_for is None and "permissão" in e.error


def test_rascunhos_cheios_esperam_horas(monkeypatch):
    _post_que_falha(monkeypatch, [tiktok.TikTokError("5 pendentes", "spam_risk_too_many_pending_share")])
    eid = _episodio()
    _roda()
    _roda()
    falta = piloto.canal._utc(_ep(eid).scheduled_for) - datetime.now(timezone.utc)
    assert timedelta(hours=2, minutes=55) < falta <= timedelta(hours=3)


def test_depois_de_entregue_nunca_posta_duas_vezes(monkeypatch):
    """O TikTok recebeu e recusou: o post não volta sozinho para a fila."""
    _post_que_falha(monkeypatch, [])
    monkeypatch.setattr(tiktok, "publish_status", lambda pid: {"status": "FAILED", "fail_reason": "HTTP 500"})
    eid = _episodio()
    _roda()
    assert _roda()["status"] == "error"
    assert _ep(eid).status == "pronto" and _ep(eid).scheduled_for is None


def test_geradores_antigos_foram_aposentados():
    with session_scope() as s:
        s.add(Job(kind="youtube", title="Cortes", params={}))
    j = _roda()
    assert j["status"] == "error" and "aposentado" in j["error"]


def test_duas_narracoes_ao_mesmo_tempo_nao_se_atrapalham(monkeypatch, tmp_path):
    """Cada narração tem o próprio pedido: com um arquivo só, a segunda apagava o texto da primeira."""
    import sys
    import threading

    from app.estudio import voz

    # no lugar da voz de verdade: espera as duas começarem, lê o pedido e grava um wav por fala
    falso = tmp_path / "voz_falsa.py"
    falso.write_text(
        "import json, sys, time, wave, pathlib\n"
        "pedido = pathlib.Path(sys.argv[1]); marca = pedido.parent / (pedido.name + '.ok'); marca.write_text('')\n"
        "fim = time.time() + 8\n"
        "while len(list(pedido.parent.glob('*.ok'))) < 2 and time.time() < fim: time.sleep(.02)\n"
        "for i, f in enumerate(json.loads(pedido.read_text('utf-8'))['falas'], 1):\n"
        "    w = wave.open(f['arquivo'], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)\n"
        "    w.writeframes(b'00' * 2400); w.close(); print(json.dumps({'feitas': i}), flush=True)\n"
    )
    real = subprocess.Popen
    monkeypatch.setattr(
        voz.subprocess, "Popen", lambda cmd, **k: real([sys.executable, str(falso), cmd[-1]], **k)
    )
    saidas, erros = {}, []

    def grava(nome):
        try:
            saidas[nome] = voz.narra([f"{nome} um", f"{nome} dois"], tmp_path / "falas", "pm_alex", 1.0)
        except Exception as exc:  # noqa: BLE001
            erros.append(exc)

    duas = [threading.Thread(target=grava, args=(n,)) for n in ("primeira", "segunda")]
    for x in duas:
        x.start()
    for x in duas:
        x.join()
    assert not erros and len(saidas) == 2
    assert all(p.is_file() for lista in saidas.values() for p in lista)
    assert not list((tmp_path / "falas").glob("pedido*.json"))


def test_faxina_apaga_so_o_que_pode(monkeypatch):
    import os
    import time

    falas = config.data_dir / "falas"
    falas.mkdir(parents=True, exist_ok=True)
    velha, nova = falas / "velha.wav", falas / "nova.wav"
    velha.write_bytes(b"0")
    nova.write_bytes(b"0")
    os.utime(velha, (time.time() - 20 * 86400,) * 2)
    perdido, agora_mesmo = falas / "pedido-perdido.json", falas / "pedido-novo.json"
    for p in (perdido, agora_mesmo):
        p.write_text("{}")
    os.utime(perdido, (time.time() - 2 * 86400,) * 2)
    st.set_many({"keep_days": "7"})
    pasta = config.media_dir / "faxina"
    pasta.mkdir(parents=True, exist_ok=True)
    antigo = datetime.now(timezone.utc) - timedelta(days=10)
    with session_scope() as s:
        for nome, situacao, quando in (
            ("a", "published", antigo),
            ("b", "", antigo),
            ("c", "published", datetime.now(timezone.utc)),
        ):
            (pasta / f"{nome}.mp4").write_bytes(b"0")
            s.add(
                Video(title=nome, file_path=f"faxina/{nome}.mp4", tiktok_status=situacao, created_at=quando)
            )
    r = piloto.faxina()
    assert r["falas"] == 1 and r["videos"] == 1 and nova.is_file() and not velha.exists()
    assert not perdido.exists() and agora_mesmo.is_file()
    assert not (pasta / "a.mp4").exists() and (pasta / "b.mp4").exists() and (pasta / "c.mp4").exists()
