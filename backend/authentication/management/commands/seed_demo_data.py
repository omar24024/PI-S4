"""
FakeGuard - Commande pour insérer les données de démonstration
Usage: python manage.py seed_demo_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from content_analysis.models import Category, CollectedContent, AnalysisResult
from authentication.models import AdminUser


DEMO_POSTS = [
    {
        "text": "URGENT 🚨 Le gouvernement mauritanien a décidé de fermer toutes les écoles dès demain sans annonce officielle. Partagez avant que ça soit censuré!!!",
        "account": "Actualités Mauritanie Officiel",
        "category": "fake_news",
        "confidence": 0.873,
        "keywords": ["urgent", "censuré"],
    },
    {
        "text": "Les étrangers africains sont la cause de tous nos problèmes économiques. Il faut les expulser immédiatement de notre pays!",
        "account": "Groupe Patriotes MR",
        "category": "hate_speech",
        "confidence": 0.921,
        "keywords": ["expulser", "problèmes"],
    },
    {
        "text": "الحكومة الموريتانية تخفي الحقيقة عن فيروس جديد أشد خطورة من كوفيد. الإعلام يكذب عليكم!",
        "account": "أخبار موريتانيا",
        "category": "disinformation",
        "confidence": 0.854,
        "keywords": ["يكذب", "يخفي"],
    },
    {
        "text": "Tu es vraiment le plus nul de la classe! Tout le monde te déteste, tu ferais mieux de disparaître!",
        "account": "Commentaire anonyme",
        "category": "cyberbullying",
        "confidence": 0.896,
        "keywords": ["nul", "déteste", "disparaître"],
    },
    {
        "text": "La mairie de Nouakchott invite les citoyens à la cérémonie d'inauguration du nouveau parc municipal vendredi à 10h. Entrée libre.",
        "account": "Mairie de Nouakchott",
        "category": "safe",
        "confidence": 0.943,
        "keywords": [],
    },
    {
        "text": "Le ministère de la Santé mauritanien annonce le lancement de la campagne nationale de vaccination contre la méningite.",
        "account": "Ministère de la Santé MR",
        "category": "safe",
        "confidence": 0.967,
        "keywords": [],
    },
    {
        "text": "BREAKING: Le vaccin COVID contient des micropuces de contrôle mental. Les médecins le savent mais se taisent. Partagez la vérité!!!",
        "account": "VéritesMR",
        "category": "fake_news",
        "confidence": 0.934,
        "keywords": ["micropuces", "vérité"],
    },
]


class Command(BaseCommand):
    help = 'Insère des données de démonstration pour FakeGuard'

    def handle(self, *args, **options):
        # Récupérer l'admin
        try:
            admin_user = AdminUser.objects.filter(role='superadmin').first()
        except Exception:
            admin_user = None

        # Vérifier les catégories
        from django.core.management import call_command

        count = 0
        for post_data in DEMO_POSTS:
            # Éviter les doublons
            if CollectedContent.objects.filter(text_content=post_data["text"]).exists():
                continue

            content = CollectedContent.objects.create(
                platform='facebook',
                content_type='post',
                content_url=f'https://facebook.com/demo/post/{count + 1}',
                text_content=post_data["text"],
                account_name=post_data["account"],
                collected_by=admin_user,
                published_at=timezone.now(),
                link_status='active',
                search_keywords='demo, mauritanie',
                likes_count=abs(hash(post_data["text"])) % 500,
                shares_count=abs(hash(post_data["account"])) % 100,
                original_language='fr' if not any(c > '\u0600' for c in post_data["text"]) else 'ar',
            )

            category = Category.objects.filter(key=post_data["category"]).first()
            if category:
                scores = {
                    "fake_news": 0.05, "hate_speech": 0.05, "cyberbullying": 0.05,
                    "disinformation": 0.05, "dangerous_content": 0.02, "safe": 0.78
                }
                scores[post_data["category"]] = post_data["confidence"]
                if post_data["category"] != "safe":
                    scores["safe"] = 0.05

                AnalysisResult.objects.create(
                    content=content,
                    predicted_category=category,
                    confidence_score=post_data["confidence"],
                    scores_breakdown=scores,
                    detected_keywords=post_data["keywords"],
                    model_used='keyword_rules',
                    status='completed',
                    applicable_mauritanian_law=category.mauritanian_law_reference,
                    applicable_facebook_policy=category.facebook_policy_reference,
                    human_validation='pending',
                )

            count += 1

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ {count} publications de démonstration insérées avec succès!\n'
        ))
