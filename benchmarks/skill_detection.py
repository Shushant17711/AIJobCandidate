"""How well does the skill detector agree with human annotators?

    git clone --depth 1 https://github.com/kris927b/SkillSpan
    python benchmarks/skill_detection.py SkillSpan --split test

SkillSpan (Zhang et al., NAACL 2022, MIT licence) is a set of real job postings in which
people marked every span that names a skill or a piece of knowledge. The detector only
knows the skills in data/skills.json, so the questions are:

precision  of the skills it reports, how many are inside a span a person marked?
recall     of the marked knowledge spans that ARE one of its skills ("Java", "SQL"),
           how many does it report?

The rules were written from mistakes on `train` and `dev`. `test` was scored twice, once
before the last round of changes, and those changes were chosen from `train` and `dev`.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
logging.disable(logging.CRITICAL)

from src.nlp_processor import NLPProcessor  # noqa: E402


def spans(tokens, tags):
    out, cur = [], []
    for tok, tag in zip([*tokens, ""], [*tags, "O"]):
        if tag.startswith("B") or tag == "O":
            if cur:
                out.append(" ".join(cur))
            cur = []
        if tag != "O":
            cur.append(tok)
    return out


def inside(term: str, text: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9+#])", text.lower()) is not None


def evaluate(nlp, rows) -> dict:
    norm = nlp.skill_normalizer
    variations: dict[str, list[str]] = {}
    for v, canon in norm.variation_to_canonical.items():
        variations.setdefault(canon, []).append(v)
    right = reported = wanted = found = 0
    wrong, missed = Counter(), Counter()
    for r in rows:
        text = " ".join(r["tokens"])
        marked = spans(r["tokens"], r["tags_skill"]) + spans(r["tokens"], r["tags_knowledge"])
        said = {s for s in nlp.normalize_skills(nlp.extract_skills_with_context(text)) if s in norm.canonical_skills}
        for s in said:
            reported += 1
            if any(inside(v, span) for v in variations[s] for span in marked):
                right += 1
            else:
                wrong[s] += 1
        gold = {norm.variation_to_canonical[k.lower()] for k in spans(r["tokens"], r["tags_knowledge"])
                if k.lower() in norm.variation_to_canonical}
        wanted += len(gold)
        found += len(gold & said)
        missed.update(gold - said)
    return {"sentences": len(rows), "reported": reported, "correct": right, "precision": round(right / max(reported, 1), 3),
            "gold": wanted, "found": found, "recall": round(found / max(wanted, 1), 3),
            "most_wrong": wrong.most_common(25), "most_missed": missed.most_common(15)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skillspan", type=Path)
    ap.add_argument("--split", choices=("train", "dev", "test"), default="test")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.skillspan / f"data/json/{a.split}.json")]
    nlp = NLPProcessor()
    for source in (*sorted({r["source"] for r in rows}), "all"):
        res = evaluate(nlp, [r for r in rows if source in ("all", r["source"])])
        wrong, missed = res.pop("most_wrong"), res.pop("most_missed")
        print(source, json.dumps(res))
    if a.verbose:
        print("reported but not marked:", wrong)
        print("marked but not reported:", missed)


if __name__ == "__main__":
    main()
