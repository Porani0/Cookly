
from database import get_connection


def add_shopping_item(user_id, name, quantity):
    """Добавляет продукт в список покупок."""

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

            # Ищем продукт в общей таблице ингредиентов.
            ingredient = connection.execute(
                """
                SELECT id FROM ingredients
                WHERE name = ? COLLATE NOCASE
                """,
                (name,)
            ).fetchone()

            # Если продукта ещё нет, создаём его.
            if ingredient:
                ingredient_id = ingredient[0]
            else:
                cursor = connection.execute(
                    "INSERT INTO ingredients (name) VALUES (?)",
                    (name,)
                )
                ingredient_id = cursor.lastrowid

            # Проверяем, нет ли уже такого продукта
            # в списке покупок пользователя.
            existing = connection.execute(
                """
                SELECT id FROM shopping_list_items
                WHERE user_id = ?
                  AND ingredient_id = ?
                  AND is_purchased = 0
                """,
                (user_id, ingredient_id)
            ).fetchone()

            if existing:
                connection.execute(
                    """
                    UPDATE shopping_list_items
                    SET quantity = quantity + ?
                    WHERE id = ?
                    """,
                    (quantity, existing[0])
                )
            else:
                connection.execute(
                    """
                    INSERT INTO shopping_list_items
                        (user_id, ingredient_id, quantity)
                    VALUES (?, ?, ?)
                    """,
                    (user_id, ingredient_id, quantity)
                )

        return True, "Продукт добавлен в список покупок"

    except Exception as error:
        return False, f"Ошибка: {error}"


def get_shopping_list(user_id):
    """Возвращает список покупок конкретного пользователя."""

    with get_connection() as connection:
        items = connection.execute(
            """
            SELECT
                shopping_list_items.id,
                ingredients.name,
                shopping_list_items.quantity,
                shopping_list_items.is_purchased
            FROM shopping_list_items
            JOIN ingredients
                ON ingredients.id = shopping_list_items.ingredient_id
            WHERE shopping_list_items.user_id = ?
            ORDER BY shopping_list_items.is_purchased,
                     ingredients.name
            """,
            (user_id,)
        ).fetchall()

    return items


def toggle_purchased(item_id, user_id):
    """
    Переключает статус покупки.
    При первой отметке «Куплено» переносит количество продукта в холодильник.
    При повторном нажатии снимает отметку, но не удаляет продукт из холодильника.
    """
    try:
        with get_connection() as connection:
            item = connection.execute(
                """
                SELECT ingredient_id, quantity, is_purchased
                FROM shopping_list_items
                WHERE id = ? AND user_id = ?
                """,
                (item_id, user_id)
            ).fetchone()

            if not item:
                return False, "Продукт не найден в вашем списке покупок"

            ingredient_id, quantity, is_purchased = item

            if is_purchased:
                # Снимаем отметку. Купленный продукт остаётся в холодильнике:
                # он уже физически куплен.
                connection.execute(
                    """
                    UPDATE shopping_list_items
                    SET is_purchased = 0
                    WHERE id = ? AND user_id = ?
                    """,
                    (item_id, user_id)
                )
                message = "Отметка о покупке снята"
            else:
                # Добавляем продукт в холодильник или увеличиваем количество,
                # если такой продукт там уже есть.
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

                connection.execute(
                    """
                    UPDATE shopping_list_items
                    SET is_purchased = 1
                    WHERE id = ? AND user_id = ?
                    """,
                    (item_id, user_id)
                )
                message = "Купленный продукт добавлен в холодильник"

        return True, message

    except Exception as error:
        return False, f"Не удалось обновить покупку: {error}"


def remove_shopping_item(item_id, user_id):
    """Удаляет продукт из списка покупок."""

    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM shopping_list_items
            WHERE id = ? AND user_id = ?
            """,
            (item_id, user_id)
        )