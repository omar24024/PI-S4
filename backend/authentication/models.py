"""
FakeGuard - Modèles d'authentification
Gestion des utilisateurs administrateurs
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


class AdminUserManager(BaseUserManager):
    """Gestionnaire personnalisé pour les utilisateurs admin."""

    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        if not username:
            raise ValueError("Le nom d'utilisateur est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'superadmin')
        return self.create_user(email, username, password, **extra_fields)


class AdminUser(AbstractBaseUser, PermissionsMixin):
    """Utilisateur administrateur du système FakeGuard."""

    ROLE_CHOICES = [
        ('superadmin', 'Super Administrateur'),
        ('admin', 'Administrateur'),
        ('analyst', 'Analyste'),
        ('viewer', 'Observateur'),
    ]

    email = models.EmailField(unique=True, verbose_name="Adresse email")
    username = models.CharField(max_length=50, unique=True, verbose_name="Nom d'utilisateur")
    full_name = models.CharField(max_length=150, verbose_name="Nom complet")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='analyst', verbose_name="Rôle")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    is_staff = models.BooleanField(default=False, verbose_name="Staff")
    date_joined = models.DateTimeField(default=timezone.now, verbose_name="Date d'inscription")
    last_login_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="Dernière IP de connexion")
    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)

    objects = AdminUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'fg_users'
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def is_analyst_or_above(self):
        return self.role in ['analyst', 'admin', 'superadmin']


class ActivityLog(models.Model):
    """Journal d'activité des utilisateurs."""

    ACTION_TYPES = [
        ('login', 'Connexion'),
        ('logout', 'Déconnexion'),
        ('analyze', 'Analyse'),
        ('collect', 'Collecte'),
        ('export', 'Export'),
        ('delete', 'Suppression'),
    ]

    user = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, related_name='activity_logs')
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'fg_activity_logs'
        ordering = ['-timestamp']
        verbose_name = "Journal d'activité"

    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp}"
