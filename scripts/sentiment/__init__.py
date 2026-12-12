"""Modul preprocessing, feature engineering, training, dan evaluasi sentimen (WBS 9.1.1-9.1.3)."""

__all__ = [
    "DEFAULT_DATA_DIR",
    "Normalize",
    "build_pipeline",
    "load_datasets",
    "norm",
    "normalize",
]


def __getattr__(name: str) -> object:
    if name in {"DEFAULT_DATA_DIR", "load_datasets", "normalize"}:
        from scripts.sentiment import preprocessing

        return getattr(preprocessing, name)
    if name in {"Normalize", "build_pipeline", "norm"}:
        from scripts.sentiment import features

        return getattr(features, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
