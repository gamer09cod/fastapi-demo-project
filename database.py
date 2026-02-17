from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus

user_name = "buddy"
password = "buddy123"

SQLALCHEMY_DATABASE_URL = "postgresql://buddy:buddy123@localhost:5432/myproducts"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

