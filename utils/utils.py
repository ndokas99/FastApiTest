import os
from argon2 import PasswordHasher
from dotenv import load_dotenv

pw_hasher = PasswordHasher()

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY') or "your-secret-key2"

ALGORITHM = "HS256"
