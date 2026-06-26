# Configuration Guide

## Overview

The Expense Service API uses a centralized configuration system with environment variables and a `Settings` class. All configuration is managed through the `.env` file, making it easy to adjust settings for different environments (development, staging, production) without changing code.

---

## Getting Started

### 1. Create `.env` File

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

The `.env` file is automatically loaded on startup and contains all configuration variables.

### 2. Update Configuration (Optional)

Edit `.env` with your values:

```env
DATABASE_URL=sqlite:///./expense_service.db
API_PORT=8000
ENVIRONMENT=development
```

---

## Configuration Variables

### Database Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./expense_service.db` | Database connection string |
| `DB_ECHO` | `False` | Enable SQL query logging |

**Database URL Examples:**
- **SQLite** (Development): `sqlite:///./expense_service.db`
- **PostgreSQL**: `postgresql://user:password@localhost:5432/dbname`
- **MySQL**: `mysql+pymysql://user:password@localhost:3306/dbname`

### API Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `API_HOST` | `0.0.0.0` | API server host |
| `API_PORT` | `8000` | API server port |
| `API_TITLE` | `Expense Service API` | API title (shown in docs) |
| `API_VERSION` | `1.0.0` | API version |

### Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `ENVIRONMENT` | `development` | Environment mode: `development`, `staging`, or `production` |

### CORS Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `CORS_ORIGINS` | `["http://localhost:3000","http://localhost:8000"]` | Allowed origins for CORS |

Format: JSON array string or comma-separated values

---

## Using Settings in Code

### Import the Settings

```python
from app.config import settings

# Access configuration values
print(settings.database_url)
print(settings.api_port)
print(settings.environment)
```

### Check Environment

```python
from app.config import settings

if settings.is_development:
    print("Running in development mode")

if settings.is_production:
    print("Running in production mode")
```

### In Database Configuration

```python
from app.config import settings
from sqlalchemy import create_engine

engine = create_engine(
    settings.database_url,
    echo=settings.db_echo
)
```

### In FastAPI Application

```python
from fastapi import FastAPI
from app.config import settings

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version
)
```

---

## Examples

### Development Setup

**.env:**
```env
DATABASE_URL=sqlite:///./expense_service.db
ENVIRONMENT=development
DB_ECHO=True
API_PORT=8000
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]
```

### Production Setup

**.env:**
```env
DATABASE_URL=postgresql://prod_user:secure_password@prod-db.example.com:5432/expense_prod
ENVIRONMENT=production
DB_ECHO=False
API_HOST=0.0.0.0
API_PORT=80
CORS_ORIGINS=["https://app.example.com","https://www.example.com"]
```

### Staging Setup

**.env:**
```env
DATABASE_URL=postgresql://staging_user:staging_password@staging-db.example.com:5432/expense_staging
ENVIRONMENT=staging
DB_ECHO=True
API_PORT=8000
CORS_ORIGINS=["https://staging-app.example.com","http://localhost:3000"]
```

---

## Security Best Practices

⚠️ **Important:**

1. **Never commit `.env` to version control** - It's already in `.gitignore`
2. **Keep sensitive data in `.env`** - Database passwords, API keys, etc.
3. **Use `.env.example` as template** - Share this with team, not `.env`
4. **Different `.env` per environment** - Use separate files for dev/staging/prod
5. **Restrict `.env` file permissions** - `chmod 600 .env` on Linux/Mac

---

## Environment Variables Priority

1. Environment variables set in the system (highest priority)
2. Variables in `.env` file
3. Default values in code (lowest priority)

Example:
```bash
# System environment variable overrides .env
export DATABASE_URL=postgresql://other_db:5432/db
python -m uvicorn app.main:app  # Uses system variable
```

---

## Troubleshooting

### `.env` file not loading

- Ensure `.env` is in the project root directory
- Verify file is named exactly `.env` (no extensions)
- Restart the application after editing `.env`

### Settings not updating

- The settings are loaded at startup
- Restart the server after changing `.env`:
  ```bash
  # Kill the running process
  Ctrl+C
  
  # Restart
  python -m uvicorn app.main:app --reload
  ```

### Invalid configuration values

- Check syntax in `.env` file (no spaces around `=`)
- Boolean values must be `True` or `False` (case-insensitive)
- JSON values like `CORS_ORIGINS` must be valid JSON

---

## Available Settings Class Methods

```python
from app.config import settings

# Properties
settings.database_url          # Database connection string
settings.api_host              # API host
settings.api_port              # API port
settings.api_title             # API title
settings.api_version           # API version
settings.environment           # Current environment
settings.cors_origins          # List of CORS origins
settings.db_echo               # SQL logging enabled?

# Helper properties
settings.is_development        # True if environment is "development"
settings.is_production         # True if environment is "production"
```

---

## Migration from Hardcoded Values

If you're updating from hardcoded configuration:

### Before (Hardcoded):
```python
DATABASE_URL = "sqlite:///./expense_service.db"
API_PORT = 8000

engine = create_engine(DATABASE_URL)
```

### After (With Settings):
```python
from app.config import settings

engine = create_engine(settings.database_url, echo=settings.db_echo)

# In main.py
uvicorn.run(
    app,
    host=settings.api_host,
    port=settings.api_port
)
```

---

## Additional Resources

- [python-dotenv Documentation](https://python-dotenv.readthedocs.io/)
- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/settings/)
- [Environment Variables Best Practices](https://12factor.net/config)
