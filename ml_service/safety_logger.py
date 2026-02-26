"""
Lightweight safety logging utilities used by the prediction pipeline.

The original project used a richer logging module; this version
provides the same function names as simple no-ops / basic log
wrappers so that imports from `predict_content` and
`source_aggregation` succeed without breaking the server.
"""

import logging
from typing import Any, Dict


logger = logging.getLogger(__name__)


def _log_debug(event: str, details: Dict[str, Any] | None = None) -> None:
    """Internal helper to log debug information safely."""
    if details is None:
        details = {}
    try:
        logger.debug("%s | %s", event, details)
    except Exception:
        # Never let logging crash the pipeline
        pass


def log_analysis_start(source: str, total_items: int, source_type: str) -> None:
    _log_debug(
        "analysis_start",
        {"source": source, "total_items": total_items, "source_type": source_type},
    )


def log_preprocessing_stats(num_texts: int, total_chars: int, avg_length: float) -> None:
    _log_debug(
        "preprocessing_stats",
        {"num_texts": num_texts, "total_chars": total_chars, "avg_length": avg_length},
    )


def log_language_distribution(distribution: Dict[str, int]) -> None:
    _log_debug("language_distribution", distribution)


def log_model_usage(usage: Dict[str, int]) -> None:
    _log_debug("model_usage", usage)


def log_credibility_indicators(indicators: Dict[str, float]) -> None:
    _log_debug("credibility_indicators", indicators)


def log_score_calculation(
    avg_fake_prob: float, std_dev: float, base_score: float, final_score: float
) -> None:
    _log_debug(
        "score_calculation",
        {
            "avg_fake_prob": avg_fake_prob,
            "std_dev": std_dev,
            "base_score": base_score,
            "final_score": final_score,
        },
    )


def log_bias_adjustment(applied: bool, adjustment: float) -> None:
    _log_debug("bias_adjustment", {"applied": applied, "adjustment": adjustment})


def log_analysis_complete(final_score: float, confidence: str, duration: float) -> None:
    _log_debug(
        "analysis_complete",
        {"final_score": final_score, "confidence": confidence, "duration": duration},
    )


def log_error(code: str, message: str, source: str | None = None) -> None:
    details: Dict[str, Any] = {"code": code, "message": message}
    if source is not None:
        details["source"] = source
    _log_debug("error", details)

