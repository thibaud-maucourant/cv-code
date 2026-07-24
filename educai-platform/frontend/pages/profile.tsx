import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import { User, UserProfile, Domain, DifficultyLevel, SpecialNeed, UserType } from '../types';
import axios from 'axios';
import toast from 'react-hot-toast';

export default function ProfilePage() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState<UserProfile>({
    favorite_domains: ['maths', 'francais'],
    interests: [],
    default_difficulty: 'moyen',
    special_needs: ['aucun'],
    prefers_audio: false,
    prefers_visual: true,
  });
  const [domains, setDomains] = useState<{name: Domain; display_name: string; category: string}[]>([]);
  const [newInterest, setNewInterest] = useState('');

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

  // Récupérer le profil utilisateur (simulé pour le MVP)
  useEffect(() => {
    // Dans une vraie application, on récupérerait les données de l'utilisateur connecté
    // Pour le MVP, on utilise des données par défaut
    const defaultUser: User = {
      id: 1,
      username: 'utilisateur',
      email: 'utilisateur@example.com',
      full_name: 'Utilisateur Test',
      user_type: 'eleve',
      profile: {
        favorite_domains: ['maths', 'francais'],
        interests: ['foot', 'pizza'],
        default_difficulty: 'moyen',
        special_needs: ['aucun'],
        prefers_audio: false,
        prefers_visual: true,
      },
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      is_active: true,
    };
    
    setUser(defaultUser);
    setFormData(defaultUser.profile);
    setIsLoading(false);
  }, []);

  // Gérer les changements du formulaire
  const handleChange = (field: keyof UserProfile, value: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  // Ajouter un centre d'intérêt
  const addInterest = () => {
    if (newInterest.trim() && !formData.interests.includes(newInterest.trim())) {
      handleChange('interests', [...formData.interests, newInterest.trim()]);
      setNewInterest('');
    }
  };

  // Supprimer un centre d'intérêt
  const removeInterest = (interest: string) => {
    handleChange('interests', formData.interests.filter(i => i !== interest));
  };

  // Gérer la sélection des domaines
  const toggleDomain = (domain: Domain) => {
    const currentDomains = formData.favorite_domains;
    if (currentDomains.includes(domain)) {
      handleChange('favorite_domains', currentDomains.filter(d => d !== domain));
    } else {
      handleChange('favorite_domains', [...currentDomains, domain]);
    }
  };

  // Gérer la sélection des besoins spécifiques
  const toggleSpecialNeed = (need: SpecialNeed) => {
    const currentNeeds = formData.special_needs;
    if (currentNeeds.includes(need)) {
      handleChange('special_needs', currentNeeds.filter(n => n !== need));
    } else {
      // Si on ajoute un besoin, retirer 'aucun'
      const newNeeds = currentNeeds.filter(n => n !== 'aucun');
      handleChange('special_needs', [...newNeeds, need]);
    }
  };

  // Gérer la soumission du formulaire
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    
    try {
      // Dans une vraie application, on enverrait les données au backend
      // Pour le MVP, on simule la mise à jour
      toast.success('Profil mis à jour avec succès !');
      setIsEditing(false);
      
      // Mettre à jour l'utilisateur local
      if (user) {
        setUser({
          ...user,
          profile: formData,
          updated_at: new Date().toISOString(),
        });
      }
    } catch (error) {
      console.error('Erreur lors de la mise à jour du profil:', error);
      toast.error('Erreur lors de la mise à jour du profil');
    } finally {
      setIsLoading(false);
    }
  };

  // Obtenir le nom du domaine
  const getDomainName = (domain: Domain) => {
    const foundDomain = domains.find(d => d.name === domain);
    return foundDomain ? foundDomain.display_name : domain;
  };

  // Obtenir le nom du besoin spécial
  const getSpecialNeedName = (need: SpecialNeed) => {
    const names: Record<SpecialNeed, string> = {
      TDAH: 'TDAH',
      dyslexie: 'Dyslexie',
      dyscalculie: 'Dyscalculie',
      autisme: 'Autisme',
      deficience_visuelle: 'Déficience visuelle',
      deficience_auditive: 'Déficience auditive',
      aucun: 'Aucun',
    };
    return names[need] || need;
  };

  // Obtenir le nom du type d'utilisateur
  const getUserTypeName = (type: UserType) => {
    const names: Record<UserType, string> = {
      eleve: 'Élève',
      professeur: 'Professeur',
      adulte: 'Adulte en reconversion',
    };
    return names[type] || type;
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

  if (isLoading) {
    return (
      <Layout title="EducAI - Profil">
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="EducAI - Profil">
      <div className="space-y-6">
        {/* En-tête */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-text-primary mb-2">
              Mon Profil
            </h1>
            <p className="text-text-secondary">
              Personnalisez votre expérience d'apprentissage.
            </p>
          </div>
          
          {!isEditing && (
            <button
              onClick={() => setIsEditing(true)}
              className="btn-primary"
            >
              Modifier le profil
            </button>
          )}
        </div>

        {/* Affichage du profil */}
        {!isEditing ? (
          <div className="space-y-4">
            {/* Informations de base */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Informations personnelles
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-text-secondary mb-1">Nom d'utilisateur</p>
                  <p className="font-medium">{user?.username}</p>
                </div>
                <div>
                  <p className="text-sm text-text-secondary mb-1">Email</p>
                  <p className="font-medium">{user?.email}</p>
                </div>
                <div>
                  <p className="text-sm text-text-secondary mb-1">Nom complet</p>
                  <p className="font-medium">{user?.full_name}</p>
                </div>
                <div>
                  <p className="text-sm text-text-secondary mb-1">Type d'utilisateur</p>
                  <p className="font-medium">{user ? getUserTypeName(user.user_type) : '-'}</p>
                </div>
              </div>
            </div>

            {/* Préférences */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Préférences d'apprentissage
              </h2>
              
              <div className="space-y-4">
                <div>
                  <p className="text-sm text-text-secondary mb-1">Niveau par défaut</p>
                  <p className="font-medium">
                    {getDifficultyName(formData.default_difficulty)}
                  </p>
                </div>
                
                <div>
                  <p className="text-sm text-text-secondary mb-1">Besoins spécifiques</p>
                  <div className="flex flex-wrap gap-2">
                    {formData.special_needs.map(need => (
                      <span key={need} className="tag">
                        {getSpecialNeedName(need)}
                      </span>
                    ))}
                  </div>
                </div>
                
                <div>
                  <p className="text-sm text-text-secondary mb-1">Préférences</p>
                  <div className="flex gap-4">
                    <span className="text-sm">
                      {formData.prefers_audio ? '✓' : '✗'} Mode audio
                    </span>
                    <span className="text-sm">
                      {formData.prefers_visual ? '✓' : '✗'} Mode visuel
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Domaines préférés */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Domaines préférés
              </h2>
              <div className="flex flex-wrap gap-2">
                {formData.favorite_domains.map(domain => (
                  <span key={domain} className="tag">
                    {getDomainName(domain)}
                  </span>
                ))}
              </div>
            </div>

            {/* Centres d'intérêt */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Centres d'intérêt
              </h2>
              {formData.interests.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {formData.interests.map(interest => (
                    <span key={interest} className="tag">
                      {interest}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-text-secondary">
                  Aucun centre d'intérêt défini.
                </p>
              )}
            </div>

            {/* Objectif */}
            {formData.goal && (
              <div className="card">
                <h2 className="text-lg font-semibold text-text-primary mb-4">
                  Objectif
                </h2>
                <p className="font-medium">{formData.goal}</p>
              </div>
            )}
          </div>
        ) : (
          {/* Formulaire de modification */}
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Informations de base */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Informations personnelles
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="label">Nom d'utilisateur</label>
                  <input
                    type="text"
                    className="input-field"
                    value={user?.username || ''}
                    readOnly
                  />
                </div>
                <div>
                  <label className="label">Email</label>
                  <input
                    type="email"
                    className="input-field"
                    value={user?.email || ''}
                    readOnly
                  />
                </div>
                <div>
                  <label className="label">Nom complet</label>
                  <input
                    type="text"
                    className="input-field"
                    value={user?.full_name || ''}
                    onChange={(e) => {
                      // Dans une vraie application, on mettrait à jour l'état user
                    }}
                  />
                </div>
                <div>
                  <label className="label">Type d'utilisateur</label>
                  <select
                    className="input-field"
                    value={user?.user_type || 'eleve'}
                    disabled
                  >
                    <option value="eleve">Élève</option>
                    <option value="professeur">Professeur</option>
                    <option value="adulte">Adulte en reconversion</option>
                  </select>
                </div>
              </div>
            </div>

            {/* Préférences */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Préférences d'apprentissage
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className="label">Niveau par défaut</label>
                  <select
                    className="input-field"
                    value={formData.default_difficulty}
                    onChange={(e) => handleChange('default_difficulty', e.target.value as DifficultyLevel)}
                  >
                    <option value="facile">Facile</option>
                    <option value="moyen">Moyen</option>
                    <option value="difficile">Difficile</option>
                    <option value="expert">Expert</option>
                  </select>
                </div>
                
                <div>
                  <label className="label">Besoins spécifiques</label>
                  <div className="flex flex-wrap gap-2">
                    {(['TDAH', 'dyslexie', 'dyscalculie', 'autisme', 'deficience_visuelle', 'deficience_auditive', 'aucun'] as SpecialNeed[]).map(need => (
                      <button
                        key={need}
                        type="button"
                        onClick={() => toggleSpecialNeed(need)}
                        className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                          formData.special_needs.includes(need)
                            ? 'bg-primary-500 text-white'
                            : 'bg-secondary-100 text-text-secondary hover:bg-secondary-200'
                        }`}
                      >
                        {getSpecialNeedName(need)}
                      </button>
                    ))}
                  </div>
                </div>
                
                <div>
                  <label className="label">Préférences</label>
                  <div className="flex gap-6">
                    <label className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={formData.prefers_audio}
                        onChange={(e) => handleChange('prefers_audio', e.target.checked)}
                        className="w-4 h-4"
                      />
                      <span>Mode audio</span>
                    </label>
                    <label className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={formData.prefers_visual}
                        onChange={(e) => handleChange('prefers_visual', e.target.checked)}
                        className="w-4 h-4"
                      />
                      <span>Mode visuel</span>
                    </label>
                  </div>
                </div>
              </div>
            </div>

            {/* Domaines préférés */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Domaines préférés
              </h2>
              <p className="text-sm text-text-secondary mb-3">
                Sélectionnez les domaines qui vous intéressent.
              </p>
              <div className="flex flex-wrap gap-2">
                {domains.map(domain => (
                  <button
                    key={domain.name}
                    type="button"
                    onClick={() => toggleDomain(domain.name)}
                    className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                      formData.favorite_domains.includes(domain.name)
                        ? 'bg-primary-500 text-white'
                        : 'bg-secondary-100 text-text-secondary hover:bg-secondary-200'
                    }`}
                  >
                    {domain.display_name}
                  </button>
                ))}
              </div>
            </div>

            {/* Centres d'intérêt */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Centres d'intérêt
              </h2>
              <p className="text-sm text-text-secondary mb-3">
                Ajoutez vos centres d'intérêt pour personnaliser les exercices (ex: foot, pizza, musique).
              </p>
              <div className="flex gap-2 mb-3">
                <input
                  type="text"
                  className="input-field flex-1"
                  placeholder="Ajouter un centre d'intérêt..."
                  value={newInterest}
                  onChange={(e) => setNewInterest(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addInterest()}
                />
                <button
                  type="button"
                  onClick={addInterest}
                  className="btn-primary whitespace-nowrap"
                >
                  Ajouter
                </button>
              </div>
              {formData.interests.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {formData.interests.map(interest => (
                    <span
                      key={interest}
                      className="tag flex items-center gap-2"
                    >
                      {interest}
                      <button
                        type="button"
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

            {/* Objectif */}
            <div className="card">
              <h2 className="text-lg font-semibold text-text-primary mb-4">
                Objectif
              </h2>
              <p className="text-sm text-text-secondary mb-3">
                Quel est votre objectif principal ? (ex: "Devenir développeur web", "Passer le brevet")
              </p>
              <textarea
                className="input-field"
                rows={3}
                placeholder="Mon objectif..."
                value={formData.goal || ''}
                onChange={(e) => handleChange('goal', e.target.value)}
              />
            </div>

            {/* Boutons de soumission */}
            <div className="flex gap-4">
              <button
                type="button"
                onClick={() => setIsEditing(false)}
                className="btn-secondary"
              >
                Annuler
              </button>
              <button
                type="submit"
                disabled={isLoading}
                className="btn-primary"
              >
                {isLoading ? 'Enregistrement...' : 'Enregistrer les modifications'}
              </button>
            </div>
          </form>
        )}
      </div>
    </Layout>
  );
}
