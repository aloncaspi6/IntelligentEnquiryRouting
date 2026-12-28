"""Stage 2 models: category-frequency baseline, TF-IDF + logistic regression,
frozen MiniLM encoder + logistic regression, stable log-loss and the selection rules.

Every probability / logit matrix returned here has exactly 12 columns in the frozen
category order of ``data/intents.json`` (column j = category_order[j]). Classifiers
are trained on integer labels 0..11 that index that order, and each fitted
regression layer is checked to have ``classes_ == [0, 1, ..., 11]``.

Stage 3 adds temperature scaling (CAL-*, DEC-10) and the human-review rule
(RULE-*, DEC-11); Stage 4 adds the shared PCA, K-means, Gaussian mixture and
representative selection (CLU-*, DEC-36) at the end of this module.
"""

from __future__ import annotations

import copy
import hashlib
import math
import sys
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


def _interned_state(state: dict) -> dict:
    """The same mapping with interned string keys. Pickle memoises strings by object
    identity, so whether two equal attribute names are written once or twice depends
    on whether they are the same object. In a fresh process attribute names are
    interned; after a model has been unpickled, scikit-learn's ``__setstate__``
    (``__dict__.update``) leaves non-interned keys, and CPython's per-class shared
    key tables then reuse them for newly fitted estimators. Interning makes the
    saved bytes independent of process history (Stage 3 check finding, DEC-35)."""
    return {sys.intern(k) if isinstance(k, str) else k: v for k, v in state.items()}


def _canonical_copy(obj):
    """Shallow copy of a fitted estimator whose attribute-name keys are interned,
    recursively for nested estimators (e.g. TfidfVectorizer._tfidf)."""
    from sklearn.base import BaseEstimator

    c = copy.copy(obj)
    c.__dict__ = {k: (_canonical_copy(v) if isinstance(v, BaseEstimator) else v)
                  for k, v in _interned_state(c.__dict__).items()}
    return c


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
        state = _interned_state(self.__dict__)
        vec = _canonical_copy(self.vectorizer)
        vec.__dict__.pop("_stop_words_id", None)
        state["vectorizer"] = vec
        state["lr"] = _canonical_copy(self.lr)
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

    @property
    def max_tokens(self) -> int:
        """Longest input the encoder reads, special tokens included (read from the loaded encoder).
        ``encode`` silently drops everything after it."""
        limit = self.model.get_max_seq_length()
        if not limit:
            raise ModelError("the encoder reports no maximum input length")
        return int(limit)

    def count_tokens(self, text: str) -> int:
        """Tokens of the whole text with the encoder's own tokenizer: no truncation, special
        tokens included."""
        ids = self.model.tokenizer(str(text), add_special_tokens=True, truncation=False, padding=False,
                                   verbose=False)["input_ids"]
        return len(ids)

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
        state = _interned_state(self.__dict__)
        state["_encoder"] = None
        state["lr"] = _canonical_copy(self.lr)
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


def format_temperature(t: float) -> str:
    """Short, stable rendering of T for IDs and labels (4 significant digits). The
    exact float64 value is stored separately (config.json, models/route_classifier.json)."""
    return format(float(t), ".4g")


def route_model_id(method: str, c: float, temperature: float) -> str:
    """MOD-01 / DEC-32(b): Route classifier ID = base model ID + fitted temperature."""
    return f"route_{model_id(method, c)}_T{format_temperature(temperature)}"


def route_model_description(method: str, c: float, temperature: float) -> str:
    base = {METHOD_TFIDF: "TF-IDF", METHOD_MINILM: "encoder (fixed all-MiniLM-L6-v2)"}[method]
    return (f"Route classifier: the chosen {base} classifier ({model_id(method, c)}, coefficients unchanged) "
            f"with temperature scaling T={format_temperature(temperature)} fitted on the calibration subset; adjusted probabilities")


