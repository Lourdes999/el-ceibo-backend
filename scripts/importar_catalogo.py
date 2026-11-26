"""
Importa el catálogo del sistema anterior (data/productos.json) a la base nueva.

Uso, desde la carpeta del backend:
    python -m scripts.importar_catalogo ../el-ceibo/data/productos.json

Se puede ejecutar más de una vez: actualiza lo que ya existe en lugar de duplicarlo.
Las fotos quedan apuntando a la página publicada en Netlify, así se ven sin subirlas de nuevo.
"""

import json
import sys
from pathlib import Path

from sqlalchemy import select

from app import models  # noqa: F401
from app.database import Base, SessionLocal, engine
from app.models import Categoria, Imagen, Producto, Variante

URL_FOTOS = "https://elceiborojas.netlify.app/"


def importar(ruta_json: Path) -> None:
    catalogo = json.loads(ruta_json.read_text(encoding="utf-8"))
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        categorias = {}
        for orden, datos in enumerate(catalogo["categorias"], start=1):
            categoria = db.scalar(select(Categoria).where(Categoria.slug == datos["id"])) or Categoria(slug=datos["id"])
            categoria.nombre = datos["nombre"]
            categoria.descripcion = datos.get("descripcion", "")
            categoria.orden = orden
            db.add(categoria)
            categorias[datos["id"]] = categoria

        for datos in catalogo["productos"]:
            producto = db.scalar(select(Producto).where(Producto.slug == datos["id"])) or Producto(slug=datos["id"])
            producto.codigo = datos.get("codigo") or None
            producto.nombre = datos["nombre"]
            producto.descripcion = datos.get("descripcion", "")
            producto.precio = datos.get("precio")
            producto.titulo_variantes = datos.get("titulo_variantes", "Opción")
            producto.destacado = datos.get("destacado", False)
            producto.disponible = datos.get("disponible", True)
            producto.publicado = True
            producto.categoria = categorias[datos["categoria"]]

            # Variantes y fotos se reemplazan enteras con las del JSON:
            # primero se borran las anteriores, para que no choquen con las nuevas
            producto.variantes.clear()
            producto.imagenes.clear()
            db.flush()
            producto.variantes = [
                Variante(nombre=v["nombre"], codigo=v.get("codigo"), precio=v.get("precio"), orden=i)
                for i, v in enumerate(datos.get("variantes", []), start=1)
            ]
            producto.imagenes = [
                Imagen(url=ruta if ruta.startswith("http") else URL_FOTOS + ruta, orden=i)
                for i, ruta in enumerate(datos.get("imagenes", []), start=1)
            ]
            db.add(producto)

        db.commit()
        print(f"Listo: {len(catalogo['categorias'])} categorías y {len(catalogo['productos'])} productos importados.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python -m scripts.importar_catalogo <ruta a productos.json>")
    importar(Path(sys.argv[1]))
