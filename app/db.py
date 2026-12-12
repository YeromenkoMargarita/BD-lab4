from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL


def make_engine(url=DATABASE_URL):
    return create_engine(url)


engine = make_engine()
Session = sessionmaker(bind=engine)