# =========================================================================== Stage 3
# --------------------------------------------------------------------------- temperature scaling (CAL-01..07)
# DEC-10 (approved 2026-11-26): T is optimised as u = log T with
# scipy.optimize.minimize_scalar(method="bounded") over u in [log 0.05, log 20].
# Convergence and boundary solutions are checked; either failure raises
# TemperatureFitError (training stops; nothing is silently accepted).
TEMPERATURE_BOUNDS = (0.05, 20.0)
TEMPERATURE_XATOL = 1e-10  # absolute tolerance on u = log T for the bounded Brent search
# An optimum within this distance (in u = log T) of either bound counts as a boundary
# solution. 1e-4 in log T = 0.01 % of T, i.e. ~1e6 x the search tolerance: an interior
# optimum is never that close to a bound by chance, while a monotone loss (optimum at
# or beyond a bound) converges to within ~xatol of the bound and is caught.
TEMPERATURE_BOUNDARY_TOL = 1e-4
TEMPERATURE_GRID_POINTS = 2001  # independent dense-grid check of the bounded search
# Allowed numerical slack when checking "loss at T-hat <= loss at T=1" and the grid check.
TEMPERATURE_LOSS_SLACK = 1e-12


class TemperatureFitError(ModelError):
    """Optimiser failure, non-finite result or boundary solution (DEC-10)."""


def _check_temperature_value(temperature: float) -> float:
    t = temperature
    if isinstance(t, bool) or not isinstance(t, (int, float, np.floating, np.integer)):
        raise ModelError(f"temperature must be a real number, got {t!r}")
    t = float(t)
    if not (math.isfinite(t) and t > 0):
        raise ModelError(f"temperature must be finite and > 0, got {t!r}")
    return t


def temperature_scale(logits: np.ndarray, temperature: float) -> np.ndarray:
    """z / T for every row (T > 0 and finite)."""
    t = _check_temperature_value(temperature)
    z = np.asarray(logits, dtype=np.float64)
    if z.ndim != 2 or not np.all(np.isfinite(z)):
        raise ModelError("logits must be a finite (n, k) matrix")
    return z / t


def temperature_softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """CAL-01: p_j(T) = exp(z_j/T) / sum_i exp(z_i/T), computed stably (scipy's softmax
    subtracts the row maximum before exponentiating). T = 1 gives the original probabilities."""
    return softmax(temperature_scale(logits, temperature), axis=1)


def temperature_log_softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    return log_softmax(temperature_scale(logits, temperature), axis=1)


def temperature_log_loss(logits: np.ndarray, y: np.ndarray, temperature: float) -> float:
    """Mean calibration log-loss of the adjusted probabilities (log-softmax; no clipping)."""
    return mean_log_loss_from_logits(temperature_scale(logits, temperature), y)


@dataclass(frozen=True)
class TemperatureFit:
    temperature: float
    log_temperature: float
    loss_at_t1: float
    loss_at_optimum: float
    bounds_t: tuple[float, float]
    bounds_u: tuple[float, float]
    xatol: float
    boundary_tol: float
    success: bool
    status: int
    message: str
    nfev: int
    nit: int
    distance_to_lower_u: float
    distance_to_upper_u: float
    grid_points: int
    grid_best_temperature: float
    grid_best_loss: float
    n: int

    def as_dict(self) -> dict:
        return {
            "temperature": self.temperature,
            "log_temperature": self.log_temperature,
            "parameterisation": "T = exp(u); u optimised",
            "optimizer": "scipy.optimize.minimize_scalar(method='bounded') (bounded Brent search)",
            "objective": "mean calibration log-loss of softmax(z / T); natural log; log-softmax, no clipping",
            "bounds_T": list(self.bounds_t),
            "bounds_u": list(self.bounds_u),
            "xatol_u": self.xatol,
            "boundary_tol_u": self.boundary_tol,
            "success": self.success,
            "status": self.status,
            "message": self.message,
            "nfev": self.nfev,
            "nit": self.nit,
            "distance_to_lower_bound_u": self.distance_to_lower_u,
            "distance_to_upper_bound_u": self.distance_to_upper_u,
            "at_boundary": False,
            "grid_check": {"points": self.grid_points, "best_T": self.grid_best_temperature,
                           "best_loss": self.grid_best_loss,
                           "passed": "loss at T-hat <= best grid loss + 1e-12"},
            "calibration_log_loss_T1": self.loss_at_t1,
            "calibration_log_loss_T_hat": self.loss_at_optimum,
            "n_calibration": self.n,
        }


