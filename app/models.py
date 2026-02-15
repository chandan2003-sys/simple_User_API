from pydantic import BaseModel, Field

class ItemCreate(BaseModel):
    item_id: int = Field(..., gt=0)
    name: str
    price: float = Field(..., gt=0)
    is_available: bool

class ItemUpdate(BaseModel):
    name: str
    price: float = Field(..., gt=0)
    is_available: bool

class ItemResponse(BaseModel):
    item_id: int
    name: str
    price: float
    is_available: bool
