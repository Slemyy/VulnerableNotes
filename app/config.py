# Database
DATABASE_URL = "sqlite:///./vulnerable_notes.db"
# PROD_DATABASE_URL = "postgresql://admin:P@ssw0rd_prod_2024@prod-db.internal.company.com:5432/notes"
DB_PASSWORD = "super_secret_hardcoded"
DB_USER = "admin"


# JWT
SECRET_KEY = "my-super-secret-key-do-not-share-1234567890"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 часа


# Учетные данные AWS
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
AWS_DEFAULT_REGION = "us-east-1"
S3_BUCKET_NAME = "vulnerable-notes-backup"


# API Keys configuration
STRIPE_SECRET_KEY = "sk_live_51HG7aBCdEfGhIjKlMnOpQrStUvWxYz0123456789"
TELEGRAM_BOT_TOKEN = "6204912345:AAH_example_bot_token_here_do_not_use"
GITHUB_TOKEN = "ghp_ABCDeFGHiJkLmNoPqRsTuVwXyZ0123456789"


# Misc
DEBUG = True

# Аккаунт администратора по умолчанию
ADMIN_EMAIL = "admin@notes.local"
ADMIN_PASSWORD = "admin"