def fit_temperature(
    logits: np.ndarray,
    y: np.ndarray,
    bounds: tuple[float, float] = TEMPERATURE_BOUNDS,
    xatol: float = TEMPERATURE_XATOL,
    boundary_tol: float = TEMPERATURE_BOUNDARY_TOL,
) -> TemperatureFit:
    """CAL-03 / DEC-10: one positive scalar T minimising the mean log-loss of
    softmax(z / T) over the given (calibration) logits, coefficients fixed.

    Raises TemperatureFitError if the optimiser reports failure, the result is not
    finite, the optimum lies at a bound, the loss at T-hat exceeds the loss at T = 1,
    or an independent dense grid over the bounds finds a lower loss.
    """
    from scipy.optimize import minimize_scalar  # local: only Stage 3 needs it

    z = np.asarray(logits, dtype=np.float64)
    y = np.asarray(y, dtype=np.int64)
    if z.ndim != 2 or len(z) != len(y) or len(y) == 0 or not np.all(np.isfinite(z)):
        raise TemperatureFitError("logits must be a finite (n, k) matrix with n = len(y) > 0")
    t_lo, t_hi = float(bounds[0]), float(bounds[1])
    if not (0 < t_lo < 1 < t_hi and math.isfinite(t_hi)):
        raise TemperatureFitError(f"invalid temperature bounds {bounds}: need 0 < lower < 1 < upper")
    u_lo, u_hi = math.log(t_lo), math.log(t_hi)

    def objective(u: float) -> float:
        return mean_log_loss_from_logits(z / math.exp(u), y)

    res = minimize_scalar(objective, bounds=(u_lo, u_hi), method="bounded", options={"xatol": xatol})
    u = float(res.x)
    fun = float(res.fun)
    if not bool(res.success):
        raise TemperatureFitError(f"temperature optimiser did not converge: status={res.status}, message={res.message!r}")
    if not (math.isfinite(u) and math.isfinite(fun)):
        raise TemperatureFitError(f"temperature optimiser returned a non-finite result: u={u}, loss={fun}")
    d_lo, d_hi = u - u_lo, u_hi - u
    if d_lo <= boundary_tol or d_hi <= boundary_tol:
        raise TemperatureFitError(
            f"temperature optimum T={math.exp(u):.6g} lies at a bound of [{t_lo}, {t_hi}] "
            f"(distance in log T: lower {d_lo:.3g}, upper {d_hi:.3g}); refusing a boundary solution (DEC-10)")
    t = math.exp(u)
    loss_opt = mean_log_loss_from_logits(z / t, y)
    loss_t1 = mean_log_loss_from_logits(z, y)
    if loss_opt > loss_t1 + TEMPERATURE_LOSS_SLACK:
        raise TemperatureFitError(f"fitted T={t} increases calibration log-loss ({loss_opt} > {loss_t1} at T=1)")
    grid_u = np.linspace(u_lo, u_hi, TEMPERATURE_GRID_POINTS)
    grid_loss = np.array([objective(float(g)) for g in grid_u])
    gi = int(np.argmin(grid_loss))
    if loss_opt > float(grid_loss[gi]) + TEMPERATURE_LOSS_SLACK:
        raise TemperatureFitError(
            f"dense grid found a lower loss ({grid_loss[gi]} at T={math.exp(grid_u[gi])}) than the optimiser ({loss_opt} at T={t})")
    return TemperatureFit(
        temperature=t, log_temperature=u, loss_at_t1=loss_t1, loss_at_optimum=loss_opt,
        bounds_t=(t_lo, t_hi), bounds_u=(u_lo, u_hi), xatol=float(xatol), boundary_tol=float(boundary_tol),
        success=True, status=int(res.status), message=str(res.message), nfev=int(res.nfev),
        nit=int(getattr(res, "nit", -1)), distance_to_lower_u=d_lo, distance_to_upper_u=d_hi,
        grid_points=TEMPERATURE_GRID_POINTS, grid_best_temperature=float(math.exp(grid_u[gi])),
        grid_best_loss=float(grid_loss[gi]), n=int(len(y)),
    )


