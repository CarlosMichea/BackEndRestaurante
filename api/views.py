from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from platos.models import Plato
from .serializers import PlatoSerializer


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def login_api(request):
    """Autentica usuario con username y password en JSON y devuelve su token de acceso."""
    username = str(request.data.get('username', '')).strip()
    password = request.data.get('password', '')

    if not username or not password:
        return Response(
            {'detail': 'Debes proporcionar username y password.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    usuario = authenticate(request=request, username=username, password=password)
    if usuario is None:
        return Response(
            {'detail': 'Credenciales inválidas.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    token, _ = Token.objects.get_or_create(user=usuario)
    return Response(
        {'token': token.key, 'username': usuario.username},
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
def logout_api(request):
    """Elimina el token del usuario autenticado para cerrar su acceso a la API."""
    request.user.auth_token.delete()
    return Response(
        {'detail': 'Token eliminado correctamente.'},
        status=status.HTTP_200_OK,
    )


@api_view(['GET', 'POST'])
def platos_collection(request):
    """Lista todos los platos (GET) o crea un plato nuevo validando sus datos (POST)."""
    if request.method == 'GET':
        platos = Plato.objects.all()
        serializer = PlatoSerializer(platos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = PlatoSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def plato_detalle_api(request, pk):
    """Obtiene (GET), actualiza completamente (PUT) o elimina (DELETE) un plato por ID."""
    try:
        plato = Plato.objects.get(pk=pk)
    except Plato.DoesNotExist:
        return Response(
            {'detail': 'Plato no encontrado.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == 'GET':
        serializer = PlatoSerializer(plato)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'PUT':
        serializer = PlatoSerializer(plato, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Eliminación del plato (DELETE)
    plato.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
