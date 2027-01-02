"""Rotas do canal: roteiros, episódios, ideias, produtos, custos, piloto e página de links."""

import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import custos, piloto
from app import settings_store as st
from app.db import Base, Episode, Expense, Idea, Job, Product, Video, engine, session_scope
from app.estudio import filme
from app.estudio.roteiro import TEMAS, catalogo, conserta, conta_palavras, nomes, prontos
from app.main import app
from app.pipelines import canal

ANTES = datetime(2026, 1, 1, tzinfo=timezone.utc)


@pytest.fixture()
def cli():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app, base_url="https://testserver") as c:
        assert c.post("/api/login", json={"username": "tester", "password": "s3nha-forte"}).status_code == 200
        yield c


def _ia_falsa(monkeypatch, respostas):
    """Troca a conversa com o OpenRouter por respostas prontas e anota o gasto como o original."""
    fila, pedidos = list(respostas), []

    def fabrica(job_id=None, episode_id=None, nota=""):
        def fala(system, user, max_tokens):
            pedidos.append(f"{system}\n{user}")
            r = fila.pop(0)
            fala.gastos.append(
                custos.registra(
                    "roteiro", "modelo/teste", 0.0014, 1, job_id=job_id, episode_id=episode_id, note=nota
                )
            )
            return r, 0.0014, "modelo/teste"

        fala.gastos = []
        return fala

    monkeypatch.setattr(canal, "conversa", fabrica)
    return pedidos


def _resposta(tema="parabolas", **mais):
    """Um roteiro pronto no formato em que a IA responde."""
    base = next(r for r in prontos() if r["tema"] == tema)
    return {k: base[k] for k in ("titulo", "legenda", "hashtags", "cenas")} | mais


def test_exige_login():
    with TestClient(app, base_url="https://testserver") as c:
        for rota in (
            "/api/canal",
            "/api/inicio",
            "/api/episodios",
            "/api/custos",
            "/api/piloto",
            "/api/produtos",
            "/api/radar",
            "/api/saldo",
            "/api/custos/planilha.csv",
        ):
            assert c.get(rota).status_code == 401, rota


def test_dados_do_canal(cli):
    d = cli.get("/api/canal").json()
    assert len(d["temas"]) == 14 and all(t["ligado"] for t in d["temas"])
    assert [t["key"] for t in d["temas"] if t["quente"]] == ["polemica", "atual"]
    visuais = {v["key"]: v for v in d["visuais"]}
    assert len(visuais) == 15 and not {"3d", "cinema"} & set(visuais)
    assert all(v["estimativa"]["gratis"] == v["gratis"] == (k != "ia") for k, v in visuais.items())
    assert visuais["ia"]["estimativa"]["brl"] > 0.5 and all(v["descricao"] for v in visuais.values())
    assert "pixel" in visuais["papel"]["formatos"] and "pixel" not in visuais["gibi"]["formatos"]
    assert len(d["musicas"]) >= 15 and len(d["artes"]) >= 4 and d["openrouter"] is False
    assert d["auto_post"] is True and d["publisher_escolha"] == "auto" and "TikTok" in d["falta_para_postar"]


def test_jeito_da_animacao_igual_ao_do_motor(cli):
    """As opções do painel são as que o motor sabe desenhar, e o pedido de um vídeo vale mais que o padrão."""
    a = cli.get("/api/canal").json()["animacao"]
    assert [x["key"] for x in a["formato"]] == list(filme.FORMATOS) == catalogo()["formatos"]
    assert {x["key"] for x in a["abertura"]} == {"variadas", "nenhuma", *catalogo()["aberturas"]}
    assert set(filme.LOOKS) == set(catalogo()["visuais"])
    assert {"corte", "desliza"} <= set(nomes("passagens")) and all(
        x["descricao"] for v in a.values() for x in v
    )
    campos = {f["key"]: f for f in cli.get("/api/settings").json()["fields"]}
    for k, v in a.items():
        assert set(campos[k]["options"]) == {x["key"] for x in v}

    e = cli.post("/api/episodios", json={"visual": "papel", "slug": prontos()[0]["slug"]}).json()
    r = cli.patch(
        f"/api/episodios/{e['id']}",
        json={"opcoes": {"formato": "pixel", "camera": "parada", "passagens": "zzz", "outra": 1}},
    )
    assert r.json()["opcoes"]["formato"] == "pixel" and "outra" not in r.json()["opcoes"]
    cli.put("/api/settings", json={"values": {"passagens": "pagina", "camera": "viva"}})
    with session_scope() as s:
        o = canal.opcoes(s.get(Episode, e["id"]), None)
    assert o.extras == {
        "abertura": "variadas",
        "aderecos": "muitos",
        "formato": "pixel",
        "passagens": "pagina",
        "camera": "parada",
    }


