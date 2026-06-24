from pydantic import BaseModel
from typing import List, Optional


class Item(BaseModel):
    id: int
    name: str
    price: float
    quantity: int


class ItemCreate(BaseModel):
    name: str
    price: float
    quantity: int


class ItemUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None


class ItemsResponse(BaseModel):
    items: List[Item]
    total: int
    page: int
    page_size: int
