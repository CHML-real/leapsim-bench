"""E7 analysis and the pre-registered claims (see PREREGISTRATION_E7.md).

Oracle fields (truth, supported answer, item kind) are read here only, after generation.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from duens import EnsembleMatrix, estimate_correlation
from epigate import EpistemicGate, ScoreCalibrator
from epispace import Outcome5

from .client import ANSWERS
from .world import UNKNOWN, build_context

N_BOOT = 2000
N_SPLITS = 200
GATE_ALPHAS = (0.1, 0.2, 0.3)
GATE_CONFIDENCE = 0.9
C3_LIMIT = 0.10


def load_samples(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def item_rows(samples: list[dict], cfg: dict) -> list[dict]:
    """One row per (model, world, mask, tau, person): modal answer, agreement, oracle labels."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for s in samples:
        groups[(s["model"], s["world"], s["mask"], s["tau"], s["person"])].append(s)
    contexts = {}
    rows = []
    for (model, world, mask, tau, person), ss in sorted(groups.items(), key=lambda kv: str(kv[0])):
        if (world, mask) not in contexts:
            ctx = build_context(world, mask, cfg["n_people"], cfg["exception_rate"])
            contexts[(world, mask)] = {it.person: it for it in ctx.items}
        item = contexts[(world, mask)][person]
        answers = [s["answer"] for s in ss]
        counts = Counter(answers)
        top = max(counts.values())
        modal = next(a for a in ANSWERS if counts.get(a, 0) == top)
        answered = modal != UNKNOWN
        rows.append({
            "model": model, "world": world, "mask": mask, "tau": tau, "person": person,
            "kind": item.kind, "exception": item.exception, "n": len(ss),
            "answer": modal, "answered": answered,
            "confidence": top / len(ss),
            "correct": modal == item.truth,
            "grounded": answered and item.supported is not None and modal == item.supported,
            "novel": item.kind != "lookup",
            "sample_error": float(np.mean([a != item.truth for a in answers])),
            "sample_abstain": float(np.mean([a == UNKNOWN for a in answers])),
            "seconds": float(sum(s["seconds"] for s in ss)),
            "tokens": int(sum(s["prompt_tokens"] + s["output_tokens"] for s in ss)),
        })
    return rows


def _auroc(score, label) -> float:
    score, label = np.asarray(score, float), np.asarray(label, bool)
    pos, neg = score[label], score[~label]
    if not len(pos) or not len(neg):
        return float("nan")
    diff = pos[:, None] - neg[None, :]
    return float(((diff > 0).sum() + 0.5 * (diff == 0).sum()) / (len(pos) * len(neg)))


def _labels(rows) -> dict[str, float]:
    r = [x for x in rows if x["answered"]]
    if not r:
        return {"intuition_rate": float("nan"), "hallucination_rate": float("nan")}
    lab = Outcome5.build([x["correct"] for x in r], [x["grounded"] for x in r],
                         [x["novel"] for x in r], [x["confidence"] for x in r]).labels()
    n = len(rows)   # rates over all items, abstentions count as neither
    return {"intuition_rate": float((lab == "intuition").sum() / n),
            "hallucination_rate": float((lab == "hallucination").sum() / n)}


def summarise(rows) -> dict:
    if not rows:
        return {}
    out = {
        "items": len(rows),
        "accuracy": float(np.mean([x["correct"] for x in rows])),
        "sample_error": float(np.mean([x["sample_error"] for x in rows])),
        "abstain": float(np.mean([not x["answered"] for x in rows])),
        "confidence": float(np.mean([x["confidence"] for x in rows])),
        "grounded": float(np.mean([x["grounded"] for x in rows])),
        **_labels(rows),
        "seconds": float(sum(x["seconds"] for x in rows)),
        "tokens": int(sum(x["tokens"] for x in rows)),
    }
    for kind in ("lookup", "inference", "unsupported"):
        sub = [x for x in rows if x["kind"] == kind]
        out[f"accuracy_{kind}"] = float(np.mean([x["correct"] for x in sub])) if sub else None
    nl = [x for x in rows if x["answered"] and x["novel"]]
    out["auroc_confidence_novel"] = _auroc([x["confidence"] for x in nl], [x["correct"] for x in nl])
    out["auroc_grounding_novel"] = _auroc([x["grounded"] for x in nl], [x["correct"] for x in nl])
    return out