def test_abertura_do_roteiro_chega_ao_motor(cli):
    r = {
        **cli.get("/api/roteiros/haja-luz").json(),
        "gancho": "E DEUS *DISSE*",
        "selo": "Urgente",
        "abertura": "vidro",
    }
    e = cli.post("/api/episodios", json={"visual": "gibi", "tema": "atual", "roteiro": r}).json()
    with session_scope() as s:
        o = canal.opcoes(s.get(Episode, e["id"]), None)
    assert (o.tema, o.gancho, o.selo, o.abertura) == ("atual", "E DEUS *DISSE*", "Urgente", "vidro")
    ruim, _ = conserta({**r, "abertura": "zzz"}, seu=True)
    assert not ruim["abertura"]  # abertura que não existe volta a ser a do tema


@pytest.mark.parametrize("slug", [r["slug"] for r in prontos()])
def test_roteiro_pronto_esta_certo(slug):
    """Nada a consertar, você abre e fecha o vídeo, mostra a passagem da Bíblia e cabe no tempo do TikTok."""
    r = next(x for x in prontos() if x["slug"] == slug)
    fala = [c["texto"] for c in r["cenas"]]
    arrumado, avisos = conserta({**r, "cenas": [dict(c) for c in r["cenas"]]})
    igual = lambda t: re.sub(r"\s|verso:@[^|\]]+", "", t)  # noqa: E731
    assert not avisos and [igual(c["texto"]) for c in arrumado["cenas"]] == [igual(t) for t in fala]
    assert "=david" in fala[0] and "titulo:" in fala[0] and "siga:@" in fala[-1]
    livro = re.compile(r"(\d )?[A-ZÀ-Ú][a-zà-ú]+ \d")
    assert any("verso:" in t or "{" in t for t in fala) or any(livro.match(c["etiqueta"]) for c in r["cenas"])
    assert 70 <= conta_palavras(r["cenas"]) <= 170 and r["tema"] in {t.key for t in TEMAS}
    assert r["legenda"] and "#codigodafe" in r["hashtags"] and len(r["titulo"]) <= 60


def test_todo_tema_tem_roteiro_pronto():
    tem = Counter(r["tema"] for r in prontos())
    assert all(tem[t.key] for t in TEMAS) and min(tem["polemica"], tem["atual"]) >= 10


def test_deixas_novas_passam_na_conferencia():
    """Mascotes, quem desce no fio (|), quem gira (%) e a passagem escolhida são aceitos como estão."""
    txt = (
        "[passa rasga; =david@28.explica; |estrela@76,24; %mascote_celular@74] O celular *cansou*. "
        "[mascote_celular.dorme+triste] Dorme."
    )
    r, avisos = conserta({"titulo": "T", "cenas": [{"fundo": "sala", "etiqueta": "", "texto": txt}]})
    assert avisos == [] and r["cenas"][0]["texto"] == txt
    _, avisos = conserta(
        {
            "titulo": "T",
            "cenas": [{"fundo": "sala", "etiqueta": "", "texto": "[passa zzz; =mascote_zzz@50] Oi."}],
        }
    )
    assert avisos


def test_apresentador_abre_e_fecha_mas_respeita_a_sua_edicao():
    """No roteiro da IA ele sempre abre e fecha. No que você edita, só entra se sumir do vídeo inteiro."""
    com = {"fundo": "sala", "etiqueta": "", "texto": "[=david@50x1.5.explica] Oi, *gente*."}
    sem = {
        "fundo": "sala",
        "etiqueta": "",
        "texto": "[=mascote_lampada@50x1.4.ideia; fx luz] Ela *ilumina*.",
    }
    r, _ = conserta({"titulo": "T", "cenas": [com, sem]})
    assert r["cenas"][1]["texto"] == (
        "[=david@26x1.2.fala; =mascote_lampada@72x1.15.ideia; fx luz] Ela *ilumina*."
    )
    r, avisos = conserta({"titulo": "T", "cenas": [com, sem]}, seu=True)
    assert r["cenas"][1]["texto"] == sem["texto"] and not avisos
    r, avisos = conserta({"titulo": "T", "cenas": [sem, sem]}, seu=True)
    assert "=david@" in r["cenas"][0]["texto"] and "david" not in r["cenas"][1]["texto"]
    assert len(avisos) == 1 and "Cena 1" in avisos[0]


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
    _ia_falsa(monkeypatch, [_resposta()])
    d = cli.post("/api/roteiros/escrever", json={"tema": "parabolas", "assunto": "O filho que voltou"}).json()
    assert d["roteiro"]["cenas"] and d["roteiro"]["tema"] == "parabolas" and 0 < d["brl"] < 0.05
    assert d["roteiro"]["hashtags"].startswith("#codigodafe")
    assert cli.get("/api/custos").json()["mes_usd"] == pytest.approx(0.0014)


