# 🐍 Proyecto 1: FastAPI Product Catalog & Qodo Cover Demo

Este proyecto es una API REST completamente funcional construida con **FastAPI** y **Python 3.12**. Está estructurado de forma profesional y escalable para demostrar la generación automática de pruebas unitarias por IA con **Qodo Cover (Cover Agent)**.

El proyecto implementa un catálogo de productos con validaciones de precio/stock, políticas complejas de descuentos acumulativos con límites de seguridad y bypass, procesamiento de compras de productos y un dashboard de estadísticas de inventario.

---

## 📂 Estructura del Proyecto

```
proyecto-python/
├── app/
│   ├── __init__.py
│   ├── main.py              # Inicialización de FastAPI, endpoints y exception handlers
│   ├── models/
│   │   ├── __init__.py
│   │   └── product.py       # Modelos Pydantic con validaciones personalizadas
│   ├── services/
│   │   ├── __init__.py
│   │   └── product_service.py # Lógica de negocio (CRUD, descuentos, compras, estadísticas)
│   └── utils/
│       ├── __init__.py
│       └── helpers.py       # Funciones auxiliares de formateo y conversión
├── tests/
│   ├── __init__.py
│   └── test_product_service.py # Pruebas iniciales de pytest (incompletas)
├── .env.example
├── .gitignore
├── Dockerfile               # Imagen Docker python:3.12-slim con Cover Agent instalado
├── docker-compose.yml       # Orquestación con soporte para variables de entorno y volumen
├── requirements.txt         # Dependencias del proyecto (FastAPI, pytest, pytest-cov)
└── README.md                # Este archivo de instrucciones
```

---

## 🚀 Requisitos Previos

- Tener instalado **Docker** y **Docker Compose**.
- Contar con una API Key de **OpenRouter** (el contenedor la tomará automáticamente desde las variables de entorno).

---

## 🛠️ Instrucciones de Ejecución con Docker

### 1. Preparar las Variables de Entorno
Crea tu archivo `.env` copiándolo del ejemplo:
```bash
cp .env.example .env
```
Asegúrate de que la variable `OPENROUTER_API_KEY` esté configurada en tu entorno del host o en el archivo `.env` del directorio principal del proyecto (el root).

### 2. Construir y Levantar el Contenedor
Inicia el servicio en segundo plano (modo "detached"):
```bash
docker compose up --build -d
```

### 3. Entrar a la Shell Interactiva del Contenedor
Para poder ejecutar comandos cómodamente dentro del entorno de desarrollo:
```bash
docker compose exec python-api bash
```

---

## 🧪 Pruebas Unitarias y Reportes de Cobertura

Una vez dentro de la shell interactiva (`docker compose exec python-api bash`), puedes ejecutar los siguientes comandos:

### Ejecutar Pruebas con pytest
Ejecuta las pruebas básicas y genera un reporte en consola:
```bash
pytest --cov=app --cov-report=term
```

### Generar Reporte de Cobertura XML (Cobertura)
Requerido por Qodo Cover para analizar qué líneas de código carecen de pruebas unitarias:
```bash
pytest --cov=app --cov-report=xml
```
*Esto generará el archivo `coverage.xml` en la raíz del proyecto.*

### Generar Reporte de Cobertura en HTML
Para visualizar de forma gráfica en tu navegador web qué líneas exactas están sin probar:
```bash
pytest --cov=app --cov-report=html
```
*Esto generará la carpeta `htmlcov/`. Puedes abrir el archivo `htmlcov/index.html` en tu navegador.*

---

## 🤖 Generación Automática de Pruebas con Qodo Cover

Este proyecto cuenta con tests iniciales muy básicos que dejan descubierta la mayor parte de la lógica empresarial compleja (descuentos, excepciones de stock, reportes de estadísticas, etc.).

Para usar la IA de Qodo Cover para generar pruebas unitarias de forma automática e incrementar tu cobertura al instante, ejecuta la herramienta `cover-agent`.

### Comando para rellenar la cobertura en `app/services/product_service.py`:
Dentro de la shell interactiva del contenedor, ejecuta:
```bash
cover-agent \
  --model openrouter/google/gemini-2.0-flash-001 \
  --source-file-path "app/services/product_service.py" \
  --test-file-path "tests/test_product_service.py" \
  --project-root "." \
  --code-coverage-report-path "coverage.xml" \
  --test-command "pytest --cov=app --cov-report=xml" \
  --test-command-dir "." \
  --coverage-type "cobertura" \
  --desired-coverage 90 \
  --max-iterations 3
```

### Comando para rellenar la cobertura en `app/utils/helpers.py`:
Primero crea un archivo de pruebas vacío `tests/test_helpers.py` y luego corre:
```bash
touch tests/test_helpers.py
cover-agent \
  --model openrouter/google/gemini-2.0-flash-001 \
  --source-file-path "app/utils/helpers.py" \
  --test-file-path "tests/test_helpers.py" \
  --project-root "." \
  --code-coverage-report-path "coverage.xml" \
  --test-command "pytest --cov=app --cov-report=xml" \
  --test-command-dir "." \
  --coverage-type "cobertura" \
  --desired-coverage 90 \
  --max-iterations 3
```

---

## 🌐 Endpoints Principales de la API

La API estará escuchando en `http://localhost:8000`. Puedes ingresar a `http://localhost:8000/docs` para interactuar con Swagger UI.

- **GET `/products`**: Obtiene el catálogo completo.
- **POST `/products`**: Crea un producto (Valida que el precio no sea `<= 0` y la categoría sea válida).
- **GET `/products/{id}`**: Obtiene el producto por ID.
- **POST `/products/{id}/purchase?quantity=X`**: Realiza la compra de `X` unidades, decrementando stock y aplicando los descuentos automáticos descritos en `product_service.py`.
- **GET `/products/stats`**: Genera estadísticas JSON del inventario.
- **GET `/products/stats?format=text`**: Genera el reporte ejecutivo de inventario formateado como texto plano (ideal para reportes de gerencia).
