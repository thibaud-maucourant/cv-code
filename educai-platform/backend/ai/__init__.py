# AI Module for EducAI Platform
from .exercise_generator import ExerciseGenerator, adapt_exercise_to_theme
from .difficulty_adapter import DifficultyAdapter
from .response_evaluator import ResponseEvaluator

__all__ = [
    "ExerciseGenerator",
    "adapt_exercise_to_theme",
    "DifficultyAdapter",
    "ResponseEvaluator"
]
