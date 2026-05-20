"""
FakeGuard - Vues d'authentification
Login, profil utilisateur, gestion des tokens JWT
"""
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import serializers
from .models import AdminUser, ActivityLog


# ============================================================
# SERIALIZERS
# ============================================================

class AdminUserSerializer(serializers.ModelSerializer):
    """Sérialisation des données utilisateur."""

    class Meta:
        model = AdminUser
        fields = ['id', 'email', 'username', 'full_name', 'role', 'is_active', 'date_joined', 'profile_image']
        read_only_fields = ['id', 'date_joined']


class LoginSerializer(serializers.Serializer):
    """Validation des données de connexion."""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    """Changement de mot de passe."""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        return data


# ============================================================
# VUES
# ============================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Connexion administrateur.
    Retourne tokens JWT (access + refresh) avec infos utilisateur.
    """
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'error': 'Données invalides.', 'details': serializer.errors},
                        status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    user = authenticate(request, username=email, password=password)

    if user is None:
        return Response({'error': 'Email ou mot de passe incorrect.'},
                        status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'error': 'Compte désactivé. Contactez l\'administrateur.'},
                        status=status.HTTP_403_FORBIDDEN)

    # Génération des tokens JWT
    refresh = RefreshToken.for_user(user)

    # Enregistrement de la connexion
    ip = request.META.get('REMOTE_ADDR', 'unknown')
    user.last_login_ip = ip
    user.save(update_fields=['last_login_ip'])

    ActivityLog.objects.create(
        user=user,
        action='login',
        description=f"Connexion depuis {ip}",
        ip_address=ip
    )

    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': AdminUserSerializer(user).data,
        'message': f'Bienvenue, {user.full_name}!'
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Déconnexion - invalide le refresh token."""
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()

        ActivityLog.objects.create(
            user=request.user,
            action='logout',
            description='Déconnexion',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        return Response({'message': 'Déconnexion réussie.'})
    except Exception:
        return Response({'message': 'Déconnexion effectuée.'})


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    """Récupération et mise à jour du profil utilisateur."""
    user = request.user

    if request.method == 'GET':
        return Response(AdminUserSerializer(user).data)

    # Mise à jour partielle du profil
    allowed_fields = ['full_name', 'username']
    for field in allowed_fields:
        if field in request.data:
            setattr(user, field, request.data[field])
    user.save()
    return Response({'message': 'Profil mis à jour.', 'user': AdminUserSerializer(user).data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """Changement de mot de passe sécurisé."""
    serializer = ChangePasswordSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    user = request.user
    if not user.check_password(serializer.validated_data['old_password']):
        return Response({'error': 'Ancien mot de passe incorrect.'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(serializer.validated_data['new_password'])
    user.save()
    return Response({'message': 'Mot de passe modifié avec succès.'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def activity_logs_view(request):
    """Journal des activités de l'utilisateur connecté."""
    logs = ActivityLog.objects.filter(user=request.user).order_by('-timestamp')[:50]
    data = [
        {
            'action': log.action,
            'description': log.description,
            'timestamp': log.timestamp,
            'ip_address': log.ip_address,
        }
        for log in logs
    ]
    return Response(data)
