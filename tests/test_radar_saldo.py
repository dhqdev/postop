"""Radar de assuntos do momento, saldo do OpenRouter e acertos no que já estava salvo (sem rede)."""

import json
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app import db as db_mod
from app import migra, piloto, saldo, tiktok
from app import settings_store as st
from app.db import Base, Episode, Expense, Idea, Job, Video, engine, session_scope
from app.main import app
from app.openrouter import OpenRouter, OpenRouterError
from app.pipelines import canal
from app.worker import JobRunner, claim_next


@pytest.fixture(autouse=True)
def limpa():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@pytest.fixture()
def cli():
    with TestClient(app, base_url="https://testserver") as c:
        assert c.post("/api/login", json={"username": "tester", "password": "s3nha-forte"}).status_code == 200
        yield c


class Rede:
    """O OpenRouter de mentira: cada caminho responde com o que o teste mandar."""

    def __init__(self, monkeypatch, **respostas):
        self.respostas, self.pedidos = respostas, []
        original = httpx.Client
        monkeypatch.setattr(
            httpx, "Client", lambda *a, **k: original(transport=httpx.MockTransport(self.atende))
        )

    def atende(self, req: httpx.Request) -> httpx.Response:
        nome = req.url.path.rsplit("/", 1)[-1]
        corpo = json.loads(req.read() or b"{}")
        self.pedidos.append((nome, corpo, req.headers.get("authorization", "")))
        r = self.respostas[nome]
        r = r(req, corpo) if callable(r) else r
        return r if isinstance(r, httpx.Response) else httpx.Response(200, json=r)

    def feitos(self, nome: str) -> list[dict]:
        return [c for n, c, _ in self.pedidos if n == nome]


def _hoje(menos: int = 0) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=menos)).date().isoformat()


def _assunto(n: int, **mais) -> dict:
    return {
        "tema": "seguranca",
        "titulo": f"Assunto {n}",
        "gancho": "Você cairia nessa?",
        "fato": "Uma coisa aconteceu, segundo a página.",
        "angulo": "Os dois lados.",
        "referencia": "Ef 4:25",
        "fonte_url": f"https://www.exemplo.com.br/noticia/{n}?utm=x",
        "fonte_nome": "Exemplo",
        "fonte_data": _hoje(2),
        "calor": 3,
    } | mais


def _chat(assuntos: list[dict], lidas=(1, 2, 3, 4, 5), custo=0.02, solta=False) -> dict:
    """A resposta do chat com as páginas lidas nas anotações (nos dois formatos que a documentação mostra)."""
    notas = [{"url": f"https://exemplo.com.br/noticia/{n}", "title": f"Página {n}"} for n in lidas]
    return {
        "model": "modelo/teste",
        "choices": [
            {
                "message": {
                    "content": "```json\n" + json.dumps({"assuntos": assuntos}) + "\n```",
                    "annotations": [
                        {"type": "url_citation", **(x if solta else {"url_citation": x})} for x in notas
                    ],
                }
            }
        ],
        "usage": {"cost": custo},
    }


def _roda() -> Job:
    job = claim_next()
    JobRunner(job).run()
    with session_scope() as s:
        j = s.get(Job, job.id)
        s.expunge(j)
        return j


# ------------------------------------------------------------------ radar
@pytest.mark.parametrize("solta", [True, False])
def test_radar_guarda_so_o_que_tem_fonte_lida(monkeypatch, cli, solta):
    rede = Rede(
        monkeypatch,
        completions=_chat(
            [
                _assunto(1),
                _assunto(2, calor=5, tema="polemica"),
                _assunto(9),  # a IA cita uma página que não leu
                _assunto(3, fonte_data=_hoje(200)),  # velho
                _assunto(4, fato=""),
                _assunto(1),  # repetido
            ],
            solta=solta,
        ),
    )
    assert cli.post("/api/radar").status_code == 400  # sem chave
    st.set_many({"openrouter_api_key": "sk-or-teste"})
    assert cli.post("/api/radar").json()["job_id"]
    cli.post("/api/radar")
    with session_scope() as s:
        assert s.query(Job).filter(Job.kind == "radar").count() == 1  # não empilha buscas
    j = _roda()
    assert j.status == "done", j.error
    d = cli.get("/api/radar").json()
    assert [i["titulo"] for i in d["ideias"]] == ["Assunto 2", "Assunto 1"]  # o mais quente primeiro
    assert d["ideias"][0]["extra"]["url"].startswith("https://exemplo.com.br/noticia/2")
    assert d["ideias"][0]["tema"] == "polemica" and d["erro"] == "" and d["achados"] == 2
    pedido = rede.feitos("completions")[0]
    assert pedido["tools"][0]["type"] == "openrouter:web_search" and "response_format" not in pedido
    assert cli.get("/api/custos").json()["mes_usd"] == pytest.approx(0.02)
    assert cli.get("/api/inicio").json()["quentes"][0]["titulo"] == "Assunto 2"