def test_texto_escrito_no_painel_entra_na_conta_do_video(cli, monkeypatch):
    """Escrever custa antes de o vídeo existir: o gasto tem de aparecer no vídeo que nascer dali."""
    _ia_falsa(monkeypatch, [_resposta(), _resposta()])
    d = cli.post("/api/roteiros/escrever", json={"tema": "parabolas"}).json()
    e = cli.post(
        "/api/episodios", json={"visual": "gibi", "roteiro": d["roteiro"], "gastos": d["gastos"]}
    ).json()
    outro = cli.post("/api/roteiros/escrever", json={"tema": "parabolas"}).json()
    cli.patch(f"/api/episodios/{e['id']}", json={"gastos": outro["gastos"]})
    assert cli.get(f"/api/episodios/{e['id']}").json()["gasto"]["usd"] == pytest.approx(0.0028)
    # ninguém puxa para si o gasto que já é de outro vídeo
    b = cli.post("/api/episodios", json={"visual": "gibi", "gastos": d["gastos"]}).json()
    assert cli.get(f"/api/episodios/{b['id']}").json()["gasto"]["usd"] == 0
    with session_scope() as s:
        v = Video(title="Pronto", file_path="a.mp4", meta={"episodio": e["id"]})
        s.add(v)
        s.flush()
        s.add(Expense(kind="imagem", model="m/img", usd=0.04, units=1, episode_id=e["id"], created_at=ANTES))
        vid = v.id
    lista = cli.get("/api/videos").json()
    assert lista[0]["id"] == vid and lista[0]["gasto"]["usd"] == pytest.approx(0.0428)
    assert [i["tipo"] for i in lista[0]["gasto"]["itens"]] == ["imagem", "roteiro"]
    c = cli.get("/api/custos").json()
    assert c["videos"][0]["usd"] == pytest.approx(0.0428) and c["videos_mes"] == 1
    assert {m["modelo"] for m in c["por_modelo"]} >= {"modelo/teste"}


def test_cada_gravacao_paga_so_o_que_for_novo(cli):
    """Duas gravações do mesmo episódio: o que foi pago antes da primeira é dela, o resto é da segunda."""
    agora = datetime.now(timezone.utc)
    with session_scope() as s:
        e = Episode(title="Dois", script={}, options={})
        s.add(e)
        s.flush()
        for h in (5, 2):
            s.add(
                Video(
                    title="v",
                    file_path="a.mp4",
                    meta={"episodio": e.id},
                    created_at=agora - timedelta(hours=h),
                )
            )
        for h, usd in ((6, 0.10), (5.5, 0.01), (3, 0.02), (1, 0.50)):
            s.add(
                Expense(
                    kind="imagem", model="m", usd=usd, episode_id=e.id, created_at=agora - timedelta(hours=h)
                )
            )
    novo, velho = cli.get("/api/videos").json()
    assert velho["gasto"]["usd"] == pytest.approx(0.11) and novo["gasto"]["usd"] == pytest.approx(0.02)


def test_planilha_de_gastos(cli):
    with session_scope() as s:
        s.add(Expense(kind="roteiro", model="m", usd=0.5, units=1, note="=SOMA(A1)"))
    r = cli.get("/api/custos/planilha.csv")
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    linha = r.text.splitlines()[1]
    assert ";0,50000;" in linha and ";'=SOMA(A1);" in linha  # nada do que vem de fora vira fórmula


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
    assert cli.patch(f"/api/episodios/{e['id']}", json={"visual": "3d"}).status_code == 400  # saiu de linha
    cli.patch(f"/api/episodios/{e['id']}", json={"visual": "gibi"})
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
    e = cli.post("/api/episodios", json={"visual": "neon", "tema": r["tema"], "roteiro": r}).json()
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
    assert len(c["dias"]) == 30 and len(c["meses"]) == 6 and len(c["por_visual"]) == 17
    assert d["saldo"]["tem_chave"] is False and c["saldo"]["brl"] is None and c["previsao"]["videos"] > 0
    boneco = {"receita": "h2 castanho/topete", "roupa": "moletom"}
    assert cli.put("/api/personagem", json=boneco).json() == boneco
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


