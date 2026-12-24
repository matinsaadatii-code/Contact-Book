from pathlib import Path


TOKEN_FILE = Path.home() / ".contact_book_token"


def save_token(token: str):
    with open(TOKEN_FILE, 'w') as f:
        f.write(token)


def load_token():
    try: 
        with open(TOKEN_FILE, 'r') as f:
            token = f.readline()        

        if token:
            return token
        else:
            return None
    except FileNotFoundError:
        return None

def clear_token():
    TOKEN_FILE.unlink(missing_ok=True)