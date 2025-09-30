from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class ProductBase(BaseModel):
    name: str
    category: str
    description: str
    price: float
    image: str

class ProductOut(ProductBase):
    id: int
    class Config:
        orm_mode = True
