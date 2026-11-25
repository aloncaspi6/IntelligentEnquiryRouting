"""Stage 2 models: category-frequency baseline, TF-IDF + logistic regression,
frozen MiniLM encoder + logistic regression, stable log-loss and the selection rules.

Every probability / logit matrix returned here has exactly 12 columns in the frozen
category order of ``data/intents.json`` (column j = category_order[j]). Classifiers
are trained on integer labels 0..11 that index that order, and each fitted
regression layer is checked to have ``classes_ == [0, 1, ..., 11]``.

Later stages add temperature scaling (Stage 3) and clustering (Stage 4) here.
"""

from __future__ import annotations

import copy
import hashlib
import math
import warnings
from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np
from scipy.special import log_softmax, softmax
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# --------------------------------------------------------------------------- constants
N_CATEGORIES = 12

# DEC-08 (approved 2026-11-25): log-loss for models with logits uses log-softmax of the
# logits (no clipping). For probability-only inputs (the baseline), probabilities are
# clipped to [PROB_CLIP_MIN, 1] before taking the log and the number of clipped values
# is reported.
PROB_CLIP_MIN = 1e-15

# DEC-22 / Stage 2 effective logistic-regression settings. scikit-learn 1.9 deprecates
# ``penalty``: L2 is expressed as ``l1_ratio=0.0`` with finite C. ``multi_class`` was
# removed; lbfgs with > 2 classes fits the multinomial (softmax) model.
LR_SOLVER = "lbfgs"
LR_MAX_ITER = 5000
LR_TOL = 1e-4  # scikit-learn default, recorded explicitly
LR_L1_RATIO = 0.0  # pure L2 penalty

# TF-IDF: unigrams + bigrams, otherwise scikit-learn defaults (DEC-22).
TFIDF_NGRAM_RANGE = (1, 2)

# Encoder inference settings. CPU is used everywhere so results do not depend on
# GPU/MPS availability.
ENCODER_DEVICE = "cpu"
ENCODER_BATCH_SIZE = 32

# DEC-07 tie preference between methods.
METHOD_TFIDF = "tfidf"
METHOD_MINILM = "minilm"
METHOD_PREFERENCE = (METHOD_TFIDF, METHOD_MINILM)


class ModelError(RuntimeError):
    """Raised for invalid inputs, non-convergence or category-order mismatches."""


# --------------------------------------------------------------------------- labels / validity
def encode_labels(categories: Iterable[str], category_order: Sequence[str]) -> np.ndarray:
    """Map category names to indices of the frozen order; unknown names raise."""
    index = {c: i for i, c in enumerate(category_order)}
    try:
        return np.array([index[c] for c in categories], dtype=np.int64)
    except KeyError as exc:
        raise ModelError(f"unknown category {exc.args[0]!r}") from None


def check_probabilities(probs: np.ndarray, n_categories: int = N_CATEGORIES, atol: float = 1e-9) -> None:
    """CLS-05: 12 non-negative finite probabilities per row, summing to 1."""
    probs = np.asarray(probs)
    if probs.ndim != 2 or probs.shape[1] != n_categories:
        raise ModelError(f"expected shape (n, {n_categories}), got {probs.shape}")
    if not np.all(np.isfinite(probs)) or np.any(probs < 0):
        raise ModelError("probabilities must be finite and non-negative")
    if not np.allclose(probs.sum(axis=1), 1.0, rtol=0, atol=atol):
        raise ModelError("probabilities must sum to 1")


def _check_classes(lr: LogisticRegression, n_categories: int) -> None:
    if not np.array_equal(lr.classes_, np.arange(n_categories)):
        raise ModelError(f"regression classes {lr.classes_} do not match category indices 0..{n_categories - 1}")


# --------------------------------------------------------------------------- log-loss (SEL-03/04, DEC-08)
def mean_log_loss_from_logits(logits: np.ndarray, y: np.ndarray) -> float:
    """Mean of -log p_true (natural log), computed with log-softmax. No clipping."""
    logits = np.asarray(logits, dtype=np.float64)
    y = np.asarray(y, dtype=np.int64)
    if logits.ndim != 2 or len(logits) != len(y) or len(y) == 0:
        raise ModelError("logits must be (n, k) with n = len(y) > 0")
    logp = log_softmax(logits, axis=1)
    return float(-np.mean(logp[np.arange(len(y)), y]))


