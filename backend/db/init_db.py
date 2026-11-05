from db.connection import engine
from db.models import *

Base.metadata.create_all(
    bind=engine
)

print("Database tables created.")