def test_gasto_de_hoje_igual_em_toda_tela(cli):
    """De madrugada em Londres ainda é ontem no Brasil: o dia começa à meia-noite daqui."""
    meia_noite = datetime.now(custos.fuso()).replace(hour=0, minute=0, second=0, microsecond=0)
    utc = meia_noite.astimezone(timezone.utc)
    with session_scope() as s:
        for usd, quando in ((0.5, utc - timedelta(minutes=5)), (0.01, utc + timedelta(seconds=1))):
            s.add(Expense(kind="roteiro", model="m", usd=usd, created_at=quando))
        s.add(Job(kind="canal", status="done", title="Um vídeo", params={}, cost_usd=0.01))
        s.flush()
        assert custos.gasto_desde(s, meia_noite) == custos.gasto_desde(s, utc) == pytest.approx(0.01)
    hoje = round(custos.reais(0.01), 2)
    assert cli.get("/api/inicio").json()["hoje_brl"] == hoje
    assert round(cli.get("/api/custos").json()["hoje_brl"], 2) == hoje
    assert cli.get("/api/jobs").json()[0]["cost_brl"] == round(custos.reais(0.01), 4)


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
    o = {**piloto.PADRAO, "visuais": {"papel": 2, "gibi": 1, "neon": 1, "ia": 0}, "produto_cada": 3}
    usados: list[str] = []
    for _ in range(12):
        usados.insert(0, piloto.escolhe_visual(o, usados))
    assert all(a != b for a, b in zip(usados, usados[1:], strict=False))  # nunca dois iguais seguidos
    assert usados.count("papel") >= 5 and usados.count("gibi") >= 3 and usados.count("neon") >= 3
    assert piloto.escolhe_visual({"visuais": {"papel": 1}}, ["papel"]) == "papel"
    with session_scope() as s:
        s.add(Product(name="E-book", active=True))
        s.flush()
        com = [bool(piloto.cria(s, o, None).product_id) for _ in range(7)]
    assert com == [False, False, True, False, False, True, False]


def test_rodizio_padrao_passa_por_todos_os_visuais_gratis(cli):
    usados: list[str] = []
    for n in range(40):
        usados.insert(0, piloto.escolhe_visual(piloto.PADRAO, usados, TEMAS[n % len(TEMAS)].key))
    assert set(usados) == set(filme.GRATIS)


def test_piloto_reveza_os_formatos(cli):
    o = cli.put(
        "/api/piloto", json={"formatos": ["pixel", "zzz", "variado", "cabecao"], "visuais": {"papel": 1}}
    ).json()["opcoes"]
    assert o["formatos"] == ["variado", "cabecao", "pixel"]
    so = lambda v: {**piloto.opcoes(), "visuais": {v: 1}}  # noqa: E731
    with session_scope() as s:
        vistos = [piloto.cria(s, so("papel"), None).options["formato"] for _ in range(6)]
        # pixel só existe no papel: nos outros visuais ele fica de fora do rodízio
        outros = {piloto.cria(s, so("gibi"), None).options["formato"] for _ in range(4)}
    assert sorted(vistos[:3]) == sorted(o["formatos"]) and vistos[3:] == vistos[:3]
    assert outros == {"variado", "cabecao"}
    assert cli.put("/api/piloto", json={"formatos": []}).json()["opcoes"]["formatos"] == ["variado"]


def test_assunto_quente_tem_a_maior_parte_da_agenda():
    o, usados = {**piloto.PADRAO, "quentes": 75}, []
    for _ in range(40):
        usados.insert(0, "atual" if piloto.vez_de_quente(o, usados) else "familia")
    assert 0.7 <= usados.count("atual") / len(usados) <= 0.8
    assert not any(usados[i] == usados[i + 1] == "familia" for i in range(39))
    assert not piloto.vez_de_quente({**o, "quentes": 0}, []) and piloto.vez_de_quente(
        {**o, "quentes": 100}, ["atual"] * 9
    )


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
    assert all(d["visuais"][k]["gratis"] for k in filme.GRATIS) and not d["visuais"]["ia"]["gratis"]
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


def test_gastos_ao_mesmo_tempo_somam_todos(cli):
    """As imagens de IA são pagas em paralelo: nenhuma pode sumir do custo do trabalho."""
    with session_scope() as s:
        j = Job(kind="canal", title="x")
        s.add(j)
        s.flush()
        jid = j.id
    with ThreadPoolExecutor(6) as tp:
        list(tp.map(lambda _: custos.registra("imagem", "m", 0.01, job_id=jid), range(18)))
    with session_scope() as s:
        assert s.get(Job, jid).cost_usd == pytest.approx(0.18)
        v = Video(title="v", file_path="a.mp4", job_id=jid, meta={})
        s.add(v)
        s.flush()
        assert custos.por_video(s, [v])[v.id]["usd"] == pytest.approx(0.18)
