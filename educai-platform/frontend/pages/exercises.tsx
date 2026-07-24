import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import ExerciseCard from '../components/ExerciseCard';
import { Exercise, Domain, DifficultyLevel } from '../types';
import axios from 'axios';
import toast from 'react-hot-toast';

export default function ExercisesPage() {
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedDomain, setSelectedDomain] = useState<Domain>('maths');
  const [selectedDifficulty, setSelectedDifficulty] = useState<DifficultyLevel>('moyen');
  const [interests, setInterests] = useState<string[]>([]);
  const [currentExerciseIndex, setCurrentExerciseIndex] = useState(0);
  const [showAll, setShowAll] = useState(false);
  const [domains, setDomains] = useState<{name: Domain; display_name: string; category: string}[]>([]);

  // Récupérer les domaines disponibles
  useEffect(() => {
    const fetchDomains = async () => {
      try {
        const response = await axios.get('/api/domains/');
        setDomains(response.data);
      } catch (error) {
        console.error('Erreur lors de la récupération des domaines:', error);
      }
    };
    
    fetchDomains();
  }, []);

  // Générer des exercices
  useEffect(() => {
    const generateExercises = async () => {
      setIsLoading(true);
      try {
        const response = await axios.post('/api/exercises/generate-multiple', {
          domain: selectedDomain,
          difficulty: selectedDifficulty,
          count: 5,
          interests: interests.length > 0 ? interests : undefined,
        });
        
        // Convertir les exercices générés en objets Exercise
        const generatedExercises: Exercise[] = response.data.map((ex: any, index: number) => ({
          id: index + 1,
          domain: ex.domain,
          difficulty: ex.difficulty,
          question: ex.question,
          theme: ex.theme,
          hint: ex.hint,
          explanation: ex.explanation,
          expected_answer: ex.expected_answer,
          expected_answer_type: ex.expected_answer_type,
          tags: ex.tags || [],
        }));
        
        setExercises(generatedExercises);
        setCurrentExerciseIndex(0);
      } catch (error) {
        console.error('Erreur lors de la génération des exercices:', error);
        toast.error('Erreur lors de la génération des exercices');
      } finally {
        setIsLoading(false);
      }
    };
    
    generateExercises();
  }, [selectedDomain, selectedDifficulty, interests]);

  // Gérer la soumission d'une réponse
  const handleAnswerSubmit = (exerciseId: number, answer: string) => {
    // Passer à l'exercice suivant après un délai
    setTimeout(() => {
      if (currentExerciseIndex < exercises.length - 1) {
        setCurrentExerciseIndex(currentExerciseIndex + 1);
      } else {
        toast.success('Félicitations ! Vous avez terminé tous les exercices.');
      }
    }, 1500);
  };

  // Changer de domaine
  const handleDomainChange = (domain: Domain) => {
    setSelectedDomain(domain);
  };

  // Changer de difficulté
  const handleDifficultyChange = (difficulty: DifficultyLevel) => {
    setSelectedDifficulty(difficulty);
  };

  // Ajouter un centre d'intérêt
  const addInterest = (interest: string) => {
    if (interest.trim() && !interests.includes(interest.trim())) {
      setInterests([...interests, interest.trim()]);
    }
  };

  // Supprimer un centre d'intérêt
  const removeInterest = (interest: string) => {
    setInterests(interests.filter(i => i !== interest));
  };

  // Obtenir le nom du domaine
  const getDomainName = (domain: Domain) => {
    const foundDomain = domains.find(d => d.name === domain);
    return foundDomain ? foundDomain.display_name : domain;
  };

  // Obtenir le nom du niveau de difficulté
  const getDifficultyName = (level: DifficultyLevel) => {
    const names: Record<DifficultyLevel, string> = {
      facile: 'Facile',
      moyen: 'Moyen',
      difficile: 'Difficile',
      expert: 'Expert',
    };
    return names[level] || level;
  };

  // Filtrer les domaines par catégorie
  const schoolDomains = domains.filter(d => d.category === 'scolaire');

  return (
    <Layout title="EducAI - Exercices">
      <div className="space-y-6">
        {/* En-tête */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div>
            <h1 className="text-2xl font-bold text-text-primary mb-2">
              Exercices
            </h1>
            <p className="text-text-secondary">
              Pratiquez avec des exercices personnalisés adaptés à votre niveau.
            </p>
          </div>
          
          {/* Bouton pour afficher/masquer les filtres */}
          <button
            onClick={() => setShowAll(!showAll)}
            className="btn-secondary text-sm"
          >
            {showAll ? 'Masquer les options' : 'Afficher toutes les options'}
          </button>
        </div>

        {/* Filtres */}
        {showAll && (
          <div className="space-y-4">
            {/* Sélection du domaine */}
            <div className="card">
              <h3 className="text-lg font-semibold text-text-primary mb-3">
                Domaine
              </h3>
              <div className="flex flex-wrap gap-2">
                {schoolDomains.map(domain => (
                  <button
                    key={domain.name}
                    onClick={() => handleDomainChange(domain.name)}
                    className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                      selectedDomain === domain.name
                        ? 'bg-primary-500 text-white'
                        : 'bg-secondary-100 text-text-secondary hover:bg-secondary-200'
                    }`}
                  >
                    {domain.display_name}
                  </button>
                ))}
              </div>
            </div>

            {/* Sélection de la difficulté */}
            <div className="card">
              <h3 className="text-lg font-semibold text-text-primary mb-3">
                Niveau de difficulté
              </h3>
              <div className="flex flex-wrap gap-2">
                {(['facile', 'moyen', 'difficile', 'expert'] as DifficultyLevel[]).map(level => (
                  <button
                    key={level}
                    onClick={() => handleDifficultyChange(level)}
                    className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                      selectedDifficulty === level
                        ? 'bg-primary-500 text-white'
                        : 'bg-secondary-100 text-text-secondary hover:bg-secondary-200'
                    }`}
                  >
                    {getDifficultyName(level)}
                  </button>
                ))}
              </div>
            </div>

            {/* Centres d'intérêt */}
            <div className="card">
              <h3 className="text-lg font-semibold text-text-primary mb-3">
                Centres d'intérêt
              </h3>
              <p className="text-sm text-text-secondary mb-3">
                Ajoutez vos centres d'intérêt pour personnaliser les exercices.
              </p>
              <div className="flex gap-2 mb-3">
                <input
                  type="text"
                  className="input-field flex-1"
                  placeholder="Ajouter un centre d'intérêt..."
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && e.currentTarget.value.trim()) {
                      addInterest(e.currentTarget.value);
                      e.currentTarget.value = '';
                    }
                  }}
                />
              </div>
              {interests.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {interests.map(interest => (
                    <span
                      key={interest}
                      className="tag flex items-center gap-2"
                    >
                      {interest}
                      <button
                        onClick={() => removeInterest(interest)}
                        className="text-text-secondary hover:text-red-500 transition-colors"
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* Affichage des exercices */}
        <div className="space-y-4">
          {/* Informations sur la session */}
          <div className="card">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
              <div>
                <h3 className="text-lg font-semibold text-text-primary">
                  Session d'exercices
                </h3>
                <p className="text-text-secondary">
                  {getDomainName(selectedDomain)} - {getDifficultyName(selectedDifficulty)}
                  {interests.length > 0 && ` (Thème: ${interests.join(', ')})`}
                </p>
              </div>
              <div className="text-sm text-text-secondary">
                Exercice {currentExerciseIndex + 1} sur {exercises.length}
              </div>
            </div>
          </div>

          {/* Chargement */}
          {isLoading ? (
            <div className="card text-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
              <p className="text-text-secondary">Génération des exercices...</p>
            </div>
          ) : (
            <>
              {/* Exercice actuel */}
              {exercises.length > 0 && (
                <ExerciseCard
                  key={exercises[currentExerciseIndex].id}
                  exercise={exercises[currentExerciseIndex]}
                  onAnswerSubmit={handleAnswerSubmit}
                  showFeedback={true}
                />
              )}

              {/* Navigation entre exercices */}
              {exercises.length > 0 && (
                <div className="flex justify-between items-center">
                  <button
                    onClick={() => {
                      if (currentExerciseIndex > 0) {
                        setCurrentExerciseIndex(currentExerciseIndex - 1);
                      }
                    }}
                    disabled={currentExerciseIndex === 0}
                    className="btn-secondary disabled:opacity-50"
                  >
                    Précédent
                  </button>
                  
                  <span className="text-text-secondary">
                    {currentExerciseIndex + 1} / {exercises.length}
                  </span>
                  
                  <button
                    onClick={() => {
                      if (currentExerciseIndex < exercises.length - 1) {
                        setCurrentExerciseIndex(currentExerciseIndex + 1);
                      }
                    }}
                    disabled={currentExerciseIndex === exercises.length - 1}
                    className="btn-secondary disabled:opacity-50"
                  >
                    Suivant
                  </button>
                </div>
              )}

              {/* Message si aucun exercice */}
              {exercises.length === 0 && !isLoading && (
                <div className="card text-center py-12">
                  <p className="text-text-secondary">
                    Aucun exercice disponible. Essayez de changer les filtres.
                  </p>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </Layout>
  );
}
