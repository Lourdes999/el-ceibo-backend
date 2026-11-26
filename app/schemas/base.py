from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class Esquema(BaseModel):
    """
    Base de todos los DTO. En Python se escribe id_categoria, pero el JSON
    sale y entra como idCategoria, igual que en Red Emprendedora.
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)
