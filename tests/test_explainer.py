from types import SimpleNamespace
from app.ai import explainer

message = SimpleNamespace(content="hehe")
choice = SimpleNamespace(message=message)
fake_response= SimpleNamespace(choices=[choice])                                           


def fake_create(**kwargs):
    print(kwargs)
    return fake_response

completions = SimpleNamespace(create=fake_create)
chat = SimpleNamespace(completions=completions)
fake_client = SimpleNamespace(chat=chat)

def fake_openai(**kwargs):
    return fake_client

def test_explain_returns_reply(monkeypatch):
    monkeypatch.setattr(explainer, "OpenAI", fake_openai)
    result={"url": "https://example.com", "status":"http_error",
            "status_code":500, "error": None}

    answer = explainer.explain(result)

    assert answer == "hehe"