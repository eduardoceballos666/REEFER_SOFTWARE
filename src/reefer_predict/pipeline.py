"""High-level helpers: folder of logs -> trained model -> risk report."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .features import FeatureConfig, build_frames
from .i18n import t
from .models import ReeferRiskModel
from .readers import merge_logs, read_folder
from .schema import ContainerLog


def load_logs(folder, brand: str | None = None, **reader_kwargs) -> tuple[list[ContainerLog], list[tuple[str, str]]]:
    logs, errors = read_folder(folder, brand=brand, **reader_kwargs)
    return merge_logs(logs), errors


def train(logs: list[ContainerLog], cfg: FeatureConfig | None = None, n_splits: int = 5, seed: int = 0):
    """Train on a list of logs. Returns (model, feature_build_errors)."""
    cfg = cfg or FeatureConfig()
    frames, errors = build_frames(logs, cfg)
    if len(frames) < 6:
        raise ValueError(t("err.too_few", n=len(frames)))
    model = ReeferRiskModel(cfg=cfg, random_state=seed).fit(frames, n_splits=n_splits)
    return model, errors


def score(model: ReeferRiskModel, logs: list[ContainerLog]):
    return model.score_logs(logs)


def to_csv(summary: pd.DataFrame, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(path, index=False)
    return path
