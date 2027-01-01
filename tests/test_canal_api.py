"""Rotas do canal: roteiros, episódios, ideias, produtos, custos, piloto e página de links."""

import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import custos, piloto
from app import settings_store as st
from app.db import Base, Episode, Expense, Idea, Job, Product, engine, session_scope
from app.estudio.roteiro import prontos
from app.main import app
from app.pipelines import canal


@pytest.fixture()
def cli():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app, base_url="https://testserver") as c:
        assert c.post("/api/login", json={"username": "tester", "password": "s3nha-forte"}).status_code == 200
        yield c


def _ia_falsa(monkeypatch, respostas):
    """Troca a conversa com o OpenRouter por respostas prontas e anota o gasto como o original."""
    fila = list(respostas)

    def fabrica(job_id=None, episode_id=None, nota=""):
        def fala(system, user, max_tokens):
            r = fila.pop(0)
            custos.registra(
                "roteiro", "modelo/teste", 0.0014, 1, job_id=job_id, episode_id=episode_id, note=nota
            )
            return r, 0.0014, "modelo/teste"

        return fala

    monkeypatch.setattr(canal, "conversa", fabrica)
    return fila


def test_exige_login():
    with TestClient(app, base_url="https://testserver") as c:
        for rota in (
            "/api/canal",
            "/api/inicio",
            "/api/episodios",
            "/api/custos",
            "/api/piloto",
            "/api/produtos",
        ):
            assert c.get(rota).status_code == 401, rota


def test_dados_do_canal(cli):
    d = cli.get("/api/canal").json()
    assert len(d["temas"]) == 12 and all(t["ligado"] for t in d["temas"])
    assert [v["key"] for v in d["visuais"]] == ["papel", "cinema", "3d", "ia"]
    assert d["visuais"][0]["estimativa"]["gratis"] is True
    assert d["visuais"][3]["estimativa"]["brl"] > 0.5
    assert len(d["musicas"]) >= 15 and d["openrouter"] is False


def test_temas_liga_e_desliga(cli):
    assert "historia" not in cli.put("/api/temas", json={"desligados": ["historia"]}).json()["ligados"]
    todos = [t["key"] for t in cli.get("/api/canal").json()["temas"]]
    assert cli.put("/api/temas", json={"desligados": todos}).status_code == 400


def test_roteiro_pronto_vira_episodio_e_vai_para_a_fila(cli):
    r = cli.get("/api/roteiros/haja-luz").json()
    e = cli.post(
        "/api/episodios", json={"visual": "papel", "tema": r["tema"], "roteiro": r, "slug": "haja-luz"}
    ).json()
    assert e["status"] == "roteiro" and e["titulo"] == r["titulo"] and e["cenas"] == len(r["cenas"])
    det = cli.get(f"/api/episodios/{e['id']}").json()
    assert det["estimativa"]["gratis"] and det["estimativa"]["minutos_vm"] > 0
    g = cli.post(f"/api/episodios/{e['id']}/gravar", json={"postar": False}).json()
    assert g["status"] == "fila"
    assert cli.get(f"/api/jobs/{g['job_id']}").json()["kind"] == "canal"
    assert (
        cli.patch(f"/api/episodios/{e['id']}", json={"titulo": "outro"}).status_code == 400
    )  # já está na fila
    assert cli.post(f"/api/jobs/{g['job_id']}/cancel").json()["status"] == "canceled"
    assert cli.get(f"/api/episodios/{e['id']}").json()["status"] == "roteiro"
    usado = next(x for x in cli.get("/api/roteiros").json() if x["slug"] == "haja-luz")
    assert usado["usado"] is True


def test_conferir_troca_versiculo_e_perfil(cli):
    cenas = [
        {"fundo": "estudio", "etiqueta": "", "texto": "[=david@50; titulo:OI] Olá, {Fp 4:13}."},
        {"fundo": "estudio", "etiqueta": "", "texto": "[=david@50; siga:@] Segue o canal."},
    ]
    d = cli.post("/api/roteiros/conferir", json={"cenas": cenas}).json()
    assert "{" not in d["prontas"][0]["fala"] and len(d["prontas"][0]["fala"]) > 30
    assert "siga:Siga @codigodafe" in d["prontas"][1]["roteiro"]


def test_escrever_com_ia(cli, monkeypatch):
    base = next(r for r in prontos() if r["tema"] == "parabolas")
    _ia_falsa(monkeypatch, [{k: base[k] for k in ("titulo", "legenda", "hashtags", "cenas")}])
    d = cli.post("/api/roteiros/escrever", json={"tema": "parabolas", "assunto": "O filho que voltou"}).json()
    assert d["roteiro"]["cenas"] and d["roteiro"]["tema"] == "parabolas" and 0 < d["brl"] < 0.05
    assert d["roteiro"]["hashtags"].startswith("#codigodafe")
    assert cli.get("/api/custos").json()["mes_usd"] == pytest.approx(0.0014)


