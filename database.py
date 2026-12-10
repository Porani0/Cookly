from contextlib import contextmanager
import sqlite3
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # При запуске EXE база находится рядом с приложением.
    DB_PATH = Path(sys.executable).resolve().parent / "cookly.db"
else:
    # При обычном запуске Python база находится в папке проекта.
    DB_PATH = Path(__file__).resolve().parent / "cookly.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def init_db(): #создаёт таблицы; 
               #PRIMARY KEY задаёт уникальный идентификатор записи. 
               #FOREIGN KEY связывает данные между таблицами.
    with get_connection() as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS user_ingredients (
                user_id INTEGER NOT NULL,
                ingredient_id INTEGER NOT NULL,
                quantity REAL NOT NULL DEFAULT 1,
                PRIMARY KEY (user_id, ingredient_id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
            );

            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                cooking_time INTEGER NOT NULL DEFAULT 0,
                author_id INTEGER,
                FOREIGN KEY (author_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS recipe_ingredients (
                recipe_id INTEGER NOT NULL,
                ingredient_id INTEGER NOT NULL,
                quantity REAL NOT NULL DEFAULT 1,
                PRIMARY KEY (recipe_id, ingredient_id),
                FOREIGN KEY (recipe_id) REFERENCES recipes(id),
                FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
            );

            CREATE TABLE IF NOT EXISTS shopping_list_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                ingredient_id INTEGER NOT NULL,
                quantity REAL NOT NULL DEFAULT 1,
                is_purchased INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
            );

            CREATE TABLE IF NOT EXISTS meal_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                recipe_id INTEGER NOT NULL,
                planned_date TEXT NOT NULL,
                meal_type TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (recipe_id) REFERENCES recipes(id)
            );
        """)
        
        # Проверяем, есть ли поле unit в recipe_ingredients
        columns = connection.execute(
            "PRAGMA table_info(recipe_ingredients)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "unit" not in column_names:
            connection.execute(
                "ALTER TABLE recipe_ingredients ADD COLUMN unit TEXT"
            )

        # Проверяем, есть ли поле source_url в recipes
        columns = connection.execute(
            "PRAGMA table_info(recipes)"
        ).fetchall()

        column_names = [column[1] for column in columns]


        if "source_url" not in column_names:
            connection.execute(
                "ALTER TABLE recipes ADD COLUMN source_url TEXT"
            )

        # Ускоряем поиск импортированных рецептов по ссылке.
        # Уникальный индекс не позволит импортировать одну ссылку дважды.
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_recipes_source_url
            ON recipes(source_url)
            WHERE source_url IS NOT NULL
        """)

        # Ускоряем поиск ингредиентов без учёта регистра.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_ingredients_name_nocase
            ON ingredients(name COLLATE NOCASE)
        """)
#idx_recipe_ingredients_recipe ускоряет поиск ингредиентов, связанных с конкретным рецептом.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_recipe_ingredients_recipe
            ON recipe_ingredients(recipe_id, ingredient_id)
        """)
#idx_user_ingredients_user ускоряет проверку, есть ли нужный ингредиент у конкретного пользователя.

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_ingredients_user
            ON user_ingredients(user_id, ingredient_id)
        """)

        # Проверяем, есть ли поле quantity_text
        columns = connection.execute(
            "PRAGMA table_info(recipe_ingredients)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "quantity_text" not in column_names:
            connection.execute(
                "ALTER TABLE recipe_ingredients ADD COLUMN quantity_text TEXT"
            )


if __name__ == "__main__":
    init_db()
    print(f"База данных создана: {DB_PATH}")
