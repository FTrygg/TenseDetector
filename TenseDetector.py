"""Backward-compatible import for the original script API."""

from tense_detector import TenseDetector

__all__ = ["TenseDetector"]


if __name__ == "__main__":
    detector = TenseDetector()
    print(detector.list_tenses("The movie has been watched."))
