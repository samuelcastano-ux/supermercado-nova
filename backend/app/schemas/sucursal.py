from pydantic import BaseModel, ConfigDict, Field


class SucursalCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    ciudad: str = Field(..., min_length=1, max_length=100)
    activa: bool = True


class SucursalUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    ciudad: str | None = Field(default=None, min_length=1, max_length=100)
    activa: bool | None = None


class SucursalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    ciudad: str
    activa: bool
