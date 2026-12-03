# Proyecto Final: Framework de Automatización de Pruebas

![Pruebas automatizadas](https://github.com/pedrorojas08/proyecto-final-automation-testing-pedro-rojas/actions/workflows/pruebas.yml/badge.svg)

## Propósito del proyecto

Framework de pruebas automatizadas en Python, desarrollado como Trabajo Final Integrador del curso de Automatización QA. Combina:

- **Pruebas de UI** con Selenium WebDriver sobre la tienda de práctica [saucedemo.com](https://www.saucedemo.com), organizadas con el patrón **Page Object Model**.
- **Pruebas de API** con Requests sobre la API pública [JSONPlaceholder](https://jsonplaceholder.typicode.com).
- **Datos de prueba externos** (CSV y JSON) y datos aleatorios con Faker, usados con `pytest.mark.parametrize`.
- **Reportes HTML** con capturas de pantalla de las pruebas fallidas, **logging** detallado y ejecución automática en **GitHub Actions**.

En total son **38 casos de prueba**: 21 de UI y 17 de API.

## Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3 | Lenguaje principal |
| Pytest | Framework de testing: fixtures, marcadores, parametrización |
| Selenium WebDriver 4 | Automatización del navegador Chrome |
| Requests | Pruebas de API REST |
| pytest-html | Reporte HTML |
| Faker | Generación de datos de prueba aleatorios |
| Git y GitHub | Control de versiones y repositorio |
| GitHub Actions | Integración continua (CI) |

## Estructura del proyecto

```
├── .github/workflows/
│   └── pruebas.yml              # GitHub Actions: ejecuta las pruebas en cada push
├── datos/                       # Datos de prueba externos
│   ├── login.csv                # Usuarios válidos e inválidos con el mensaje esperado
│   ├── checkout.csv             # Formularios de compra incompletos con el error esperado
│   ├── productos.json           # Productos y precios esperados
│   └── posts_nuevos.json        # Posts a crear en la API
├── pages/                       # Page Objects (localizadores y acciones de cada pantalla)
│   ├── base_page.py             # Esperas y acciones comunes a todas las páginas
│   ├── login_page.py            # Pantalla de login
│   ├── inventory_page.py        # Catálogo de productos
│   ├── cart_page.py             # Carrito
│   └── checkout_page.py         # Datos del comprador, resumen y confirmación
├── tests/
│   ├── ui/                      # Pruebas de interfaz (Selenium)
│   │   ├── conftest.py          # Fixture 'inventario': inicia sesión antes del test
│   │   ├── test_login.py
│   │   ├── test_catalogo.py
│   │   ├── test_carrito.py
│   │   └── test_checkout.py
│   └── api/                     # Pruebas de API (Requests)
│       ├── conftest.py          # Fixture 'api': cliente HTTP compartido
│       ├── test_posts.py
│       └── test_flujos_encadenados.py
├── utils/
│   ├── config.py                # URLs, credenciales, tiempos de espera y carpetas
│   ├── driver_factory.py        # Creación y configuración de Chrome
│   ├── api_client.py            # Cliente HTTP con logging de cada petición
│   ├── lector_datos.py          # Lectura de los CSV y JSON de datos/
│   ├── generador_datos.py       # Datos aleatorios con Faker
│   └── validaciones.py          # Validación de la estructura de los JSON
├── reports/                     # Se generan al ejecutar: reporte.html y ejecucion.log
├── screenshots/                 # Se generan al ejecutar: capturas de las pruebas fallidas
├── conftest.py                  # Fixture del navegador, capturas, reporte y logging
├── pytest.ini                   # Configuración de Pytest, marcadores y logs
└── requirements.txt             # Dependencias
```

**Cómo se separan las responsabilidades:** los tests solo describen el flujo y las verificaciones. Los localizadores y las acciones viven en `pages/`, la configuración en `utils/config.py` y los datos en `datos/`. Para agregar una prueba nueva alcanza con escribir el test, y si hace falta, un método en el Page Object o una fila en el CSV.

## Casos de prueba

### UI: SauceDemo (Selenium)

| Archivo | Test | Qué valida |
|---|---|---|
| `test_login.py` | `test_login_exitoso` (2 usuarios del CSV) | Login válido: redirección a `/inventory.html`, título "Swag Labs" y sección "Products" |
| `test_login.py` | `test_login_fallido` (5 casos del CSV) | **Negativo:** usuario bloqueado, clave incorrecta, usuario inexistente, usuario vacío y clave vacía muestran el mensaje esperado y no ingresan |
| `test_login.py` | `test_cerrar_sesion` | Logout desde el menú; sin sesión no se puede entrar al inventario |
| `test_catalogo.py` | `test_catalogo_inventario` | Título, productos visibles, nombre y precio, menú, filtro y carrito |
| `test_catalogo.py` | `test_ordenar_por_precio` / `test_ordenar_por_nombre` | El orden de la lista coincide con la opción elegida (4 variantes) |
| `test_carrito.py` | `test_agregar_producto_al_carrito` (3 productos del JSON) | Precio en el catálogo, contador en 1, producto y precio en el carrito |
| `test_carrito.py` | `test_quitar_producto_del_carrito` | Al quitar un producto quedan los demás y el contador baja |
| `test_checkout.py` | `test_checkout_completo` | Compra completa con datos de Faker: productos y subtotal en el resumen, mensaje "Thank you for your order!" |
| `test_checkout.py` | `test_checkout_datos_incompletos` (3 casos del CSV) | **Negativo:** sin nombre, sin apellido o sin código postal se muestra el error y no se avanza |

### API: JSONPlaceholder (Requests)

| Archivo | Test | Método | Qué valida |
|---|---|---|---|
| `test_posts.py` | `test_listar_posts` | GET | 200, JSON, 100 posts con la estructura correcta e ids únicos |
| `test_posts.py` | `test_obtener_post_por_id` (3 ids) | GET | 200 y el post pedido |
| `test_posts.py` | `test_filtrar_posts_por_usuario` (2 usuarios) | GET | Solo devuelve posts del usuario indicado |
| `test_posts.py` | `test_recurso_inexistente_devuelve_404` (3 rutas) | GET | **Error:** 404 y cuerpo vacío |
| `test_posts.py` | `test_crear_post` (3 casos del JSON) | POST | 201, mismos datos enviados e id nuevo |
| `test_posts.py` | `test_actualizar_post_completo` | PUT | 200 y el post reemplazado |
| `test_posts.py` | `test_actualizar_titulo_post` | PATCH | Solo cambia el título |
| `test_posts.py` | `test_eliminar_post` | DELETE | 200 y cuerpo vacío |
| `test_flujos_encadenados.py` | `test_usuario_sus_posts_y_comentarios` | GET → GET → GET | Usuario → sus posts → comentarios del primer post, usando los ids de cada respuesta |
| `test_flujos_encadenados.py` | `test_crear_post_para_usuario_existente` | GET → POST → GET | Se crea un post para un usuario obtenido de la API y se verifica su autor |

> JSONPlaceholder es una API de práctica: responde como una API real pero **no guarda los cambios**. Un post recién creado no se puede consultar después (devuelve 404). Por eso los flujos encadenados parten de recursos que sí existen.

Cada prueba es independiente: las de UI abren un Chrome nuevo y las de API no dependen del orden de ejecución.

## Instalación de dependencias

Requisitos previos: **Python 3.10 o superior** y **Google Chrome**. Selenium descarga el ChromeDriver adecuado automáticamente.

```bash
git clone https://github.com/pedrorojas08/proyecto-final-automation-testing-pedro-rojas.git
cd proyecto-final-automation-testing-pedro-rojas
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

## Ejecución de las pruebas

Todas las pruebas (el reporte HTML se genera solo, configurado en `pytest.ini`):

```bash
pytest
```

Por grupo, usando los marcadores:

```bash
pytest -m ui          # solo interfaz
pytest -m api         # solo API
pytest -m smoke       # flujos principales
pytest -m negativo    # escenarios con datos inválidos
```

Un archivo o un test en particular:

```bash
pytest tests/ui/test_login.py
pytest tests/ui/test_login.py::test_cerrar_sesion
```

Sin abrir la ventana del navegador (modo headless), como en GitHub Actions:

```bash
# Windows (PowerShell)
$env:HEADLESS="1"; pytest
# Linux / macOS
HEADLESS=1 pytest
```

## Cómo interpretar los reportes

Cada ejecución genera tres tipos de evidencia:

### 1. Reporte HTML: `reports/reporte.html`

Se abre con cualquier navegador y es autocontenido: las imágenes están dentro del archivo.

- **Encabezado:** fecha, duración total y entorno (sitio de UI, API, navegador, versiones de Python y de las librerías).
- **Resumen:** cantidad de pruebas *Passed* (pasadas), *Failed* (fallidas), *Skipped* y *Errors* (fallas en la preparación). Al hacer clic en cada contador se filtra la tabla.
- **Tabla de resultados:** una fila por caso, con resultado, nombre del test, **descripción** (qué valida) y **duración**. Los tests parametrizados muestran el caso entre corchetes, por ejemplo `test_login_fallido[usuario_bloqueado]`.
- **Detalle de un test fallido:** al expandir la fila se ve el `assert` que falló con el valor esperado y el obtenido, la **captura de pantalla** del navegador en el momento del fallo y el log de ese test.

### 2. Log de ejecución: `reports/ejecucion.log`

Registra paso a paso lo que hizo cada prueba, para depurar sin repetir la ejecución:

- `===== INICIO` y `===== FIN` delimitan cada test, y la línea `Resultado de ...` muestra si pasó y cuánto tardó.
- Pruebas de UI: páginas abiertas, usuario con el que se inició sesión, clics, productos agregados y mensajes de error mostrados.
- Pruebas de API: método y URL de cada petición, código de respuesta, tiempo en milisegundos y cuerpo enviado y recibido.
- Ante un fallo (nivel `ERROR`): el detalle del error, la URL donde estaba el navegador y la ruta de la captura.

En la consola se muestran los mismos pasos de nivel `INFO`. El archivo además incluye el nivel `DEBUG`.

### 3. Capturas de pantalla: `screenshots/`

Cuando falla una prueba de UI se guarda una imagen con el nombre del test y la fecha y hora, por ejemplo `test_login_fallido_usuario_bloqueado_20261202_153045.png`. Si todas las pruebas pasan, la carpeta queda vacía.

## Integración continua (GitHub Actions)

El workflow `.github/workflows/pruebas.yml` se ejecuta en cada `push` y `pull request`, y también a mano desde la pestaña **Actions** con *Run workflow*. Instala las dependencias y ejecuta todas las pruebas con Chrome en modo headless.

Para ver los resultados:

1. Entrar a la pestaña **Actions** del repositorio y abrir la ejecución.
2. El ícono verde indica que todas las pruebas pasaron. El rojo indica que alguna falló, y el detalle está en el paso *Ejecutar pruebas de UI y de API*.
3. Al final de la página, en **Artifacts**, descargar `reporte-pruebas`. Contiene `reporte.html`, `ejecucion.log` y las capturas. Se guarda aunque las pruebas fallen.

## Flujo de trabajo con Git

Cada funcionalidad se desarrolló en su propia rama y se fusionó en `main`:

| Rama | Contenido |
|---|---|
| `feature/datos-y-escenarios-negativos` | Datos CSV/JSON, Faker, escenarios negativos y nuevas pruebas de UI |
| `feature/pruebas-api` | Cliente de API y pruebas con Requests |
| `feature/reportes-y-logging` | Capturas en el reporte HTML y logging detallado |
| `feature/github-actions` | Integración continua |
| `docs/readme-final` | Esta documentación |

## Autor

Pedro Rojas
