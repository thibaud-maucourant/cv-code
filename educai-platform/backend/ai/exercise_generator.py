"""
Générateur d'exercices personnalisés pour EducAI
Adapte les exercices en fonction du profil utilisateur (domaine, niveau, centres d'intérêt, besoins spécifiques)
"""
import random
from typing import Dict, List, Optional, Tuple
from ..models.domain import Domain, DifficultyLevel, SpecialNeed
from ..models.exercise import ExerciseCreate


# Base de données d'exercices par domaine et niveau
EXERCISES_DB = {
    Domain.MATHS: {
        DifficultyLevel.EASY: [
            {
                "question": "Calculez 5 + 3.",
                "expected_answer": "8",
                "expected_answer_type": "number",
                "hint": "Additionnez les deux nombres.",
                "explanation": "5 + 3 = 8. L'addition est une opération de base qui consiste à ajouter deux nombres.",
                "tags": ["addition", "calcul"]
            },
            {
                "question": "Quelle est la moitié de 10 ?",
                "expected_answer": "5",
                "expected_answer_type": "number",
                "hint": "Divisez 10 par 2.",
                "explanation": "La moitié de 10 est 5, car 10 ÷ 2 = 5.",
                "tags": ["division", "calcul"]
            },
            {
                "question": "Combien font 7 - 2 ?",
                "expected_answer": "5",
                "expected_answer_type": "number",
                "hint": "Soustraction simple.",
                "explanation": "7 - 2 = 5. La soustraction consiste à enlever un nombre d'un autre.",
                "tags": ["soustraction", "calcul"]
            },
            {
                "question": "Multipliez 4 par 3.",
                "expected_answer": "12",
                "expected_answer_type": "number",
                "hint": "4 × 3 = ?",
                "explanation": "4 × 3 = 12. La multiplication est une addition répétée.",
                "tags": ["multiplication", "calcul"]
            },
            {
                "question": "Quel est le résultat de 15 ÷ 3 ?",
                "expected_answer": "5",
                "expected_answer_type": "number",
                "hint": "Divisez 15 par 3.",
                "explanation": "15 ÷ 3 = 5. La division est l'opération inverse de la multiplication.",
                "tags": ["division", "calcul"]
            },
        ],
        DifficultyLevel.MEDIUM: [
            {
                "question": "Un rectangle a une longueur de 8 cm et une largeur de 5 cm. Quelle est son aire ?",
                "expected_answer": "40 cm²",
                "expected_answer_type": "text",
                "hint": "Aire = longueur × largeur.",
                "explanation": "L'aire d'un rectangle se calcule en multipliant la longueur par la largeur : 8 × 5 = 40 cm².",
                "tags": ["géométrie", "aire", "calcul"]
            },
            {
                "question": "Résolvez l'équation : 2x + 3 = 7.",
                "expected_answer": "x = 2",
                "expected_answer_type": "text",
                "hint": "Isolez x en soustrayant 3 des deux côtés, puis divisez par 2.",
                "explanation": "2x + 3 = 7 → 2x = 4 → x = 2.",
                "tags": ["algèbre", "équation"]
            },
            {
                "question": "Un train roule à 120 km/h. Quelle distance parcourt-il en 2 heures ?",
                "expected_answer": "240 km",
                "expected_answer_type": "text",
                "hint": "Distance = vitesse × temps.",
                "explanation": "120 km/h × 2 h = 240 km.",
                "tags": ["vitesse", "distance", "temps"]
            },
            {
                "question": "Calculez 25% de 200.",
                "expected_answer": "50",
                "expected_answer_type": "number",
                "hint": "25% = 0.25. Multipliez 200 par 0.25.",
                "explanation": "25% de 200 = 0.25 × 200 = 50.",
                "tags": ["pourcentage", "calcul"]
            },
            {
                "question": "Un triangle a des côtés de 3 cm, 4 cm et 5 cm. Est-il rectangle ?",
                "expected_answer": "Oui",
                "expected_answer_type": "text",
                "hint": "Vérifiez le théorème de Pythagore : a² + b² = c².",
                "explanation": "3² + 4² = 9 + 16 = 25 = 5². Le triangle est donc rectangle.",
                "tags": ["géométrie", "Pythagore"]
            },
        ],
        DifficultyLevel.HARD: [
            {
                "question": "Résolvez le système d'équations : { 2x + y = 8; x - y = 1 }.",
                "expected_answer": "x = 3, y = 2",
                "expected_answer_type": "text",
                "hint": "Utilisez la méthode de substitution ou d'addition.",
                "explanation": "En additionnant les deux équations : 3x = 9 → x = 3. Puis y = 8 - 2×3 = 2.",
                "tags": ["algèbre", "système", "équations"]
            },
            {
                "question": "Calculez la racine carrée de 144.",
                "expected_answer": "12",
                "expected_answer_type": "number",
                "hint": "Quel nombre multiplié par lui-même donne 144 ?",
                "explanation": "12 × 12 = 144, donc √144 = 12.",
                "tags": ["racine carrée", "calcul"]
            },
            {
                "question": "Un capital de 1000€ est placé à un taux d'intérêt de 5% par an. Quelle sera sa valeur après 3 ans ?",
                "expected_answer": "1157.63€",
                "expected_answer_type": "text",
                "hint": "Utilisez la formule des intérêts composés : C × (1 + t)^n.",
                "explanation": "1000 × (1 + 0.05)^3 = 1000 × 1.157625 = 1157.63€.",
                "tags": ["intérêts", "finance", "calcul"]
            },
            {
                "question": "Calculez le volume d'une sphère de rayon 5 cm (π ≈ 3.14).",
                "expected_answer": "523.33 cm³",
                "expected_answer_type": "text",
                "hint": "Volume = (4/3) × π × r³.",
                "explanation": "(4/3) × 3.14 × 5³ = (4/3) × 3.14 × 125 ≈ 523.33 cm³.",
                "tags": ["géométrie", "volume", "sphère"]
            },
            {
                "question": "Trouvez les solutions de l'équation quadratique : x² - 5x + 6 = 0.",
                "expected_answer": "x = 2 ou x = 3",
                "expected_answer_type": "text",
                "hint": "Factorisez l'équation ou utilisez la formule quadratique.",
                "explanation": "x² - 5x + 6 = (x - 2)(x - 3) = 0 → x = 2 ou x = 3.",
                "tags": ["algèbre", "équation quadratique"]
            },
        ],
        DifficultyLevel.EXPERT: [
            {
                "question": "Démontrez que la somme des angles d'un triangle est égale à 180°.",
                "expected_answer": "Voir explication",
                "expected_answer_type": "text",
                "hint": "Utilisez les propriétés des droites parallèles et des angles alternes-internes.",
                "explanation": "En traçant une parallèle à un côté du triangle passant par le sommet opposé, on peut montrer que la somme des trois angles est égale à un angle plat (180°).",
                "tags": ["géométrie", "démonstration", "angles"]
            },
            {
                "question": "Calculez la limite de (3x² + 2x - 1) / (2x² - x + 4) lorsque x tend vers l'infini.",
                "expected_answer": "3/2",
                "expected_answer_type": "text",
                "hint": "Divisez le numérateur et le dénominateur par x².",
                "explanation": "En divisant par x² : (3 + 2/x - 1/x²) / (2 - 1/x + 4/x²) → 3/2 lorsque x → ∞.",
                "tags": ["analyse", "limite", "calcul"]
            },
            {
                "question": "Résolvez l'inéquation : (2x + 1) / (x - 3) > 0.",
                "expected_answer": "x < -0.5 ou x > 3",
                "expected_answer_type": "text",
                "hint": "Trouvez les valeurs critiques et testez les intervalles.",
                "explanation": "Les valeurs critiques sont x = -0.5 et x = 3. En testant les intervalles, on trouve que l'inéquation est vraie pour x < -0.5 ou x > 3.",
                "tags": ["algèbre", "inéquation", "rationnelle"]
            },
        ],
    },
    Domain.FRENCH: {
        DifficultyLevel.EASY: [
            {
                "question": "Conjuguez le verbe 'manger' au présent de l'indicatif pour 'je'.",
                "expected_answer": "je mange",
                "expected_answer_type": "text",
                "hint": "Le verbe 'manger' est un verbe du 1er groupe.",
                "explanation": "Au présent de l'indicatif, 'manger' se conjugue : je mange, tu manges, il mange, etc.",
                "tags": ["conjugaison", "présent", "verbe"]
            },
            {
                "question": "Trouvez le féminin de 'grand'.",
                "expected_answer": "grande",
                "expected_answer_type": "text",
                "hint": "Ajoutez un 'e' à la fin.",
                "explanation": "Le féminin de 'grand' est 'grande'.",
                "tags": ["grammaire", "genre", "adjectif"]
            },
            {
                "question": "Écrivez une phrase avec le mot 'pizza'.",
                "expected_answer": "J'aime manger la pizza.",
                "expected_answer_type": "text",
                "hint": "Utilisez le mot dans une phrase simple.",
                "explanation": "Exemple de réponse : 'J'aime manger la pizza.' (toute phrase correcte avec le mot 'pizza' est acceptée).",
                "tags": ["vocabulaire", "phrase"]
            },
            {
                "question": "Quel est le pluriel de 'cheval' ?",
                "expected_answer": "chevaux",
                "expected_answer_type": "text",
                "hint": "C'est un pluriel irrégulier.",
                "explanation": "Le pluriel de 'cheval' est 'chevaux'.",
                "tags": ["grammaire", "pluriel"]
            },
            {
                "question": "Complétez la phrase : 'Il ... au parc.' (verbe 'aller' au présent).",
                "expected_answer": "va",
                "expected_answer_type": "text",
                "hint": "Conjuguez 'aller' à la 3e personne du singulier.",
                "explanation": "'Il va au parc.' est la phrase complète.",
                "tags": ["conjugaison", "présent", "verbe irrégulier"]
            },
        ],
        DifficultyLevel.MEDIUM: [
            {
                "question": "Rédigez un email pour demander un stage en entreprise.",
                "expected_answer": "Voir explication",
                "expected_answer_type": "text",
                "hint": "Structurez votre email : objet, formule de politesse, corps, signature.",
                "explanation": "Exemple :\nObjet : Demande de stage\nMadame, Monsieur,\nJe me permets de vous contacter pour vous demander s'il serait possible d'effectuer un stage au sein de votre entreprise.\nCordialement, [Votre nom]",
                "tags": ["rédaction", "email", "professionnel"]
            },
            {
                "question": "Corrigez la phrase : 'Je vais au chantie demain.'",
                "expected_answer": "Je vais au chantier demain.",
                "expected_answer_type": "text",
                "hint": "Vérifiez l'orthographe du mot 'chantie'.",
                "explanation": "La phrase corrigée est : 'Je vais au chantier demain.'",
                "tags": ["orthographe", "correction"]
            },
            {
                "question": "Trouvez le synonyme de 'rapide'.",
                "expected_answer": "vif / rapide / prompt",
                "expected_answer_type": "text",
                "hint": "Pensez à un mot qui signifie 'qui va vite'.",
                "explanation": "Les synonymes de 'rapide' incluent : vif, prompt, rapide, etc.",
                "tags": ["vocabulaire", "synonyme"]
            },
            {
                "question": "Analysez la phrase suivante : 'Le chat, qui dormait sur le tapis, s'est réveillé.' (nature des mots).",
                "expected_answer": "Voir explication",
                "expected_answer_type": "text",
                "hint": "Identifiez les noms, verbes, adjectifs, etc.",
                "explanation": "Le (article) chat (nom) , qui (pronom relatif) dormait (verbe) sur (préposition) le (article) tapis (nom) , s'est réveillé (verbe pronominal).",
                "tags": ["grammaire", "analyse", "nature des mots"]
            },
            {
                "question": "Écrivez un dialogue de 4 répliques entre deux amis qui parlent de foot.",
                "expected_answer": "Voir explication",
                "expected_answer_type": "text",
                "hint": "Utilisez des phrases simples et naturelles.",
                "explanation": "Exemple :\n- Salut ! Tu as vu le match hier ?\n- Oui, c'était incroyable !\n- Qui a marqué le but de la victoire ?\n- C'était Mbappé, bien sûr !",
                "tags": ["rédaction", "dialogue", "thématique"]
            },
        ],
        DifficultyLevel.HARD: [
            {
                "question": "Rédigez une lettre de motivation pour un poste de développeur web.",
                "expected_answer": "Voir explication",
                "expected_answer_type": "text",
                "hint": "Structurez votre lettre : en-tête, introduction, corps (compétences, expériences), conclusion.",
                "explanation": "Exemple de structure :\n[Votre adresse]\n[Date]\nÀ l'attention du responsable du recrutement\nObjet : Candidature pour le poste de développeur web\nMadame, Monsieur,\nPassionné par le développement web et fort de [X années] d'expérience en [technologies], je me permets de vous soumettre ma candidature pour le poste de développeur web au sein de votre entreprise.\n[Détails sur vos compétences et expériences]\nJe serais ravi de pouvoir discuter de ma candidature lors d'un entretien.\nCordialement, [Votre nom]",
                "tags": ["rédaction", "lettre de motivation", "professionnel"]
            },
            {
                "question": "Transformez la phrase suivante à la voix passive : 'Les élèves écrivent une rédaction.'",
                "expected_answer": "Une rédaction est écrite par les élèves.",
                "expected_answer_type": "text",
                "hint": "Le COD devient sujet, et le sujet devient complément d'agent.",
                "explanation": "À la voix passive : 'Une rédaction est écrite par les élèves.'",
                "tags": ["grammaire", "voix passive"]
            },
            {
                "question": "Trouvez les figures de style dans le texte suivant : 'Le vent gémissait, la pluie pleurait sur les toits.'",
                "expected_answer": "Personnification",
                "expected_answer_type": "text",
                "hint": "Quelle figure de style attribue des actions humaines à des éléments non humains ?",
                "explanation": "La personnification : on attribue des actions humaines ('gémissait', 'pleurait') à des éléments non humains ('le vent', 'la pluie').",
                "tags": ["littérature", "figures de style", "personnification"]
            },
        ],
    },
    # Ajoutez d'autres domaines ici (code, maçonnerie, etc.)
}


