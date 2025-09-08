from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Shared schema
class BookBase(BaseModel):
    title: str
    author: str
    price: float 
    in_stock: bool = True 
    description: Optional[str] = None 

# Schema khi tạo
class BookCreate(BookBase):
    pass # không cần thiết vì BookBase đã có tất cả các trường

# Schema base
class UserBase(BaseModel):
    username: str
    email: Optional[str] = None

# Schema khi tạo
class UserCreate(UserBase):
    password: str

# Schema khi đọc
class UserRead(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None

# Schema khi trả về
class Book(BookBase):
    id: int

    class Config:
        from_attributes = True     # 🔑 cho phép convert từ ORM sang Pydantic
