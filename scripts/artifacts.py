"""Read, validate, and write benchmark artifacts."""
from __future__ import annotations

import argparse
import json
import math
import platform
import re
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"
SCHEMA_VERSION = 3
PROVENANCE_KEYS = ("versions", "commits", "python", "machine")


def positive_int(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a positive integer") from exc
    if value < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return value


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def load_sweep(path: Path) -> tuple[range, dict[str, dict]]:
    data = read_json(path)
    if not isinstance(data, dict) or type(data.get("seeds")) is not int or data["seeds"] < 1:
        raise ValueError(f"{path}: seeds must be a positive integer")
    if not isinstance(data.get("configs"), list) or not data["configs"]:
        raise ValueError(f"{path}: configs must be a nonempty list")
    configs = {}
    for item in data["configs"]:
        name = item.get("name") if isinstance(item, dict) else None
        if (not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name)
                or name.lower() == "claims_matrix"):
            raise ValueError(f"{path}: invalid configuration name {name!r}")
        if name.lower() in (key.lower() for key in configs):
            raise ValueError(f"{path}: duplicate configuration name {name!r}")
        if not isinstance(item.get("world_kw"), dict):
            raise ValueError(f"{path}: {name}: world_kw must be an object")
        configs[name] = item["world_kw"]
    return range(data["seeds"]), configs


def lock_pins() -> tuple[dict[str, str], dict[str, str]]:
    versions = {}
    commits = {}
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if " @ git+" in line:
            name, url = line.split(" @ ", 1)
            commits[name] = url.rsplit("@", 1)[1]
        else:
            name, version = line.split("==", 1)
            versions[name] = version
    return versions, commits


def provenance() -> dict[str, Any]:
    pinned_versions, pinned_commits = lock_pins()
    versions = {}
    commits = {}
    for name in sorted(pinned_versions.keys() | pinned_commits.keys()):
        try:
            package = distribution(name)
        except PackageNotFoundError as exc:
            raise ValueError(f"{name} is missing. Install requirements.txt in a fresh environment.") from exc
        versions[name] = package.version
        if name in pinned_commits:
            direct_url = json.loads(package.read_text("direct_url.json") or "{}")
            commits[name] = direct_url.get("vcs_info", {}).get("commit_id")
            expected, actual = pinned_commits[name], commits[name]
        else:
            expected, actual = pinned_versions[name], versions[name]
        if actual != expected:
            raise ValueError(f"{name}: expected {expected}, found {actual}. Install requirements.txt in a fresh environment.")
    return {"versions": versions, "commits": commits, "python": platform.python_version(), "machine": platform.machine()}


def run_config(seeds: range, world_kw: dict | None, experiment: str, origin: dict) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "experiment": experiment,
        "seeds": list(seeds),
        "world_kw": world_kw or {},
        **origin,
    }


def read_result(path: Path, expected: dict | None = None) -> dict:
    data = read_json(path)
    config = data.get("config") if isinstance(data, dict) else None
    if (not isinstance(config, dict) or type(config.get("schema_version")) is not int
            or config["schema_version"] != SCHEMA_VERSION):
        raise ValueError(f"{path}: missing or outdated metadata. Regenerate this result.")
    seeds = config.get("seeds")
    if not isinstance(seeds, list) or not seeds or any(type(seed) is not int for seed in seeds):
        raise ValueError(f"{path}: invalid seeds metadata. Regenerate this result.")
    for key, value in (expected or {}).items():
        if config.get(key) != value:
            raise ValueError(f"{path}: {key} does not match the requested run. Regenerate this result.")
    runtime = config.get("runtime_seconds")
    if type(runtime) not in (int, float) or not math.isfinite(runtime) or runtime <= 0:
        raise ValueError(f"{path}: invalid runtime_seconds. Regenerate this result.")
    return data


def result_provenance(config: dict, path: Path) -> dict:
    pinned_versions, pinned_commits = lock_pins()
    versions = config.get("versions")
    if (not isinstance(versions, dict) or versions.keys() != pinned_versions.keys() | pinned_commits.keys()
            or any(versions[name] != version for name, version in pinned_versions.items())
            or any(not isinstance(v, str) or not v for v in versions.values())
            or config.get("commits") != pinned_commits):
        raise ValueError(f"{path}: package provenance does not match requirements.txt. Regenerate this result.")
    if any(not isinstance(config.get(key), str) or not config[key] for key in ("python", "machine")):
        raise ValueError(f"{path}: missing Python or machine metadata. Regenerate this result.")
    return {key: config[key] for key in PROVENANCE_KEYS}


def claim_status(data: dict, path: Path) -> dict[str, bool | None]:
    claims = data.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError(f"{path}: missing claims. Regenerate this result.")
    status = {}
    for claim in claims:
        if (not isinstance(claim, dict) or not isinstance(claim.get("id"), str) or claim["id"] in status
                or "passed" not in claim or type(claim["passed"]) not in (bool, type(None))):
            raise ValueError(f"{path}: invalid claim entry. Regenerate this result.")
        status[claim["id"]] = claim["passed"]
    return status


def json_value(value: Any) -> Any:
    """Map undefined statistics to JSON null."""
    if isinstance(value, dict):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_text(path: Path, contents: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False)
    temporary = Path(file.name)
    try:
        with file:
            file.write(contents)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    print("saved", path)


def write_json(path: Path, data: Any) -> None:
    write_text(path, json.dumps(json_value(data), indent=1, allow_nan=False) + "\n")
