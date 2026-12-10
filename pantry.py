
from database import get_connection


def get_pantry(user_id):
    """Возвращает продукты пользователя."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT ingredients.id, ingredients.name,
                   user_ingredients.quantity
            FROM user_ingredients
            JOIN ingredients
                ON ingredients.id = user_ingredients.ingredient_id
            WHERE user_ingredients.user_id = ?
            ORDER BY ingredients.name
            """,
            (user_id,)
        ).fetchall()

    return rows


def add_product(user_id, name, quantity):
    """Добавляет продукт или увеличивает его количество."""
    name = name.strip()

    if not name:
        return False, "Введи название продукта"

    try:
        quantity = float(quantity)
    except (ValueError, TypeError):
        return False, "Количество должно быть числом"

    if quantity <= 0:
        return False, "Количество должно быть больше нуля"

    try:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT id FROM ingredients
                WHERE name = ? COLLATE NOCASE
                """,
                (name,)
            ).fetchone()

            if row:
                ingredient_id = row[0]
            else:
                cursor = connection.execute(
                    "INSERT INTO ingredients (name) VALUES (?)",
                    (name,)
                )
                ingredient_id = cursor.lastrowid

            connection.execute(
                """
                INSERT INTO user_ingredients
                    (user_id, ingredient_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, ingredient_id)
                DO UPDATE SET quantity =
                    user_ingredients.quantity + excluded.quantity
                """,
                (user_id, ingredient_id, quantity)
            )

        return True, f"Добавлено: {name}"

    except Exception as error:
        return False, f"Не удалось добавить продукт: {error}"


def remove_product(user_id, ingredient_id):
    """Удаляет продукт из холодильника пользователя."""
    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM user_ingredients
            WHERE user_id = ? AND ingredient_id = ?
            """,
            (user_id, ingredient_id)
        )


def format_quantity(quantity):
    """Убирает ненужную десятичную часть."""
    if quantity == int(quantity):
        return str(int(quantity))
    return str(quantity)
