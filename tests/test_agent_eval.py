import json

from agent_eval import buyer, config, files, judge, sender


class FakeWebSocket:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.sent = []

    def send(self, text):
        self.sent.append(json.loads(text))

    def recv(self, timeout=None):
        return json.dumps(next(self.responses))


def test_buyer_uses_one_session_and_records_errors():
    ws = FakeWebSocket([{"answer": "459k"}, {"error": "failed"}])

    result = buyer.chat(ws, ["price?", "stock?"], "session")

    assert [r["answer"] for r in result] == ["459k", "ERROR: failed"]
    assert {m["session_id"] for m in ws.sent} == {"session"}


def test_failed_evaluation_is_an_error_not_a_score(monkeypatch):
    def explode(*_):
        raise TimeoutError("model did not respond")

    monkeypatch.setattr(judge, "score", explode)

    report = judge.evaluate([{"question": "a", "answer": "b"}])

    assert report[0]["error"] == "model did not respond"
    assert "scores" not in report[0]


def test_second_turn_is_scored_with_history(monkeypatch):
    seen = []
    monkeypatch.setattr(judge, "score", lambda q, a, h: seen.append(h) or {})

    judge.evaluate([{"question": "a", "answer": "b"}, {"question": "c", "answer": "d"}])

    assert seen == ["", "Customer: a\nAssistant: b\n"]


def test_webhook_request_carries_the_secret():
    request = sender.build_request([{"question": "a"}], "abc")

    assert request.get_header("X-webhook-secret") == "abc"
    assert json.loads(request.data) == {"results": [{"question": "a"}]}


def test_golden_examples_are_complete():
    for e in files.read_json(config.GOLDEN_FILE):
        assert e["criterion"] in judge.Scores.model_fields
        assert e["expected"] in ("pass", "fail", "unknown")
