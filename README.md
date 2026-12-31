# Contact Book

**Programmer:** Matin Saadatii

- **LinkedIn:** [Matin Saadatii](https://www.linkedin.com/in/matin-saadatii/)
- **Website:** [matechs.ir](https://matechs.ir)
- **Telegram:** [@sMATINss](https://t.me/sMATINss)

---

## Introduction

A multi-user contact book with three interfaces on top of one shared core: a command-line app, a Streamlit web dashboard and a REST API built with FastAPI. Data is stored in PostgreSQL.

## Features

- Create, view, update, delete and search contacts (by part of a name or by full phone number)
- A separate contact list for every user
- Phone, email, address and note are encrypted at rest; phone lookup uses an HMAC hash
- Passwords hashed with Argon2
- Server-side sessions that expire after 7 days, so you stay logged in
- Login is locked for 5 minutes after 5 failed attempts
- Rate limiting on the API

## Tech Stack

Python, PostgreSQL, SQLAlchemy, Alembic, Pydantic, FastAPI, Uvicorn, Streamlit, Rich, pwdlib, cryptography, SlowAPI

## Requirements

- Python 3.12 or newer
- A running PostgreSQL server
- The packages listed in `requirements.txt`

## Installation

1. Clone the repository and enter the project folder (the one that contains `src/`):
   ```bash
   git clone https://github.com/matinsaadatii-code/Contact-Book.git
   cd <project-folder>
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create an empty PostgreSQL database:
   ```sql
   CREATE DATABASE contact_book;
   ```
5. Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp example.env .env
   ```

   Generate a value for `PHONE_HMAC_KEY` with:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
6. Create the tables:
   ```bash
   alembic upgrade head
   ```

The encryption key `secret.key` is created automatically on the first run.

## Usage

Run all commands from the project folder.

### Command line

```bash
python -m src.ui.cli
```

Choose an option by its number. Type `/q` or press `Ctrl+C` to go back; do it in the main menu to exit.

### Web dashboard

```bash
python -m streamlit run src/ui/dashboard.py
```

### REST API

```bash
uvicorn src.api.main:app --reload
```

Interactive documentation is available at <http://127.0.0.1:8000/docs>.

Register, log in, then send the token with every protected request:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "demo_user", "password": "Demo#Pass123"}'

curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=demo_user" --data-urlencode "password=Demo#Pass123"

curl http://127.0.0.1:8000/contacts \
  -H "Authorization: Bearer <access_token>"
```

Usernames are 3–50 characters (letters, numbers and `_`). Passwords are 10–128 characters with no spaces and need at least one letter, one number and one symbol.

## API Reference

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get an access token |
| POST | `/auth/logout` | Revoke the current token |
| GET | `/contacts` | List contacts |
| POST | `/contacts` | Create a contact |
| GET | `/contacts/search?q=` | Search contacts |
| GET | `/contacts/{item_id}` | Get one contact |
| PATCH | `/contacts/{item_id}` | Update a contact |
| DELETE | `/contacts/{item_id}` | Delete a contact |
| GET | `/users/me` | Show your account |
| PATCH | `/users/me` | Change username or password |
| DELETE | `/users/me` | Delete your account and contacts |

## Project Structure

```
src/
├── api/        # FastAPI app and routers
├── core/       # settings, security, encryption, exceptions
├── db/         # database, models, queries
├── ui/         # CLI and Streamlit dashboard
├── utils/      # helpers
├── schemas.py  # Pydantic schemas
└── service.py  # business logic shared by all interfaces
alembic/        # database migrations
```

## Security Notes

- Never commit `.env` or `secret.key`.
- Back up `secret.key` and `PHONE_HMAC_KEY`. Without them, existing data cannot be read or searched by phone.

## FAQ

**I get** `relation "users" does not exist`**.**
Run `alembic upgrade head`.

**I get** `ModuleNotFoundError: No module named 'src'`**.**
Run the command from the project folder, not from inside `src/`.

## Roadmap

- Automated tests with pytest

## Contributing

Issues and pull requests are welcome. Please create a separate branch for each change, and add a migration when you change a database model.

## License

See the [LICENCE](LICENCE) file.