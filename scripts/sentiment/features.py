"""Transformasi fitur teks dan eksperimen pipeline sentimen (WBS 9.1.3)."""

from __future__ import annotations

import re
from collections.abc import Iterable

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline

INFORMAL_PATTERN = re.compile(r"\b(?:gk|gak|nggak|ga)\b")
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]", flags=re.UNICODE)
PUNCT_PATTERN = re.compile(r"[^\w\s]")
NEGATION_WORDS = {"tidak", "gak", "gk", "nggak", "ga", "tanpa", "bukan"}
VALID_KINDS = {"unigram", "bigram", "informal", "negation", "wordchar", "nb"}


def norm(text: str, informal: bool = False, negation: bool = False) -> str:
    """Normalisasi teks dengan opsi slang informal dan cakupan negasi hingga tanda baca."""
    cleaned = " ".join(str(text).lower().split())
    if informal:
        cleaned = INFORMAL_PATTERN.sub("tidak", cleaned)
    if negation:
        tokens = TOKEN_PATTERN.findall(cleaned)
        out: list[str] = []
        scope = 0
        for token in tokens:
            if PUNCT_PATTERN.fullmatch(token):
                scope = 0
            elif token in NEGATION_WORDS:
                scope = 2
            elif scope > 0:
                out.append(f"NEG_{token}")
                scope -= 1
            out.append(token)
        cleaned = " ".join(out)
    return cleaned


class Normalize(BaseEstimator, TransformerMixin):
    """Transformer scikit-learn stateless untuk normalisasi teks pada awal pipeline."""

    def __init__(self, informal: bool = False, negation: bool = False) -> None:
        self.informal = informal
        self.negation = negation

    def fit(self, X: Iterable[str], y: object = None) -> Normalize:  # noqa: N803
        return self

    def transform(self, X: Iterable[str]) -> list[str]:  # noqa: N803
        return [norm(item, informal=self.informal, negation=self.negation) for item in X]


def build_pipeline(kind: str, strength: float = 1.0, min_df: int = 1) -> Pipeline:
    """Membangun pipeline TF-IDF + classifier sesuai varian eksperimen feature engineering."""
    if kind not in VALID_KINDS:
        raise ValueError(f"Unsupported pipeline kind: {kind!r}. Valid kinds: {sorted(VALID_KINDS)}")

    prep = Normalize(informal=(kind == "informal"), negation=(kind == "negation"))
    if kind == "wordchar":
        tfidf: TfidfVectorizer | FeatureUnion = FeatureUnion(
            [
                ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=min_df)),
                ("char", TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=min_df)),
            ]
        )
    else:
        ngram_range = (1, 2) if kind in {"bigram", "informal", "negation"} else (1, 1)
        tfidf = TfidfVectorizer(ngram_range=ngram_range, min_df=min_df)

    classifier = (
        MultinomialNB(alpha=strength)
        if kind == "nb"
        else LogisticRegression(C=strength, max_iter=2000, random_state=42)
    )
    return Pipeline([("normalize", prep), ("tfidf", tfidf), ("classifier", classifier)])