def mean_log_loss_from_probs(probs: np.ndarray, y: np.ndarray, clip_min: float = PROB_CLIP_MIN) -> tuple[float, int]:
    """Mean of -log p_true for probability-only inputs. ``p_true`` is clipped to
    ``[clip_min, 1]`` (DEC-08). Returns ``(mean_loss, n_clipped)``."""
    probs = np.asarray(probs, dtype=np.float64)
    y = np.asarray(y, dtype=np.int64)
    if probs.ndim != 2 or len(probs) != len(y) or len(y) == 0:
        raise ModelError("probs must be (n, k) with n = len(y) > 0")
    p_true = probs[np.arange(len(y)), y]
    n_clipped = int(np.sum((p_true < clip_min) | (p_true > 1.0)))
    p_true = np.clip(p_true, clip_min, 1.0)
    return float(-np.mean(np.log(p_true))), n_clipped


def accuracy(probs_or_logits: np.ndarray, y: np.ndarray) -> float:
    """Fraction of rows whose argmax (first index on ties) equals the label."""
    return float(np.mean(np.argmax(probs_or_logits, axis=1) == np.asarray(y)))


# --------------------------------------------------------------------------- selection (SEL-05/06, DEC-07)
def select_c(losses_by_c: dict[float, float]) -> float:
    """Lowest mean log-loss; exact ties (full float precision) → smaller C."""
    if not losses_by_c:
        raise ModelError("no candidates")
    for c, loss in losses_by_c.items():
        if not (math.isfinite(c) and c > 0 and math.isfinite(loss)):
            raise ModelError(f"invalid candidate C={c}, loss={loss}")
    return min(losses_by_c, key=lambda c: (losses_by_c[c], c))


def select_route_method(losses_by_method: dict[str, float]) -> str:
    """Lower retained loss; exact ties → TF-IDF (DEC-07)."""
    if set(losses_by_method) != set(METHOD_PREFERENCE):
        raise ModelError(f"expected methods {METHOD_PREFERENCE}, got {sorted(losses_by_method)}")
    return min(METHOD_PREFERENCE, key=lambda m: (losses_by_method[m], METHOD_PREFERENCE.index(m)))


# --------------------------------------------------------------------------- logistic regression
def make_logistic_regression(c: float) -> LogisticRegression:
    return LogisticRegression(
        C=float(c), l1_ratio=LR_L1_RATIO, solver=LR_SOLVER, max_iter=LR_MAX_ITER, tol=LR_TOL,
    )


def fit_logistic_regression(X, y: np.ndarray, c: float, n_categories: int = N_CATEGORIES) -> LogisticRegression:
    """Fit one multinomial L2 regression layer; non-convergence is an error."""
    if len(np.unique(y)) != n_categories:
        raise ModelError("every category must appear in the training labels")
    lr = make_logistic_regression(c)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        lr.fit(X, y)
    conv = [w for w in caught if issubclass(w.category, ConvergenceWarning)]
    n_iter = int(np.max(lr.n_iter_))
    if conv or n_iter >= LR_MAX_ITER:
        raise ModelError(f"logistic regression (C={c}) did not converge in {LR_MAX_ITER} iterations")
    other = [w for w in caught if not issubclass(w.category, ConvergenceWarning)]
    if other:  # e.g. a deprecation warning would mean the settings are not as recorded
        raise ModelError(f"unexpected warning while fitting C={c}: {other[0].message}")
    _check_classes(lr, n_categories)
    return lr


def lr_settings() -> dict:
    return {
        "estimator": "sklearn.linear_model.LogisticRegression",
        "penalty": "l2 (l1_ratio=0.0; scikit-learn 1.9 'penalty' argument is deprecated)",
        "l1_ratio": LR_L1_RATIO,
        "solver": LR_SOLVER,
        "multinomial": True,
        "max_iter": LR_MAX_ITER,
        "tol": LR_TOL,
        "fit_intercept": True,
        "class_weight": None,
        "random_state": None,
        "random_state_note": "lbfgs is deterministic; no random state is used",
    }


