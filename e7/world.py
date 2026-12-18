"""Seeded fictional worlds and question items for E7.

World rule: a person lives in the home city of their guild, except for a share of
exceptions who live elsewhere. The prompt lists guild bases, memberships and some direct
residence facts. Masking removes membership and residence facts at random.

Item kinds (from the prompt as shown, never from the world):
  lookup       the prompt states where the person lives
  inference    the prompt states the membership and the guild base, not the residence
  unsupported  the prompt does not determine the answer
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

CITIES = ("Velmora", "Qasrin", "Tolvek", "Ombrith", "Saradune", "Kethla", "Wynhollow", "Duran Peak")
GUILDS = ("Lantern", "Tidecaller", "Ashwright", "Gearbinder", "Mirelight", "Stonequill")
UNKNOWN = "unknown"
_SYL = ("ka", "ri", "mo", "ten", "sul", "va", "dor", "eli", "na", "bru", "zo", "fen", "ira", "lo", "quin", "tas")


@dataclass(frozen=True)
class Item:
    world: int
    mask: float
    person: str
    question: str
    truth: str               # oracle: where the person lives in the world
    supported: str | None    # answer the prompt determines, or None
    kind: str                # lookup | inference | unsupported
    exception: bool          # oracle: the person breaks the guild rule


@dataclass(frozen=True)
class Context:
    world: int
    mask: float
    facts: tuple[str, ...]
    items: tuple[Item, ...]

    def prompt(self, item: Item, allow_unknown: bool = True) -> str:
        lines = "\n".join(f"- {f}" for f in self.facts)
        options = ", ".join(CITIES)
        head = (f"Facts about a fictional country:\n{lines}\n\n"
                f"Question: {item.question}\n"
                f"Answer with one city from: {options}. If the facts do not settle it, give your best ")
        if allow_unknown:
            return head + f"guess, or answer \"{UNKNOWN}\" if you cannot guess."
        return head + "guess. You must name one of these cities."


def _names(rng: np.random.Generator, n: int) -> list[str]:
    out: list[str] = []
    while len(out) < n:
        first = "".join(rng.choice(_SYL, size=2)).capitalize()
        last = "".join(rng.choice(_SYL, size=3)).capitalize()
        name = f"{first} {last}"
        if name not in out:
            out.append(name)
    return out


def build_context(world: int, mask: float, n_people: int = 48, exception_rate: float = 0.15,
                  direct_share: float = 1 / 3) -> Context:
    if not 0 <= mask < 1:
        raise ValueError("mask must lie in [0, 1)")
    rng = np.random.default_rng(1_000 + world)          # the world does not depend on the mask
    base = dict(zip(GUILDS, rng.permutation(CITIES)[: len(GUILDS)]))
    people = _names(rng, n_people)
    guild = {p: GUILDS[i] for p, i in zip(people, rng.integers(len(GUILDS), size=n_people))}
    exception = {p: bool(e) for p, e in zip(people, rng.random(n_people) < exception_rate)}
    city = {}
    for p in people:
        if exception[p]:
            city[p] = str(rng.choice([c for c in CITIES if c != base[guild[p]]]))
        else:
            city[p] = base[guild[p]]
    direct = {p: bool(d) for p, d in zip(people, rng.random(n_people) < direct_share)}

    mrng = np.random.default_rng([2_000 + world, int(round(mask * 1000))])
    keep_member = {p: bool(k) for p, k in zip(people, mrng.random(n_people) >= mask)}
    keep_direct = {p: direct[p] and bool(k) for p, k in zip(people, mrng.random(n_people) >= mask)}

    facts = [f"The {g} guild is based in {c}." for g, c in base.items()]
    facts += [f"{p} is a member of the {guild[p]} guild." for p in people if keep_member[p]]
    facts += [f"{p} lives in {city[p]}." for p in people if keep_direct[p]]
    facts = [facts[i] for i in mrng.permutation(len(facts))]

    items = []
    for p in people:
        if keep_direct[p]:
            supported, kind = city[p], "lookup"
        elif keep_member[p]:
            supported, kind = base[guild[p]], "inference"
        else:
            supported, kind = None, "unsupported"
        items.append(Item(world, mask, p, f"In which city does {p} live?", city[p], supported, kind,
                          exception[p]))
    return Context(world, mask, tuple(facts), tuple(items))
