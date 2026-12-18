"""Resumable E7 runner: one JSON line per generated sample."""
from __future__ import annotations

import json
import zlib
from pathlib import Path

from .client import Client
from .world import build_context


def sample_seed(model: str, world: int, mask: float, tau: float, person: str, k: int) -> int:
    key = f"{model}|{world}|{mask}|{tau}|{person}|{k}".encode()
    return zlib.crc32(key) & 0x7FFFFFFF


def _key(rec: dict) -> tuple:
    return (rec["model"], rec["world"], rec["mask"], rec["tau"], rec["person"], rec["sample"])


def run(client: Client, cfg: dict, out: Path, log=print) -> int:
    """Generate every missing sample for cfg into out (JSONL). Returns the number written."""
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        with out.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    done.add(_key(json.loads(line)))
    total = (len(cfg["models"]) * len(cfg["worlds"]) * len(cfg["masks"]) * len(cfg["taus"])
             * cfg["n_people"] * cfg["samples"])
    written = 0
    with out.open("a", encoding="utf-8") as f:
        for model in cfg["models"]:
            for world in cfg["worlds"]:
                for mask in cfg["masks"]:
                    ctx = build_context(world, mask, cfg["n_people"], cfg["exception_rate"])
                    for tau in cfg["taus"]:
                        for item in ctx.items:
                            prompt = ctx.prompt(item)
                            for k in range(cfg["samples"]):
                                rec = {"model": model, "world": world, "mask": mask, "tau": tau,
                                       "person": item.person, "sample": k}
                                if _key(rec) in done:
                                    continue
                                seed = sample_seed(model, world, mask, tau, item.person, k)
                                reply = client.ask(model, prompt, tau, seed)
                                rec.update(seed=seed, answer=reply.answer, raw=reply.raw,
                                           prompt_tokens=reply.prompt_tokens,
                                           output_tokens=reply.output_tokens,
                                           seconds=round(reply.seconds, 4))
                                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                                written += 1
                                if written % 50 == 0:
                                    f.flush()
                                    log(f"  {len(done) + written}/{total} samples")
    return written
