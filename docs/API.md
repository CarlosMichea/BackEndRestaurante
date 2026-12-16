# Documentación de la API REST - Sabores del Chef

La API REST utiliza **Django REST Framework** con autenticación exclusiva por **Token** (`TokenAuthentication`) y formato **JSON** tanto para peticiones como para respuestas.

- **URL base local:** `http://127.0.0.1:8000`
- **Encabezado requerido (endpoints protegidos):** `Authorization: Token <clave>`
- **Encabezado de contenido (POST / PUT):** `Content-Type: application/json`

## Tabla de endpoints

| Método | Ruta | Autenticación | Descripción | Códigos esperados |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/login/` | Pública (`AllowAny`) | Inicia sesión con JSON y obtiene el token del usuario | `200`, `400`, `401` |
| `POST` | `/api/auth/logout/` | Token requerido | Elimina el token actual del usuario autenticado | `200`, `401` |
| `GET` | `/api/platos/` | Token requerido | Lista todos los platos registrados | `200`, `401` |
| `POST` | `/api/platos/` | Token requerido | Crea un nuevo plato (valida reglas de negocio) | `201`, `400`, `401` |
| `GET` | `/api/platos/<int:pk>/` | Token requerido | Obtiene el detalle de un plato por su `id` | `200`, `401`, `404` |
| `PUT` | `/api/platos/<int:pk>/` | Token requerido | Actualización completa de un plato existente | `200`, `400`, `401`, `404` |
| `DELETE` | `/api/platos/<int:pk>/` | Token requerido | Elimina un plato por su `id` | `204`, `401`, `404` |

---

## Ejemplos con `curl` para CMD de Windows

> **Nota:** En `cmd.exe` de Windows las comillas dobles dentro del cuerpo JSON deben escaparse con `\"`. Reemplaza `<TU_TOKEN>` por el token entregado por `/api/auth/login/`.

### 1. Obtener token (`POST /api/auth/login/`)

```cmd
curl -i -X POST http://127.0.0.1:8000/api/auth/login/ ^
  -H "Content-Type: application/json" ^
  -d "{\"username\": \"admin\", \"password\": \"tu_clave\"}"
```

**Respuesta esperada (`200 OK`):**

```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b",
  "username": "admin"
}
```

**Si faltan campos (`400 Bad Request`):**

```json
{
  "detail": "Debes proporcionar username y password."
}
```

**Si las credenciales son incorrectas (`401 Unauthorized`):**

```json
{
  "detail": "Credenciales inválidas."
}
```

---

### 2. Listar platos (`GET /api/platos/`)

```cmd
curl -i -X GET http://127.0.0.1:8000/api/platos/ ^
  -H "Authorization: Token <TU_TOKEN>"
```

**Respuesta esperada (`200 OK`):**

```json
[
  {
    "id": 1,
    "nombre": "Pastel de choclo",
    "descripcion": "Clásico pastel chileno en librillo de greda con pino de carne, pollo y cubierta de choclo.",
    "categoria": "fondo",
    "precio": 9800,
    "stock": 14,
    "tiempo_preparacion": 35,
    "es_vegetariano": false,
    "disponible": true,
    "imagen_url": "",
    "fecha_creacion": "2026-12-16T00:00:00-03:00",
    "fecha_actualizacion": "2026-12-16T00:00:00-03:00"
  }
]
```

**Sin token o con token inválido (`401 Unauthorized`):**

```json
{
  "detail": "Las credenciales de autenticación no se proveyeron."
}
```

---

### 3. Crear un plato (`POST /api/platos/`)

Si no envías `disponible`, la API lo asigna automáticamente según `stock > 0`.

```cmd
curl -i -X POST http://127.0.0.1:8000/api/platos/ ^
  -H "Authorization: Token <TU_TOKEN>" ^
  -H "Content-Type: application/json" ^
  -d "{\"nombre\": \"Cazuela de vacuno\", \"descripcion\": \"Caldo tradicional chileno con carne, zapallo, papa y choclo.\", \"categoria\": \"fondo\", \"precio\": 8900, \"stock\": 10, \"tiempo_preparacion\": 30, \"es_vegetariano\": false, \"imagen_url\": \"https://ejemplo.com/cazuela.jpg\"}"
```

