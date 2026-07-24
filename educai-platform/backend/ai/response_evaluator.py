"""
Évaluateur de réponses pour EducAI
Évalue les réponses des utilisateurs et fournit des feedbacks détaillés.
"""
import re
from typing import Dict, List, Optional, Tuple
from ..models.domain import Domain, DifficultyLevel
from ..models.exercise import ExerciseCreate, ExerciseFeedback


class ResponseEvaluator:
    """
    Évalue les réponses des utilisateurs et génère des feedbacks.
    """
    
    @staticmethod
    def evaluate_response(
        exercise: ExerciseCreate,
        user_answer: str,
        domain: Domain = None,
        difficulty: DifficultyLevel = None
    ) -> ExerciseFeedback:
        """
        Évalue une réponse d'utilisateur et génère un feedback.
        
        Args:
            exercise: Exercice concerné
            user_answer: Réponse de l'utilisateur
            domain: Domaine de l'exercice
            difficulty: Niveau de difficulté
        
        Returns:
            ExerciseFeedback: Feedback détaillé
        """
        # Normaliser les réponses (supprimer les espaces, majuscules)
        normalized_user_answer = ResponseEvaluator._normalize_answer(user_answer)
        normalized_expected = ResponseEvaluator._normalize_answer(
            exercise.expected_answer or ""
        )
        
        # Vérifier si la réponse est correcte
        is_correct = False
        
        if exercise.expected_answer_type == "number":
            # Comparaison numérique
            is_correct = ResponseEvaluator._evaluate_numeric(
                user_answer, exercise.expected_answer
            )
        elif exercise.expected_answer_type == "multiple_choice":
            # QCM : vérifier l'index
            if exercise.correct_option_index is not None:
                try:
                    user_choice = int(user_answer)
                    is_correct = user_choice == exercise.correct_option_index
                except (ValueError, TypeError):
                    is_correct = False
        else:
            # Comparaison textuelle (avec tolérance)
            is_correct = ResponseEvaluator._evaluate_text(
                normalized_user_answer, normalized_expected, exercise
            )
        
        # Générer le feedback
        feedback = ResponseEvaluator._generate_feedback(
            is_correct, exercise, user_answer, domain, difficulty
        )
        
        return ExerciseFeedback(
            is_correct=is_correct,
            feedback=feedback,
            correct_answer=exercise.expected_answer,
            explanation=exercise.explanation,
            suggestions=ResponseEvaluator._generate_suggestions(
                is_correct, exercise, user_answer, domain
            )
        )
    
    @staticmethod
    def _normalize_answer(answer: str) -> str:
        """Normalise une réponse (supprime les espaces, majuscules, ponctuation)."""
        if not answer:
            return ""
        # Supprimer la ponctuation et les espaces multiples
        answer = re.sub(r'[\W_]+', ' ', answer)
        # Convertir en minuscules et supprimer les espaces en trop
        answer = answer.strip().lower()
        return answer
    
    @staticmethod
    def _evaluate_numeric(user_answer: str, expected_answer: str) -> bool:
        """Évalue une réponse numérique."""
        try:
            user_num = float(user_answer)
            expected_num = float(expected_answer)
            # Tolérance pour les erreurs d'arrondi
            return abs(user_num - expected_num) < 0.01
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def _evaluate_text(
        user_answer: str,
        expected_answer: str,
        exercise: ExerciseCreate
    ) -> bool:
        """Évalue une réponse textuelle avec tolérance."""
        # Si la réponse attendue contient plusieurs possibilités (séparées par /)
        if "/" in expected_answer:
            expected_options = [opt.strip() for opt in expected_answer.split("/")]
            return user_answer in expected_options
        
        # Comparaison exacte
        if user_answer == expected_answer:
            return True
        
        # Vérifier si la réponse de l'utilisateur contient la réponse attendue
        # (utile pour les phrases longues)
        if expected_answer in user_answer:
            return True
        
        # Pour les exercices de français, vérifier les variantes
        if exercise.domain == Domain.FRENCH:
            return ResponseEvaluator._evaluate_french_specific(
                user_answer, expected_answer
            )
        
        return False
    
    @staticmethod
    def _evaluate_french_specific(user_answer: str, expected_answer: str) -> bool:
        """Évalue les réponses spécifiques au français (conjugaison, accords)."""
        # Supprimer les accents pour la comparaison
        user_no_accents = ResponseEvaluator._remove_accents(user_answer)
        expected_no_accents = ResponseEvaluator._remove_accents(expected_answer)
        
        return user_no_accents == expected_no_accents
    
    @staticmethod
    def _remove_accents(text: str) -> str:
        """Supprime les accents d'un texte."""
        accents = {
            'à': 'a', 'â': 'a', 'ä': 'a',
            'ç': 'c',
            'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
            'î': 'i', 'ï': 'i',
            'ô': 'o', 'ö': 'o',
            'ù': 'u', 'û': 'u', 'ü': 'u',
            'ÿ': 'y',
            'À': 'A', 'Â': 'A', 'Ä': 'A',
            'Ç': 'C',
            'É': 'E', 'È': 'E', 'Ê': 'E', 'Ë': 'E',
            'Î': 'I', 'Ï': 'I',
            'Ô': 'O', 'Ö': 'O',
            'Ù': 'U', 'Û': 'U', 'Ü': 'U',
        }
        
        result = []
        for char in text:
            result.append(accents.get(char, char))
        return ''.join(result)
    
    @staticmethod
    def _generate_feedback(
        is_correct: bool,
        exercise: ExerciseCreate,
        user_answer: str,
        domain: Domain = None,
        difficulty: DifficultyLevel = None
    ) -> str:
        """Génère un feedback personnalisé."""
        if is_correct:
            # Réponse correcte
            if difficulty == DifficultyLevel.EASY:
                return "Bravo ! C'est correct. Continuez comme ça !"
            elif difficulty == DifficultyLevel.MEDIUM:
                return "Excellent ! Vous avez bien compris. Passons à un exercice un peu plus difficile."
            elif difficulty == DifficultyLevel.HARD:
                return "Félicitations ! C'était un exercice difficile, vous l'avez réussi !"
            else:
                return "Impressionnant ! Vous maîtrisez parfaitement ce sujet."
        else:
            # Réponse incorrecte
            if domain == Domain.MATHS:
                return f"Presque ! La bonne réponse était : {exercise.expected_answer}. {exercise.hint or ''}"
            elif domain == Domain.FRENCH:
                return f"Pas tout à fait. La réponse attendue était : '{exercise.expected_answer}'. {exercise.hint or ''}"
            else:
                return f"Désolé, ce n'est pas la bonne réponse. {exercise.hint or 'Essayez encore !'}"
    
    @staticmethod
    def _generate_suggestions(
        is_correct: bool,
        exercise: ExerciseCreate,
        user_answer: str,
        domain: Domain = None
    ) -> List[str]:
        """Génère des suggestions pour l'utilisateur."""
        suggestions = []
        
        if not is_correct:
            # Suggestions pour les erreurs courantes
            if domain == Domain.MATHS:
                if "+" in exercise.question or "addition" in exercise.question.lower():
                    suggestions.append("Revoyez les tables d'addition.")
                elif "×" in exercise.question or "multiplication" in exercise.question.lower():
                    suggestions.append("Entraînez-vous avec les tables de multiplication.")
                elif "÷" in exercise.question or "division" in exercise.question.lower():
                    suggestions.append("Révisez les divisions et les fractions.")
                elif "équation" in exercise.question.lower():
                    suggestions.append("Pensez à isoler l'inconnue (x) en utilisant les opérations inverses.")
            
            elif domain == Domain.FRENCH:
                if "conjug" in exercise.question.lower():
                    suggestions.append("Révisez la conjugaison des verbes du 1er groupe.")
                elif "accord" in exercise.question.lower():
                    suggestions.append("Vérifiez les accords en genre et en nombre.")
                elif "orthographe" in exercise.question.lower():
                    suggestions.append("Relisez-vous à voix haute pour repérer les erreurs.")
            
            # Suggestions générales
            suggestions.append("Relisez la leçon correspondante.")
            suggestions.append("Essayez de comprendre votre erreur avant de recommencer.")
        else:
            # Suggestions pour continuer à progresser
            if difficulty == DifficultyLevel.EASY:
                suggestions.append("Essayez un exercice de niveau moyen pour progresser.")
            elif difficulty == DifficultyLevel.MEDIUM:
                suggestions.append("Passez à un niveau difficile pour vous challenger.")
            elif difficulty == DifficultyLevel.HARD:
                suggestions.append("Vous êtes prêt pour les exercices experts !")
        
        return suggestions
    
    @staticmethod
    def evaluate_code_response(
        user_code: str,
        expected_output: str,
        test_cases: List[Dict[str, str]] = None
    ) -> Tuple[bool, str]:
        """
        Évalue une réponse de code (à implémenter avec un exécuteur de code sécurisé).
        
        Args:
            user_code: Code soumis par l'utilisateur
            expected_output: Sortie attendue
            test_cases: Cas de test supplémentaires
        
        Returns:
            Tuple[bool, str]: (is_correct, feedback)
        """
        # TODO: Implémenter avec un exécuteur de code sécurisé (ex: Docker, Piston API)
        # Pour le MVP, on retourne un message générique
        return False, "L'exécution de code n'est pas encore implémentée. Veuillez vérifier manuellement."
