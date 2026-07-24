import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Link from 'next/link';
import { Domain, DifficultyLevel } from '../types';
import axios from 'axios';
import toast from 'react-hot-toast';

export default function HomePage() {
  const [domains, setDomains] = useState<{name: Domain; display_name: string; category: string}[]>([]);
  const [selectedDomain, setSelectedDomain] = useState<Domain | null>(null);
  const [selectedDifficulty, setSelectedDifficulty] = useState<DifficultyLevel>('moyen');
  const [interests, setInterests] = useState<string[]>([]);
  const [newInterest, setNewInterest] = useState('');
  const [sampleExercise, setSampleExercise] = useState<{
    domain: Domain;
    difficulty: DifficultyLevel;
    question: string;
    theme?: string;
    hint?: string;
  } | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Récupérer les domaines disponibles
  useEffect(() => {
    const fetchDomains = async () => {
      try {
        const response = await axios.get('/api/domains/');
        setDomains(response.data);
      } catch (error) {
        console.error('Erreur lors de la récupération des domaines:', error);
        toast.error('Erreur lors du chargement des domaines');
      }
    };
    
    fetchDomains();
  }, []);

  // Générer un exercice d'exemple
  const generateSampleExercise = async () => {
    if (!selectedDomain) {
      toast.error('Veuillez sélectionner un domaine');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post('/api/exercises/generate', {
        domain: selectedDomain,
        difficulty: selectedDifficulty,
        interests: interests.length > 0 ? interests : undefined,
      });
      
      setSampleExercise({
        domain: response.data.domain,
        difficulty: response.data.difficulty,
        question: response.data.question,
        theme: response.data.theme,
        hint: response.data.hint,
      });
    } catch (error) {
      console.error('Erreur lors de la génération de l\'exercice:', error);
      toast.error('Erreur lors de la génération de l\'exercice');
    } finally {
      setIsLoading(false);
    }
  };

  // Ajouter un centre d'intérêt
  const addInterest = () => {
    if (newInterest.trim() && !interests.includes(newInterest.trim())) {
      setInterests([...interests, newInterest.trim()]);
      setNewInterest('');
    }
  };

  // Supprimer un centre d'intérêt
  const removeInterest = (interest: string) => {
    setInterests(interests.filter(i => i !== interest));
  };

  // Filtrer les domaines par catégorie
  const schoolDomains = domains.filter(d => d.category === 'scolaire');
  const tradeDomains = domains.filter(d => d.category === 'metier');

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

  return (
    <Layout title="EducAI - Accueil">
      <div className="space-y-8">
        {/* Section Hero */}
        <section className="text-center py-12">
          <h1 className="text-4xl md:text-5xl font-bold text-text-primary mb-4">
            Bienvenue sur <span className="text-primary-600">EducAI</span>
          </h1>
          <p className="text-xl text-text-secondary max-w-3xl mx-auto mb-8">
            La plateforme éducative intelligente qui s'adapte à vos besoins et à vos centres d'intérêt.
            Parfaite pour les élèves, les professeurs et les adultes en reconversion professionnelle.
          </p>
          
          {/* Boutons d'action */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/exercises" className="btn-primary px-8 py-3 text-lg">
              Commencer les exercices
            </Link>
            <Link href="/profile" className="btn-secondary px-8 py-3 text-lg">
              Personnaliser mon profil
            </Link>
          </div>
        </section>

        {/* Section Domaines */}
        <section className="py-8">
          <h2 className="text-2xl font-bold text-text-primary mb-6">
            Choisissez un domaine
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            {/* Domaines scolaires */}
            <div className="card">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Matières scolaires
              </h3>
              <div className="flex flex-wrap gap-2">
                {schoolDomains.map(domain => (
                  <button
                    key={domain.name}
                    onClick={() => setSelectedDomain(domain.name)}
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

            {/* Domaines métiers */}
            <div className="card">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Métiers
              </h3>
              <div className="flex flex-wrap gap-2">
                {tradeDomains.map(domain => (
                  <button
                    key={domain.name}
                    onClick={() => setSelectedDomain(domain.name)}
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
          </div>

          {/* Sélection du niveau de difficulté */}
          {selectedDomain && (
            <div className="card mb-8">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Niveau de difficulté
              </h3>
              <div className="flex flex-wrap gap-2">
                {(['facile', 'moyen', 'difficile', 'expert'] as DifficultyLevel[]).map(level => (
                  <button
                    key={level}
                    onClick={() => setSelectedDifficulty(level)}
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
          )}

          {/* Centres d'intérêt */}
          {selectedDomain && (
            <div className="card mb-8">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Centres d'intérêt (optionnel)
              </h3>
              <p className="text-sm text-text-secondary mb-3">
                Ajoutez vos centres d'intérêt pour personnaliser les exercices (ex: foot, pizza, musique)
              </p>
              <div className="flex gap-2 mb-4">
                <input
                  type="text"
                  className="input-field flex-1"
                  placeholder="Ajouter un centre d'intérêt..."
                  value={newInterest}
                  onChange={(e) => setNewInterest(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addInterest()}
                />
                <button onClick={addInterest} className="btn-primary whitespace-nowrap">
                  Ajouter
                </button>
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
          )}

          {/* Génération d'exercice d'exemple */}
          {selectedDomain && (
            <div className="text-center">
              <button
                onClick={generateSampleExercise}
                disabled={isLoading}
                className="btn-primary px-8 py-3 text-lg"
              >
                {isLoading ? 'Génération...' : 'Générer un exercice d\'exemple'}
              </button>
            </div>
          )}

          {/* Affichage de l'exercice d'exemple */}
          {sampleExercise && (
            <div className="card animate-fade-in">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Exercice généré
              </h3>
              <div className="mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-text-secondary">
                    Domaine: {domains.find(d => d.name === sampleExercise.domain)?.display_name || sampleExercise.domain}
                  </span>
                  <span className="text-sm text-text-secondary">
                    Niveau: {getDifficultyName(sampleExercise.difficulty)}
                  </span>
                </div>
                {sampleExercise.theme && (
                  <p className="text-sm text-text-secondary mb-2">
                    Thème: {sampleExercise.theme}
                  </p>
                )}
                <p className="text-lg font-medium">{sampleExercise.question}</p>
              </div>
              {sampleExercise.hint && (
                <p className="text-sm text-text-secondary italic">
                  Indice: {sampleExercise.hint}
                </p>
              )}
            </div>
          )}
        </section>

        {/* Section Fonctionnalités */}
        <section className="py-8">
          <h2 className="text-2xl font-bold text-text-primary mb-6 text-center">
            Nos fonctionnalités
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Carte fonctionnalité 1 */}
            <div className="card text-center">
              <div className="mb-4">
                <svg
                  className="w-12 h-12 mx-auto text-primary-500"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">
                Exercices personnalisés
              </h3>
              <p className="text-text-secondary">
                Des exercices adaptés à vos centres d'intérêt et à votre niveau.
              </p>
            </div>

            {/* Carte fonctionnalité 2 */}
            <div className="card text-center">
              <div className="mb-4">
                <svg
                  className="w-12 h-12 mx-auto text-primary-500"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M13 10V3L4 14h7v7l9-11h-7z"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">
                Apprentissage adapté
              </h3>
              <p className="text-text-secondary">
                L'IA ajuste automatiquement la difficulté en fonction de vos progrès.
              </p>
            </div>

            {/* Carte fonctionnalité 3 */}
            <div className="card text-center">
              <div className="mb-4">
                <svg
                  className="w-12 h-12 mx-auto text-primary-500"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">
                Tous les domaines
              </h3>
              <p className="text-text-secondary">
                Maths, français, code, maçonnerie, cuisine... et bien plus encore !
              </p>
            </div>
          </div>
        </section>

        {/* Section CTA */}
        <section className="text-center py-12">
          <h2 className="text-2xl font-bold text-text-primary mb-4">
            Prêt à commencer ?
          </h2>
          <p className="text-xl text-text-secondary mb-8">
            Créez votre compte ou connectez-vous pour accéder à toutes les fonctionnalités.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/register" className="btn-primary px-8 py-3 text-lg">
              S'inscrire
            </Link>
            <Link href="/login" className="btn-secondary px-8 py-3 text-lg">
              Se connecter
            </Link>
          </div>
        </section>
      </div>
    </Layout>
  );
}
