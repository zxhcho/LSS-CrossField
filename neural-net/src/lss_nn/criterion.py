# SPDX-License-Identifier: MIT
"""Loss: L = λ_geo L_geo + λ_index L_index (λ_size = 0 when there is no size supervision).

L_geo is the vertex mean of |d / (d_hat + ε) − 1|, ε = 1e-2.
L_index is class-weighted cross entropy: weight 1 on the regular class, 100 on each singularity class.
"""
import torch
import torch.nn.functional as F

GEO_EPS = 1e-2
SINGULARITY_CLASS_WEIGHT = 100.0
REGULAR_CLASS_WEIGHT = 1.0


def geodesic_rel(geodesic_pred, geodesic, eps=GEO_EPS, **_unused):
    """Vertex mean of |d / (d̂ + ε) − 1|. d is ground truth, d̂ is the prediction."""
    gt = torch.flatten(geodesic).to(dtype=geodesic_pred.dtype)
    pred = torch.flatten(geodesic_pred)
    return torch.mean(torch.abs(gt / (pred + eps) - 1.0))


def index_cross_entropy(index_pred, index, regular_class=1, **_unused):
    """Weight 1 on the regular class and 100 on singularity classes."""
    target = torch.flatten(index).to(dtype=torch.long)
    if index_pred.dim() == 3:
        # (B, N, C) -> (B * N, C)
        logits = index_pred.reshape(-1, index_pred.size(-1))
    else:
        logits = index_pred
        if logits.dim() == 2 and logits.size(0) != target.numel():
            logits = logits.reshape(-1, logits.size(-1))
    n_classes = logits.size(-1)
    weight = torch.full(
        (n_classes,),
        SINGULARITY_CLASS_WEIGHT,
        device=logits.device,
        dtype=logits.dtype,
    )
    if 0 <= int(regular_class) < n_classes:
        weight[int(regular_class)] = REGULAR_CLASS_WEIGHT
    return F.cross_entropy(
        input=logits,
        target=target,
        weight=weight,
        label_smoothing=0.0,
    )


class SingularityIndexCriterion:
    def __init__(self, config):
        types = list(config.criterion.types)
        weights = list(config.criterion.weights)
        if len(types) != len(weights):
            raise ValueError("criterion.types and criterion.weights must have the same length")
        kept_types = []
        kept_weights = []
        for t, w in zip(types, weights):
            if float(w) == 0.0:
                continue
            kept_types.append(t)
            kept_weights.append(float(w))
        self.types = kept_types
        self.weights = kept_weights
        self.regular_class = int(
            getattr(config.criterion, "regular_class", 1))
        self.eps = float(getattr(config.criterion, "geo_eps", GEO_EPS))

    def __call__(self, geodesic_pred, index_pred, geodesic, index, **_unused):
        loss_dic = {}
        for name, weight in zip(self.types, self.weights):
            if name in ("GeodesicRel", "geodesic"):
                raw = geodesic_rel(geodesic_pred, geodesic, eps=self.eps)
            elif name in ("CrossEntropy", "index"):
                raw = index_cross_entropy(
                    index_pred, index, regular_class=self.regular_class)
            else:
                raise ValueError(f"Unknown criterion type: {name}")
            loss_dic[name] = raw * weight
        return loss_dic