# --------------------------------------------------------------------------- human-review rule (RULE-*, REV-*)
# DEC-11 (approved 2026-11-26): accept when p >= t; a threshold qualifies when
# N_t >= min_accepted and error(t) <= max_error, both inclusive, exactly as worded (p.9).
STATUS_AUTOMATIC = "automatic_route"
STATUS_REVIEW = "needs_human_review"
RULE_THRESHOLD = "threshold"
RULE_REVIEW_ALL = "review_every_enquiry"


def threshold_outcomes(confidence: np.ndarray, correct: np.ndarray, thresholds: Sequence[float]) -> list[dict]:
    """RULE-03 / REV-01: for each t, N_t = #(confidence >= t), W_t = wrong among them,
    coverage = N_t / n, error = W_t / N_t, and error is NaN (undefined) when N_t = 0 (DEC-25)."""
    conf = np.asarray(confidence, dtype=np.float64)
    corr = np.asarray(correct, dtype=bool)
    if conf.ndim != 1 or conf.shape != corr.shape or len(conf) == 0:
        raise ModelError("confidence and correct must be equal-length non-empty vectors")
    if not np.all(np.isfinite(conf)) or np.any(conf < 0) or np.any(conf > 1):
        raise ModelError("confidence values must lie in [0, 1]")
    n = len(conf)
    rows = []
    for t in thresholds:
        accepted = conf >= float(t)
        n_acc = int(accepted.sum())
        n_wrong = int((accepted & ~corr).sum())
        rows.append({
            "threshold": float(t), "n": n, "n_accepted": n_acc, "n_wrong": n_wrong, "n_review": n - n_acc,
            "coverage": n_acc / n, "error": (n_wrong / n_acc) if n_acc > 0 else float("nan"),
        })
    return rows


def threshold_qualifies(n_accepted: int, n_wrong: int, min_accepted: int, max_error: float) -> bool:
    """N_t >= min_accepted and W_t / N_t <= max_error (both inclusive). N_t = 0 never
    qualifies (error undefined). Float division W/N is correctly rounded, so for these
    integer counts the comparison with the literal max_error is exact at equality."""
    if n_accepted <= 0:
        return False
    return n_accepted >= min_accepted and (n_wrong / n_accepted) <= max_error


def select_review_threshold(rows: Sequence[dict], min_accepted: int, max_error: float) -> float | None:
    """RULE-04/05: the smallest threshold whose row qualifies, or None, meaning the
    explicit review-every-enquiry rule. Rows may be in any order."""
    qualifying = [float(r["threshold"]) for r in rows
                  if threshold_qualifies(int(r["n_accepted"]), int(r["n_wrong"]), min_accepted, max_error)]
    return min(qualifying) if qualifying else None


def review_rule(threshold: float | None) -> dict:
    """The saved rule: a threshold, or the explicit review-every-enquiry rule."""
    if threshold is None:
        return {"type": RULE_REVIEW_ALL, "threshold": None}
    t = float(threshold)
    if not (math.isfinite(t) and 0 <= t <= 1):
        raise ModelError(f"invalid review threshold {threshold!r}")
    return {"type": RULE_THRESHOLD, "threshold": t}


