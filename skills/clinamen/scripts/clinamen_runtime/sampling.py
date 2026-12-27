"""Agent-facing, request-local rank-window sampling. Importing this module needs no Torch."""
from dataclasses import asdict, dataclass
from math import isfinite
from typing import Optional


@dataclass(frozen=True)
class SamplingPolicy:
    rank_min: int = 1
    rank_max: Optional[int] = None
    sampling: str = "weighted"
    temperature: float = 1.0
    randomness: float = 0.0
    sampling_scope: str = "cue"
    top_p: float = 1.0

    def __post_init__(self):
        if type(self.rank_min) is not int or self.rank_min < 1:
            raise ValueError("--rank-min must be a positive integer (1-based)")
        if self.rank_max is not None and (type(self.rank_max) is not int or self.rank_max < self.rank_min):
            raise ValueError("--rank-max must be an integer >= --rank-min")
        if self.sampling not in ("weighted", "uniform"):
            raise ValueError("--sampling must be weighted or uniform")
        if (type(self.temperature) not in (int, float) or not 0 < self.temperature < float("inf")
                or not isfinite(self.temperature)):
            raise ValueError("--temperature must be finite and > 0")
        if type(self.randomness) not in (int, float) or not 0 <= self.randomness <= 1:
            raise ValueError("--randomness must be in [0, 1]")
        if type(self.top_p) not in (int, float) or not 0 < self.top_p <= 1:
            raise ValueError("--top-p must be in (0, 1]")
        if self.sampling_scope not in ("cue", "cue_start", "output", "all"):
            raise ValueError("Invalid --sampling-scope")

    def as_dict(self):
        return asdict(self)

    @property
    def uniform_weight(self):
        return 1.0 if self.sampling == "uniform" else self.randomness

    def bounds(self, size):
        end = size if self.rank_max is None else self.rank_max
        if not self.rank_min <= end <= size:
            raise ValueError(f"Requested ranks do not fit the {size} available tokens")
        return self.rank_min - 1, end


def distribution(scores, policy):
    """A single vector in increasing token-ID order. Return indices and normalized mass.

    Tie-break equal logits by ascending token ID before slicing. A full window
    with top_p=1 avoids sorting entirely. Pure top-p uses every valid logit.
    """
    import torch
    if scores.ndim != 1 or not torch.isfinite(scores).all():
        raise ValueError("Expected a finite vector of valid token logits")
    left, right = policy.bounds(scores.numel())
    if left or right != scores.numel() or policy.top_p < 1:
        indices = torch.argsort(scores, descending=True, stable=True)[left:right]
        scores = scores[indices]
    else:
        indices = torch.arange(scores.numel(), device=scores.device)
    r = policy.uniform_weight
    if r == 1 and policy.top_p == 1:
        probs = torch.full_like(scores, 1.0 / len(scores), dtype=torch.float64)
    else:
        z = scores.double()
        probs = ((z - z.max()) / policy.temperature).softmax(dim=0)
        if policy.top_p < 1.0:
            # Include the first token reaching p. No top-k when no bounds were supplied.
            end = min(1 + int(torch.searchsorted(probs.cumsum(0), policy.top_p)), len(probs))
            indices, probs = indices[:end], probs[:end]
            probs = probs / probs.sum()
        if r:
            probs = probs * (1.0 - r) + r / len(probs)
    return indices, probs


def ordinal(scores, index):
    """1-based rank, including the deterministic tie-break used by distribution."""
    return 1 + int((scores > scores[index]).sum()) + int((scores[:index] == scores[index]).sum())
