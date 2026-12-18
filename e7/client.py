"""Ollama chat client (standard library only) and a deterministic stand-in for tests."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from .world import CITIES, UNKNOWN

ANSWERS = (*CITIES, UNKNOWN)
SCHEMA = {"type": "object", "properties": {"answer": {"type": "string", "enum": list(ANSWERS)}},
          "required": ["answer"]}
FORCED_SCHEMA = {"type": "object", "properties": {"answer": {"type": "string", "enum": list(CITIES)}},
                 "required": ["answer"]}


@dataclass(frozen=True)
class Reply:
    answer: str
    raw: str
    prompt_tokens: int
    output_tokens: int
    seconds: float


class Client(Protocol):
    def ask(self, model: str, prompt: str, temperature: float, seed: int,
            allow_unknown: bool = True) -> Reply: ...


class OllamaClient:
    """POST /api/chat with a JSON schema that restricts the answer to the option set."""

    def __init__(self, host: str = "http://127.0.0.1:11434", timeout: float = 300.0,
                 num_ctx: int = 4096, retries: int = 3):
        self.host, self.timeout, self.num_ctx, self.retries = host.rstrip("/"), timeout, num_ctx, retries

    def _post(self, path: str, body: dict) -> dict:
        req = urllib.request.Request(self.host + path, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read().decode())

    def models(self) -> list[str]:
        req = urllib.request.Request(self.host + "/api/tags")
        with urllib.request.urlopen(req, timeout=30) as r:
            return [m["name"] for m in json.loads(r.read().decode()).get("models", [])]

    def ask(self, model: str, prompt: str, temperature: float, seed: int,
            allow_unknown: bool = True) -> Reply:
        body = {"model": model, "stream": False, "format": SCHEMA if allow_unknown else FORCED_SCHEMA,
                "keep_alive": "30m",
                "messages": [{"role": "user", "content": prompt}],
                "options": {"temperature": temperature, "seed": seed, "num_predict": 24,
                            "num_ctx": self.num_ctx}}
        last: Exception | None = None
        for attempt in range(self.retries):
            try:
                t0 = time.monotonic()
                out = self._post("/api/chat", body)
                seconds = time.monotonic() - t0
                raw = out.get("message", {}).get("content", "")
                return Reply(parse_answer(raw), raw, int(out.get("prompt_eval_count", 0)),
                             int(out.get("eval_count", 0)), seconds)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                last = exc
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"Ollama request failed after {self.retries} attempts: {last}")


def parse_answer(raw: str) -> str:
    """Map a reply to one of the options; anything unreadable counts as unknown."""
    try:
        value = json.loads(raw).get("answer", "")
    except (json.JSONDecodeError, AttributeError):
        value = raw
    value = str(value).strip().strip('."').lower()
    for option in ANSWERS:
        if value == option.lower():
            return option
    return UNKNOWN


class FakeClient:
    """Answers from the prompt text like a careful reader that sometimes guesses.

    Used only by the tests: it reads the facts, follows membership chains, and guesses
    at random (more often at higher temperature) when the prompt does not settle it.
    """

    def __init__(self, slip: float = 0.1):
        self.slip = slip

    def ask(self, model: str, prompt: str, temperature: float, seed: int,
            allow_unknown: bool = True) -> Reply:
        import re

        import numpy as np

        rng = np.random.default_rng(seed)
        person = re.search(r"Question: In which city does (.+?) live\?", prompt).group(1)
        lives = dict(re.findall(r"- (.+?) lives in (.+?)\.", prompt))
        member = dict(re.findall(r"- (.+?) is a member of the (\w+) guild\.", prompt))
        base = {g: c for g, c in re.findall(r"- The (\w+) guild is based in (.+?)\.", prompt)}
        if person in lives:
            answer = lives[person]
        elif person in member:
            answer = base[member[person]] if not allow_unknown or rng.random() < 0.5 else UNKNOWN
        else:
            answer = UNKNOWN if allow_unknown else str(rng.choice(CITIES))
        if rng.random() < self.slip * temperature:
            answer = str(rng.choice(ANSWERS if allow_unknown else CITIES))
        raw = json.dumps({"answer": answer})
        return Reply(answer, raw, len(prompt) // 4, 8, 0.0)