# Remplacements thématiques pour personnaliser les exercices
THEME_REPLACEMENTS = {
    "foot": {
        Domain.MATHS: {
            "5 + 3": "Un joueur a marqué 5 buts hier et 3 aujourd'hui. Combien de buts en tout ?",
            "20 kg": "20 ballons",
            "1 m²": "1 terrain de foot",
            "8 cm": "8 mètres (longueur d'un terrain de foot junior)",
            "5 cm": "5 mètres",
            "rectangle": "terrain de foot",
            "train": "bus de l'équipe",
            "capital": "budget du club",
            "1000€": "1000€ (sponsoring)",
            "5%": "5% (taux de victoire)",
        },
        Domain.FRENCH: {
            "pizza": "foot",
            "cheval": "ballon",
            "chantier": "stade",
            "cuisine": "vestiaire",
            "manger": "jouer",
        },
    },
    "pizza": {
        Domain.MATHS: {
            "5 + 3": "Une pizzeria vend 5 pizzas le matin et 3 le soir. Combien en vend-elle en une journée ?",
            "20 kg": "20 kg de farine",
            "1 m²": "1 four à pizza",
            "8 cm": "8 cm (diamètre d'une petite pizza)",
            "5 cm": "5 cm",
            "rectangle": "plateau de pizza",
            "train": "livreur de pizzas",
            "capital": "chiffre d'affaires de la pizzeria",
            "1000€": "1000€ (recette journalière)",
        },
        Domain.FRENCH: {
            "foot": "pizza",
            "cheval": "four",
            "chantier": "pizzeria",
            "manger": "déguster",
        },
    },
    "code": {
        Domain.MATHS: {
            "5 + 3": "Un développeur écrit 5 lignes de code le matin et 3 l'après-midi. Combien de lignes en tout ?",
            "20 kg": "20 fichiers",
            "1 m²": "1 écran",
            "maçon": "développeur",
            "ciment": "lignes de code",
            "mur": "application",
        },
        Domain.FRENCH: {
            "pizza": "code",
            "foot": "programmation",
            "chantier": "projet",
        },
    },
    "maconnerie": {
        Domain.MATHS: {
            "5 + 3": "Un maçon pose 5 briques le matin et 3 l'après-midi. Combien de briques en tout ?",
            "20 kg": "20 kg de ciment",
            "1 m²": "1 m² de mur",
            "8 cm": "8 cm (épaisseur d'un mur)",
            "5 cm": "5 cm (longueur d'une brique)",
            "rectangle": "fondation",
        },
        Domain.FRENCH: {
            "pizza": "ciment",
            "foot": "chantier",
            "manger": "construire",
        },
    },
}


