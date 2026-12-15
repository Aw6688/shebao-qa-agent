import json
import uuid
from pathlib import Path
import pytest
import requests

URL = "http://127.0.0.1:8020/chat"
EVAL_FILE = Path(__file__).parent / "eval_set.jsonl"


def load_eval():
    with open(EVAL_FILE, encoding="utf-8") as f:
        arr = []
        for line in f:
            if line.strip():
                lines = json.loads(line)
                arr.append((lines["question"], lines["keywords"]))
        return arr
            


def ask(question):
    # 每题独立 session_id：HISTORIES 按会话分桶，全新会话零历史污染
    resp = requests.post(
        URL,
        json={"question": question, "session_id": str(uuid.uuid4())},
        timeout=300,
    )
    resp.raise_for_status()
    tokens = []
    for line in resp.text.splitlines():
        if line.startswith("data: "):
            tokens.append(json.loads(line[6:])["token"])
    return "".join(tokens)


@pytest.mark.parametrize("question, keywords", load_eval())
def test_shebao(question, keywords):
    answer = ask(question)
    missing = [w for w in keywords if w not in answer]
    assert not missing, f"问题:{question} 缺:{missing} | 答案:{answer[:200]}"