def test_escrever_sem_chave_explica(cli):
    r = cli.post("/api/roteiros/escrever", json={"tema": "parabolas"})
    assert r.status_code == 400 and "OpenRouter" in r.json()["detail"]


def test_teto_do_mes_barra_a_ia(cli, monkeypatch):
    _ia_falsa(monkeypatch, [])
    st.set_many({"budget_brl": "1"})
    with session_scope() as s:
        s.add(Expense(kind="imagem", model="x", usd=0.2))
    r = cli.post("/api/roteiros/escrever", json={"tema": "parabolas"})
    assert r.status_code == 400 and "teto" in r.json()["detail"]
    roteiro = cli.get("/api/roteiros/haja-luz").json()
    e = cli.post("/api/episodios", json={"visual": "ia", "tema": "biblia_dev", "roteiro": roteiro}).json()
    assert "teto" in cli.post(f"/api/episodios/{e['id']}/gravar", json={}).json()["detail"]
    cli.patch(f"/api/episodios/{e['id']}", json={"visual": "3d"})
    assert cli.post(f"/api/episodios/{e['id']}/gravar", json={}).status_code == 200  # sem IA não tem custo


def test_ideias(cli, monkeypatch):
    _ia_falsa(
        monkeypatch,
        [
            {
                "ideias": [
                    {"titulo": "Wi-Fi no céu", "angulo": "a", "referencia": "Jo 3:16"},
                    {"titulo": "", "angulo": "x"},
                ]
            }
        ],
    )
    d = cli.post("/api/ideias/gerar", json={"tema": "devocional", "quantas": 5}).json()
    assert [i["titulo"] for i in d["ideias"]] == ["Wi-Fi no céu"] and "João" in d["ideias"][0]["referencia"]
    minha = cli.post("/api/ideias", json={"tema": "familia", "titulo": "Domingo sem tela"}).json()
    assert cli.delete(f"/api/ideias/{minha['id']}").json()["ok"]
    assert len(cli.get("/api/ideias").json()) == 1


def test_produtos_e_pagina_de_links(cli):
    assert cli.post("/api/produtos", json={"nome": "X1", "url": "javascript:alert(1)"}).status_code == 400
    p = cli.post(
        "/api/produtos",
        json={"nome": "E-book <Fé>", "preco": "R$ 27", "url": "loja.com/ebook", "descricao": "Um guia"},
    ).json()
    assert p["url"] == "https://loja.com/ebook"
    with TestClient(app, base_url="https://testserver") as fora:
        assert fora.get("/links").status_code == 404  # desligada por padrão
        st.set_many({"links_on": "sim"})
        pagina = fora.get("/links")
        assert pagina.status_code == 200 and "E-book &lt;Fé&gt;" in pagina.text and "R$ 27" in pagina.text
        r = fora.get(f"/l/{p['id']}", follow_redirects=False)
        assert r.status_code == 302 and r.headers["location"] == "https://loja.com/ebook"
    assert cli.get("/api/produtos").json()[0]["cliques"] == 1
    cli.put(f"/api/produtos/{p['id']}", json={"nome": "E-book", "ativo": False, "url": "loja.com/ebook"})
    assert cli.get(f"/l/{p['id']}").status_code == 404


def test_imagem_do_produto(cli, tmp_path):
    from PIL import Image

    p = cli.post("/api/produtos", json={"nome": "Curso"}).json()
    foto = tmp_path / "capa.png"
    Image.new("RGB", (1600, 1200), "#7C5CFF").save(foto)
    with foto.open("rb") as fh:
        d = cli.post(f"/api/produtos/{p['id']}/imagem", files={"file": ("capa.png", fh, "image/png")}).json()
    assert cli.get(d["imagem"]).status_code == 200
    ruim = cli.post(f"/api/produtos/{p['id']}/imagem", files={"file": ("capa.png", b"nada", "image/png")})
    assert ruim.status_code == 400


def test_piloto_guarda_e_mostra_agenda(cli):
    assert cli.put("/api/piloto", json={"ligado": True, "horarios": ["25:00"]}).status_code == 400
    d = cli.put("/api/piloto", json={"ligado": True, "horarios": ["19h", "8:30"], "dias": [0, 2, 4]}).json()
    assert d["opcoes"]["horarios"] == ["08:30", "19:00"] and len(d["agenda"]) == 14
    assert d["previsao"]["videos"] == 26 and d["prontos_livres"] == len(prontos())
    e = cli.post("/api/piloto/agora").json()
    assert e["origem"] == "piloto" and e["status"] == "fila" and e["slug"]


