"""
FakeGuard - Modèles de contenu et d'analyse
Tables principales : contenus, analyses, catégories, résultats IA
"""
from django.db import models
from django.utils import timezone
from authentication.models import AdminUser


class Category(models.Model):
    """Catégories de contenus nocifs."""

    CATEGORY_KEYS = [
        ('fake_news', 'Fake News'),
        ('hate_speech', 'Discours de Haine'),
        ('cyberbullying', 'Cyberharcèlement'),
        ('disinformation', 'Désinformation'),
        ('dangerous_content', 'Contenu Dangereux'),
        ('safe', 'Contenu Sûr'),
    ]

    SEVERITY_LEVELS = [
        ('low', 'Faible'),
        ('medium', 'Modéré'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ]

    key = models.CharField(max_length=30, unique=True, choices=CATEGORY_KEYS)
    name = models.CharField(max_length=100, verbose_name="Nom")
    description = models.TextField(verbose_name="Description")
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS, default='medium')
    color_hex = models.CharField(max_length=7, default='#3B82F6', help_text="Couleur HEX pour l'interface")
    icon = models.CharField(max_length=50, default='alert-circle', help_text="Icône Lucide React")
    is_active = models.BooleanField(default=True)

    # Texte juridique mauritanien applicable
    mauritanian_law_reference = models.TextField(
        blank=True,
        verbose_name="Référence juridique mauritanienne",
        help_text="Articles de loi mauritaniens applicables"
    )

    # Politique Facebook potentiellement violée
    facebook_policy_reference = models.TextField(
        blank=True,
        verbose_name="Politique Facebook applicable"
    )

    class Meta:
        db_table = 'fg_categories'
        verbose_name = "Catégorie"

    def __str__(self):
        return self.name


class CollectedContent(models.Model):
    """Contenu collecté depuis les réseaux sociaux (Facebook via Apify)."""

    PLATFORM_CHOICES = [
        ('facebook', 'Facebook'),
        ('tiktok', 'TikTok'),          # Prévu pour intégration future
        ('twitter', 'Twitter/X'),       # Prévu pour intégration future
        ('manual', 'Saisie manuelle'),
    ]

    CONTENT_TYPE_CHOICES = [
        ('post', 'Publication'),
        ('comment', 'Commentaire'),
        ('video', 'Vidéo'),
        ('image', 'Image'),
        ('audio', 'Audio'),
        ('live', 'Live'),
        ('story', 'Story'),
        ('reel', 'Reel'),
    ]

    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('deleted', 'Supprimé'),
        ('inaccessible', 'Inaccessible'),
        ('restricted', 'Restreint'),
        ('unknown', 'Inconnu'),
    ]

    LANGUAGE_CHOICES = [
        ('fr', 'Français'),
        ('ar', 'Arabe'),
        ('hsn', 'Hassaniya'),
        ('en', 'Anglais'),
        ('mixed', 'Multilingue'),
        ('unknown', 'Inconnu'),
    ]

    # Informations de base
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='facebook')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='post')
    content_url = models.URLField(max_length=500, verbose_name="Lien vers le contenu")
    post_id = models.CharField(max_length=200, blank=True, verbose_name="ID de la publication")

    # Texte du contenu
    text_content = models.TextField(verbose_name="Texte du contenu")
    original_language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='unknown')

    # Informations du compte auteur
    account_name = models.CharField(max_length=200, verbose_name="Nom du compte")
    account_id = models.CharField(max_length=200, blank=True)
    account_url = models.URLField(max_length=500, blank=True)
    account_followers = models.IntegerField(null=True, blank=True, verbose_name="Nombre d'abonnés")

    # Dates
    published_at = models.DateTimeField(null=True, blank=True, verbose_name="Date de publication")
    collected_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de collecte")

    # Statut du lien
    link_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unknown')
    link_checked_at = models.DateTimeField(null=True, blank=True)

    # Métriques d'engagement
    likes_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    reactions_count = models.IntegerField(default=0)

    # Mots-clés de recherche utilisés pour collecter ce contenu
    search_keywords = models.CharField(max_length=500, blank=True)

    # Collecté par
    collected_by = models.ForeignKey(
        AdminUser, on_delete=models.SET_NULL, null=True,
        related_name='collected_contents'
    )

    # Données brutes de l'API Apify
    raw_data = models.JSONField(default=dict, blank=True, verbose_name="Données brutes Apify")

    class Meta:
        db_table = 'fg_collected_contents'
        ordering = ['-collected_at']
        verbose_name = "Contenu collecté"
        indexes = [
            models.Index(fields=['platform', 'collected_at']),
            models.Index(fields=['account_name']),
            models.Index(fields=['link_status']),
        ]

    def __str__(self):
        return f"[{self.platform}] {self.account_name} - {self.collected_at.strftime('%d/%m/%Y')}"


