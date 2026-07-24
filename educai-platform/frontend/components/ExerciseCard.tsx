import React, { useState } from 'react';
import { Exercise as ExerciseType, DifficultyLevel } from '../types';
import toast from 'react-hot-toast';
import axios from 'axios';

interface ExerciseCardProps {
  exercise: ExerciseType;
  onAnswerSubmit?: (exerciseId: number, answer: string) => void;
  showFeedback?: boolean;
}

export default function ExerciseCard({ exercise, onAnswerSubmit, showFeedback = true }: ExerciseCardProps) {
  const [userAnswer, setUserAnswer] = useState('');
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [feedback, setFeedback] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Déterminer la classe du badge de difficulté
  const getDifficultyBadgeClass = () => {
    switch (exercise.difficulty) {
      case DifficultyLevel.EASY:
        return 'badge-easy';
      case DifficultyLevel.MEDIUM:
        return 'badge-medium';
      case DifficultyLevel.HARD:
        return 'badge-hard';
      case DifficultyLevel.EXPERT:
        return 'badge-expert';
      default:
        return 'badge-medium';
    }
  };

  // Gérer la soumission de la réponse
  const handleSubmit = async () => {
    if (!userAnswer.trim()) {
      toast.error('Veuillez entrer une réponse');
      return;
    }

    setIsLoading(true);
    
    try {
      // Appeler l'API pour évaluer la réponse
      const response = await axios.post('/api/exercises/evaluate', {
        exercise: {
          domain: exercise.domain,
          difficulty: exercise.difficulty,
          question: exercise.question,
          expected_answer: exercise.expected_answer,
          expected_answer_type: exercise.expected_answer_type,
        },
        user_answer: userAnswer,
        domain: exercise.domain,
        difficulty: exercise.difficulty,
      });

      const result = response.data;
      setIsCorrect(result.is_correct);
      setFeedback(result.feedback);
      setIsSubmitted(true);

      // Appeler le callback si fourni
      if (onAnswerSubmit) {
        onAnswerSubmit(exercise.id, userAnswer);
      }

      // Afficher un toast
      if (result.is_correct) {
        toast.success('Bravo ! Réponse correcte.');
      } else {
        toast.error('Réponse incorrecte. Essayez encore !');
      }
    } catch (error) {
      console.error('Erreur lors de l\'évaluation:', error);
      toast.error('Erreur lors de l\'évaluation de la réponse');
    } finally {
      setIsLoading(false);
    }
  };

  // Réinitialiser l'exercice
  const handleReset = () => {
    setUserAnswer('');
    setIsSubmitted(false);
    setIsCorrect(null);
    setFeedback('');
  };

  // Afficher un indice
  const handleShowHint = () => {
    if (exercise.hint) {
      toast(exercise.hint, {
        duration: 5000,
      });
    } else {
      toast('Pas d\'indice disponible pour cet exercice.');
    }
  };

  return (
    <div className="card card-hover animate-fade-in">
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-text-secondary">
            {exercise.theme && `Thème: ${exercise.theme}`}
          </span>
          <span className={`text-xs ${getDifficultyBadgeClass()}`}>
            {exercise.difficulty}
          </span>
        </div>
        <h3 className="text-lg font-semibold text-text-primary mb-3">
          {exercise.question}
        </h3>
      </div>

      {!isSubmitted ? (
        <>
          {/* Champ de réponse */}
          <div className="mb-4">
            {exercise.expected_answer_type === 'multiple_choice' && exercise.options ? (
              <div className="space-y-2">
                {exercise.options.map((option, index) => (
                  <label
                    key={index}
                    className={`flex items-center p-3 rounded-lg border cursor-pointer ${
                      userAnswer === index.toString()
                        ? 'border-primary-500 bg-primary-50'
                        : 'border-border-color'
                    }`}
                  >
                    <input
                      type="radio"
                      name={`exercise-${exercise.id}`}
                      value={index}
                      checked={userAnswer === index.toString()}
                      onChange={() => setUserAnswer(index.toString())}
                      className="mr-3"
                    />
                    <span>{option}</span>
                  </label>
                ))}
              </div>
            ) : (
              <textarea
                className="input-field"
                rows={3}
                placeholder="Votre réponse..."
                value={userAnswer}
                onChange={(e) => setUserAnswer(e.target.value)}
              />
            )}
          </div>

          {/* Boutons */}
          <div className="flex gap-3">
            <button
              onClick={handleSubmit}
              disabled={isLoading}
              className="btn-primary flex-1"
            >
              {isLoading ? 'Vérification...' : 'Soumettre'}
            </button>
            {exercise.hint && (
              <button
                onClick={handleShowHint}
                className="btn-secondary whitespace-nowrap"
              >
                Indice
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          {/* Feedback */}
          <div
            className={`p-4 rounded-lg mb-4 ${
              isCorrect ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
            }`}
          >
            <p className={isCorrect ? 'text-green-800' : 'text-red-800'}>
              {feedback}
            </p>
            {!isCorrect && exercise.expected_answer && (
              <p className="mt-2 text-sm">
                <strong>Réponse attendue :</strong> {exercise.expected_answer}
              </p>
            )}
          </div>

          {/* Bouton pour réessayer */}
          <button onClick={handleReset} className="btn-secondary w-full">
            Réessayer
          </button>
        </>
      )}

      {/* Explication */}
      {showFeedback && exercise.explanation && isSubmitted && (
        <div className="mt-4 p-3 bg-secondary-50 rounded-lg">
          <h4 className="font-medium text-text-primary mb-1">Explication :</h4>
          <p className="text-sm text-text-secondary">{exercise.explanation}</p>
        </div>
      )}
    </div>
  );
}
