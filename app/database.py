"""Conexión a PostgreSQL con SQLAlchemy."""

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# URL.create arma la conexión sin problemas aunque la contraseña tenga símbolos como # o @
url = URL.create(
    "postgresql+psycopg",
    username=settings.db_username,
    password=settings.db_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)

engine = create_engine(url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Clase madre de todas las entidades (como @Entity en Spring)."""


def get_db():
    """Abre una sesión por pedido y la cierra al terminar (se inyecta con Depends)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
