
import hashlib
import hmac
import secrets
import sqlite3

from database import get_connection


def hash_password(password):
    """Создаёт безопасный хеш пароля."""
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200_000
    ).hex()

    return f"{salt}${password_hash}"


def verify_password(password, saved_hash):
    """Проверяет пароль."""
    try:
        salt, original_hash = saved_hash.split("$", 1)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            200_000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)

    except (ValueError, AttributeError):
        return False


def register_user(username, password): #добавляет нового пользователя в базу.
    """Регистрирует нового пользователя."""
    username = username.strip()

    if not username or not password:
        return False, "Заполни все поля"

    if len(password) < 6:
        return False, "Пароль должен содержать минимум 6 символов"

    password_hash = hash_password(password)

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO users (username, password_hash)
                VALUES (?, ?)
                """,
                (username, password_hash)
            )

        return True, "Регистрация успешна"

    except sqlite3.IntegrityError:
        return False, "Такой логин уже существует"


def login_user(username, password): #проверяет логин и пароль
    """Проверяет данные пользователя."""
    with get_connection() as connection:
        user = connection.execute(
            """
            SELECT id, username, password_hash
            FROM users
            WHERE username = ?
            """,
            (username.strip(),)
        ).fetchone()

    if user is None:
        return None

    if verify_password(password, user[2]):
        return {"id": user[0], "username": user[1]}

    return None
