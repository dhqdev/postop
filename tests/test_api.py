from fastapi.testclient import TestClient

from app.main import app


def client():
    c = TestClient(app, base_url="https://testserver")
    c.__enter__()
    return c


def login(c):
    r = c.post("/api/login", json={"username": "tester", "password": "s3nha-forte"})
    assert r.status_code == 200
    return c


def test_health_and_auth_required():
    c = client()
    assert c.get("/api/health").json()["ok"]
    assert c.get("/api/jobs").status_code == 401
    assert c.post("/api/login", json={"username": "tester", "password": "errada"}).status_code == 401


def test_settings_flow_keeps_secret_when_blank():
    c = login(client())
    r = c.put(
        "/api/settings",
        json={"values": {"openrouter_api_key": "sk-or-abcdefghijkl", "channel_handle": "um"}},
    )
    assert r.status_code == 200
    r = c.put("/api/settings", json={"values": {"openrouter_api_key": "", "channel_handle": "codigodafe"}})
    fields = {f["key"]: f for f in r.json()["fields"]}
    assert fields["openrouter_api_key"]["is_set"]
    assert fields["channel_handle"]["value"] == "codigodafe"
    assert r.json()["tiktok"]["redirect_uri"] == "https://postop.example.com/api/tiktok/callback"


def test_old_generators_are_out_of_the_api():
    c = login(client())
    for path in ("jobs/youtube", "jobs/prompt3d", "jobs/anim2d", "youtube/preview"):
        assert c.post(f"/api/{path}", json={"prompt": "abc"}).status_code in (404, 405), path


def test_list_and_cancel_jobs():
    from app.db import Job, init_db, session_scope

    init_db()
    c = login(client())
    with session_scope() as s:
        j = Job(kind="canal", title="vídeo", params={})
        s.add(j)
        s.flush()
        jid = j.id
    assert jid in [x["id"] for x in c.get("/api/jobs").json()]
    assert c.post(f"/api/jobs/{jid}/cancel").json()["status"] == "canceled"
    assert c.get("/api/stats").json()["jobs"]


def test_tiktok_connect_requires_client_key():
    c = login(client())
    r = c.get("/api/tiktok/connect", follow_redirects=False)
    assert r.status_code == 302 and "/#/tiktok?erro=" in r.headers["location"]
    c.put("/api/settings", json={"values": {"tiktok_client_key": "abc", "tiktok_client_secret": "xyz"}})
    r = c.get("/api/tiktok/connect", follow_redirects=False)
    loc = r.headers["location"]
    assert loc.startswith("https://www.tiktok.com/v2/auth/authorize/")
    assert "video.publish" in loc and "client_key=abc" in loc


def test_tiktok_callback_rejects_bad_state():
    c = login(client())
    r = c.get("/api/tiktok/callback?code=x&state=y", follow_redirects=False)
    assert r.status_code == 302 and "/#/tiktok?erro=" in r.headers["location"]


def test_media_path_traversal_blocked():
    c = login(client())
    assert c.get("/media/../test.db").status_code == 404


def test_public_pages():
    c = client()
    assert c.get("/termos").status_code == 200
    assert c.get("/privacidade").status_code == 200
    assert "PostOp" in c.get("/").text


def test_settings_have_the_models_of_each_step():
    c = login(client())
    keys = {f["key"] for f in c.get("/api/settings").json()["fields"]}
    assert {"text_model", "text_fallback_model", "image_model", "video_model"} <= keys


def test_index_uses_versioned_assets():
    html = client().get("/").text
    assert "/static/js/base.js?v=" in html and "/static/js/liga.js?v=" in html and "{{v}}" not in html


def test_index_has_logo_and_icons():
    c = client()
    html = c.get("/").text
    assert "/static/logo.svg?v=" in html and "/static/favicon.svg?v=" in html and "apple-touch-icon" in html
    for name in ("logo.svg", "favicon.svg", "favicon-32.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png",
                 "manifest.webmanifest"):  # fmt: skip
        assert c.get(f"/static/{name}").status_code == 200, name


def test_post_options_follow_tiktok_rules():
    from app import settings_store as st
    from app.db import Video, init_db, session_scope

    init_db()
    c = login(client())
    with session_scope() as s:
        v = Video(kind="anim2d", title="t", caption="c", file_path="x/v.mp4")
        s.add(v)
        s.flush()
        vid = v.id
    st.set_many({"tiktok_access_token": "tok"})
    try:
        r = c.post(
            f"/api/videos/{vid}/tiktok",
            json={"mode": "direct", "privacy": "SELF_ONLY", "brand_content": True},
        )
        assert r.status_code == 400 and "Só eu" in r.json()["detail"]
        assert c.post(f"/api/videos/{vid}/tiktok", json={"privacy": "TODO_MUNDO"}).status_code == 422
        j = c.post(
            f"/api/videos/{vid}/tiktok",
            json={
                "mode": "direct",
                "privacy": "PUBLIC_TO_EVERYONE",
                "brand_organic": True,
                "disable_comment": True,
            },
        ).json()
        assert j["kind"] == "tiktok_post" and j["params"]["video_id"] == vid
        assert j["params"]["brand_organic"] is True and j["params"]["brand_content"] is False
        assert j["params"]["disable_comment"] is True and j["params"]["privacy"] == "PUBLIC_TO_EVERYONE"
    finally:
        st.set_many({"tiktok_access_token": ""})