def test_resposta_sem_pesquisa_nao_serve(monkeypatch):
    """O modelo que responde de cabeça é ignorado, e o que já foi cobrado continua na conta."""
    st.set_many({"openrouter_api_key": "sk-or-teste", "text_model": "m/a", "text_fallback_model": "m/b"})
    rede = Rede(monkeypatch, completions=_chat([_assunto(1)], lidas=()))
    with session_scope() as s:
        piloto.pede_radar(s)
    j = _roda()
    assert j.status == "error" and "sem pesquisar" in j.error
    assert len(rede.pedidos) == 4 and rede.feitos("completions")[1]["plugins"][0]["id"] == "web"
    with session_scope() as s:
        assert s.query(Expense).one().usd == pytest.approx(0.08)
    assert piloto.estado_radar()["erro"]


def test_sem_credito_para_na_primeira(monkeypatch):
    rede = Rede(
        monkeypatch, completions=httpx.Response(402, json={"error": {"message": "Insufficient credits"}})
    )
    with pytest.raises(OpenRouterError, match="acabou o saldo"):
        OpenRouter("sk").pesquisa_json(["m/a"], "s", "u")
    assert len(rede.pedidos) == 1


def _ideia(titulo="Notícia", dias=1, calor=3, **mais) -> Idea:
    base = {
        "theme": "atual",
        "source": "radar",
        "extra": {"fato": "F", "url": "https://x.com", "calor": calor},
    }
    quando = datetime.now(timezone.utc) - timedelta(days=dias)
    return Idea(**{**base, "title": titulo, "created_at": quando, **mais})


def test_piloto_usa_a_noticia_mais_quente_e_ignora_a_velha():
    st.set_many({"openrouter_api_key": "sk-or-teste"})
    with session_scope() as s:
        s.add_all([_ideia("Velha", dias=20, calor=5), _ideia("Morna", calor=2), _ideia("Quente", calor=4)])
        s.flush()
        e = piloto.cria(s, {**piloto.PADRAO, "aprovar": "radar"}, None)
        assert e.title == "Quente" and e.options["escrever"]["fato"]["url"] == "https://x.com"
        assert e.options["aprovar"] == "video"  # notícia espera o seu ok...
        outro = piloto.cria(s, {**piloto.PADRAO, "aprovar": "radar", "quentes": 0}, None)
        assert outro.options["aprovar"] == "nenhuma"  # ...o resto segue sozinho
        assert piloto.cria(s, piloto.PADRAO, None).options["aprovar"] == "nenhuma"


def test_video_na_hora_sobre_um_assunto(cli):
    """O botão “Fazer vídeo” do assunto em alta: usa aquela ideia e respeita quem quer ver antes de postar."""
    with session_scope() as s:
        s.add_all([_ideia("Quente", calor=5), _ideia("Escolhida", calor=1)])
        s.flush()
        uma = s.query(Idea).filter(Idea.title == "Escolhida").one().id
    sem_chave = cli.post("/api/piloto/agora", json={"ideia_id": uma})
    assert sem_chave.status_code == 400 and "OpenRouter" in sem_chave.json()["detail"]
    st.set_many({"openrouter_api_key": "sk-or-teste"})
    assert cli.post("/api/piloto/agora", json={"ideia_id": 999}).status_code == 404
    e = cli.post("/api/piloto/agora", json={"ideia_id": uma, "ver_antes": True}).json()
    assert e["titulo"] == "Escolhida" and e["status"] == "fila"
    assert cli.get(f"/api/episodios/{e['id']}").json()["opcoes"]["aprovar"] == "video"
    assert [i["titulo"] for i in cli.get("/api/radar").json()["ideias"]] == ["Quente"]  # a usada sai da lista
    cli.put("/api/piloto", json={"aprovar": "video"})
    for corpo, espera in ({"ver_antes": False}, "nenhuma"), ({}, "video"):
        e = cli.post("/api/piloto/agora", json=corpo).json()
        assert cli.get(f"/api/episodios/{e['id']}").json()["opcoes"]["aprovar"] == espera


