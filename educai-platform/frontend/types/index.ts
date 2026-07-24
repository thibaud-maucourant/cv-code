// Types pour l'application EducAI

// Domaines disponibles
export type Domain = 
  | 'maths'
  | 'francais'
  | 'histoire'
  | 'sciences'
  | 'physique'
  | 'chimie'
  | 'geographie'
  | 'anglais'
  | 'code'
  | 'maconnerie'
  | 'batiment'
  | 'cuisine'
  | 'electricite'
  | 'plomberie';

// Niveaux de difficulté
export type DifficultyLevel = 'facile' | 'moyen' | 'difficile' | 'expert';

// Types d'utilisateurs
export type UserType = 'eleve' | 'professeur' | 'adulte';

// Besoins spécifiques
export type SpecialNeed = 
  | 'TDAH'
  | 'dyslexie'
  | 'dyscalculie'
  | 'autisme'
  | 'deficience_visuelle'
  | 'deficience_auditive'
  | 'aucun';

// Modèle pour un exercice
export interface Exercise {
  id: number;
  domain: Domain;
  difficulty: DifficultyLevel;
  question: string;
  theme?: string;
  hint?: string;
  explanation?: string;
  expected_answer?: string;
  expected_answer_type?: 'text' | 'number' | 'code' | 'multiple_choice';
  options?: string[];
  correct_option_index?: number;
  tags?: string[];
  created_at?: string;
  updated_at?: string;
  success_rate?: number;
  attempt_count?: number;
  is_ai_generated?: boolean;
}

// Modèle pour une leçon
export interface Lesson {
  id: number;
  title: string;
  domain: Domain;
  difficulty: DifficultyLevel;
  content: string;
  summary: string;
  exercise_ids?: number[];
  prerequisites?: number[];
  estimated_duration?: number;
  tags?: string[];
  created_at?: string;
  updated_at?: string;
  view_count?: number;
  completion_rate?: number;
}

// Modèle pour un utilisateur
export interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  user_type: UserType;
  profile: UserProfile;
  created_at?: string;
  updated_at?: string;
  is_active?: boolean;
}

// Modèle pour le profil utilisateur
export interface UserProfile {
  favorite_domains: Domain[];
  interests: string[];
  default_difficulty: DifficultyLevel;
  special_needs: SpecialNeed[];
  goal?: string;
  prefers_audio: boolean;
  prefers_visual: boolean;
}

// Modèle pour la progression dans une leçon
export interface LessonProgress {
  user_id: number;
  lesson_id: number;
  is_completed: boolean;
  progress_percentage: number;
  last_accessed?: string;
  notes?: string;
}

// Modèle pour le feedback d'un exercice
export interface ExerciseFeedback {
  is_correct: boolean;
  feedback: string;
  correct_answer?: string;
  explanation?: string;
  suggestions?: string[];
}

// Modèle pour un domaine
export interface DomainInfo {
  name: Domain;
  display_name: string;
  category: 'scolaire' | 'metier';
}

// Props pour les composants

export interface ExerciseCardProps {
  exercise: Exercise;
  onAnswerSubmit?: (exerciseId: number, answer: string) => void;
  showFeedback?: boolean;
}

// État de l'application
export interface AppState {
  currentUser: User | null;
  exercises: Exercise[];
  currentExerciseIndex: number;
  isLoading: boolean;
  error: string | null;
}
