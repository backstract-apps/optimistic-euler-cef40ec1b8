

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-09c9517db036402192a9842851f1eb8a-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0MTUwODMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNDljLWYyMDEtNzMxMi04NGNkLTlhOTM3NWU5OWM0ZCJdfSwicnciOnsibnMiOlsiMDE5ZWM0OWMtZjIwMS03MzEyLTg0Y2QtOWE5Mzc1ZTk5YzRkIl19fSwicmlkIjoiZjIyODY1M2YtZTcyNC00ZDI4LWJhYzItNjM0NjFlNzhmNjJhIn0.5aeVDmM2HHBuz-nEvgtrxGYsqHwBI2GCajdxBKkQhPamCeMXtLkfUlBd9LD3Kf0y-7vfQiMUbJohyTbt42OgCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