**Respuesta esperada (`201 Created`):**

```json
{
  "id": 13,
  "nombre": "Cazuela de vacuno",
  "descripcion": "Caldo tradicional chileno con carne, zapallo, papa y choclo.",
  "categoria": "fondo",
  "precio": 8900,
  "stock": 10,
  "tiempo_preparacion": 30,
  "es_vegetariano": false,
  "disponible": true,
  "imagen_url": "https://ejemplo.com/cazuela.jpg",
  "fecha_creacion": "2026-12-16T00:15:00-03:00",
  "fecha_actualizacion": "2026-12-16T00:15:00-03:00"
}
```

**Error de validación (`400 Bad Request`):**

```json
{
  "precio": [
    "El precio debe ser mayor a $0 CLP."
  ]
}
```

---

### 4. Ver detalle de un plato (`GET /api/platos/<id>/`)

```cmd
curl -i -X GET http://127.0.0.1:8000/api/platos/13/ ^
  -H "Authorization: Token <TU_TOKEN>"
```

**Respuesta esperada (`200 OK`):**

```json
{
  "id": 13,
  "nombre": "Cazuela de vacuno",
  "descripcion": "Caldo tradicional chileno con carne, zapallo, papa y choclo.",
  "categoria": "fondo",
  "precio": 8900,
  "stock": 10,
  "tiempo_preparacion": 30,
  "es_vegetariano": false,
  "disponible": true,
  "imagen_url": "https://ejemplo.com/cazuela.jpg",
  "fecha_creacion": "2026-12-16T00:15:00-03:00",
  "fecha_actualizacion": "2026-12-16T00:15:00-03:00"
}
```

**Si el ID no existe (`404 Not Found`):**

```json
{
  "detail": "Plato no encontrado."
}
```

---

### 5. Actualizar completamente un plato (`PUT /api/platos/<id>/`)

```cmd
curl -i -X PUT http://127.0.0.1:8000/api/platos/13/ ^
  -H "Authorization: Token <TU_TOKEN>" ^
  -H "Content-Type: application/json" ^
  -d "{\"nombre\": \"Cazuela de vacuno especial\", \"descripcion\": \"Caldo tradicional chileno con carne, zapallo, papa, choclo y cilantro.\", \"categoria\": \"fondo\", \"precio\": 9500, \"stock\": 0, \"tiempo_preparacion\": 30, \"es_vegetariano\": false, \"disponible\": false, \"imagen_url\": \"https://ejemplo.com/cazuela.jpg\"}"
```

**Respuesta esperada (`200 OK`):**

```json
{
  "id": 13,
  "nombre": "Cazuela de vacuno especial",
  "descripcion": "Caldo tradicional chileno con carne, zapallo, papa, choclo y cilantro.",
  "categoria": "fondo",
  "precio": 9500,
  "stock": 0,
  "tiempo_preparacion": 30,
  "es_vegetariano": false,
  "disponible": false,
  "imagen_url": "https://ejemplo.com/cazuela.jpg",
  "fecha_creacion": "2026-12-16T00:15:00-03:00",
  "fecha_actualizacion": "2026-12-16T00:16:00-03:00"
}
```

---

### 6. Eliminar un plato (`DELETE /api/platos/<id>/`)

```cmd
curl -i -X DELETE http://127.0.0.1:8000/api/platos/13/ ^
  -H "Authorization: Token <TU_TOKEN>"
```

**Respuesta esperada (`204 No Content`):** cuerpo vacío.

---

### 7. Cerrar sesión / invalidar token (`POST /api/auth/logout/`)

```cmd
curl -i -X POST http://127.0.0.1:8000/api/auth/logout/ ^
  -H "Authorization: Token <TU_TOKEN>"
```

**Respuesta esperada (`200 OK`):**

```json
{
  "detail": "Token eliminado correctamente."
}
```

Después de ejecutar `logout`, cualquier petición posterior con ese mismo token devolverá **`401 Unauthorized`**.
