"""
FakeGuard - Service de collecte Facebook via Apify
"""
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests
from django.conf import settings
from django.utils.dateparse import parse_datetime

logger = logging.getLogger('facebook_collector')


class ApifyFacebookCollector:
    """Client Apify pour lancer et suivre des collectes Facebook."""

    def __init__(self):
        self.base_url = settings.APIFY_BASE_URL.rstrip('/')
        self.token = settings.APIFY_API_TOKEN
        self.actor_id = settings.APIFY_FACEBOOK_SCRAPER
        self.session = requests.Session()
        self.session.params = {'token': self.token}

    def get_account_info(self, token: Optional[str] = None) -> Dict[str, Any]:
        """Vérifie la validité du token Apify."""
        params = {'token': token or self.token}
        try:
            response = requests.get(
                f'{self.base_url}/users/me',
                params=params,
                timeout=30,
            )
            if response.status_code == 200:
                data = response.json().get('data', response.json())
                return {
                    'valid': True,
                    'username': data.get('username'),
                    'email': data.get('email'),
                }
            return {
                'valid': False,
                'error': response.json().get('error', {}).get('message', response.text),
            }
        except requests.RequestException as exc:
            logger.error('Erreur vérification token Apify: %s', exc)
            return {'valid': False, 'error': str(exc)}

    def collect_facebook_posts(
        self,
        keywords: List[str],
        max_posts: int = 50,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Démarre un acteur Apify pour collecter des publications Facebook."""
        actor_input: Dict[str, Any] = {
            'searchQueries': keywords,
            'maxPosts': max_posts,
            'resultsLimit': max_posts,
        }
        if start_date:
            actor_input['startDate'] = start_date
        if end_date:
            actor_input['endDate'] = end_date

        response = self.session.post(
            f'{self.base_url}/acts/{self.actor_id}/runs',
            json=actor_input,
            timeout=60,
        )
        response.raise_for_status()
        run_data = response.json().get('data', response.json())
        return {'run_id': run_data.get('id'), 'status': run_data.get('status')}

    def get_run_status(self, run_id: str) -> Dict[str, Any]:
        """Retourne le statut d'un run Apify."""
        response = self.session.get(
            f'{self.base_url}/actor-runs/{run_id}',
            timeout=30,
        )
        response.raise_for_status()
        data = response.json().get('data', response.json())
        return {
            'status': data.get('status'),
            'stats': data.get('stats', {}),
            'defaultDatasetId': data.get('defaultDatasetId'),
        }

    def get_run_results(self, run_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère et normalise les publications d'un run terminé."""
        status = self.get_run_status(run_id)
        dataset_id = status.get('defaultDatasetId')
        if not dataset_id:
            return []

        response = self.session.get(
            f'{self.base_url}/datasets/{dataset_id}/items',
            params={'limit': limit, 'format': 'json'},
            timeout=60,
        )
        response.raise_for_status()
        items = response.json()
        if not isinstance(items, list):
            items = items.get('items', [])

        return [self._normalize_post(item) for item in items]

    def _normalize_post(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        """Convertit un item Apify au format attendu par FakeGuard."""
        published = raw.get('time') or raw.get('timestamp') or raw.get('publishedAt')
        published_at = None
        if published:
            if isinstance(published, (int, float)):
                published_at = datetime.fromtimestamp(published)
            else:
                published_at = parse_datetime(str(published))

        return {
            'post_id': str(raw.get('postId') or raw.get('id') or ''),
            'content_type': 'post',
            'content_url': raw.get('url') or raw.get('postUrl') or '',
            'text_content': raw.get('text') or raw.get('message') or '',
            'account_name': raw.get('pageName') or raw.get('user', {}).get('name', 'Inconnu'),
            'account_id': str(raw.get('pageId') or raw.get('userId') or ''),
            'account_url': raw.get('pageUrl') or raw.get('profileUrl') or '',
            'account_followers': raw.get('followersCount'),
            'published_at': published_at,
            'likes_count': raw.get('likes', raw.get('likesCount', 0)) or 0,
            'shares_count': raw.get('shares', raw.get('sharesCount', 0)) or 0,
            'comments_count': raw.get('comments', raw.get('commentsCount', 0)) or 0,
            'reactions_count': raw.get('reactions', raw.get('reactionsCount', 0)) or 0,
            'comments_data': raw.get('comments', []) if isinstance(raw.get('comments'), list) else [],
            'raw_data': raw,
        }
