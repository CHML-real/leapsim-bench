"""Generate E7 samples from local Ollama models (resumable)."""
import argparse
import json
import platform
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from e7.client import OllamaClient  # noqa: E402
from e7.run import run  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=Path("configs/e7.json"))
    ap.add_argument("--models", nargs="+", help="override the model list in the config")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--out", type=Path, default=Path("results/e7"))
    args = ap.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    if args.models:
        cfg["models"] = args.models
    client = OllamaClient(args.host)
    try:
        available = client.models()
    except OSError as exc:
        ap.error(f"cannot reach Ollama at {args.host}: {exc}. Start it with `ollama serve`.")
    missing = [m for m in cfg["models"] if m not in available and f"{m}:latest" not in available]
    if missing:
        ap.error(f"models not pulled: {', '.join(missing)}. Run `ollama pull <model>` first.")

    meta_path = args.out / "run_meta.json"
    if meta_path.exists():
        old = json.loads(meta_path.read_text(encoding="utf-8"))["config"]
        if {k: v for k, v in old.items() if k != "models"} != {k: v for k, v in cfg.items() if k != "models"}:
            ap.error(f"{meta_path} was made with a different config. Use a new --out directory.")
        cfg["models"] = list(dict.fromkeys(old["models"] + cfg["models"]))
    with urllib.request.urlopen(args.host.rstrip("/") + "/api/version", timeout=30) as r:
        ollama_version = json.loads(r.read().decode()).get("version")
    with urllib.request.urlopen(args.host.rstrip("/") + "/api/tags", timeout=30) as r:
        tags = {m["name"]: m.get("digest") for m in json.loads(r.read().decode()).get("models", [])}
    meta = {"config": cfg, "ollama_version": ollama_version,
            "model_digests": {m: tags.get(m) or tags.get(f"{m}:latest") for m in cfg["models"]},
            "python": platform.python_version(), "machine": platform.machine(),
            "platform": platform.platform(), "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    args.out.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    print(f"models {cfg['models']}, Ollama {ollama_version}")
    t0 = time.monotonic()
    n = run(client, {**cfg, "models": args.models or cfg["models"]}, args.out / "samples.jsonl")
    print(f"wrote {n} samples in {time.monotonic() - t0:.0f} s -> {args.out / 'samples.jsonl'}")


if __name__ == "__main__":
    main()
