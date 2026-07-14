# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
plagiarism.py — Offline Java source similarity detection.

Algorithm:
  1. Normalize each file (strip comments, literals, rename tokens)
  2. Tokenize into a sequence of keywords + structural tokens
  3. For each pair, compute Jaccard similarity on overlapping n-grams (n=6)
     — This catches copy-paste even with renamed variables or reformatted code

Complexity: O(n²) pairs, each O(k) where k = token count.
For 100 files it runs in ~2-4 seconds.
"""
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

# ── Java keywords we KEEP as-is (they reveal structure) ──────────────────────
_JAVA_KEYWORDS = {
    "class", "extends", "implements", "interface", "abstract",
    "public", "private", "protected", "static", "final", "void",
    "int", "double", "float", "long", "boolean", "String", "char",
    "new", "return", "if", "else", "for", "while", "do",
    "switch", "case", "break", "continue", "this", "super",
    "import", "package", "null", "true", "false",
    "throws", "throw", "try", "catch", "finally",
    "override", "instanceof",
}

_NGRAM_SIZE = 6   # tune: larger = fewer false positives


# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SimilarityPair:
    file_a:     str
    file_b:     str
    roll_a:     str
    roll_b:     str
    similarity: float          # 0.0 – 1.0
    shared:     int            # shared n-grams count
    label:      str = ""       # "High" / "Medium" / "Low"

    def pct(self) -> str:
        return f"{self.similarity * 100:.1f}%"


@dataclass
class PlagiarismResult:
    pairs:   list[SimilarityPair] = field(default_factory=list)
    total:   int = 0
    high:    int = 0   # >= 80 %
    medium:  int = 0   # 60 – 79 %


# ── Normalisation & tokenisation ─────────────────────────────────────────────

def _normalize(source: str) -> str:
    # Remove block comments
    source = re.sub(r'/\*[\s\S]*?\*/', ' ', source)
    # Remove line comments
    source = re.sub(r'//[^\n]*', ' ', source)
    # Remove string/char literals
    source = re.sub(r'"[^"\\]*(?:\\.[^"\\]*)*"', ' _STR_ ', source)
    source = re.sub(r"'[^'\\](?:\\.)??'", ' _CHR_ ', source)
    # Replace numeric literals
    source = re.sub(r'\b\d+\.?\d*[fdlFL]?\b', ' _NUM_ ', source)
    # Collapse whitespace
    return re.sub(r'\s+', ' ', source).strip()


def _tokenize(source: str) -> list[str]:
    """
    Keep Java keywords as-is; replace all identifiers with _ID_.
    Structural punctuation {};(),=+-*/<>!& etc. is kept too.
    """
    tokens = re.findall(r'[A-Za-z_]\w*|[{}();,=+\-*/<>!&|@\[\]]', source)
    result = []
    for tok in tokens:
        if tok in _JAVA_KEYWORDS or tok.startswith('_'):
            result.append(tok)
        else:
            result.append('_ID_')
    return result


def _ngrams(tokens: list[str], n: int) -> set[tuple]:
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _jaccard(a: set, b: set) -> tuple[float, int]:
    if not a or not b:
        return 0.0, 0
    inter = len(a & b)
    union = len(a | b)
    return inter / union, inter


# ── Public API ────────────────────────────────────────────────────────────────

def run_check(
    files: list[Path],
    roll_map: dict[str, str],          # filename → roll number
    threshold: float = 0.30,           # only report pairs above this
    on_progress: Callable[[int, int], None] = None,
    stop_event: threading.Event = None,
) -> PlagiarismResult:
    """
    Compare all pairs and return a PlagiarismResult sorted by similarity desc.
    """
    # Pre-compute token sets
    token_sets: dict[str, set] = {}
    for f in files:
        try:
            src = f.read_text(encoding="utf-8", errors="replace")
            tokens = _tokenize(_normalize(src))
            token_sets[f.name] = _ngrams(tokens, _NGRAM_SIZE)
        except Exception:
            token_sets[f.name] = set()

    pairs: list[SimilarityPair] = []
    names = list(token_sets.keys())
    total_pairs = len(names) * (len(names) - 1) // 2
    done = 0

    for i in range(len(names)):
        if stop_event and stop_event.is_set():
            break
        for j in range(i + 1, len(names)):
            sim, shared = _jaccard(token_sets[names[i]], token_sets[names[j]])
            done += 1
            if on_progress:
                on_progress(done, total_pairs)

            if sim < threshold:
                continue

            label = "High" if sim >= 0.80 else "Medium" if sim >= 0.60 else "Low"

            # Resolve roll numbers
            roll_a = roll_map.get(names[i], names[i].split(".")[0])
            roll_b = roll_map.get(names[j], names[j].split(".")[0])

            pairs.append(SimilarityPair(
                file_a=names[i], file_b=names[j],
                roll_a=roll_a, roll_b=roll_b,
                similarity=sim, shared=shared, label=label,
            ))

    pairs.sort(key=lambda p: p.similarity, reverse=True)

    result = PlagiarismResult(pairs=pairs, total=total_pairs)
    result.high   = sum(1 for p in pairs if p.similarity >= 0.80)
    result.medium = sum(1 for p in pairs if 0.60 <= p.similarity < 0.80)
    return result
