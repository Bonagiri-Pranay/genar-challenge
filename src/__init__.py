"""
GenAR PADER Report Generator - Package Initialization
"""

try:
    from .data_loader import DataLoader  # type: ignore # noqa # pyrefly: disable
    from .analytics import AnalyticsEngine, TextAnalytics  # type: ignore # noqa # pyrefly: disable
    from .context_builder import ContextBuilder  # type: ignore # noqa # pyrefly: disable
    from .generator_hf import HuggingFaceGenerator, LightweightGenerator, HFGenerator  # type: ignore # noqa # pyrefly: disable
    from .human_review import HumanReview, HumanReviewer  # type: ignore # noqa # pyrefly: disable
except (ImportError, ValueError):
    from data_loader import DataLoader  # type: ignore # noqa # pyrefly: disable
    from analytics import AnalyticsEngine, TextAnalytics  # type: ignore # noqa # pyrefly: disable
    from context_builder import ContextBuilder  # type: ignore # noqa # pyrefly: disable
    from generator_hf import HuggingFaceGenerator, LightweightGenerator, HFGenerator  # type: ignore # noqa # pyrefly: disable
    from human_review import HumanReview, HumanReviewer  # type: ignore # noqa # pyrefly: disable


__all__ = [
    'DataLoader',
    'AnalyticsEngine',
    'TextAnalytics',
    'ContextBuilder',
    'HuggingFaceGenerator',
    'LightweightGenerator',
    'HFGenerator',
    'HumanReview',
    'HumanReviewer'
]

__version__ = '1.0.0'