# --------------------------------------------------------------------------- baseline (CLS-01)
@dataclass
class FrequencyBaseline:
    """Category proportions of the fit subset, returned for every message."""

    category_order: list[str]
    proportions: np.ndarray = field(default=None, repr=False)
    counts: np.ndarray = field(default=None, repr=False)

    def fit(self, y: np.ndarray) -> "FrequencyBaseline":
        y = np.asarray(y, dtype=np.int64)
        k = len(self.category_order)
        if len(y) == 0 or y.min() < 0 or y.max() >= k:
            raise ModelError("labels must be indices into the category order")
        self.counts = np.bincount(y, minlength=k).astype(np.int64)
        self.proportions = self.counts / self.counts.sum()
        return self

    def predict_proba(self, texts: Sequence[str]) -> np.ndarray:
        """Same 12-vector for every message; the text is ignored."""
        return np.tile(self.proportions, (len(texts), 1))

    def predict(self, texts: Sequence[str]) -> np.ndarray:
        return np.full(len(texts), int(np.argmax(self.proportions)), dtype=np.int64)


# --------------------------------------------------------------------------- TF-IDF (CLS-02)
def fit_tfidf(fit_texts: Sequence[str]) -> TfidfVectorizer:
    """Learn vocabulary and IDF weights from fit messages only."""
    vec = TfidfVectorizer(ngram_range=TFIDF_NGRAM_RANGE)
    vec.fit(list(fit_texts))
    return vec


def tfidf_settings(vec: TfidfVectorizer) -> dict:
    p = vec.get_params()
    return {
        "estimator": "sklearn.feature_extraction.text.TfidfVectorizer",
        "ngram_range": list(p["ngram_range"]),
        "lowercase": p["lowercase"],
        "analyzer": p["analyzer"],
        "token_pattern": p["token_pattern"],
        "min_df": p["min_df"],
        "max_df": p["max_df"],
        "max_features": p["max_features"],
        "norm": p["norm"],
        "use_idf": p["use_idf"],
        "smooth_idf": p["smooth_idf"],
        "sublinear_tf": p["sublinear_tf"],
        "stop_words": p["stop_words"],
        "vocabulary_size": len(vec.vocabulary_) if hasattr(vec, "vocabulary_") else None,
    }


@dataclass
class TfidfClassifier:
    """Fitted TF-IDF transformation + one regression layer (columns = category order)."""

    category_order: list[str]
    C: float
    vectorizer: TfidfVectorizer = field(repr=False)
    lr: LogisticRegression = field(repr=False)

    def __getstate__(self):
        # scikit-learn caches ``id(stop_words)`` in ``_stop_words_id`` (a memory address)
        # only to skip repeating a stop-word warning check. Dropping it from the pickle
        # makes the saved artifact byte-identical across runs; the check simply runs
        # again after loading (stop_words=None here, so it is a no-op).
        state = self.__dict__.copy()
        vec = copy.copy(self.vectorizer)
        vec.__dict__.pop("_stop_words_id", None)
        state["vectorizer"] = vec
        return state

    def logits(self, texts: Sequence[str]) -> np.ndarray:
        return self.lr.decision_function(self.vectorizer.transform(list(texts)))

    def predict_proba(self, texts: Sequence[str]) -> np.ndarray:
        return softmax(self.logits(texts), axis=1)

    def predict(self, texts: Sequence[str]) -> np.ndarray:
        return np.argmax(self.logits(texts), axis=1)


# --------------------------------------------------------------------------- MiniLM (CLS-03)
@dataclass(frozen=True)
class EncoderConfig:
    model_name: str
    revision: str
    dim: int = 384
    normalize_embeddings: bool = True
    device: str = ENCODER_DEVICE
    batch_size: int = ENCODER_BATCH_SIZE

    def as_dict(self) -> dict:
        return {
            "model_name": self.model_name, "revision": self.revision, "dim": self.dim,
            "normalize_embeddings": self.normalize_embeddings, "device": self.device,
            "batch_size": self.batch_size, "weights": "frozen (eval mode, requires_grad=False, inference only)",
        }


def state_dict_sha256(module) -> str:
    """Hash of all parameter/buffer tensors, used to prove the weights are unchanged."""
    h = hashlib.sha256()
    for name, tensor in sorted(module.state_dict().items()):
        h.update(name.encode("utf-8"))
        h.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