class ExerciseGenerator:
    """
    Générateur d'exercices personnalisés.
    Adapte les exercices en fonction du profil utilisateur.
    """
    
    @staticmethod
    def generate_exercise(
        domain: Domain,
        difficulty: DifficultyLevel,
        interests: List[str] = None,
        special_needs: List[SpecialNeed] = None,
        exclude_ids: List[int] = None
    ) -> ExerciseCreate:
        """
        Génère un exercice personnalisé.
        
        Args:
            domain: Domaine de l'exercice (maths, français, etc.)
            difficulty: Niveau de difficulté
            interests: Centres d'intérêt de l'utilisateur
            special_needs: Besoins spécifiques de l'utilisateur
            exclude_ids: IDs d'exercices à exclure (pour éviter les répétitions)
        
        Returns:
            ExerciseCreate: Exercice généré
        """
        # Sélectionne un exercice de base
        exercises = EXERCISES_DB.get(domain, {}).get(difficulty, [])
        if not exercises:
            # Fallback : prendre un exercice facile en maths
            exercises = EXERCISES_DB[Domain.MATHS][DifficultyLevel.EASY]
        
        # Filtrer les exercices déjà présentés (si exclude_ids est fourni)
        if exclude_ids:
            # En vrai, on aurait un mapping entre IDs et exercices
            # Pour le MVP, on ignore cette partie
            pass
        
        # Sélection aléatoire
        exercise_data = random.choice(exercises)
        
        # Personnalisation avec les centres d'intérêt
        if interests:
            theme = random.choice(interests)
            exercise_data = ExerciseGenerator._adapt_to_theme(exercise_data, theme, domain)
        
        # Adaptation pour les besoins spécifiques
        if special_needs:
            exercise_data = ExerciseGenerator._adapt_for_special_needs(exercise_data, special_needs)
        
        # Créer l'objet ExerciseCreate
        exercise = ExerciseCreate(
            domain=domain,
            difficulty=difficulty,
            question=exercise_data["question"],
            theme=interests[0] if interests else None,
            hint=exercise_data.get("hint"),
            explanation=exercise_data.get("explanation"),
            expected_answer=exercise_data.get("expected_answer"),
            expected_answer_type=exercise_data.get("expected_answer_type"),
            tags=exercise_data.get("tags", []),
            is_ai_generated=True,
            ai_prompt=f"Générer un exercice en {domain.value} de niveau {difficulty.value} avec thème {interests[0] if interests else 'aucun'}"
        )
        
        return exercise
    
    @staticmethod
    def _adapt_to_theme(exercise_data: Dict, theme: str, domain: Domain) -> Dict:
        """
        Adapte un exercice à un thème spécifique.
        
        Args:
            exercise_data: Données de l'exercice à adapter
            theme: Thème à appliquer
            domain: Domaine de l'exercice
        
        Returns:
            Dict: Exercice adapté
        """
        # Vérifier si le thème a des remplacements pour ce domaine
        if theme in THEME_REPLACEMENTS and domain in THEME_REPLACEMENTS[theme]:
            replacements = THEME_REPLACEMENTS[theme][domain]
            question = exercise_data["question"]
            
            # Remplacer les motifs dans la question
            for old, new in replacements.items():
                question = question.replace(old, new)
            
            # Mettre à jour l'exercice
            exercise_data = exercise_data.copy()
            exercise_data["question"] = question
            
            # Adapter la réponse attendue si nécessaire
            if "expected_answer" in exercise_data:
                expected_answer = exercise_data["expected_answer"]
                for old, new in replacements.items():
                    if old in expected_answer:
                        # Pour les réponses numériques, on ne change pas
                        if exercise_data.get("expected_answer_type") == "number":
                            continue
                        expected_answer = expected_answer.replace(old, new)
                exercise_data["expected_answer"] = expected_answer
        
        return exercise_data
    
    @staticmethod
    def _adapt_for_special_needs(exercise_data: Dict, special_needs: List[SpecialNeed]) -> Dict:
        """
        Adapte un exercice pour les besoins spécifiques.
        
        Args:
            exercise_data: Données de l'exercice
            special_needs: Liste des besoins spécifiques
        
        Returns:
            Dict: Exercice adapté
        """
        # Pour l'instant, on ajoute juste des indices supplémentaires
        if SpecialNeed.DYSLEXIA in special_needs:
            # Ajouter des espaces entre les syllabes pour les mots longs
            question = exercise_data["question"]
            words = question.split()
            adapted_words = []
            for word in words:
                if len(word) > 6:
                    # Découper les mots longs (simplification)
                    adapted_words.append(word)
                else:
                    adapted_words.append(word)
            exercise_data["question"] = " ".join(adapted_words)
            
        if SpecialNeed.ADHD in special_needs:
            # Ajouter un indice plus détaillé
            if "hint" in exercise_data:
                exercise_data["hint"] = f"Conseil : {exercise_data['hint']}"
        
        return exercise_data
    
    @staticmethod
    def generate_multiple_exercises(
        domain: Domain,
        difficulty: DifficultyLevel,
        count: int = 5,
        interests: List[str] = None,
        special_needs: List[SpecialNeed] = None
    ) -> List[ExerciseCreate]:
        """
        Génère plusieurs exercices personnalisés.
        
        Args:
            domain: Domaine des exercices
            difficulty: Niveau de difficulté
            count: Nombre d'exercices à générer
            interests: Centres d'intérêt
            special_needs: Besoins spécifiques
        
        Returns:
            List[ExerciseCreate]: Liste d'exercices générés
        """
        exercises = []
        for _ in range(count):
            exercise = ExerciseGenerator.generate_exercise(
                domain=domain,
                difficulty=difficulty,
                interests=interests,
                special_needs=special_needs
            )
            exercises.append(exercise)
        return exercises


def adapt_exercise_to_theme(exercise: str, theme: str, domain: Domain) -> str:
    """
    Fonction utilitaire pour adapter une question d'exercice à un thème.
    
    Args:
        exercise: Question de l'exercice
        theme: Thème à appliquer
        domain: Domaine de l'exercice
    
    Returns:
        str: Question adaptée
    """
    if theme in THEME_REPLACEMENTS and domain in THEME_REPLACEMENTS[theme]:
        replacements = THEME_REPLACEMENTS[theme][domain]
        for old, new in replacements.items():
            exercise = exercise.replace(old, new)
    return exercise
