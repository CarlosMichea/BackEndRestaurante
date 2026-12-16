from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from platos.models import Plato

User = get_user_model()


def _datos_plato_valido(**overrides):
    """Devuelve un diccionario válido de ejemplo para crear o actualizar platos vía API."""
    datos = {
        'nombre': 'Cazuela de vacuno',
        'descripcion': 'Caldo tradicional chileno con carne, zapallo, papa y choclo.',
        'categoria': Plato.Categoria.PLATO_FONDO,
        'precio': 8900,
        'stock': 10,
        'tiempo_preparacion': 30,
        'es_vegetariano': False,
        'imagen_url': 'https://ejemplo.com/cazuela.jpg',
    }
    datos.update(overrides)
    return datos


class ApiRestPlatosTest(TestCase):
    """Pruebas de integración de la API REST con TokenAuthentication usando APIClient."""

    def setUp(self):
        self.client = APIClient()
        self.usuario = User.objects.create_user(
            username='admin_api',
            password='Password123!',
        )
        self.token = Token.objects.create(user=self.usuario)
        self.plato = Plato.objects.create(
            nombre='Pastel de choclo',
            descripcion='Pastel chileno tradicional con pino de carne y choclo molido.',
            categoria=Plato.Categoria.PLATO_FONDO,
            precio=9800,
            stock=5,
            tiempo_preparacion=35,
            es_vegetariano=False,
            disponible=True,
        )
        self.url_login = reverse('api:login')
        self.url_logout = reverse('api:logout')
        self.url_lista = reverse('api:platos_collection')
        self.url_detalle = reverse('api:plato_detalle', args=[self.plato.pk])
        self.url_inexistente = reverse('api:plato_detalle', args=[99999])

    def _autenticar(self, clave=None):
        """Agrega el encabezado Authorization: Token <clave> al APIClient."""
        token_a_usar = clave if clave is not None else self.token.key
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token_a_usar}')

    def test_sin_token_retorna_401(self):
        self.assertEqual(self.client.get(self.url_lista).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(self.url_detalle).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.client.post(self.url_lista, _datos_plato_valido(), format='json').status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(self.client.post(self.url_logout).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_invalido_retorna_401(self):
        self._autenticar('token-invalido-000')
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_lista_y_por_id_200(self):
        self._autenticar()
        resp_lista = self.client.get(self.url_lista)
        self.assertEqual(resp_lista.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_lista.json()), 1)
        self.assertEqual(resp_lista.json()[0]['nombre'], 'Pastel de choclo')

        resp_detalle = self.client.get(self.url_detalle)
        self.assertEqual(resp_detalle.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detalle.json()['id'], self.plato.pk)
        self.assertEqual(resp_detalle.json()['nombre'], 'Pastel de choclo')

    def test_get_id_inexistente_404(self):
        self._autenticar()
        respuesta = self.client.get(self.url_inexistente)
        self.assertEqual(respuesta.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(respuesta.json(), {'detail': 'Plato no encontrado.'})

    def test_post_valido_201_y_existe_en_bd(self):
        self._autenticar()
        # Sin enviar 'disponible', stock > 0 debe quedar disponible=True
        respuesta = self.client.post(self.url_lista, _datos_plato_valido(), format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_201_CREATED)
        datos = respuesta.json()
        self.assertTrue(datos['disponible'])
        self.assertTrue(Plato.objects.filter(pk=datos['id'], nombre='Cazuela de vacuno').exists())

        # Sin enviar 'disponible' y stock=0, debe quedar disponible=False
        resp_sin_stock = self.client.post(
            self.url_lista,
            _datos_plato_valido(nombre='Porotos granados', stock=0),
            format='json',
        )
        self.assertEqual(resp_sin_stock.status_code, status.HTTP_201_CREATED)
        self.assertFalse(resp_sin_stock.json()['disponible'])

    def test_post_errores_validacion_400(self):
        self._autenticar()

        # Precio 0
        resp_precio = self.client.post(
            self.url_lista,
            _datos_plato_valido(precio=0),
            format='json',
        )
        self.assertEqual(resp_precio.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('precio', resp_precio.json())

        # Stock negativo
        resp_stock = self.client.post(
            self.url_lista,
            _datos_plato_valido(stock=-3),
            format='json',
        )
        self.assertEqual(resp_stock.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('stock', resp_stock.json())

        # Nombre duplicado sin distinguir mayúsculas ni espacios
        resp_nombre = self.client.post(
            self.url_lista,
            _datos_plato_valido(nombre='  pastel DE choclo  '),
            format='json',
        )
        self.assertEqual(resp_nombre.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', resp_nombre.json())

        # URL de imagen inválida (no http/https)
        resp_url = self.client.post(
            self.url_lista,
            _datos_plato_valido(nombre='Humitas', imagen_url='ftp://ejemplo.com/humita.jpg'),
            format='json',
        )
        self.assertEqual(resp_url.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('imagen_url', resp_url.json())

        # Stock 0 con disponible=True
        resp_disp = self.client.post(
            self.url_lista,
            _datos_plato_valido(nombre='Charquicán', stock=0, disponible=True),
            format='json',
        )
        self.assertEqual(resp_disp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('disponible', resp_disp.json())

    def test_put_200_con_cambios_en_bd(self):
        self._autenticar()
        datos_actualizados = _datos_plato_valido(
            nombre='Pastel de choclo premium',
            precio=11500,
            stock=0,
            disponible=False,
        )
        respuesta = self.client.put(self.url_detalle, datos_actualizados, format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)

        self.plato.refresh_from_db()
        self.assertEqual(self.plato.nombre, 'Pastel de choclo premium')
        self.assertEqual(self.plato.precio, 11500)
        self.assertEqual(self.plato.stock, 0)
        self.assertFalse(self.plato.disponible)

    def test_put_id_inexistente_404(self):
        self._autenticar()
        respuesta = self.client.put(self.url_inexistente, _datos_plato_valido(), format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(respuesta.json(), {'detail': 'Plato no encontrado.'})

    def test_delete_204_y_ya_no_existe(self):
        self._autenticar()
        respuesta = self.client.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Plato.objects.filter(pk=self.plato.pk).exists())

    def test_logout_api_invalida_token(self):
        self._autenticar()
        resp_logout = self.client.post(self.url_logout)
        self.assertEqual(resp_logout.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(key=self.token.key).exists())

        # La siguiente petición con el mismo token debe responder 401
        resp_despues = self.client.get(self.url_lista)
        self.assertEqual(resp_despues.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_api_correcto_incorrecto_y_datos_faltantes(self):
        # Correcto -> 200 con token y username
        resp_ok = self.client.post(
            self.url_login,
            {'username': 'admin_api', 'password': 'Password123!'},
            format='json',
        )
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.json()['token'], self.token.key)
        self.assertEqual(resp_ok.json()['username'], 'admin_api')

        # Incorrecto -> 401
        resp_err = self.client.post(
            self.url_login,
            {'username': 'admin_api', 'password': 'clave-erronea'},
            format='json',
        )
        self.assertEqual(resp_err.status_code, status.HTTP_401_UNAUTHORIZED)

        # Datos faltantes -> 400
        resp_faltante = self.client.post(
            self.url_login,
            {'username': 'admin_api'},
            format='json',
        )
        self.assertEqual(resp_faltante.status_code, status.HTTP_400_BAD_REQUEST)
