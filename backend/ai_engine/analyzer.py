"""
FakeGuard - Moteur d'IA pour la détection de contenus nocifs
Utilise des transformers multilingues (français + arabe + hassaniya)
"""
import re
import time
import logging
import unicodedata
from typing import Dict, List, Tuple

logger = logging.getLogger('ai_engine')

# Mots-clés et règles pour la détection - Approche hybride (règles + ML)
# Cette approche garantit le fonctionnement même sans modèles pré-entraînés

HARMFUL_KEYWORDS = {
    'fake_news': {
        'fr': [
            'faux', 'mensonge', 'rumeur', 'non vérifié', 'intox', 'hoax',
            'complot', 'manipulé', 'trucage', 'propagande', 'fake', 'falsifié',
            'démentir', 'démenti', 'contrevérité', 'canular',
        ],
        'ar': [
            'أخبار كاذبة', 'معلومة مزيفة', 'شائعة', 'كذب', 'تضليل',
            'مزيف', 'خدعة', 'خبر زائف', 'تلفيق', 'ادعاء كاذب',
        ],
    },
    'hate_speech': {
        'fr': [
            'haine', 'raciste', 'discrimination', 'inférieur', 'sous-homme',
            'traître', 'envahisseur', 'parasite', 'vermine', 'expulser',
            'immigré', 'étranger sale', 'terroriste', 'ennemi',
        ],
        'ar': [
            'كره', 'عنصرية', 'تمييز', 'حقد', 'ازدراء', 'كافر', 'مهاجر',
            'أجنبي', 'طرد', 'تكفير', 'نجس', 'حرام',
        ],
    },
    'cyberbullying': {
        'fr': [
            'harcèlement', 'menace', 'intimider', 'humilier', 'insulte',
            'idiot', 'nul', 'suicide', 'crève', 'tue-toi', 'perdant',
            'dénonce', 'exposer', 'humiliation publique',
        ],
        'ar': [
            'تهديد', 'مضايقة', 'إهانة', 'تنمر', 'احتقار', 'استهزاء',
            'سأقتلك', 'سأؤذيك', 'شخصية سيئة',
        ],
    },
    'disinformation': {
        'fr': [
            'désinformation', 'infox', 'manipulation', 'trompeur',
            'santé dangereuse', 'vaccin tueur', 'complot mondial',
            'gouvernement cache', 'médias mentent', 'vérité cachée',
        ],
        'ar': [
            'تضليل', 'خداع', 'التلاعب', 'مؤامرة', 'نظرية المؤامرة',
            'الحكومة تخفي', 'الإعلام يكذب',
        ],
    },
    'dangerous_content': {
        'fr': [
            'comment fabriquer', 'recette bombe', 'drogue', 'trafic',
            'contrebande', 'arnaque', 'fraude', 'escroquerie',
            'blanchiment', 'terrorisme', 'attentat', 'explosif',
        ],
        'ar': [
            'إرهاب', 'مواد متفجرة', 'تجارة مخدرات', 'تهريب', 'احتيال',
            'غسيل أموال',
        ],
    },
}

# Mots-clés positifs (indicateurs de contenu sûr et factuel)
SAFE_INDICATORS = [
    'officiel', 'confirmé', 'annonce officielle', 'ministère', 'gouvernement mauritanien',
    'communiqué', 'décision officielle', 'approuvé', 'certifié', 'vérifié',
]


