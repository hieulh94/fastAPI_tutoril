from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import Optional
from . import models, schemas, database
from sqlalchemy.orm import Session
from .auth import router as auth_router, get_current_active_user
from .database import get_db

# NOTE: Schema migrations are handled by Alembic; do not auto-create tables here

app = FastAPI(title="Bookstore API Demo", description="This is a simple bookstore API", version="1.0.0")
app.include_router(auth_router)  # thêm auth routes (/signup, /token)


class Book(BaseModel):
    id: int
    title: str
    author: str
    price: float
    in_stock: bool = True
    description: Optional[str] = None

# fake database
books_db = [
    Book(id=1, title="The Great Gatsby", author="F. Scott Fitzgerald", price=10.99, in_stock=True, description="A classic novel about the American Dream"),
    Book(id=2, title="1984", author="George Orwell", price=12.99, in_stock=True, description="A dystopian novel about a totalitarian society"),
    Book(id=3, title="To Kill a Mockingbird", author="Harper Lee", price=14.99, in_stock=True, description="A novel about the American South and the civil rights movement")
]

# GET all books
@app.get("/books/", response_model=list[Book])
def get_books(in_stock: Optional[bool] = Query(None, description="Chỉ lấy sách còn hàng nếu True")):
    if in_stock is None:
        return books_db
    return [book for book in books_db if book.in_stock == in_stock]

# GET a book by id
@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

# CREATE a book
@app.post("/books", response_model=schemas.Book, status_code=201)
def create_book(book: Book, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

# UPDATE a book
@app.put("/books/{book_id}", response_model=schemas.Book)
def update_book(book_id: int, updated_book: schemas.Book, db: Session = Depends(get_db)):
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    db_book.title = updated_book.title
    db_book.author = updated_book.author
    db_book.price = updated_book.price
    db_book.in_stock = updated_book.in_stock
    db_book.description = updated_book.description
    db.commit()
    db.refresh(db_book)
    return db_book

# DELETE a book
@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(db_book)
    db.commit()
    return

# Root
@app.get("/")
def read_root():
    return {"message": "Hello World"}
