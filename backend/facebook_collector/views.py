"""
FakeGuard - Vues de collecte Facebook
Endpoints API pour la collecte via Apify
"""
import logging
from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from content_analysis.models import CollectedContent, ContentComment, CollectionJob
from .services import ApifyFacebookCollector

logger = logging.getLogger('facebook_collector')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_collection(request):
    """
    Démarre une collecte de contenus Facebook via Apify.
    
    Body JSON:
    {
        "keywords": ["mauritanie", "fake news"],
        "max_posts": 50,
        "start_date": "2024-01-01",   // optionnel
        "end_date": "2024-12-31"       // optionnel
    }
    """
    keywords = request.data.get('keywords', [])
    max_posts = min(int(request.data.get('max_posts', 50)), 200)
    start_date = request.data.get('start_date')
    end_date = request.data.get('end_date')

    if not keywords or not isinstance(keywords, list):
        return Response(
            {'error': 'Veuillez fournir une liste de mots-clés.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if settings.APIFY_API_TOKEN == 'YOUR_APIFY_TOKEN_HERE':
        return Response(
            {'error': 'Token Apify non configuré. Veuillez configurer APIFY_API_TOKEN dans les paramètres.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )

    collector = ApifyFacebookCollector()

    # Vérifier le token Apify
    account_info = collector.get_account_info(settings.APIFY_API_TOKEN)
    if not account_info.get('valid'):
        return Response(
            {'error': f"Token Apify invalide: {account_info.get('error')}"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    try:
        result = collector.collect_facebook_posts(
            keywords=keywords,
            max_posts=max_posts,
            start_date=start_date,
            end_date=end_date
        )

        # Enregistrer le job de collecte en base
        job = CollectionJob.objects.create(
            apify_run_id=result.get('run_id', ''),
            keywords=keywords,
            platform='facebook',
            max_posts=max_posts,
            status='running',
            started_by=request.user
        )

        return Response({
            'success': True,
            'job_id': job.id,
            'apify_run_id': result.get('run_id'),
            'status': 'running',
            'message': f"Collecte démarrée pour: {', '.join(keywords)}"
        })

    except Exception as e:
        logger.error(f"Erreur démarrage collecte: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def job_status(request, job_id):
    """Vérifie le statut d'un job de collecte."""
    try:
        job = CollectionJob.objects.get(id=job_id, started_by=request.user)
    except CollectionJob.DoesNotExist:
        return Response({'error': 'Job non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

    if job.status == 'completed':
        return Response({
            'job_id': job_id,
            'status': 'completed',
            'posts_collected': job.posts_collected,
            'completed_at': job.completed_at,
        })

    if not job.apify_run_id:
        return Response({'job_id': job_id, 'status': job.status})

    collector = ApifyFacebookCollector()

    try:
        apify_status = collector.get_run_status(job.apify_run_id)
        apify_run_status = apify_status.get('status', 'UNKNOWN')

        if apify_run_status == 'SUCCEEDED':
            # Récupérer et sauvegarder les résultats
            posts = collector.get_run_results(job.apify_run_id, limit=job.max_posts)
            saved_count = _save_posts_to_db(posts, job, request.user)

            job.status = 'completed'
            job.posts_collected = saved_count
            job.completed_at = timezone.now()
            job.save()

            return Response({
                'job_id': job_id,
                'status': 'completed',
                'posts_collected': saved_count,
                'message': f"{saved_count} publications sauvegardées."
            })

        elif apify_run_status in ['FAILED', 'ABORTED']:
            job.status = 'failed'
            job.error_message = f"Run Apify {apify_run_status}"
            job.save()

            return Response({'job_id': job_id, 'status': 'failed', 'error': job.error_message})

        else:
            return Response({
                'job_id': job_id,
                'status': 'running',
                'apify_status': apify_run_status,
                'stats': apify_status.get('stats', {}),
            })

    except Exception as e:
        logger.error(f"Erreur vérification statut job {job_id}: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def manual_content_entry(request):
    """
    Saisie manuelle d'un contenu pour analyse.
    Utile pour analyser un contenu spécifique sans passer par Apify.
    """
    required_fields = ['text_content', 'content_url']
    for field in required_fields:
        if not request.data.get(field):
            return Response(
                {'error': f"Le champ '{field}' est requis."},
                status=status.HTTP_400_BAD_REQUEST
            )

    content = CollectedContent.objects.create(
        platform='manual',
        content_type=request.data.get('content_type', 'post'),
        content_url=request.data.get('content_url'),
        text_content=request.data.get('text_content'),
        account_name=request.data.get('account_name', 'Saisie manuelle'),
        collected_by=request.user,
        link_status='active',
    )

    return Response({
        'success': True,
        'content_id': content.id,
        'message': 'Contenu ajouté avec succès. Prêt pour analyse.'
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def collection_jobs_list(request):
    """Liste des jobs de collecte de l'utilisateur."""
    jobs = CollectionJob.objects.filter(started_by=request.user).order_by('-started_at')[:20]
    data = [
        {
            'id': job.id,
            'keywords': job.keywords,
            'platform': job.platform,
            'status': job.status,
            'posts_collected': job.posts_collected,
            'started_at': job.started_at,
            'completed_at': job.completed_at,
            'max_posts': job.max_posts,
        }
        for job in jobs
    ]
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_apify_token(request):
    """Vérifie que le token Apify est valide."""
    if settings.APIFY_API_TOKEN == 'YOUR_APIFY_TOKEN_HERE':
        return Response({
            'valid': False,
            'message': 'Token Apify non configuré.'
        })

    collector = ApifyFacebookCollector()
    info = collector.get_account_info(settings.APIFY_API_TOKEN)
    return Response(info)


def _save_posts_to_db(posts: list, job: CollectionJob, user) -> int:
    """
    Sauvegarde les posts collectés en base de données.
    Retourne le nombre de posts sauvegardés.
    """
    saved = 0
    for post_data in posts:
        try:
            # Éviter les doublons par post_id
            if post_data.get('post_id'):
                exists = CollectedContent.objects.filter(
                    post_id=post_data['post_id'],
                    platform='facebook'
                ).exists()
                if exists:
                    continue

            content = CollectedContent.objects.create(
                platform='facebook',
                post_id=post_data.get('post_id', ''),
                content_type=post_data.get('content_type', 'post'),
                content_url=post_data.get('content_url', ''),
                text_content=post_data.get('text_content', ''),
                account_name=post_data.get('account_name', 'Inconnu'),
                account_id=post_data.get('account_id', ''),
                account_url=post_data.get('account_url', ''),
                account_followers=post_data.get('account_followers'),
                published_at=post_data.get('published_at'),
                likes_count=post_data.get('likes_count', 0),
                shares_count=post_data.get('shares_count', 0),
                comments_count=post_data.get('comments_count', 0),
                reactions_count=post_data.get('reactions_count', 0),
                search_keywords=', '.join(job.keywords),
                collected_by=user,
                raw_data=post_data.get('raw_data', {}),
                link_status='active',
            )

            # Sauvegarder les commentaires associés
            for comment in post_data.get('comments_data', [])[:10]:
                if comment.get('text'):
                    ContentComment.objects.create(
                        content=content,
                        comment_id=str(comment.get('id', '')),
                        author_name=comment.get('author', comment.get('authorName', 'Inconnu')),
                        text=comment.get('text', ''),
                        published_at=comment.get('date'),
                        likes_count=comment.get('likes', 0),
                    )

            saved += 1

        except Exception as e:
            logger.error(f"Erreur sauvegarde post: {e}")
            continue

    return saved
