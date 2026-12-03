# Proyecto Final: Framework de Automatización de Pruebas

![CI Proyecto Final](https://github.com/pedrorojas08/proyecto-final-automation-testing-pedro-rojas/actions/workflows/ci.yml/badge.svg)

## Propósito del proyecto

Trabajo Final Integrador del curso de Automation Testing de Talento Tech. Es un framework de pruebas automatizadas en Python que parte de mi pre-entrega (login, catálogo, carrito y checkout en SauceDemo) y le suma lo que vimos en las clases 10 a 15:

- **Pruebas de UI** con Selenium WebDriver sobre [saucedemo.com](https://www.saucedemo.com), usando **Page Object Model**.
- **Pruebas de API** con Requests sobre [JSONPlaceholder](https://jsonplaceholder.typicode.com).
- **Datos de prueba externos** en CSV y JSON, y datos aleatorios con Faker.
- **Reporte HTML** con capturas de pantalla de los tests que fallan, **logs** de ejecución y **GitHub Actions**.

En total son **41 casos de prueba**: 21 de UI y 20 de API.

## Tecnologías utilizadas

- Python 3
- Pytest (fixtures, marcadores y parametrización)
- Selenium WebDriver 4 con Chrome
- Requests
- pytest-html
- Faker
- Git, GitHub y GitHub Actions

## Estructura del proyecto

```
├── .github/workflows/ci.yml   # Pipeline de GitHub Actions
├── datos/                     # Datos de prueba
│   ├── login.csv              # Usuarios válidos e inválidos con el mensaje esperado
│   ├── checkout.csv           # Formularios incompletos con el error esperado
│   ├── productos.json         # Productos y precios
│   └── posts_nuevos.json      # Posts para crear en la API
├── pages/                     # Page Objects
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── tests/                     # Pruebas de UI
│   ├── test_login.py
│   ├── test_catalogo.py
│   ├── test_carrito.py
│   └── test_checkout.py
├── tests_api/                 # Pruebas de API
│   ├── conftest.py            # URLs de la API y fixture created_post
│   ├── test_posts.py
│   ├── test_post_lifecycle.py
│   └── test_encadenamiento.py
├── utils/
│   ├── config.py              # URLs, credenciales, tiempos y carpetas
│   ├── driver_factory.py      # Creación de Chrome
│   ├── datos.py               # Lectura de los CSV y JSON
│   └── validaciones_api.py    # Validación de las respuestas de la API
├── reports/                   # Se genera al ejecutar: reporte.html y ejecucion.log
├── screenshots/               # Se genera al ejecutar: capturas de los tests fallidos
├── conftest.py                # Fixtures driver y usuario_logueado, capturas y reporte
├── pytest.ini                 # Configuración de Pytest, marcadores y logs
└── requirements.txt
```

Los tests solo tienen los pasos y los `assert`. Los localizadores y las acciones están en `pages/`, la configuración en `utils/config.py` y los datos en `datos/`. Para agregar un test nuevo alcanza con crear la función y, si hace falta, un método en la página o una fila en el CSV.

## Casos de prueba

### UI (SauceDemo)

| Archivo | Test | Qué valida |
|---|---|---|
| `test_login.py` | `test_login_exitoso` (2 usuarios del CSV) | Entra al inventario y se ve "Products" |
| `test_login.py` | `test_login_fallido` (5 casos del CSV) | **Negativo:** usuario bloqueado, clave incorrecta, usuario inexistente y campos vacíos muestran el mensaje esperado |
| `test_login.py` | `test_logout` | Cierra sesión y sin sesión no se puede entrar al inventario |
| `test_catalogo.py` | `test_catalogo_inventario` | Título, productos, nombre, precio, menú, filtro y carrito |
| `test_catalogo.py` | `test_ordenar_por_precio` y `test_ordenar_por_nombre` | Los 4 órdenes del selector |
| `test_carrito.py` | `test_agregar_producto_al_carrito` (3 productos del JSON) | Precio, contador y producto en el carrito |
| `test_carrito.py` | `test_quitar_producto_del_carrito` | Al quitar uno quedan los demás |
| `test_checkout.py` | `test_checkout_completo` | Compra completa con datos de Faker, productos y subtotal del resumen |
| `test_checkout.py` | `test_checkout_datos_incompletos` (3 casos del CSV) | **Negativo:** falta nombre, apellido o código postal |

### API (JSONPlaceholder)

| Archivo | Test | Método | Qué valida |
|---|---|---|---|
| `test_posts.py` | `test_get_todos_los_posts` | GET | 200, los 100 posts con sus campos e ids sin repetir |
| `test_posts.py` | `test_get_post_por_id` (3 ids) | GET | Devuelve el post pedido |
| `test_posts.py` | `test_filtrar_posts_por_usuario` (2 usuarios) | GET | Solo posts de ese usuario |
| `test_posts.py` | `test_recurso_inexistente` (3 rutas) | GET | **Error:** 404 y cuerpo vacío |
| `test_posts.py` | `test_crear_post` (3 posts del JSON) | POST | 201 y los mismos datos enviados |
| `test_posts.py` | `test_put_post` / `test_patch_post` | PUT / PATCH | Actualización completa y parcial |
| `test_posts.py` | `test_delete_post` | DELETE | 200 y cuerpo vacío |
| `test_post_lifecycle.py` | 3 tests con la fixture `created_post` | POST → PATCH → DELETE | Ciclo de vida de un post usando el id que devolvió el POST |
| `test_encadenamiento.py` | 2 tests | GET → GET → GET / GET → POST → GET | Usuario → posts → comentarios, y crear un post para un usuario existente |

Todas las respuestas pasan por `validar_respuesta()`, que revisa código de estado, que sea JSON, los campos esperados y que tarde menos de 3 segundos.

> JSONPlaceholder no guarda los cambios: el post creado (id 101) no se puede consultar después con GET. Por eso el ciclo de vida usa PATCH y DELETE, que sí responden 200.

## Instalación de dependencias

Hace falta Python y Google Chrome. Selenium descarga solo el driver de Chrome.

```bash
git clone https://github.com/pedrorojas08/proyecto-final-automation-testing-pedro-rojas.git
cd proyecto-final-automation-testing-pedro-rojas
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución de las pruebas

```bash
pytest                 # todas (UI y API) y genera el reporte HTML
pytest tests           # solo UI
pytest tests_api       # solo API
pytest -m smoke        # flujos principales
pytest -m negativo     # escenarios negativos
pytest -m e2e          # flujos de API encadenados
```

Sin abrir la ventana del navegador:

```powershell
$env:HEADLESS="1"; pytest
```

## Cómo interpretar los reportes

**`reports/reporte.html`** (se abre con el navegador):
- Arriba está el resumen: cuántos tests pasaron (*Passed*), fallaron (*Failed*) o tuvieron error (*Errors*), y cuánto tardó todo. Haciendo clic en cada número se filtra la tabla.
- En la tabla hay una fila por test con el resultado, el nombre, una **descripción** de lo que valida y la **duración**. Los tests parametrizados muestran el caso entre corchetes, por ejemplo `test_login_fallido[usuario_bloqueado]`.
- Si un test falla, al abrir la fila se ve el `assert` que falló (valor esperado y obtenido), la **captura de pantalla** del navegador en ese momento y el log del test.

**`reports/ejecucion.log`**: todos los pasos de la ejecución con fecha y hora. Cada test empieza con `===== INICIO` y termina con `===== FIN`. Para la API se registra el método, la URL, el código de respuesta y el tiempo. Los fallos aparecen como `ERROR` con la URL donde estaba el navegador y la ruta de la captura.

**`screenshots/`**: una captura por cada test de UI que falla, con el nombre del test y la fecha y hora. Si todo pasa, la carpeta queda vacía.

## GitHub Actions

El workflow `.github/workflows/ci.yml` corre todas las pruebas en cada `push` y `pull request`. Los resultados se ven en la pestaña **Actions**. Al final de cada ejecución, en **Artifacts**, se puede descargar `reporte-pruebas` con el reporte, el log y las capturas, aunque algún test haya fallado.

## Ramas

Cada parte se hizo en una rama y después se unió a `main`:
`feature/datos-y-escenarios-negativos`, `feature/pruebas-api`, `feature/reportes-y-logging`, `feature/github-actions`, `docs/readme-final`, `refactor/estilo-del-curso` y `fix/espera-boton-checkout`.

## Autor

Pedro Rojas