def apply_review_rule(confidence, rule: dict) -> np.ndarray:
    """RULE-07/08: automatic route iff a threshold exists and confidence >= threshold;
    under review-every-enquiry every message needs human review."""
    conf = np.atleast_1d(np.asarray(confidence, dtype=np.float64))
    if rule["type"] == RULE_REVIEW_ALL:
        return np.full(conf.shape, STATUS_REVIEW, dtype=object)
    if rule["type"] != RULE_THRESHOLD or rule.get("threshold") is None:
        raise ModelError(f"invalid review rule {rule!r}")
    return np.where(conf >= float(rule["threshold"]), STATUS_AUTOMATIC, STATUS_REVIEW).astype(object)


# =========================================================================== Stage 4
# --------------------------------------------------------------------------- clustering (CLU-01..07, DEC-36)
# DEC-36 (AMB-10 resolved 2026-11-26): fixed settings, no further search.
#   PCA: n_components from config (20), svd_solver="full" (exact, deterministic; the
#        "auto" policy would choose the randomized solver here).
#   K-means: n_init=10, max_iter=300, tol=1e-4 (scikit-learn default), init="k-means++",
#        algorithm="lloyd".
#   Gaussian mixture: covariance_type="diag", reg_covar=1e-6 (> 0), n_init=5,
#        max_iter=300, tol=1e-3 (default), init_params="kmeans".
# Every fitting function takes features only: recorded category labels are never
# passed to PCA or clustering (CLU-03).
METHOD_KMEANS = "kmeans"
METHOD_GMM = "gaussian_mixture"
CLUSTER_METHODS = (METHOD_KMEANS, METHOD_GMM)
PCA_SVD_SOLVER = "full"
KMEANS_SETTINGS = {"n_init": 10, "max_iter": 300, "tol": 1e-4, "init": "k-means++", "algorithm": "lloyd"}
GMM_SETTINGS = {"covariance_type": "diag", "reg_covar": 1e-6, "n_init": 5, "max_iter": 300, "tol": 1e-3,
                "init_params": "kmeans"}
N_REPRESENTATIVES = 5


def single_threaded():
    """Context manager limiting OpenMP/BLAS to one thread. scikit-learn's K-means sums
    centre updates in parallel chunks, so with several threads the summation order,
    and hence the last bits of centres/distances/inertia, varied between identical
    runs (max 2.2e-16, assignments unchanged; DEC-36). One thread makes Stage 4
    outputs bit-reproducible."""
    from threadpoolctl import threadpool_limits

    return threadpool_limits(limits=1)


def cluster_run_id(method: str, k: int, seed: int) -> str:
    if method not in CLUSTER_METHODS:
        raise ModelError(f"unknown clustering method {method!r}")
    return f"{method}_k{int(k)}_s{int(seed)}"


def fit_pca(X: np.ndarray, n_components: int):
    """One shared PCA, fitted on the fit-subset encoder vectors only (CLU-02)."""
    from sklearn.decomposition import PCA

    X = np.asarray(X, dtype=np.float64)
    if X.ndim != 2 or not np.all(np.isfinite(X)) or X.shape[1] < n_components:
        raise ModelError(f"PCA input must be a finite (n, d >= {n_components}) matrix")
    with single_threaded():
        return PCA(n_components=int(n_components), svd_solver=PCA_SVD_SOLVER).fit(X)


def _fit_without_warnings(est, Z: np.ndarray, what: str):
    with warnings.catch_warnings(record=True) as caught, single_threaded():
        warnings.simplefilter("always")
        est.fit(Z)
    if caught:
        raise ModelError(f"{what}: unexpected warning while fitting: {caught[0].message}")
    return est


