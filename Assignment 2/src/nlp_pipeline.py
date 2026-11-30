"""
CS-5592: Design and Analysis of Algorithms - Assignment 2
Problem 2: Natural Language Processing on Shakespeare's Complete Works
Authors: Haoran (hzwkg@umsystem.edu) & Tina Nguyen (qpnh58@umsystem.edu)
Affiliation: University of Missouri - Kansas City (UMKC)

Implements Haoran's Problem 2 NLP pipelines comparing custom algorithms against
built-in NLTK components:
- KMP string matching (build_lps, kmp_search) for editorial header/notice stripping
- Deterministic noise cleaning (clean_noise) and character-scan tokenization (scan_words)
- Open-addressed linear-probing HashTable (initial capacity 8, load threshold > 2/3)
- Morphological rule-based lemmatizer (custom_lemma) backed by lazy-loaded WordNet 3.0
  LEXICON and EXCEPTIONS
- Comparable 6-stage nltk_pipeline and custom_pipeline sharing NLTK POS tags
"""

from functools import cache
from pathlib import Path
import re
from typing import Any, Callable, Dict, List, Optional, Set, Tuple


HEADER_START = "This is the 100th Etext file presented by Project Gutenberg,"
BODY_START = "\n1609\n\nTHE SONNETS\n"
NOTICE_OPEN = "<<THIS ELECTRONIC VERSION OF THE COMPLETE WORKS OF WILLIAM"
NOTICE_CLOSE = "SERVICE THAT CHARGES FOR DOWNLOAD TIME OR FOR MEMBERSHIP.>>"

STAGE_DIRECTIONS = frozenset({"act", "scene", "enter", "exit", "exeunt"})
ARCHAIC_PRONOUNS = frozenset({"thou", "thee", "thy", "thine", "ye"})
TOKEN_PATTERN = r"[a-z]+(?:'[a-z]+)*"
POS_MAP = {"N": "n", "V": "v", "J": "a", "R": "r"}
WORDNET_FILES = {"n": "noun", "v": "verb", "a": "adj", "r": "adv"}

THEMES: Dict[str, Tuple[str, ...]] = {
    "Power and rank": ("king", "queen", "prince", "lord", "duke", "crown", "throne", "majesty"),
    "Affection and joy": ("love", "joy", "delight", "kiss", "embrace", "pleasure", "merry", "happy"),
    "Grief and fear": ("grief", "sorrow", "weep", "tear", "fear", "dread", "woe", "despair"),
    "Conflict and death": ("war", "battle", "sword", "fight", "kill", "blood", "death", "die"),
}

RULES: Dict[str, List[Tuple[str, str]]] = {
    "n": [
        ("ies", "y"), ("ves", "f"), ("ves", "fe"), ("men", "man"),
        ("ches", "ch"), ("shes", "sh"), ("xes", "x"), ("zes", "z"),
        ("sses", "ss"), ("ses", "s"), ("s", ""),
    ],
    "v": [("ied", "y"), ("ies", "y"), ("es", "e"), ("es", ""), ("s", "")],
    "a": [("iest", "y"), ("ier", "y"), ("est", ""), ("est", "e"), ("er", ""), ("er", "e")],
    "r": [],
}

# Populated lazily on first WordNet lookup so offline imports and core unit tests never fail.
LEXICON: Dict[str, Set[str]] = {}
EXCEPTIONS: Dict[str, Dict[str, List[str]]] = {}
_STOP_WORDS: Optional[Set[str]] = None
_CUSTOM_STOPWORDS: Optional["HashTable"] = None
_TOKENIZER: Any = None
_WORDNET_LEMMATIZER: Any = None


