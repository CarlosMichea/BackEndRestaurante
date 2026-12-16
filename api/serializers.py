from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import URLValidator
from rest_framework import serializers

from platos.models import Plato


class PlatoSerializer(serializers.ModelSerializer):
    """Serializador del modelo Plato para la API REST con validaciones de negocio."""

    class Meta:
        model = Plato
        fields = [
            'id',
            'nombre',
            'descripcion',
            'categoria',
            'precio',
            'stock',
            'tiempo_preparacion',
            'es_vegetariano',
            'disponible',
            'imagen_url',
            'fecha_creacion',
            'fecha_actualizacion',
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_actualizacion']
        # Quitamos el UniqueValidator automático para validar nombre con strip y sin distinguir mayúsculas
        extra_kwargs = {
            'nombre': {'validators': []},
        }

    def validate_nombre(self, value):
        """Elimina espacios extremos, exige mínimo 3 caracteres y valida unicidad sin distinguir mayúsculas."""
        nombre = value.strip()
        if len(nombre) < 3:
            raise serializers.ValidationError('El nombre debe tener al menos 3 caracteres.')

        duplicados = Plato.objects.filter(nombre__iexact=nombre)
        if self.instance is not None:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise serializers.ValidationError('Ya existe un plato registrado con ese nombre.')

        return nombre

    def validate_precio(self, value):
        """Valida que el precio sea mayor a 0 y no supere $500.000 CLP."""
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a $0 CLP.')
        if value > 500000:
            raise serializers.ValidationError('El precio no puede superar los $500.000 CLP.')
        return value

    def validate_stock(self, value):
        """Valida que el stock sea mayor o igual a 0."""
        if value < 0:
            raise serializers.ValidationError('El stock no puede ser negativo.')
        return value

    def validate_imagen_url(self, value):
        """Valida que la URL de imagen (si se envía) utilice esquema http o https."""
        url = (value or '').strip()
        if url:
            validador = URLValidator(schemes=['http', 'https'])
            try:
                validador(url)
            except DjangoValidationError:
                raise serializers.ValidationError(
                    'Ingresa una URL válida que comience con http:// o https://.'
                )
        return url

    def validate(self, attrs):
        """
        Verifica coherencia entre stock y disponibilidad.
        En POST, si no se envía 'disponible', se calcula automáticamente como stock > 0.
        """
        stock = attrs.get('stock', self.instance.stock if self.instance else 0)

        # En creación (POST), si no viene 'disponible' en la petición, se calcula según el stock
        if self.instance is None and 'disponible' not in self.initial_data:
            attrs['disponible'] = stock > 0

        disponible = attrs.get(
            'disponible',
            self.instance.disponible if self.instance else False,
        )

        if stock == 0 and disponible:
            raise serializers.ValidationError({
                'disponible': 'Un plato con stock 0 no puede quedar marcado como disponible.'
            })

        return attrs