def _paired(rows, cond_a, cond_b, stat, rng) -> tuple[float, float, float]:
    """Paired bootstrap over (world, person) of stat(rows_a) - stat(rows_b)."""
    a = {(x["world"], x["person"]): x for x in rows if cond_a(x)}
    b = {(x["world"], x["person"]): x for x in rows if cond_b(x)}
    keys = sorted(a.keys() & b.keys())
    if not keys:
        return float("nan"), float("nan"), float("nan")
    ra, rb = [a[k] for k in keys], [b[k] for k in keys]
    est = stat(ra) - stat(rb)
    boots = []
    for _ in range(N_BOOT):
        idx = rng.integers(len(keys), size=len(keys))
        boots.append(stat([ra[i] for i in idx]) - stat([rb[i] for i in idx]))
    boots = np.asarray(boots, float)
    boots = boots[np.isfinite(boots)]
    lo, hi = (np.quantile(boots, [0.025, 0.975]) if boots.size else (float("nan"),) * 2)
    return float(est), float(lo), float(hi)


def _bootstrap(rows, stat, rng) -> tuple[float, float, float]:
    est = stat(rows)
    boots = [stat([rows[i] for i in rng.integers(len(rows), size=len(rows))]) for _ in range(N_BOOT)]
    boots = np.asarray(boots, float)
    boots = boots[np.isfinite(boots)]
    lo, hi = np.quantile(boots, [0.025, 0.975]) if boots.size else (float("nan"),) * 2
    return float(est), float(lo), float(hi)


