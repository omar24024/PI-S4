"""
FakeGuard - Vues du moteur IA
Endpoints pour l'analyse de contenus
"""
import logging
from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from content_analysis.models import CollectedContent, AnalysisResult, Category
from .analyzer import get_analyzer

logger = logging.getLogger('ai_engine')


def _get_or_create_category(category_key: str) -> Category:
    """Récupère ou crée une catégorie en base de données."""
    defaults = {
        'fake_news': {
            'name': 'Fake News', 'severity': 'high', 'color_hex': '#EF4444',
            'icon': 'alert-triangle',
            'mauritanian_law_reference': 'Loi n° 2016-019 relative à la cybercriminalité - Art. 12 : Diffusion de fausses informations',
            'facebook_policy_reference': 'Politique de confidentialité Facebook - Section "Intégrité et authenticité"',
        },
        'hate_speech': {
            'name': 'Discours de Haine', 'severity': 'critical', 'color_hex': '#DC2626',
            'icon': 'shield-alert',
            'mauritanian_law_reference': 'Code pénal mauritanien - Art. 306 : Incitation à la haine raciale ou religieuse',
            'facebook_policy_reference': 'Standards communautaires Facebook - "Discours haineux"',
        },
        'cyberbullying': {
            'name': 'Cyberharcèlement', 'severity': 'high', 'color_hex': '#F97316',
            'icon': 'user-x',
            'mauritanian_law_reference': 'Loi n° 2016-019 - Art. 15 : Harcèlement électronique',
            'facebook_policy_reference': 'Standards communautaires Facebook - "Intimidation et harcèlement"',
        },
        'disinformation': {
            'name': 'Désinformation', 'severity': 'high', 'color_hex': '#F59E0B',
            'icon': 'info',
            'mauritanian_law_reference': 'Loi n° 2016-019 - Art. 13 : Propagation de fausses nouvelles',
            'facebook_policy_reference': 'Politique de confidentialité Facebook - "Informations erronées"',
        },
        'dangerous_content': {
            'name': 'Contenu Dangereux', 'severity': 'critical', 'color_hex': '#7C3AED',
            'icon': 'zap',
            'mauritanian_law_reference': 'Code pénal mauritanien - Art. 178 : Incitation à la violence',
            'facebook_policy_reference': 'Standards communautaires Facebook - "Violence et incitation"',
        },
        'safe': {
            'name': 'Contenu Sûr', 'severity': 'low', 'color_hex': '#10B981',
            'icon': 'check-circle',
            'mauritanian_law_reference': '',
            'facebook_policy_reference': '',
        },
    }

    cat_defaults = defaults.get(category_key, {
        'name': category_key.replace('_', ' ').title(),
        'severity': 'medium',
        'color_hex': '#3B82F6',
        'icon': 'circle',
    })

    category, _ = Category.objects.get_or_create(
        key=category_key,
        defaults={
            'description': f"Contenu de type {cat_defaults['name']}",
            **cat_defaults
        }
    )
    return category


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_single_content(request):
    """
    Analyse un contenu spécifique par son ID.
    
    Body: {"content_id": 123}
    """
    content_id = request.data.get('content_id')
    if not content_id:
        return Response({'error': 'content_id requis.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        content = CollectedContent.objects.get(id=content_id)
    except CollectedContent.DoesNotExist:
        return Response({'error': 'Contenu non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

    # Vérifier si déjà analysé
    if hasattr(content, 'analysis_result') and content.analysis_result.status == 'completed':
        existing = content.analysis_result
        return Response({
            'already_analyzed': True,
            'content_id': content_id,
            'category': existing.predicted_category.key if existing.predicted_category else 'unknown',
            'confidence': existing.confidence_score,
            'analysis_id': existing.id,
        })

    try:
        analyzer = get_analyzer()

        # Marquer comme en cours
        analysis, _ = AnalysisResult.objects.get_or_create(
            content=content,
            defaults={'confidence_score': 0.0, 'status': 'processing'}
        )
        analysis.status = 'processing'
        analysis.save()

        # Lancer l'analyse
        result = analyzer.analyze_content(content.text_content)

        # Récupérer/créer la catégorie prédite
        category = _get_or_create_category(result['predicted_category'])

        # Sauvegarder les résultats
        analysis.predicted_category = category
        analysis.confidence_score = result['confidence_score']
        analysis.scores_breakdown = result['scores_breakdown']
        analysis.detected_keywords = result['detected_keywords']
        analysis.model_used = result['model_used']
        analysis.analysis_duration_ms = result.get('analysis_duration_ms', 0)
        analysis.status = 'completed'
        analysis.applicable_mauritanian_law = category.mauritanian_law_reference
        analysis.applicable_facebook_policy = category.facebook_policy_reference

        # Marquer pour révision si confiance faible sur contenu nocif
        if result['predicted_category'] != 'safe' and result['confidence_score'] < 0.65:
            analysis.status = 'requires_review'

        analysis.save()

        # Mettre à jour la langue du contenu si détectée
        if result.get('language') and result['language'] != 'unknown':
            content.original_language = result['language']
            content.save(update_fields=['original_language'])

        return Response({
            'success': True,
            'content_id': content_id,
            'analysis_id': analysis.id,
            'category': result['predicted_category'],
            'category_name': category.name,
            'confidence_score': result['confidence_score'],
            'confidence_percentage': round(result['confidence_score'] * 100, 1),
            'scores_breakdown': result['scores_breakdown'],
            'detected_keywords': result['detected_keywords'],
            'language': result['language'],
            'model_used': result['model_used'],
            'status': analysis.status,
            'requires_review': analysis.status == 'requires_review',
            'mauritanian_law': category.mauritanian_law_reference,
            'facebook_policy': category.facebook_policy_reference,
            'is_harmful': result['predicted_category'] != 'safe',
        })

    except Exception as e:
        logger.error(f"Erreur analyse contenu {content_id}: {e}")
        if 'analysis' in locals():
            analysis.status = 'failed'
            analysis.save()
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_text_direct(request):
    """
    Analyse directe d'un texte sans le sauvegarder.
    Utile pour les tests et démonstrations.
    
    Body: {"text": "Texte à analyser"}
    """
    text = request.data.get('text', '').strip()
    if not text:
        return Response({'error': 'Texte requis.'}, status=status.HTTP_400_BAD_REQUEST)
    if len(text) < 5:
        return Response({'error': 'Texte trop court (minimum 5 caractères).'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        analyzer = get_analyzer()
        result = analyzer.analyze_content(text)
        category = _get_or_create_category(result['predicted_category'])

        return Response({
            'text_preview': text[:200] + '...' if len(text) > 200 else text,
            'category': result['predicted_category'],
            'category_name': category.name,
            'confidence_score': result['confidence_score'],
            'confidence_percentage': round(result['confidence_score'] * 100, 1),
            'scores_breakdown': result['scores_breakdown'],
            'detected_keywords': result['detected_keywords'],
            'language': result['language'],
            'model_used': result['model_used'],
            'is_harmful': result['predicted_category'] != 'safe',
            'severity': category.severity,
            'color': category.color_hex,
            'mauritanian_law': category.mauritanian_law_reference,
            'facebook_policy': category.facebook_policy_reference,
        })
    except Exception as e:
        logger.error(f"Erreur analyse directe: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def batch_analyze(request):
    """
    Analyse en lot de tous les contenus en attente.
    Body: {"limit": 20}  // nombre max à analyser
    """
    limit = min(int(request.data.get('limit', 10)), 50)

    # Récupérer les contenus non encore analysés
    pending_contents = CollectedContent.objects.filter(
        analysis_result__isnull=True
    ).order_by('-collected_at')[:limit]

    if not pending_contents:
        return Response({'message': 'Aucun contenu en attente d\'analyse.', 'analyzed': 0})

    analyzer = get_analyzer()
    analyzed_count = 0
    errors = 0

    for content in pending_contents:
        try:
            result = analyzer.analyze_content(content.text_content)
            category = _get_or_create_category(result['predicted_category'])

            AnalysisResult.objects.create(
                content=content,
                predicted_category=category,
                confidence_score=result['confidence_score'],
                scores_breakdown=result['scores_breakdown'],
                detected_keywords=result['detected_keywords'],
                model_used=result['model_used'],
                analysis_duration_ms=result.get('analysis_duration_ms', 0),
                status='completed' if result['confidence_score'] >= 0.65 else 'requires_review',
                applicable_mauritanian_law=category.mauritanian_law_reference,
                applicable_facebook_policy=category.facebook_policy_reference,
            )
            analyzed_count += 1
        except Exception as e:
            logger.error(f"Erreur analyse lot - contenu {content.id}: {e}")
            errors += 1

    return Response({
        'success': True,
        'analyzed': analyzed_count,
        'errors': errors,
        'message': f"{analyzed_count} contenus analysés avec succès."
    })


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def validate_analysis(request, analysis_id):
    """
    Validation humaine d'une analyse IA.
    Permet à l'analyste de confirmer ou corriger la prédiction.
    """
    try:
        analysis = AnalysisResult.objects.get(id=analysis_id)
    except AnalysisResult.DoesNotExist:
        return Response({'error': 'Analyse non trouvée.'}, status=status.HTTP_404_NOT_FOUND)

    validation = request.data.get('validation')  # 'confirmed', 'rejected', 'escalated'
    notes = request.data.get('notes', '')
    corrected_category_key = request.data.get('corrected_category')

    if validation not in ['confirmed', 'rejected', 'escalated']:
        return Response(
            {'error': 'Validation doit être: confirmed, rejected, ou escalated.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    analysis.human_validation = validation
    analysis.validated_by = request.user
    analysis.validated_at = timezone.now()
    analysis.validation_notes = notes

    # Corriger la catégorie si fournie
    if corrected_category_key and corrected_category_key != analysis.predicted_category.key:
        corrected_category = _get_or_create_category(corrected_category_key)
        analysis.predicted_category = corrected_category

    # Marquer pour action si validé comme nocif
    if validation == 'confirmed' and analysis.predicted_category.key != 'safe':
        analysis.is_flagged = True
        analysis.flagged_by = request.user

    analysis.save()

    return Response({
        'success': True,
        'analysis_id': analysis_id,
        'validation': validation,
        'message': 'Validation enregistrée avec succès.'
    })
