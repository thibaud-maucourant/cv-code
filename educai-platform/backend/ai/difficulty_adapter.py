"""
Adaptateur de difficulté pour EducAI
Ajuste dynamiquement la difficulté des exercices en fonction des performances de l'utilisateur.
"""
from typing import Dict, List, Optional
from ..models.domain import Domain, DifficultyLevel
from ..models.exercise import ExerciseResponse
from collections import defaultdict


class DifficultyAdapter:
    """
    Adapte la difficulté des exercices en fonction des performances de l'utilisateur.
    """
    
    # Seuil de réussite pour augmenter la difficulté
    SUCCESS_THRESHOLD = 0.8  # 80% de réussite
    
    # Seuil d'échec pour diminuer la difficulté
    FAILURE_THRESHOLD = 0.3  # 30% de réussite
    
    # Nombre minimum d'exercices pour ajuster la difficulté
    MIN_EXERCISES_FOR_ADAPTATION = 5
    
    def __init__(self):
        # Historique des performances par domaine et niveau
        self.performance_history: Dict[str, Dict[DifficultyLevel, Dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: {"success": 0, "total": 0})
        )
    
    def record_response(self, response: ExerciseResponse, is_correct: bool) -> None:
        """
        Enregistre une réponse d'utilisateur pour ajuster la difficulté.
        
        Args:
            response: Réponse de l'utilisateur
            is_correct: Si la réponse est correcte
        """
        domain = self._get_domain_from_exercise(response.exercise_id)
        difficulty = self._get_difficulty_from_exercise(response.exercise_id)
        
        if domain and difficulty:
            key = f"{response.user_id}_{domain.value}"
            self.performance_history[key][difficulty]["total"] += 1
            if is_correct:
                self.performance_history[key][difficulty]["success"] += 1
    
    def get_recommended_difficulty(
        self,
        user_id: int,
        domain: Domain,
        current_difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    ) -> DifficultyLevel:
        """
        Recommande un niveau de difficulté pour un utilisateur dans un domaine.
        
        Args:
            user_id: ID de l'utilisateur
            domain: Domaine concerné
            current_difficulty: Niveau de difficulté actuel
        
        Returns:
            DifficultyLevel: Niveau de difficulté recommandé
        """
        key = f"{user_id}_{domain.value}"
        
        # Si pas assez de données, retourner le niveau actuel
        if key not in self.performance_history:
            return current_difficulty
        
        domain_performance = self.performance_history[key]
        total_exercises = sum(
            stats["total"] for stats in domain_performance.values()
        )
        
        if total_exercises < self.MIN_EXERCISES_FOR_ADAPTATION:
            return current_difficulty
        
        # Calculer le taux de réussite global pour ce domaine
        total_success = sum(
            stats["success"] for stats in domain_performance.values()
        )
        success_rate = total_success / total_exercises if total_exercises > 0 else 0
        
        # Adapter la difficulté
        if success_rate >= self.SUCCESS_THRESHOLD:
            # Augmenter la difficulté
            return self._increase_difficulty(current_difficulty)
        elif success_rate <= self.FAILURE_THRESHOLD:
            # Diminuer la difficulté
            return self._decrease_difficulty(current_difficulty)
        else:
            # Garder le même niveau
            return current_difficulty
    
    def _increase_difficulty(self, current: DifficultyLevel) -> DifficultyLevel:
        """Augmente le niveau de difficulté."""
        difficulty_order = [
            DifficultyLevel.EASY,
            DifficultyLevel.MEDIUM,
            DifficultyLevel.HARD,
            DifficultyLevel.EXPERT
        ]
        
        current_index = difficulty_order.index(current)
        if current_index < len(difficulty_order) - 1:
            return difficulty_order[current_index + 1]
        return current
    
    def _decrease_difficulty(self, current: DifficultyLevel) -> DifficultyLevel:
        """Diminue le niveau de difficulté."""
        difficulty_order = [
            DifficultyLevel.EASY,
            DifficultyLevel.MEDIUM,
            DifficultyLevel.HARD,
            DifficultyLevel.EXPERT
        ]
        
        current_index = difficulty_order.index(current)
        if current_index > 0:
            return difficulty_order[current_index - 1]
        return current
    
    def _get_domain_from_exercise(self, exercise_id: int) -> Optional[Domain]:
        """
        Récupère le domaine d'un exercice (à implémenter avec la base de données).
        Pour le MVP, on retourne None et on utilise le domaine passé en paramètre.
        """
        # TODO: Implémenter avec la base de données
        return None
    
    def _get_difficulty_from_exercise(self, exercise_id: int) -> Optional[DifficultyLevel]:
        """
        Récupère la difficulté d'un exercice (à implémenter avec la base de données).
        """
        # TODO: Implémenter avec la base de données
        return None
    
    def get_performance_stats(self, user_id: int, domain: Domain) -> Dict:
        """
        Récupère les statistiques de performance pour un utilisateur dans un domaine.
        
        Args:
            user_id: ID de l'utilisateur
            domain: Domaine concerné
        
        Returns:
            Dict: Statistiques de performance
        """
        key = f"{user_id}_{domain.value}"
        
        if key not in self.performance_history:
            return {
                "total_exercises": 0,
                "success_rate": 0.0,
                "by_difficulty": {}
            }
        
        domain_performance = self.performance_history[key]
        total_exercises = sum(
            stats["total"] for stats in domain_performance.values()
        )
        total_success = sum(
            stats["success"] for stats in domain_performance.values()
        )
        
        return {
            "total_exercises": total_exercises,
            "success_rate": total_success / total_exercises if total_exercises > 0 else 0.0,
            "by_difficulty": {
                difficulty.value: {
                    "success": stats["success"],
                    "total": stats["total"],
                    "rate": stats["success"] / stats["total"] if stats["total"] > 0 else 0.0
                }
                for difficulty, stats in domain_performance.items()
            }
        }