def test_aprovacoes(cli):
    r = cli.get("/api/roteiros/ctrl-z").json()
    e = cli.post("/api/episodios", json={"visual": "papel", "tema": r["tema"], "roteiro": r}).json()
    assert cli.post(f"/api/episodios/{e['id']}/aprovar").status_code == 400
    with session_scope() as s:
        s.get(Episode, e["id"]).status = "aprovar_roteiro"
    assert cli.post(f"/api/episodios/{e['id']}/aprovar").json()["status"] == "fila"


def test_copiar_e_apagar(cli):
    r = cli.get("/api/roteiros/ctrl-z").json()
    e = cli.post("/api/episodios", json={"visual": "cinema", "tema": r["tema"], "roteiro": r}).json()
    c = cli.post(f"/api/episodios/{e['id']}/copiar").json()
    assert (
        c["id"] != e["id"]
        and c["roteiro"]["cenas"] == cli.get(f"/api/episodios/{e['id']}").json()["roteiro"]["cenas"]
    )
    assert (
        cli.delete(f"/api/episodios/{e['id']}").json()["ok"]
        and cli.get(f"/api/episodios/{e['id']}").status_code == 404
    )


def test_inicio_custos_e_personagem(cli):
    d = cli.get("/api/inicio").json()
    assert d["maquina"]["cpus"] >= 1 and d["proximos"] == []
    c = cli.get("/api/custos").json()
    assert len(c["dias"]) == 30 and len(c["meses"]) == 6 and len(c["por_visual"]) == 6
    assert (
        cli.put("/api/personagem", json={"receita": "h2 castanho/topete", "roupa3d": "moletom"}).json()[
            "roupa3d"
        ]
        == "moletom"
    )
    assert cli.put("/api/personagem", json={"receita": "<script>"}).status_code == 422


def test_gasto_do_mes_no_fuso(cli):
    with session_scope() as s:
        s.add(
            Expense(
                kind="imagem", model="m", usd=1, created_at=datetime(2026, 12, 1, 2, 0, tzinfo=timezone.utc)
            )
        )  # 30/11 23h em SP
        s.add(
            Expense(
                kind="imagem", model="m", usd=2, created_at=datetime(2026, 12, 1, 4, 0, tzinfo=timezone.utc)
            )
        )
        s.flush()
        assert custos.gasto_mes(s, datetime(2026, 12, 15, tzinfo=timezone.utc)) == 2


def test_tarefa_antiga_nao_volta(cli):
    with session_scope() as s:
        s.add(Job(kind="youtube", status="error", title="Cortes", params={}))
    jid = cli.get("/api/jobs").json()[0]["id"]
    r = cli.post(f"/api/jobs/{jid}/retry")
    assert r.status_code == 400 and "aposentado" in r.json()["detail"]


def test_ideia_usada_quando_vira_episodio(cli):
    i = cli.post("/api/ideias", json={"tema": "familia", "titulo": "Domingo sem tela"}).json()
    cli.post(
        "/api/episodios",
        json={"visual": "papel", "tema": "familia", "titulo": "Domingo sem tela", "ideia_id": i["id"]},
    )
    with session_scope() as s:
        assert s.get(Idea, i["id"]).status == "usada"


def test_piloto_respeita_silencio_e_antecedencia():
    st.set_many({"quiet_hours": "09-18", "timezone": "America/Sao_Paulo"})
    slot = datetime(2026, 12, 10, 22, 0, tzinfo=timezone.utc)  # 19h em SP
    comeca = piloto.hora_de_gravar(slot, 6)  # 13h cairia no silêncio
    assert comeca.astimezone(custos.fuso()).strftime("%H:%M") == "08:15"
    st.set_many({"quiet_hours": ""})
    assert piloto.hora_de_gravar(slot, 6) == slot - timedelta(hours=6)


def test_rodizio_de_visual_e_produto(cli):
    o = {**piloto.PADRAO, "visuais": {"papel": 2, "3d": 1, "cinema": 1, "ia": 0}, "produto_cada": 3}
    usados: list[str] = []
    for _ in range(8):
        usados.append(piloto.escolhe_visual(o, usados))
    assert usados.count("papel") == 4 and usados.count("3d") == 2 and usados.count("cinema") == 2
    with session_scope() as s:
        s.add(Product(name="E-book", active=True))
        s.flush()
        com = [bool(piloto.cria(s, o, None).product_id) for _ in range(7)]
    assert com == [False, False, True, False, False, True, False]


