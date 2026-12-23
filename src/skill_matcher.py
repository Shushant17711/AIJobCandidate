"""Find skill names in text without mistaking ordinary words for technology.

"Go", "REST", "Spring", "R" and about sixty other skill names are also everyday English.
Those are listed in data/ambiguous_terms.json and are reported only when the text around
them says the technology is meant: they stand in a list next to other skills ("Python, Go,
Rust"), or they are capitalised beside a word such as "developer" or "experience in".
"""

import json
import re
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

DATA = Path(__file__).resolve().parent.parent / "data"

# Words that, right beside a name, say it is a technology.
_BEFORE = {
    "in", "with", "using", "of", "language", "languages", "framework", "frameworks", "library", "libraries",
    "tools", "tool", "skills", "know", "knowledge", "experience", "experienced", "proficient", "proficiency",
    "expert", "advanced", "programming", "stack", "technologies", "scripting", "coding", "microsoft", "ms", "apache",
}
_AFTER = {
    "developer", "developers", "engineer", "engineers", "programmer", "programmers", "programming", "language",
    "languages", "framework", "frameworks", "library", "api", "apis", "code", "codebase", "script", "scripts",
    "scripting", "endpoints", "database", "databases", "application", "applications", "app", "apps", "backend", "services",
    "microservices", "development", "experience", "skills", "boot", "mvc", "cluster", "clusters", "jobs", "charts",
}
_NOT_A_SKILL_AFTER = re.compile(r"\s*(?:&|of|\d{2,4}\b|semester|term|break|season|and\s+(?:summer|fall|autumn|winter))", re.I)
_SEPARATORS = re.compile(r"[,;|•·/()\[\]\t]|\s+(?:and|or|&|-|–)\s+|:\s")
_SOFT_SKILLS = set(json.loads((DATA / "skills.json").read_text(encoding="utf-8"))["soft_skills"])


class Match(NamedTuple):
    text: str
    start: int
    end: int


class SkillMatcher:
    """Finds known skill names in text. Longer names win over the shorter ones inside them."""

    def __init__(self, variation_to_canonical: Dict[str, str], ambiguous_path: Optional[Path] = None):
        self.known = variation_to_canonical
        terms = json.loads((ambiguous_path or DATA / "ambiguous_terms.json").read_text(encoding="utf-8"))
        self.list_only = set(terms["only_in_a_list"])
        self.capitals = set(terms["only_in_capitals"])
        self.ambiguous = set(terms["needs_context"]) | self.list_only | self.capitals
        # Soft skills are common in ordinary sentences, so they cannot vouch for a neighbour.
        self.plain_words = {v for v in self.known if v.isalpha() and self.known[v] in _SOFT_SKILLS}
        names = sorted(self.known, key=len, reverse=True)
        self._pattern = re.compile(
            # "+", "#" and "&" are part of a name's edge, so "C" is not found in "C++", "C#" or "R&D".
            r"(?<![A-Za-z0-9_+#&@])(?:" + "|".join(re.escape(n) for n in names) + r")(?![A-Za-z0-9_+#&@]|-[a-z]|\.[A-Za-z0-9])",
            re.IGNORECASE,
        )

    def find(self, text: str) -> List[Match]:
        found = [Match(m.group(), m.start(), m.end()) for m in self._pattern.finditer(text)]
        clear = [m for m in found if m.text.lower() not in self.ambiguous]
        unsure = [m for m in found if m.text.lower() in self.ambiguous]
        while True:  # each name accepted can vouch for its neighbour: "experience in Go, R and C"
            accepted = [m for m in unsure if self._means_technology(m, text, clear)]
            if not accepted:
                return sorted(clear, key=lambda m: m.start)
            clear += accepted
            unsure = [m for m in unsure if m not in accepted]

    # ------------------------------------------------------------ ambiguous names

    def _means_technology(self, m: Match, text: str, clear: List[Match]) -> bool:
        name = m.text.lower()
        line_start = text.rfind("\n", 0, m.start) + 1
        line_end = text.find("\n", m.end)
        line_end = len(text) if line_end < 0 else line_end
        if self._in_skill_list(m, text, line_start, line_end, clear):
            return True
        if name in self.capitals and m.text.isupper() and not text[line_start:line_end].isupper():
            return True
        # Tags with no commas: "java spring docker", "linux c c++".
        if name not in self.list_only and any(
            c.end < m.start and text[c.end : m.start].isspace() or m.end < c.start and text[m.end : c.start].isspace()
            for c in clear if c.text.lower() not in self.plain_words
        ):
            return True
        if name in self.list_only or not self._written_as_a_name(m.text):
            return False
        if _NOT_A_SKILL_AFTER.match(text, m.end):
            return False
        before = re.findall(r"[A-Za-z]+", text[line_start : m.start])[-2:]
        after = re.findall(r"[A-Za-z]+", text[m.end : line_end])[:1]
        if after and after[0].lower() in _AFTER:
            return True
        starts_sentence = not text[line_start : m.start].strip(" \t•*-–·") or text[: m.start].rstrip()[-1:] in ".!?"
        if starts_sentence:
            return False
        if before and before[-1].lower() in _BEFORE and (len(name) > 1 or m.text.isupper()):
            return True
        # Capitalised mid-sentence with a clear skill close by: "built with Spring on PostgreSQL".
        return len(name) > 1 and any(line_start <= c.start < line_end and abs(c.start - m.start) < 60 for c in clear)

    def _written_as_a_name(self, word: str) -> bool:
        return word.isupper() if word.lower() in self.capitals or len(word) < 2 else word[:1].isupper()

    def _in_skill_list(self, m: Match, text: str, line_start: int, line_end: int, clear: List[Match]) -> bool:
        """Is this name a whole item of a list whose neighbouring item is a clear skill?"""
        items, at = [], line_start
        line = text[line_start:line_end]
        for sep in [*_SEPARATORS.finditer(line), None]:
            end = line_start + (sep.start() if sep else len(line))
            items.append((at, end))
            at = line_start + sep.end() if sep else end
        for i, (start, end) in enumerate(items):
            if start <= m.start and m.end <= end:
                if text[start:end].strip(" .*-–•").lower() != m.text.lower():
                    return False
                near = items[max(i - 3, 0) : i] + items[i + 1 : i + 4]
                return any(s <= c.start and c.end <= e and len(text[s:e].split()) <= 8 for s, e in near for c in clear)
        return False
