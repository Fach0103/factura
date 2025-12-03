import os
from dotenv import load_dotenv

# Cargar variables desde .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./invoices.db")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
APP_BASE_URL = os.getenv("APP_BASE_URL", "http://127.0.0.1:8000")
EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@mi-sistema.local")