class FakeGuardAnalyzer:
    """
    Analyseur principal de contenus nocifs.
    
    Architecture hybride :
    1. Règles basées sur mots-clés (rapide, multilingual)
    2. Modèles ML si disponibles (transformers)
    3. Score de confiance combiné
    """

    def __init__(self):
        self.ml_model = None
        self.ml_available = False
        self._try_load_ml_model()

    def _try_load_ml_model(self):
        """
        Tente de charger le modèle ML.
        Si non disponible, utilise uniquement les règles.
        """
        try:
            from transformers import pipeline
            # Modèle multilingue léger pour la classification de texte
            self.ml_model = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                return_all_scores=True,
                max_length=512,
                truncation=True,
            )
            self.ml_available = True
            logger.info("Modèle ML chargé avec succès: XLM-RoBERTa multilingual")
        except Exception as e:
            logger.warning(f"Modèle ML non disponible, utilisation des règles seules: {e}")
            self.ml_available = False

    def preprocess_text(self, text: str) -> str:
        """Nettoie et normalise le texte avant analyse."""
        if not text:
            return ""

        # Normaliser les caractères Unicode (arabe, hassaniya)
        text = unicodedata.normalize('NFC', text)

        # Supprimer les URLs (garder le contexte textuel)
        text = re.sub(r'http[s]?://\S+', '[URL]', text)

        # Supprimer les mentions et hashtags
        text = re.sub(r'@\w+', '[MENTION]', text)
        text = re.sub(r'#(\w+)', r'\1', text)  # Garder le mot du hashtag

        # Normaliser les espaces
        text = ' '.join(text.split())

        return text.lower().strip()

    def detect_language(self, text: str) -> str:
        """Détecte la langue du texte (fr, ar, hsn, mixed)."""
        if not text:
            return 'unknown'

        # Détection basique par script
        arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
        latin_chars = len(re.findall(r'[a-zA-ZÀ-ÿ]', text))
        total = len(text.replace(' ', ''))

        if total == 0:
            return 'unknown'

        arabic_ratio = arabic_chars / total
        latin_ratio = latin_chars / total

        # Heuristique hassaniya : mélange arabe avec caractères latins spéciaux
        # Le hassaniya s'écrit souvent avec l'alphabet arabe
        if arabic_ratio > 0.6:
            return 'ar'  # Arabe ou hassaniya
        elif latin_ratio > 0.6:
            return 'fr'
        elif arabic_ratio > 0.3 and latin_ratio > 0.3:
            return 'mixed'
        else:
            return 'unknown'

    def keyword_analysis(self, text: str, language: str) -> Dict[str, float]:
        """
        Analyse basée sur les mots-clés nocifs.
        Retourne un score par catégorie (0.0 - 1.0).
        """
        text_lower = text.lower()
        scores = {}

        # Langues à vérifier selon la langue détectée
        langs_to_check = ['fr', 'ar'] if language in ['fr', 'ar', 'mixed', 'unknown'] else ['fr']

        for category, lang_keywords in HARMFUL_KEYWORDS.items():
            category_score = 0.0
            total_matches = 0

            for lang, keywords in lang_keywords.items():
                if lang in langs_to_check:
                    matches = sum(1 for kw in keywords if kw in text_lower)
                    total_matches += matches

            # Normaliser le score (logarithmique pour éviter la saturation)
            if total_matches > 0:
                import math
                category_score = min(0.3 + (math.log1p(total_matches) * 0.2), 0.95)

            scores[category] = round(category_score, 3)

        return scores

    def analyze_content(self, text: str) -> Dict:
        """
        Analyse principale d'un contenu textuel.
        
        Retourne:
        {
            'predicted_category': str,
            'confidence_score': float,
            'scores_breakdown': dict,
            'detected_keywords': list,
            'language': str,
            'model_used': str,
            'analysis_duration_ms': int
        }
        """
        start_time = time.time()

        if not text or len(text.strip()) < 5:
            return self._empty_result("Texte trop court pour analyse")

        # 1. Prétraitement
        processed_text = self.preprocess_text(text)
        language = self.detect_language(text)

        # 2. Analyse par mots-clés
        keyword_scores = self.keyword_analysis(processed_text, language)

        # 3. Analyse ML si disponible
        ml_scores = {}
        if self.ml_available and self.ml_model:
            try:
                ml_scores = self._ml_analysis(processed_text[:512])
            except Exception as e:
                logger.warning(f"Erreur analyse ML: {e}")

        # 4. Combiner les scores
        final_scores = self._combine_scores(keyword_scores, ml_scores)

        # 5. Déterminer la catégorie principale
        predicted_category, confidence = self._get_top_category(final_scores)

        # 6. Extraire les mots-clés détectés
        detected_keywords = self._extract_detected_keywords(processed_text, predicted_category)

        duration_ms = int((time.time() - start_time) * 1000)

        return {
            'predicted_category': predicted_category,
            'confidence_score': round(confidence, 4),
            'scores_breakdown': final_scores,
            'detected_keywords': detected_keywords,
            'language': language,
            'model_used': 'hybrid_rules_ml' if self.ml_available else 'keyword_rules',
            'analysis_duration_ms': duration_ms,
        }

    def _ml_analysis(self, text: str) -> Dict[str, float]:
        """Analyse avec le modèle ML (transformers)."""
        try:
            results = self.ml_model(text)
            # Mapper les labels du modèle vers nos catégories
            ml_scores = {}
            if isinstance(results, list) and results:
                for item in results[0]:
                    label = item.get('label', '').upper()
                    score = item.get('score', 0)
                    if 'NEG' in label or label in ['NEGATIVE', 'HATE', 'OFFENSIVE']:
                        ml_scores['hate_speech'] = max(ml_scores.get('hate_speech', 0), score * 0.6)
                        ml_scores['cyberbullying'] = max(ml_scores.get('cyberbullying', 0), score * 0.4)
            return ml_scores
        except Exception:
            return {}

    def _combine_scores(self, keyword_scores: Dict, ml_scores: Dict) -> Dict[str, float]:
        """Combine les scores des règles et du ML."""
        combined = {}
        all_categories = set(keyword_scores.keys()) | set(ml_scores.keys())

        for cat in all_categories:
            kw_score = keyword_scores.get(cat, 0.0)
            ml_score = ml_scores.get(cat, 0.0)

            if ml_score > 0:
                combined[cat] = round((kw_score * 0.5) + (ml_score * 0.5), 3)
            else:
                combined[cat] = kw_score

        # Calculer le score "safe" comme complément
        max_harmful = max(combined.values()) if combined else 0
        combined['safe'] = round(max(0.0, 1.0 - max_harmful), 3)

        return combined

    def _get_top_category(self, scores: Dict[str, float]) -> Tuple[str, float]:
        """Retourne la catégorie avec le score le plus élevé."""
        if not scores:
            return ('safe', 0.95)

        top_category = max(scores, key=scores.get)
        top_score = scores[top_category]

        # Si aucun contenu nocif détecté avec confiance suffisante
        if top_category != 'safe' and top_score < 0.25:
            return ('safe', scores.get('safe', 0.85))

        return (top_category, top_score)

    def _extract_detected_keywords(self, text: str, category: str) -> List[str]:
        """Extrait les mots-clés nocifs détectés dans le texte."""
        if category == 'safe' or category not in HARMFUL_KEYWORDS:
            return []

        found_keywords = []
        lang_keywords = HARMFUL_KEYWORDS.get(category, {})

        for lang, keywords in lang_keywords.items():
            for kw in keywords:
                if kw in text:
                    found_keywords.append(kw)

        return found_keywords[:10]  # Limiter à 10 mots-clés

    def _empty_result(self, reason: str) -> Dict:
        """Résultat vide pour textes non analysables."""
        return {
            'predicted_category': 'safe',
            'confidence_score': 0.5,
            'scores_breakdown': {'safe': 0.5},
            'detected_keywords': [],
            'language': 'unknown',
            'model_used': 'none',
            'analysis_duration_ms': 0,
            'note': reason,
        }

    def batch_analyze(self, texts: List[str]) -> List[Dict]:
        """Analyse en lot pour plusieurs textes."""
        results = []
        for i, text in enumerate(texts):
            logger.debug(f"Analyse en lot: {i+1}/{len(texts)}")
            results.append(self.analyze_content(text))
        return results


# Instance singleton du moteur d'analyse
_analyzer_instance = None


def get_analyzer() -> FakeGuardAnalyzer:
    """Retourne l'instance singleton du moteur d'analyse."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = FakeGuardAnalyzer()
    return _analyzer_instance
