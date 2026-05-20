"""
FakeGuard - Vues du tableau de bord
Statistiques, graphiques et données pour l'interface admin
"""
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from content_analysis.models import CollectedContent, AnalysisResult, Category, CollectionJob


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """
    Statistiques principales pour le tableau de bord.
    Retourne les KPIs et métriques globales.
    """
    now = timezone.now()
    last_30_days = now - timedelta(days=30)
    last_7_days = now - timedelta(days=7)

    # --- Statistiques générales ---
    total_contents = CollectedContent.objects.count()
    total_analyzed = AnalysisResult.objects.filter(status='completed').count()
    total_harmful = AnalysisResult.objects.filter(
        status='completed'
    ).exclude(predicted_category__key='safe').count()
    pending_analysis = CollectedContent.objects.filter(analysis_result__isnull=True).count()
    pending_validation = AnalysisResult.objects.filter(human_validation='pending').count()

    # --- Statistiques 30 derniers jours ---
    recent_contents = CollectedContent.objects.filter(collected_at__gte=last_30_days).count()
    recent_analyses = AnalysisResult.objects.filter(analyzed_at__gte=last_30_days).count()

    # --- Score de confiance moyen ---
    avg_confidence = AnalysisResult.objects.filter(
        status='completed'
    ).aggregate(avg=Avg('confidence_score'))['avg'] or 0

    # --- Répartition par catégorie ---
    category_distribution = (
        AnalysisResult.objects
        .filter(status='completed', predicted_category__isnull=False)
        .values('predicted_category__key', 'predicted_category__name', 'predicted_category__color_hex')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    # --- Répartition par plateforme ---
    platform_distribution = (
        CollectedContent.objects
        .values('platform')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    # --- Contenus flaggés en attente d'action ---
    flagged_contents = AnalysisResult.objects.filter(
        is_flagged=True,
        human_validation='confirmed'
    ).count()

    return Response({
        'overview': {
            'total_contents': total_contents,
            'total_analyzed': total_analyzed,
            'total_harmful': total_harmful,
            'pending_analysis': pending_analysis,
            'pending_validation': pending_validation,
            'flagged_contents': flagged_contents,
            'avg_confidence': round(avg_confidence * 100, 1),
            'detection_rate': round(total_harmful / total_analyzed * 100, 1) if total_analyzed > 0 else 0,
        },
        'recent': {
            'contents_30d': recent_contents,
            'analyses_30d': recent_analyses,
        },
        'category_distribution': list(category_distribution),
        'platform_distribution': list(platform_distribution),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def timeline_data(request):
    """
    Données temporelles pour les graphiques en courbes.
    Collectes et détections par jour sur les 30 derniers jours.
    """
    days = int(request.query_params.get('days', 30))
    days = min(days, 90)  # Max 90 jours

    now = timezone.now()
    start_date = now - timedelta(days=days)

    # Collectes par jour
    collections_by_day = {}
    detections_by_day = {}

    # Initialiser tous les jours à 0
    for i in range(days):
        day = (start_date + timedelta(days=i)).strftime('%Y-%m-%d')
        collections_by_day[day] = 0
        detections_by_day[day] = 0

    # Remplir avec les données réelles
    contents = CollectedContent.objects.filter(collected_at__gte=start_date).values('collected_at')
    for content in contents:
        day = content['collected_at'].strftime('%Y-%m-%d')
        if day in collections_by_day:
            collections_by_day[day] += 1

    harmful_analyses = AnalysisResult.objects.filter(
        analyzed_at__gte=start_date,
        status='completed'
    ).exclude(predicted_category__key='safe').values('analyzed_at')

    for analysis in harmful_analyses:
        day = analysis['analyzed_at'].strftime('%Y-%m-%d')
        if day in detections_by_day:
            detections_by_day[day] += 1

    timeline = [
        {
            'date': day,
            'collections': collections_by_day[day],
            'detections': detections_by_day[day],
        }
        for day in sorted(collections_by_day.keys())
    ]

    return Response({'timeline': timeline, 'period_days': days})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def contents_list(request):
    """
    Liste paginée des contenus collectés avec leurs analyses.
    Supporte filtrage et recherche.
    """
    queryset = CollectedContent.objects.select_related(
        'analysis_result', 'analysis_result__predicted_category'
    ).order_by('-collected_at')

    # Filtres
    platform = request.query_params.get('platform')
    category = request.query_params.get('category')
    has_analysis = request.query_params.get('has_analysis')
    search = request.query_params.get('search')
    is_harmful = request.query_params.get('is_harmful')

    if platform:
        queryset = queryset.filter(platform=platform)
    if category:
        queryset = queryset.filter(analysis_result__predicted_category__key=category)
    if has_analysis == 'true':
        queryset = queryset.filter(analysis_result__isnull=False)
    elif has_analysis == 'false':
        queryset = queryset.filter(analysis_result__isnull=True)
    if is_harmful == 'true':
        queryset = queryset.exclude(analysis_result__predicted_category__key='safe')
    if search:
        queryset = queryset.filter(
            Q(text_content__icontains=search) |
            Q(account_name__icontains=search) |
            Q(search_keywords__icontains=search)
        )

    # Pagination
    page = int(request.query_params.get('page', 1))
    page_size = min(int(request.query_params.get('page_size', 20)), 50)
    total = queryset.count()
    offset = (page - 1) * page_size
    contents = queryset[offset:offset + page_size]

    data = []
    for content in contents:
        analysis = getattr(content, 'analysis_result', None)
        item = {
            'id': content.id,
            'platform': content.platform,
            'content_type': content.content_type,
            'content_url': content.content_url,
            'text_preview': content.text_content[:200] + '...' if len(content.text_content) > 200 else content.text_content,
            'account_name': content.account_name,
            'account_url': content.account_url,
            'published_at': content.published_at,
            'collected_at': content.collected_at,
            'link_status': content.link_status,
            'language': content.original_language,
            'likes': content.likes_count,
            'shares': content.shares_count,
            'comments': content.comments_count,
            'analysis': None,
        }

        if analysis:
            item['analysis'] = {
                'id': analysis.id,
                'status': analysis.status,
                'category_key': analysis.predicted_category.key if analysis.predicted_category else None,
                'category_name': analysis.predicted_category.name if analysis.predicted_category else None,
                'category_color': analysis.predicted_category.color_hex if analysis.predicted_category else None,
                'confidence_score': analysis.confidence_score,
                'confidence_percentage': round(analysis.confidence_score * 100, 1),
                'detected_keywords': analysis.detected_keywords,
                'is_harmful': analysis.is_harmful,
                'is_flagged': analysis.is_flagged,
                'human_validation': analysis.human_validation,
                'mauritanian_law': analysis.applicable_mauritanian_law,
                'facebook_policy': analysis.applicable_facebook_policy,
            }

        data.append(item)

    return Response({
        'results': data,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def content_detail(request, content_id):
    """Détail complet d'un contenu avec son analyse."""
    try:
        content = CollectedContent.objects.select_related(
            'analysis_result__predicted_category',
            'analysis_result__validated_by',
            'collected_by'
        ).prefetch_related('comments').get(id=content_id)
    except CollectedContent.DoesNotExist:
        return Response({'error': 'Contenu non trouvé.'}, status=404)

    analysis = getattr(content, 'analysis_result', None)

    data = {
        'id': content.id,
        'platform': content.platform,
        'content_type': content.content_type,
        'content_url': content.content_url,
        'text_content': content.text_content,
        'account_name': content.account_name,
        'account_url': content.account_url,
        'account_followers': content.account_followers,
        'published_at': content.published_at,
        'collected_at': content.collected_at,
        'link_status': content.link_status,
        'language': content.original_language,
        'engagement': {
            'likes': content.likes_count,
            'shares': content.shares_count,
            'comments': content.comments_count,
            'reactions': content.reactions_count,
        },
        'comments': [
            {
                'author': c.author_name,
                'text': c.text,
                'published_at': c.published_at,
                'likes': c.likes_count,
            }
            for c in content.comments.all()[:20]
        ],
        'collected_by': content.collected_by.full_name if content.collected_by else None,
        'analysis': None,
    }

    if analysis:
        data['analysis'] = {
            'id': analysis.id,
            'status': analysis.status,
            'category': {
                'key': analysis.predicted_category.key if analysis.predicted_category else None,
                'name': analysis.predicted_category.name if analysis.predicted_category else None,
                'color': analysis.predicted_category.color_hex if analysis.predicted_category else None,
                'severity': analysis.predicted_category.severity if analysis.predicted_category else None,
            },
            'confidence_score': analysis.confidence_score,
            'confidence_percentage': round(analysis.confidence_score * 100, 1),
            'scores_breakdown': analysis.scores_breakdown,
            'detected_keywords': analysis.detected_keywords,
            'model_used': analysis.model_used,
            'analysis_duration_ms': analysis.analysis_duration_ms,
            'analyzed_at': analysis.analyzed_at,
            'is_harmful': analysis.is_harmful,
            'is_high_confidence': analysis.is_high_confidence,
            'is_flagged': analysis.is_flagged,
            'human_validation': analysis.human_validation,
            'validation_notes': analysis.validation_notes,
            'validated_by': analysis.validated_by.full_name if analysis.validated_by else None,
            'validated_at': analysis.validated_at,
            'mauritanian_law': analysis.applicable_mauritanian_law,
            'facebook_policy': analysis.applicable_facebook_policy,
        }

    return Response(data)
