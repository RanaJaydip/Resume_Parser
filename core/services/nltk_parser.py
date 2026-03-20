import re
from collections import Counter
from typing import Any, Dict, List

import nltk
from nltk import ne_chunk, pos_tag
from nltk.tree import Tree
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords


_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(
    r"(\+?\d{1,3}[\s-]?)?(\(?\d{2,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{3,4}"
)
_LINKEDIN_RE = re.compile(r"(https?://)?(www\.)?linkedin\.com/[^\s]+", re.IGNORECASE)
_GITHUB_RE = re.compile(r"(https?://)?(www\.)?github\.com/[^\s]+", re.IGNORECASE)


def _try_basic_nltk_pipeline(text: str) -> bool:
    """
    Checks that the required NLTK data packages are available locally.
    """
    try:
        tokens = word_tokenize(text)
        _ = stopwords.words("english")
        tagged = pos_tag(tokens[:50])
        _ = ne_chunk(tagged)
        return True
    except LookupError:
        return False


def ensure_nltk_resources(*, raise_on_failure: bool = False) -> bool:
    """
    Ensures NLTK corpora are present.

    In restricted environments, downloads may fail. In that case, we can either
    raise (for setup scripts) or return False (for API responses).
    """
    if _try_basic_nltk_pipeline("Testing NLTK resources for resume parsing."):
        return True

    # Attempt downloads as a best-effort. If this environment has no internet,
    # the downloads will fail and we can surface a clear error.
    packages = [
        ("tokenizers/punkt", "punkt"),
        ("corpora/stopwords", "stopwords"),
        ("taggers/averaged_perceptron_tagger", "averaged_perceptron_tagger"),
        ("chunkers/maxent_ne_chunker", "maxent_ne_chunker"),
        ("corpora/words", "words"),
    ]

    downloaded_all = True
    for _path, pkg in packages:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            downloaded_all = False

    ok = _try_basic_nltk_pipeline("Testing NLTK resources for resume parsing.")
    if not ok and raise_on_failure:
        raise RuntimeError(
            "NLTK resources are missing. Run `python manage.py setup_nltk` and retry."
        )
    return ok and downloaded_all


def extract_contact_details(text: str) -> Dict[str, List[str]]:
    return {
        "emails": sorted(set(_EMAIL_RE.findall(text))),
        "phones": sorted(set(_PHONE_RE.findall(text))),
        "linkedin": sorted(set(_LINKEDIN_RE.findall(text))),
        "github": sorted(set(_GITHUB_RE.findall(text))),
    }


def extract_keywords(text: str, *, top_n: int = 15) -> List[Dict[str, Any]]:
    """
    Simple NLTK-based keyword extraction using stopword filtering + frequency.
    """
    tokens = word_tokenize(text.lower())
    english_stopwords = set(stopwords.words("english"))
    filtered = [
        t
        for t in tokens
        if t.isalpha() and t not in english_stopwords and len(t) >= 3
    ]
    counts = Counter(filtered)
    return [{"keyword": k, "count": v} for k, v in counts.most_common(top_n)]


def _extract_entities(ne_tree: Tree) -> List[Dict[str, str]]:
    entities: List[Dict[str, str]] = []
    for subtree in ne_tree:
        if hasattr(subtree, "label"):
            entity_type = subtree.label()
            entity_text = " ".join([w for w, _tag in subtree.leaves()])
            entities.append({"type": str(entity_type), "text": entity_text})
    # Deduplicate while keeping output stable.
    seen = set()
    out = []
    for e in entities:
        key = (e["type"], e["text"])
        if key not in seen:
            seen.add(key)
            out.append(e)
    return out


def parse_resume_text(text: str) -> Dict[str, Any]:
    cleaned = (text or "").strip()
    if not cleaned:
        return {"error": "No resume text provided."}

    tokens = word_tokenize(cleaned)
    word_count = sum(1 for t in tokens if t.strip())
    tagged = pos_tag(tokens[:5000])
    ne_tree = ne_chunk(tagged)
    entities = _extract_entities(ne_tree)

    return {
        "word_count": word_count,
        "entities": entities,
        "keywords": extract_keywords(cleaned, top_n=20),
        "contact": extract_contact_details(cleaned),
    }