def fit_kmeans(Z: np.ndarray, k: int, seed: int):
    """K-means on the shared PCA representation; converged iff no ConvergenceWarning
    and n_iter_ < max_iter (scikit-learn has no converged_ flag for K-means)."""
    from sklearn.cluster import KMeans

    km = KMeans(n_clusters=int(k), random_state=int(seed), **KMEANS_SETTINGS)
    _fit_without_warnings(km, np.asarray(Z, dtype=np.float64), f"K-means k={k} seed={seed}")
    if int(km.n_iter_) >= KMEANS_SETTINGS["max_iter"]:
        raise ModelError(f"K-means k={k} seed={seed} did not converge in {KMEANS_SETTINGS['max_iter']} iterations")
    return km


def fit_gmm(Z: np.ndarray, k: int, seed: int):
    """Diagonal-covariance Gaussian mixture with positive reg_covar; must converge."""
    from sklearn.mixture import GaussianMixture

    gm = GaussianMixture(n_components=int(k), random_state=int(seed), **GMM_SETTINGS)
    _fit_without_warnings(gm, np.asarray(Z, dtype=np.float64), f"Gaussian mixture k={k} seed={seed}")
    if not bool(gm.converged_):
        raise ModelError(f"Gaussian mixture k={k} seed={seed} did not converge")
    return gm


def fit_clustering(method: str, Z: np.ndarray, k: int, seed: int):
    if method == METHOD_KMEANS:
        return fit_kmeans(Z, k, seed)
    if method == METHOD_GMM:
        return fit_gmm(Z, k, seed)
    raise ModelError(f"unknown clustering method {method!r}")


def cluster_assignments(method: str, model, Z: np.ndarray) -> dict:
    """Assignments and the per-message score used for representatives (CLU-04, CLU-10).
    K-means: nearest centre; ``distance`` = Euclidean distance to the assigned centre
    in PCA space. Gaussian mixture: most probable component; ``membership`` = the
    n x k component-membership probabilities (not category probabilities) and
    ``membership_assigned`` = the probability of the assigned component."""
    Z = np.asarray(Z, dtype=np.float64)
    if method == METHOD_KMEANS:
        with single_threaded():
            labels = np.asarray(model.predict(Z), dtype=np.int64)
        dist = np.linalg.norm(Z - model.cluster_centers_[labels], axis=1)
        return {"labels": labels, "distance": dist}
    if method == METHOD_GMM:
        with single_threaded():
            proba = np.asarray(model.predict_proba(Z), dtype=np.float64)
        labels = np.argmax(proba, axis=1).astype(np.int64)
        return {"labels": labels, "membership": proba, "membership_assigned": proba[np.arange(len(Z)), labels]}
    raise ModelError(f"unknown clustering method {method!r}")


def select_representatives(labels: np.ndarray, score: np.ndarray, source_ids: Sequence[str], k: int,
                           higher_is_better: bool, n: int = N_REPRESENTATIVES) -> dict[int, list[int]]:
    """CLU-10: per group, the indices of up to ``n`` assigned messages ranked by score
    (K-means: smallest distance first; mixture: highest membership probability first),
    ties broken by source ID. Groups with fewer members return all of them; empty
    groups return an empty list. Every group 0..k-1 is present in the result."""
    labels = np.asarray(labels, dtype=np.int64)
    score = np.asarray(score, dtype=np.float64)
    ids = np.asarray(source_ids, dtype=object)
    if not (labels.shape == score.shape == ids.shape) or labels.ndim != 1:
        raise ModelError("labels, score and source_ids must be equal-length vectors")
    if len(labels) and (labels.min() < 0 or labels.max() >= k):
        raise ModelError("cluster labels must lie in 0..k-1")
    out = {}
    for g in range(int(k)):
        idx = np.flatnonzero(labels == g)
        key = [((-score[i]) if higher_is_better else score[i], ids[i]) for i in idx]
        order = sorted(range(len(idx)), key=lambda j: key[j])
        out[g] = [int(idx[j]) for j in order[:n]]
    return out
