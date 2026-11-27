# El Ceibo · Backend

API REST del catálogo y la gestión de El Ceibo, talabartería de Rojas.
FastAPI + SQLAlchemy + PostgreSQL, organizada en capas como un proyecto Spring Boot.

## Requisitos

- Python 3.12 o superior
- PostgreSQL

## Configuración

1. Creá una base de datos en PostgreSQL llamada `el_ceibo_db`.
2. Copiá `.env.example` como `.env` y completá tus datos.
3. Creá el entorno virtual e instalá las dependencias:

   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. (Opcional) Importá el catálogo del sistema anterior:

   ```
   python -m scripts.importar_catalogo ..\el-ceibo\data\productos.json
   ```

## Cómo ejecutar

```
.venv\Scripts\activate
uvicorn app.main:app --reload
```

La API queda en `http://localhost:8000`, y la documentación interactiva en `http://localhost:8000/docs`.
Las tablas se crean solas al arrancar.

## Estructura

```
app/
  main.py          punto de entrada
  config.py        lee el .env
  database.py      conexión a PostgreSQL
  exceptions.py    excepciones propias y manejador global de errores
  models/          entidades (tablas)
  schemas/         DTO de entrada y salida
  repositories/    acceso a datos
  services/        reglas de negocio
  routers/         endpoints
scripts/           tareas sueltas, como importar el catálogo
```

## Endpoints

| Recurso | Ruta |
|---|---|
| Categorías | `/api/categorias` (GET, POST, PUT, DELETE) |
| Productos | `/api/productos` (GET, POST, PUT, DELETE; filtros del GET: `?idCategoria=&texto=&destacado=`) |

`texto` busca por nombre, descripción, código del producto o código de un talle.

Al crear o editar un producto se mandan sus variantes (talles) e imágenes en una lista, en el orden en que se muestran. Al editar, la lista reemplaza a la anterior.

Reglas: el identificador (`slug`) no se repite; un código de la lista de precios no puede usarlo otro producto (sí varios talles del mismo); la categoría tiene que existir; no puede haber dos talles con el mismo nombre.

## Errores

Todas las respuestas de error tienen el mismo formato:

```json
{ "timestamp": "2026-11-26T10:48:06", "status": 400, "mensaje": "Hay campos con datos inválidos",
  "errores": { "nombre": "No puede estar vacío" } }
```

| Código | Cuándo |
|---|---|
| 400 | Datos inválidos o regla de negocio no cumplida |
| 404 | El recurso no existe |
| 409 | Se viola una restricción de la base |

## Forma de trabajo

- Nada directo a `main`: una rama por tarea y merge a `main` cuando está lista.
- Versiones con tags: `v0.1.0`, `v0.2.0`…