def test_radar_roda_uma_vez_por_dia():
    agora = datetime.now(timezone.utc)
    fila = lambda: session_scope()  # noqa: E731

    def pedidos() -> int:
        with fila() as s:
            n = s.query(Job).filter(Job.kind == "radar").count()
            s.query(Job).delete()
            return n

    piloto._radar(piloto.PADRAO, agora)
    assert pedidos() == 0  # sem chave não procura
    st.set_many({"openrouter_api_key": "sk-or-teste"})
    piloto._radar({**piloto.PADRAO, "radar": "nao"}, agora)
    assert pedidos() == 0
    piloto._radar(piloto.PADRAO, agora)
    assert pedidos() == 1
    st.set_many({"radar": json.dumps({"quando": agora.isoformat(), "erro": ""})})
    piloto._radar(piloto.PADRAO, agora + timedelta(hours=5))
    assert pedidos() == 0
    piloto._radar(piloto.PADRAO, agora + timedelta(hours=23))
    assert pedidos() == 1
    st.set_many({"radar": json.dumps({"quando": agora.isoformat(), "erro": "sem rede"})})
    piloto._radar(piloto.PADRAO, agora + timedelta(hours=5))
    assert pedidos() == 1  # depois de um erro, tenta mais cedo


# ------------------------------------------------------------------ saldo
CHAVE = {"data": {"label": "postop", "usage": 1.5, "usage_daily": 0.1, "limit": 10, "limit_remaining": 8.5}}


def test_saldo_com_chave_de_gestao(monkeypatch, cli):
    def creditos(req, _corpo):
        if "gestao" in req.headers["authorization"]:
            return {"data": {"total_credits": 20, "total_usage": 4}}
        return httpx.Response(403, json={"error": {"message": "Only management keys"}})

    rede = Rede(monkeypatch, key=CHAVE, credits=creditos)
    st.set_many({"openrouter_api_key": "sk-comum"})
    d = cli.get("/api/saldo").json()
    assert d["fonte"] == "chave" and d["usd"] == 8.5 and d["chave"]["hoje_brl"] > 0
    cli.get("/api/saldo")
    assert len(rede.pedidos) == 2  # a resposta vale cinco minutos
    cli.get("/api/saldo?agora=true")
    assert len(rede.pedidos) == 3  # já sabe que a chave comum não vê o saldo da conta
    st.set_many({"openrouter_gestao_key": "sk-gestao"})
    d = cli.post("/api/openrouter/test").json()
    assert d["fonte"] == "conta" and d["usd"] == 16 and d["conta"]["usado_brl"] > 20
    assert d["da_para"]["com_roteiro_ia"] > d["da_para"]["com_imagem_ia"] > 10
    assert "sk-" not in st.get("saldo")  # nenhuma chave vai parar no resumo guardado


def test_saldo_informado_e_aviso_de_pouco(monkeypatch, cli):
    Rede(
        monkeypatch,
        key={"data": {"usage": 4.5, "limit": None, "limit_remaining": None}},
        credits=httpx.Response(401, json={"error": {"message": "no"}}),
    )
    st.set_many({"openrouter_api_key": "sk-comum"})
    d = cli.get("/api/saldo").json()
    assert d["fonte"] == "" and d["brl"] is None and not d["pouco"]
    cli.put("/api/settings", json={"values": {"credito_usd": "5", "saldo_minimo_brl": "10"}})
    d = cli.get("/api/custos").json()["saldo"]
    assert d["fonte"] == "informado" and d["usd"] == pytest.approx(0.5) and d["pouco"]
    with session_scope() as s:
        assert saldo.acabou(s, 0.6) and not saldo.acabou(s, 0.1)


def test_saldo_com_chave_recusada(monkeypatch, cli):
    Rede(
        monkeypatch,
        key=httpx.Response(401, json={"error": {"message": "User not found"}}),
        credits=httpx.Response(401, json={"error": {"message": "no"}}),
    )
    assert cli.post("/api/openrouter/test").status_code == 400
    st.set_many({"openrouter_api_key": "sk-errada"})
    r = cli.post("/api/openrouter/test")
    assert r.status_code == 400 and "chave do OpenRouter foi recusada" in r.json()["detail"]


def test_piloto_sem_saldo_grava_no_visual_que_nao_custa(monkeypatch):
    st.set_many({"openrouter_api_key": "sk-comum", "credito_usd": "1"})
    Rede(
        monkeypatch,
        key={"data": {"usage": 0.99}},
        credits=httpx.Response(401, json={"error": {"message": "no"}}),
    )
    o = {**piloto.PADRAO, "visuais": {"papel": 1, "ia": 9}}
    with session_scope() as s:
        assert piloto.cria(s, o, None).look == "ia"  # ainda não sabe o saldo
    saldo.consulta()
    with session_scope() as s:
        assert piloto.cria(s, o, None).look == "papel"


# ------------------------------------------------------------------ vídeos prontos que ficaram parados
def test_espalha_os_prontos_na_agenda(cli):
    with session_scope() as s:
        for n in range(3):
            v = Video(title=f"v{n}", file_path=f"{n}.mp4")
            s.add(v)
            s.flush()
            s.add(Episode(title=f"v{n}", status="pronto", video_id=v.id, script={}, options={}))
        s.add(Episode(title="guardado", status="pronto", video_id=1, script={}, options={"publicar": "nao"}))
    assert cli.post("/api/piloto/espalhar").status_code == 400  # falta conectar
    st.set_many({"tiktok_access_token": "tok"})
    cli.put("/api/piloto", json={"horarios": ["12:00", "19:00"], "dias": []})
    assert cli.post("/api/piloto/espalhar").json()["marcados"] == 3
    with session_scope() as s:
        horas = [e.scheduled_for for e in s.query(Episode).filter(Episode.scheduled_for.is_not(None))]
        assert len(set(horas)) == 3
        assert cli.get("/api/inicio").json()["parados"] == cli.get("/api/canal").json()["parados"] == 0