def test_passo_do_piloto_cria_uma_vez_so(cli):
    cli.put(
        "/api/piloto", json={"ligado": True, "horarios": ["19:00"], "antecedencia_h": 6, "aprovar": "nenhuma"}
    )
    agora = datetime(2026, 12, 10, 17, 0, tzinfo=timezone.utc)  # 14h em SP, dentro das 6 h
    piloto.passo(agora)
    piloto.passo(agora + timedelta(minutes=1))
    with session_scope() as s:
        eps = s.query(Episode).all()
        assert len(eps) == 1 and eps[0].status == "fila" and s.query(Job).count() == 1
        assert json.dumps(eps[0].options)


def test_media_real_do_roteiro_entra_na_estimativa(cli):
    antes = cli.post("/api/estimativa", json={"visual": "papel", "roteiro_ia": True}).json()
    with session_scope() as s:
        for _ in range(3):
            s.add(Expense(kind="roteiro", model="google/gemini-x", usd=0.01, units=1, note="Roteiro"))
        s.add(Expense(kind="roteiro", model="google/gemini-x", usd=5, units=1, note="Ideias"))
    depois = cli.post("/api/estimativa", json={"visual": "papel", "roteiro_ia": True}).json()
    assert antes["usd"] < 0.005 and depois["usd"] == pytest.approx(0.01)


def test_compara_o_preco_dos_visuais(cli):
    d = cli.post("/api/estimativas", json={"cenas": 7, "segundos": 40}).json()
    assert (
        d["visuais"]["papel"]["gratis"] and d["visuais"]["3d"]["gratis"] and d["visuais"]["cinema"]["gratis"]
    )
    assert d["modos"]["cenario"]["brl"] < d["modos"]["video"]["brl"]


def test_narracao_para_a_previa(cli):
    from app.config import config
    from app.estudio import voz

    r = cli.get("/api/roteiros/ctrl-z").json()
    e = cli.post("/api/episodios", json={"visual": "papel", "tema": r["tema"], "roteiro": r}).json()
    d = cli.get(f"/api/episodios/{e['id']}/falas").json()
    assert d["falta"] == len(r["cenas"]) and d["job_id"] is None
    assert cli.post(f"/api/episodios/{e['id']}/narrar").json()["job_id"]
    with session_scope() as s:
        _op, textos, _a = canal.falas(s.get(Episode, e["id"]), None)
    import numpy as np

    pasta = config.data_dir / "falas"
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / f"{voz.chave(textos[0], 'pm_alex', 1.05)}.wav"
    voz.grava_wav(arq, (np.sin(np.arange(24000) * 0.1) * 0.5).astype(np.float32), 24000)
    d = cli.get(f"/api/episodios/{e['id']}/falas").json()
    assert d["falta"] == len(r["cenas"]) - 1 and d["cenas"][0]["fim"] == pytest.approx(1, abs=0.02)
    assert cli.get(d["cenas"][0]["url"]).headers["content-type"] == "audio/wav"
    assert cli.get("/api/falas/../segredo.wav").status_code == 404
    arq.unlink()


def test_grava_a_propria_voz(cli, tmp_path):
    import subprocess

    r = cli.get("/api/roteiros/ctrl-z").json()
    e = cli.post(
        "/api/episodios",
        json={"visual": "papel", "tema": r["tema"], "roteiro": r, "opcoes": {"voz": "minha"}},
    ).json()
    som = tmp_path / "fala.webm"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "sine=f=220:d=2",
            "-c:a",
            "libopus",
            str(som),
        ],
        check=True,
    )
    with som.open("rb") as fh:
        d = cli.post(
            f"/api/episodios/{e['id']}/voz/0", files={"file": ("fala.webm", fh, "audio/webm")}
        ).json()
    assert d["dur"] == pytest.approx(2, abs=0.4)
    det = cli.get(f"/api/episodios/{e['id']}").json()
    assert det["vozes"]["0"]["mudou"] is False
    assert (
        cli.get(f"/api/episodios/{e['id']}/falas")
        .json()["cenas"][0]["url"]
        .startswith(f"/api/episodios/{e['id']}/voz/0")
    )
    det["roteiro"]["cenas"][0]["texto"] += " E mais uma frase."
    cli.patch(f"/api/episodios/{e['id']}", json={"roteiro": det["roteiro"]})
    assert cli.get(f"/api/episodios/{e['id']}").json()["vozes"]["0"]["mudou"] is True
    cli.delete(f"/api/episodios/{e['id']}/voz/0")
    assert cli.get(f"/api/episodios/{e['id']}/voz/0").status_code == 404
    ruim = cli.post(f"/api/episodios/{e['id']}/voz/0", files={"file": ("fala.webm", b"nada", "audio/webm")})
    assert ruim.status_code == 400
