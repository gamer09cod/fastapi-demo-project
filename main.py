from sqlalchemy.orm import Session

import database_models
from model import Product
from fastapi import Depends, FastAPI, HTTPException
from database import SessionLocal, engine
from sqlalchemy import text

app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)

PRODUCTS = [
    Product(id=1, name="Laptop", description="Gaming", price=5.99, quantity=3),
    Product(id=2, name="Mouse", description="Wireless", price=19.99, quantity=10),
    Product(id=3, name="Keyboard", description="Mechanical", price=49.99, quantity=5),
]


@app.get("/")
def greet():
    return "Hello World"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT id, name, description, price, quantity FROM products ORDER BY id")
    )
    rows = result.fetchall()
    return [
        Product(
            id=row.id,
            name=row.name,
            description=row.description,
            price=row.price,
            quantity=row.quantity,
        )
        for row in rows
    ]


@app.get("/products/{product_id}")
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    result = db.execute(
        text(
            "SELECT id, name, description, price, quantity "
            "FROM products WHERE id = :product_id"
        ),
        {"product_id": product_id},
    )
    row = result.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return Product(
        id=row.id,
        name=row.name,
        description=row.description,
        price=row.price,
        quantity=row.quantity,
    )


@app.post("/products", status_code=201)
def add_product(product: Product, db: Session = Depends(get_db)):
    existing_product = db.get(database_models.ProductDB, product.id)
    if existing_product:
        raise HTTPException(status_code=400, detail="Product with this id already exists")

    db_product = database_models.ProductDB(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        quantity=product.quantity,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    return Product(
        id=db_product.id,
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        quantity=db_product.quantity,
    )


@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: Product, db: Session = Depends(get_db)):
    db_product = db.get(database_models.ProductDB, product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    if updated_product.id != product_id:
        existing_product = db.get(database_models.ProductDB, updated_product.id)
        if existing_product is not None:
            raise HTTPException(status_code=400, detail="Product with this id already exists")

    db_product.id = updated_product.id
    db_product.name = updated_product.name
    db_product.description = updated_product.description
    db_product.price = updated_product.price
    db_product.quantity = updated_product.quantity
    db.commit()
    db.refresh(db_product)

    return Product(
        id=db_product.id,
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        quantity=db_product.quantity,
    )


@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.get(database_models.ProductDB, product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    deleted_product = Product(
        id=db_product.id,
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        quantity=db_product.quantity,
    )
    db.delete(db_product)
    db.commit()
    return deleted_product