class FrozenEncoder:
    """``SentenceTransformer`` at a pinned revision; weights frozen, inference only."""

    def __init__(self, config: EncoderConfig):
        import torch  # local imports: only needed when the encoder is used
        from sentence_transformers import SentenceTransformer

        self.config = config
        self._torch = torch
        self.model = SentenceTransformer(config.model_name, revision=config.revision, device=config.device)
        self.model.eval()
        for p in self.model.parameters():
            p.requires_grad_(False)
        dim = self.model.get_embedding_dimension()
        if dim != config.dim:
            raise ModelError(f"encoder dimension {dim} != expected {config.dim}")
        self.weights_sha256 = state_dict_sha256(self.model)

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        with self._torch.inference_mode():
            emb = self.model.encode(
                list(texts), batch_size=self.config.batch_size, normalize_embeddings=self.config.normalize_embeddings,
                convert_to_numpy=True, show_progress_bar=False,
            )
        emb = np.asarray(emb, dtype=np.float32)
        if emb.ndim != 2 or emb.shape[1] != self.config.dim:
            raise ModelError(f"unexpected embedding shape {emb.shape}")
        return emb


def embedding_features(emb: np.ndarray) -> np.ndarray:
    """Regression-layer input: the encoder's float32 vectors as float64, so the
    regression is fitted and evaluated in float64 (float32 coefficients would make
    softmax rows sum to 1 only to ~1e-7)."""
    return np.asarray(emb, dtype=np.float64)


def check_unit_norm(emb: np.ndarray, atol: float = 1e-5) -> None:
    norms = np.linalg.norm(np.asarray(emb, dtype=np.float64), axis=1)
    if not np.allclose(norms, 1.0, rtol=0, atol=atol):
        raise ModelError(f"embeddings are not unit length (max deviation {np.max(np.abs(norms - 1)):.2e})")


@dataclass
class EncoderClassifier:
    """Regression layer on frozen MiniLM embeddings. The encoder itself is not
    pickled (DEC-20): only its configuration; it is loaded lazily from the pinned revision."""

    category_order: list[str]
    C: float
    encoder_config: EncoderConfig
    lr: LogisticRegression = field(repr=False)
    _encoder: FrozenEncoder | None = field(default=None, repr=False, compare=False)

    def __getstate__(self):
        state = self.__dict__.copy()
        state["_encoder"] = None
        return state

    def attach_encoder(self, encoder: FrozenEncoder) -> None:
        if encoder.config != self.encoder_config:
            raise ModelError("encoder configuration does not match the saved classifier")
        self._encoder = encoder

    @property
    def encoder(self) -> FrozenEncoder:
        if self._encoder is None:
            self._encoder = FrozenEncoder(self.encoder_config)
        return self._encoder

    def logits_from_embeddings(self, emb: np.ndarray) -> np.ndarray:
        return self.lr.decision_function(embedding_features(emb))

    def logits(self, texts: Sequence[str]) -> np.ndarray:
        return self.logits_from_embeddings(self.encoder.encode(texts))

    def predict_proba(self, texts: Sequence[str]) -> np.ndarray:
        return softmax(self.logits(texts), axis=1)

    def predict(self, texts: Sequence[str]) -> np.ndarray:
        return np.argmax(self.logits(texts), axis=1)


# --------------------------------------------------------------------------- model IDs (MOD-01)
def format_c(c: float) -> str:
    return format(float(c), "g")


def model_id(method: str, c: float | None = None) -> str:
    if method == "baseline":
        return "baseline_freq"
    if method in METHOD_PREFERENCE:
        return f"{method}_lr_C{format_c(c)}"
    raise ModelError(f"unknown method {method!r}")


def model_description(method: str, c: float | None = None) -> str:
    if method == "baseline":
        return "Category-frequency baseline: the 12 fit-subset category proportions, returned for every message"
    if method == METHOD_TFIDF:
        return f"TF-IDF classifier: TF-IDF (unigrams+bigrams, fit vocabulary) + multinomial L2 logistic regression, C={format_c(c)}, original probabilities"
    if method == METHOD_MINILM:
        return f"Encoder classifier: fixed all-MiniLM-L6-v2 embeddings (unit length) + multinomial L2 logistic regression, C={format_c(c)}, original probabilities"
    raise ModelError(f"unknown method {method!r}")