# ------------------------------------------------------------------ o que já estava salvo
def test_acerta_o_que_era_do_3d():
    with session_scope() as s:
        for look, situacao in (
            ("3d", "roteiro"),
            ("cinema", "fila"),
            ("3d", "postado"),
            ("papel", "roteiro"),
        ):
            job = Job(
                kind="canal", title="Cinema: cinema fila", status="queued" if situacao == "fila" else "done"
            )
            s.add(job)
            s.flush()
            s.add(Episode(title=f"{look} {situacao}", look=look, status=situacao, job_id=job.id))
    st.set_many(
        {
            "piloto": json.dumps({"ligado": True, "visuais": {"papel": 4, "3d": 1, "cinema": 1, "ia": 2}}),
            "personagem": json.dumps({"receita": "h2", "roupa3d": "moletom"}),
            "ritmo": json.dumps({"3d:cheio": 9, "papel:cheio": 12}),
        }
    )
    migra.roda()
    migra.roda()  # a segunda vez não muda nada
    with session_scope() as s:
        assert [e.look for e in s.query(Episode).order_by(Episode.id)] == ["gibi", "neon", "3d", "papel"]
        titulos = [j.title for j in s.query(Job).order_by(Job.id)]
        assert (
            titulos[1] == "Neon: cinema fila" and titulos[2] == "Cinema: cinema fila"
        )  # o feito fica como era
    o = piloto.opcoes()
    assert o["ligado"] and o["visuais"]["ia"] == 2 and o["visuais"]["gibi"] == 1 and "3d" not in o["visuais"]
    assert json.loads(st.get("personagem")) == {"receita": "h2", "roupa": "moletom"}
    assert json.loads(st.get("ritmo")) == {"papel:cheio": 12}


def test_banco_antigo_ganha_a_coluna_nova(tmp_path, monkeypatch):
    velho = create_engine(f"sqlite:///{tmp_path}/velho.db")
    Base.metadata.create_all(velho)
    with velho.begin() as c:
        c.execute(text("ALTER TABLE ideas DROP COLUMN extra"))
        c.execute(
            text(
                "INSERT INTO ideas (theme, title, angle, reference, status, source, created_at) "
                "VALUES ('familia', 'Antiga', '', '', 'nova', 'manual', '2026-12-01 00:00:00')"
            )
        )
    monkeypatch.setattr(db_mod, "engine", velho)
    db_mod._completa_colunas()
    db_mod._completa_colunas()
    assert "extra" in {c["name"] for c in inspect(velho).get_columns("ideas")}
    with velho.connect() as c:
        assert c.execute(text("SELECT title, extra FROM ideas")).all() == [("Antiga", None)]


# ------------------------------------------------------------------ envio que cai no meio
@pytest.mark.parametrize(
    ("situacao", "resultado"), [("PROCESSING_UPLOAD", "cai"), ("SEND_TO_USER_INBOX", "ok"), (None, "duvida")]
)
def test_resposta_perdida_nao_vira_post_dobrado(monkeypatch, tmp_path, situacao, resultado):
    arq = tmp_path / "v.mp4"
    arq.write_bytes(b"0" * 1000)
    monkeypatch.setattr(
        tiktok, "_call", lambda *a, **k: {"data": {"publish_id": "p1", "upload_url": "https://x"}}
    )
    monkeypatch.setattr(tiktok, "upload", lambda *a, **k: (_ for _ in ()).throw(httpx.ReadTimeout("perdeu")))

    def status(_pid, _client=None):
        if situacao is None:
            raise httpx.ConnectError("sem rede")
        return {"status": situacao}

    monkeypatch.setattr(tiktok, "publish_status", status)
    if resultado == "ok":
        assert tiktok.publish(arq, "t", mode="inbox") == "p1"
        return
    with pytest.raises(httpx.ReadTimeout if resultado == "cai" else tiktok.TikTokError) as e:
        tiktok.publish(arq, "t", mode="inbox")
    from app import publicador

    assert bool(publicador.tenta_em(e.value, 0)) == (resultado == "cai")


def test_titulo_do_radar_nao_se_repete():
    with session_scope() as s:
        s.add(Episode(title="Já feito", script={}, options={}))
    with session_scope() as s:
        assert "Já feito" in canal.titulos_feitos(s)