class ContentComment(models.Model):
    """Commentaires associés à un contenu collecté."""

    content = models.ForeignKey(CollectedContent, on_delete=models.CASCADE, related_name='comments')
    comment_id = models.CharField(max_length=200, blank=True)
    author_name = models.CharField(max_length=200)
    text = models.TextField()
    published_at = models.DateTimeField(null=True, blank=True)
    likes_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'fg_content_comments'

    def __str__(self):
        return f"Commentaire de {self.author_name}"


class AnalysisResult(models.Model):
    """Résultats d'analyse IA pour un contenu collecté."""

    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours d\'analyse'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
        ('requires_review', 'Nécessite une révision'),
    ]

    VALIDATION_CHOICES = [
        ('pending', 'En attente de validation'),
        ('confirmed', 'Confirmé par l\'analyste'),
        ('rejected', 'Rejeté par l\'analyste'),
        ('escalated', 'Escaladé'),
    ]

    content = models.OneToOneField(
        CollectedContent, on_delete=models.CASCADE,
        related_name='analysis_result'
    )

    # Résultat principal
    predicted_category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True,
        related_name='analysis_results'
    )
    confidence_score = models.FloatField(verbose_name="Score de confiance (0-1)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Scores détaillés par catégorie
    scores_breakdown = models.JSONField(
        default=dict,
        verbose_name="Scores par catégorie",
        help_text="{'fake_news': 0.87, 'hate_speech': 0.12, ...}"
    )

    # Mots-clés détectés
    detected_keywords = models.JSONField(default=list, verbose_name="Mots-clés détectés")

    # Modèle IA utilisé
    model_used = models.CharField(max_length=100, blank=True)
    model_version = models.CharField(max_length=50, blank=True)

    # Dates
    analyzed_at = models.DateTimeField(auto_now_add=True)
    analysis_duration_ms = models.IntegerField(null=True, verbose_name="Durée analyse (ms)")

    # Validation humaine
    human_validation = models.CharField(max_length=20, choices=VALIDATION_CHOICES, default='pending')
    validated_by = models.ForeignKey(
        AdminUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='validations'
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    validation_notes = models.TextField(blank=True, verbose_name="Notes de l'analyste")

    # Contexte juridique et politique
    applicable_mauritanian_law = models.TextField(blank=True)
    applicable_facebook_policy = models.TextField(blank=True)

    # Signalement
    is_flagged = models.BooleanField(default=False, verbose_name="Signalé pour action")
    flagged_by = models.ForeignKey(
        AdminUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='flagged_analyses'
    )

    class Meta:
        db_table = 'fg_analysis_results'
        ordering = ['-analyzed_at']
        verbose_name = "Résultat d'analyse"

    def __str__(self):
        return f"Analyse #{self.id} - {self.predicted_category} ({self.confidence_score:.0%})"

    @property
    def confidence_percentage(self):
        return round(self.confidence_score * 100, 1)

    @property
    def is_high_confidence(self):
        return self.confidence_score >= 0.85

    @property
    def is_harmful(self):
        return self.predicted_category and self.predicted_category.key != 'safe'


class CollectionJob(models.Model):
    """Jobs de collecte lancés via Apify."""

    STATUS_CHOICES = [
        ('queued', 'En file d\'attente'),
        ('running', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
        ('cancelled', 'Annulé'),
    ]

    apify_run_id = models.CharField(max_length=200, blank=True, verbose_name="ID run Apify")
    keywords = models.JSONField(default=list, verbose_name="Mots-clés de recherche")
    platform = models.CharField(max_length=20, default='facebook')
    max_posts = models.IntegerField(default=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='queued')
    started_by = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    posts_collected = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)

    class Meta:
        db_table = 'fg_collection_jobs'
        ordering = ['-started_at']
        verbose_name = "Job de collecte"

    def __str__(self):
        return f"Collecte #{self.id} - {self.status} - {self.keywords}"
