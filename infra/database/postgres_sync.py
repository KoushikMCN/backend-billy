import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL_SYNC", "postgresql://postgres:postgres@localhost:5432/billy")

sync_engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocalSync = sessionmaker(
    bind=sync_engine,
    expire_on_commit=False,
)