@cache
def build_lps(pattern: str) -> List[int]:
    """Computes the KMP longest-proper-prefix-suffix (LPS) table in O(|pattern|) time."""
    lps = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = lps[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
        lps[i] = j
    return lps


def kmp_search(text: str, pattern: str, start: int = 0) -> int:
    """Finds the first occurrence of pattern in text[start:] in O(|text| + |pattern|) time."""
    if not pattern:
        return start if 0 <= start <= len(text) else -1
    lps = build_lps(pattern)
    j = 0
    for i in range(start, len(text)):
        while j > 0 and text[i] != pattern[j]:
            j = lps[j - 1]
        if text[i] == pattern[j]:
            j += 1
            if j == len(pattern):
                return i - j + 1
    return -1


def remove_editorial_text(text: str, find: Callable[[str, str, int], int]) -> str:
    """Strips Project Gutenberg header, embedded copyright notices, and closing footers."""
    if text.startswith(HEADER_START):
        body = find(text, BODY_START, 0)
        if body != -1:
            text = text[body:]
    parts: List[str] = []
    cursor = 0
    start = find(text, NOTICE_OPEN, cursor)
    while start != -1:
        end = find(text, NOTICE_CLOSE, start + len(NOTICE_OPEN))
        if end == -1:
            break
        parts.append(text[cursor:start])
        cursor = end + len(NOTICE_CLOSE)
        start = find(text, NOTICE_OPEN, cursor)
    parts.append(text[cursor:])
    text = " ".join(parts)
    return re.sub(
        r"(?m)^(?:THE END|End of this Etext of The Complete Works of William Shakespeare)[ \t]*$",
        " ",
        text,
    )


def clean_noise(text: str) -> str:
    """Removes heading numerals, URLs, emails, HTML tags, and non-alphabetic noise."""
    text = re.sub(
        r"(?m)^([ \t]*(?:ACT|SCENE))[ \t]+[IVXLCDM0-9]+(?:\.[ \t]+(SCENE)[ \t]+[IVXLCDM0-9]+)?(?=[ \t]*(?:[.:]|$))",
        r"\1 \2 ",
        text,
    )
    text = re.sub(r"(?i)(?:https?://|ftp://|www\.)[^\s<>]+", " ", text)
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b", " ", text)
    text = re.sub(r"</?[a-zA-Z][^<>\r\n]*>", " ", text)
    text = text.translate(str.maketrans({"’": "'", "‘": "'", "ʼ": "'"}))
    return re.sub(r"[^A-Za-z']+", " ", text).strip()


def scan_words(text: str) -> List[str]:
    """Tokenizes lowercase ASCII letters and internal apostrophes in a single linear scan."""
    tokens: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        if not "a" <= text[i] <= "z":
            i += 1
            continue
        start = i
        while i < n and "a" <= text[i] <= "z":
            i += 1
        while i + 1 < n and text[i] == "'" and "a" <= text[i + 1] <= "z":
            i += 1
            while i < n and "a" <= text[i] <= "z":
                i += 1
        tokens.append(text[start:i])
    return tokens


def wordnet_pos(word: str, tag: str) -> Optional[str]:
    """Maps Penn Treebank POS tags to WordNet POS, preserving contractions and archaic pronouns."""
    if "'" in word or word in ARCHAIC_PRONOUNS:
        return None
    return POS_MAP.get(tag[0]) if tag else None


class HashTable:
    """Open-addressed hash table with linear probing and dynamic 2x resizing above 2/3 load."""

    def __init__(self) -> None:
        self.slots: List[Optional[List[Any]]] = [None] * 8
        self.size = 0

    def _slot(self, word: str) -> int:
        index = hash(word) % len(self.slots)
        while self.slots[index] is not None and self.slots[index][0] != word:
            index = (index + 1) % len(self.slots)
        return index

    def _grow(self) -> None:
        old_slots = self.slots
        self.slots = [None] * (2 * len(old_slots))
        for entry in old_slots:
            if entry is not None:
                self.slots[self._slot(entry[0])] = entry

    def __contains__(self, word: str) -> bool:
        return self.slots[self._slot(word)] is not None

    def increment(self, word: str) -> None:
        index = self._slot(word)
        if self.slots[index] is not None:
            self.slots[index][1] += 1
            return
        if (self.size + 1) / len(self.slots) > 2 / 3:
            self._grow()
            index = self._slot(word)
        self.slots[index] = [word, 1]
        self.size += 1

    def items(self) -> List[Tuple[str, int]]:
        return [(entry[0], entry[1]) for entry in self.slots if entry is not None]


def load_wordnet_resources() -> Tuple[Dict[str, Set[str]], Dict[str, Dict[str, List[str]]]]:
    """Lazy-loads Princeton WordNet 3.0 vocabulary and exception tables on first use."""
    if LEXICON and EXCEPTIONS:
        return LEXICON, EXCEPTIONS

    from nltk.corpus import wordnet

    wordnet.ensure_loaded()
    for pos, filename in WORDNET_FILES.items():
        LEXICON[pos] = set(wordnet.all_lemma_names(pos=pos))
        exc_map: Dict[str, List[str]] = {}
        with wordnet.open(filename + ".exc") as lines:
            for line in lines:
                form, *lemmas = line.split()
                exc_map[form] = lemmas
        EXCEPTIONS[pos] = exc_map
    return LEXICON, EXCEPTIONS


def get_stop_words() -> Tuple[Set[str], HashTable]:
    """Lazy-loads English stopwords plus domain stage directions and archaic pronouns."""
    global _STOP_WORDS, _CUSTOM_STOPWORDS
    if _STOP_WORDS is not None and _CUSTOM_STOPWORDS is not None:
        return _STOP_WORDS, _CUSTOM_STOPWORDS

    from nltk.corpus import stopwords

    stop_set = set(stopwords.words("english")) | set(STAGE_DIRECTIONS) | set(ARCHAIC_PRONOUNS)
    table = HashTable()
    for word in sorted(stop_set):
        table.increment(word)
    _STOP_WORDS = stop_set
    _CUSTOM_STOPWORDS = table
    return _STOP_WORDS, _CUSTOM_STOPWORDS


def custom_lemma(word: str, pos: Optional[str]) -> str:
    """Applies irregular exception lookups and suffix rules validated against WordNet 3.0."""
    if pos is None:
        return word
    lexicon, exceptions = load_wordnet_resources()
    vocabulary = lexicon[pos]

    for candidate in exceptions[pos].get(word, []):
        if candidate in vocabulary:
            return candidate

    candidates: List[str] = []
    for suffix, replacement in RULES[pos]:
        if word.endswith(suffix) and len(word) > len(suffix):
            candidates.append(word[: -len(suffix)] + replacement)

    if pos == "v" and word.endswith(("ing", "ed")):
        ending = "ing" if word.endswith("ing") else "ed"
        base = word[: -len(ending)]
        if len(base) >= 3 and base[-1] == base[-2] and base[-1] in "bdgklmnprt":
            candidates.append(base[:-1])
        if base:
            candidates.extend([base + "e", base])

    for candidate in candidates:
        if candidate in vocabulary:
            return candidate
    return word


def nltk_lemma(word: str, pos: Optional[str]) -> str:
    """Wraps NLTK's WordNetLemmatizer lazily for pipeline parity with custom_lemma."""
    global _WORDNET_LEMMATIZER
    if not pos:
        return word
    if _WORDNET_LEMMATIZER is None:
        from nltk.stem import WordNetLemmatizer

        _WORDNET_LEMMATIZER = WordNetLemmatizer()
    return _WORDNET_LEMMATIZER.lemmatize(word, pos=pos)


def nltk_pipeline(text: str):
    """Built-in NLTK 6-stage NLP pipeline (str.find, RegexpTokenizer, set, WordNet, FreqDist)."""
    global _TOKENIZER
    from nltk import FreqDist, pos_tag
    from nltk.tokenize import RegexpTokenizer

    if _TOKENIZER is None:
        _TOKENIZER = RegexpTokenizer(TOKEN_PATTERN)
    stop_words, _ = get_stop_words()

    cleaned = clean_noise(remove_editorial_text(text, str.find))
    lowered = cleaned.lower()
    tokens = _TOKENIZER.tokenize(lowered)
    kept = [i for i, word in enumerate(tokens) if word not in stop_words]
    tags = pos_tag(tokens)
    lemma = cache(nltk_lemma)
    lemmas = [lemma(tokens[i], wordnet_pos(*tags[i])) for i in kept]
    return tokens, kept, lemmas, FreqDist(lemmas)


def custom_pipeline(text: str):
    """Custom 6-stage NLP pipeline (KMP, scan_words, HashTable stopwords/BoW, custom_lemma)."""
    from nltk import pos_tag

    _, custom_stopwords = get_stop_words()
    load_wordnet_resources()

    cleaned = clean_noise(remove_editorial_text(text, kmp_search))
    lowered = cleaned.lower()
    tokens = scan_words(lowered)
    kept = [i for i, word in enumerate(tokens) if word not in custom_stopwords]
    tags = pos_tag(tokens)
    lemma = cache(custom_lemma)
    lemmas = [lemma(tokens[i], wordnet_pos(*tags[i])) for i in kept]

    bow = HashTable()
    for word in lemmas:
        bow.increment(word)
    return tokens, kept, lemmas, bow


def resolve_shakespeare_path() -> Path:
    """Locates shakespeare.txt across standard project and notebook working directories."""
    module_dir = Path(__file__).resolve().parent
    rel_candidates = [
        Path("../docs/shakespeare.txt"),
        Path("docs/shakespeare.txt"),
        Path("Assignment 2/docs/shakespeare.txt"),
        Path("shakespeare.txt"),
    ]
    search_paths: List[Path] = []
    for rel in rel_candidates:
        search_paths.append(rel)
        search_paths.append(module_dir / rel)

    for candidate in search_paths:
        if candidate.is_file():
            return candidate.resolve()

    searched = ", ".join(str(p) for p in rel_candidates)
    raise FileNotFoundError(f"Could not locate shakespeare.txt in any of: {searched}")


def run_core_unit_tests() -> None:
    """Verifies KMP, editorial stripping, noise cleaning, scan_words, and HashTable offline."""
    assert build_lps("ababaca") == [0, 0, 1, 2, 3, 0, 1]
    assert kmp_search("abababaca", "ababaca") == 2
    assert kmp_search("aaaaa", "aaa", 1) == 1
    assert kmp_search("abc", "xyz") == -1
    assert kmp_search("abc", "", 2) == 2

    header_sample = HEADER_START + " preface " + BODY_START + "From fairest creatures"
    stripped_header = remove_editorial_text(header_sample, kmp_search)
    assert stripped_header.startswith(BODY_START)

    notice = NOTICE_OPEN + " metadata " + NOTICE_CLOSE
    assert remove_editorial_text("one " + notice + " two", kmp_search).split() == ["one", "two"]
    assert remove_editorial_text("finale\nTHE END\n", kmp_search).strip() == "finale"

    sample = (
        "ACT IV. Enter KINGS. Thou loved me. O’er the sea; 'tis high-born. "
        "<b>red</b>42blue https://example.org test@example.org 😀 EXEUNT."
    )
    expected_tokens = (
        "act enter kings thou loved me o'er the sea tis high born red blue exeunt".split()
    )
    cleaned = clean_noise(sample)
    assert scan_words(cleaned.lower()) == expected_tokens
    assert wordnet_pos("o'er", "NN") is None
    assert wordnet_pos("thou", "NN") is None
    assert wordnet_pos("kings", "NNS") == "n"

    # Force 8 colliding keys in bucket 0 to test linear probing and dynamic resizing.
    keys: List[str] = []
    i = 0
    while len(keys) < 8:
        key = f"key{i}"
        if hash(key) % 8 == 0:
            keys.append(key)
        i += 1

    table = HashTable()
    for key in keys:
        table.increment(key)
        table.increment(key)
    assert len(table.slots) >= 16
    assert table.size == 8
    assert dict(table.items()) == {key: 2 for key in keys}
    assert all(key in table for key in keys) and "absent" not in table

    shakespeare_path = resolve_shakespeare_path()
    assert shakespeare_path.is_file()

    print("Core NLP unit tests passed (KMP, editorial stripping, clean_noise, scan_words, HashTable).")


if __name__ == "__main__":
    run_core_unit_tests()