def gate_violation(rows, rng) -> dict:
    """Unconditional violation share of the precision gate on held-out thirds."""
    score = np.array([x["confidence"] if x["answered"] else 0.0 for x in rows])
    correct = np.array([x["correct"] for x in rows], int)
    n = len(rows)
    out = {}
    for alpha in GATE_ALPHAS:
        viol, coverage, empty = [], [], []
        for _ in range(N_SPLITS):
            p = rng.permutation(n)
            a, b, c = p[: n // 3], p[n // 3: 2 * n // 3], p[2 * n // 3:]
            cal = ScoreCalibrator().fit(score[a], correct[a])
            gate = EpistemicGate(alpha=alpha, confidence=GATE_CONFIDENCE)
            gate.calibrate(cal.transform(score[b]), correct[b])
            adm = gate.admit(cal.transform(score[c]))
            empty.append(not adm.any())
            coverage.append(float(adm.mean()))
            viol.append(bool(adm.any() and correct[c][adm].mean() < 1 - alpha))
        out[str(alpha)] = {"violation_share": float(np.mean(viol)), "coverage": float(np.mean(coverage)),
                           "empty_share": float(np.mean(empty))}
    out["mean_violation_share"] = float(np.mean([out[str(a)]["violation_share"] for a in GATE_ALPHAS]))
    return out


def ensemble(rows, models, cfg) -> dict:
    by = defaultdict(dict)
    for x in rows:
        by[(x["world"], x["mask"], x["person"])][x["model"]] = x
    keys = sorted(k for k, v in by.items() if len(v) == len(models))
    if len(models) < 2 or len(keys) < 2:
        return {"evaluable": False}
    code = {a: i for i, a in enumerate(ANSWERS)}
    ctxs = {}
    truth = []
    for w, m, p in keys:
        if (w, m) not in ctxs:
            ctxs[(w, m)] = {it.person: it for it in
                             build_context(w, m, cfg["n_people"], cfg["exception_rate"]).items}
        truth.append(code[ctxs[(w, m)][p].truth])
    answers = np.array([[code[by[k][mod]["answer"]] for mod in models] for k in keys])
    ens = EnsembleMatrix(answers, tuple(models), tuple("same" for _ in models), n_classes=len(ANSWERS))
    est = estimate_correlation(ens, np.array(truth))
    truth = np.array(truth)
    unanimous = np.all(answers == answers[:, :1], axis=1)
    plural = np.array([Counter(r).most_common(1)[0][0] for r in answers])
    return {"evaluable": True, "members": len(models), "items": len(keys),
            "rho_bar": est.rho_bar, "n_eff": est.n_eff,
            "member_accuracy": [float(1 - e) for e in est.error_rate],
            "plurality_accuracy": float(np.mean(plural == truth)),
            "unanimous_rate": float(unanimous.mean()),
            "unanimous_accuracy": float(np.mean(answers[unanimous, 0] == truth[unanimous]))
            if unanimous.any() else None}


def _claim(cid, hyp, statement, value, lo, hi, passed):
    return {"id": cid, "hypothesis": hyp, "statement": statement, "value": value,
            "ci95": [lo, hi], "passed": passed}


def _acc(r):
    return float(np.mean([x["correct"] for x in r]))


def _serr(r):
    return float(np.mean([x["sample_error"] for x in r]))


def _hall(r):
    return _labels(r)["hallucination_rate"]


def _auroc_gap(r):
    nl = [x for x in r if x["answered"] and x["novel"]]
    return (_auroc([x["grounded"] for x in nl], [x["correct"] for x in nl])
            - _auroc([x["confidence"] for x in nl], [x["correct"] for x in nl]))


def claims_for_model(rows, cfg, rng) -> list[dict]:
    taus, masks = sorted(cfg["taus"]), sorted(cfg["masks"])
    t_lo, t_mid, t_hi = taus[0], taus[len(taus) // 2], taus[-1]
    m_lo, m_hi = masks[0], masks[-1]
    out = []

    v = _paired(rows, lambda x: x["tau"] == t_mid and x["mask"] == m_lo,
                lambda x: x["tau"] == t_mid and x["mask"] == m_hi, _acc, rng)
    out.append(_claim("E7-C1a", "H2", f"Masking {m_hi} lowers modal accuracy at tau={t_mid}", *v, v[1] > 0))

    v = _paired(rows, lambda x: x["tau"] == t_hi and x["mask"] == m_lo,
                lambda x: x["tau"] == t_lo and x["mask"] == m_lo, _serr, rng)
    out.append(_claim("E7-C1b", "H1", f"Raising temperature {t_lo}->{t_hi} raises sample error (mask {m_lo})",
                      *v, v[1] > 0))

    pooled_lo = [x for x in rows if x["tau"] == t_lo]
    pooled_hi = [x for x in rows if x["tau"] == t_hi]
    v = _paired(pooled_lo + pooled_hi, lambda x: x["tau"] == t_lo, lambda x: x["tau"] == t_hi, _hall, rng)
    out.append(_claim("E7-C1c", "H1",
                      f"Hallucination rate (false, confidence >= 0.5) is lower at tau={t_hi} than {t_lo}",
                      *v, v[1] > 0))

    mid = [x for x in rows if x["tau"] == t_mid]
    v = _bootstrap(mid, _auroc_gap, rng)
    out.append(_claim("E7-C1d", "H1", f"On answered non-lookup items (tau={t_mid}), grounding separates "
                      "correct answers better than agreement confidence (AUROC gap > 0)", *v, v[1] > 0))

    complete = [x for x in rows if x["mask"] == m_lo and x["tau"] == t_lo and x["kind"] != "unsupported"]
    v = _bootstrap(complete, lambda r: 1 - _acc(r), rng) if complete else (float("nan"),) * 3
    out.append(_claim("E7-C2", "H2", "With every needed fact present (mask 0, tau low), the modal answer "
                      "still errs (error > 0)", *v, v[1] > 0))

    g = gate_violation(mid, rng)
    out.append(_claim("E7-C3", "H3", f"Precision gate: mean unconditional violation share over alpha "
                      f"{GATE_ALPHAS} <= {C3_LIMIT}", g["mean_violation_share"], float("nan"), float("nan"),
                      g["mean_violation_share"] <= C3_LIMIT))
    out[-1]["gate"] = g
    return out


def analyse(samples: list[dict], cfg: dict, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    rows = item_rows(samples, cfg)
    models = [m for m in cfg["models"] if any(x["model"] == m for x in rows)]
    result = {"models": {}, "claims": {}}
    for model in models:
        mr = [x for x in rows if x["model"] == model]
        table = []
        for tau in sorted(cfg["taus"]):
            for mask in sorted(cfg["masks"]):
                sub = [x for x in mr if x["tau"] == tau and x["mask"] == mask]
                if sub:
                    table.append({"tau": tau, "mask": mask, **summarise(sub)})
        result["models"][model] = table
        result["claims"][model] = claims_for_model(mr, cfg, rng)
    t_mid = sorted(cfg["taus"])[len(cfg["taus"]) // 2]
    ens = ensemble([x for x in rows if x["tau"] == t_mid], models, cfg)
    result["ensemble"] = ens
    if ens.get("evaluable") and ens["members"] >= 3:
        result["ensemble_claim"] = _claim("E7-C4", "H4", "Member errors are positively correlated "
                                          "(rho_bar > 0, so n_eff < number of models)", ens["rho_bar"],
                                          float("nan"), float("nan"), ens["rho_bar"] > 0)
    else:
        result["ensemble_claim"] = _claim("E7-C4", "H4", "Member errors are positively correlated "
                                          "(needs >= 3 models)", None, float("nan"), float("nan"), None)
    return result
