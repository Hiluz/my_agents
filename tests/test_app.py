import time

import web.app as app_module
from fastapi.testclient import TestClient


def test_run_status_result_flow(monkeypatch):
    # Make the pipeline instant and deterministic.
    async def fake_run_pipeline(topic):
        return "done"

    def fake_collect(root, since_ts):
        return {
            "agents": [{"id": "chen", "name": "חן", "icon": "🔍",
                        "type": "markdown", "content": "x"}],
            "final": {"type": "html", "html": "<p>ok</p>"},
        }

    monkeypatch.setattr(app_module, "run_pipeline", fake_run_pipeline)
    monkeypatch.setattr(app_module, "collect_outputs", fake_collect)

    client = TestClient(app_module.app)

    r = client.post("/api/run", json={"topic": "נושא"})
    assert r.status_code == 200
    job_id = r.json()["jobId"]

    # poll until done (fake pipeline is fast)
    for _ in range(50):
        s = client.get(f"/api/status/{job_id}").json()
        if s["status"] != "running":
            break
        time.sleep(0.05)
    assert s["status"] == "done"

    res = client.get(f"/api/result/{job_id}").json()
    assert res["topic"] == "נושא"
    assert res["final"]["html"] == "<p>ok</p>"


def test_empty_topic_rejected():
    client = TestClient(app_module.app)
    r = client.post("/api/run", json={"topic": "   "})
    assert r.status_code == 422


def test_unknown_job_404():
    client = TestClient(app_module.app)
    assert client.get("/api/status/nope").status_code == 404
    assert client.get("/api/result/nope").status_code == 404
