"""
FakeGuard - Commande de création du superadmin initial
Usage: python manage.py create_admin
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Crée le compte administrateur initial FakeGuard'

    def handle(self, *args, **options):
        email = 'admin@fakeguard.mr'
        username = 'admin'
        password = 'admin123'
        full_name = 'Administrateur FakeGuard'

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'L\'utilisateur {email} existe déjà.'))
            return

        user = User.objects.create_superuser(
            email=email,
            username=username,
            password=password,
            full_name=full_name,
            role='superadmin',
        )

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Compte administrateur créé avec succès !\n'
            f'   Email    : {email}\n'
            f'   Username : {username}\n'
            f'   Mot de passe : {password}\n'
            f'\n⚠️  Changez le mot de passe en production !\n'
        ))
