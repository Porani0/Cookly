
from database import get_connection
from datetime import datetime


def add_meal_plan(user_id, recipe_id, planned_date, meal_type):
    """Добавляет рецепт в план питания."""

    if meal_type not in ("Завтрак", "Обед", "Ужин"):
        return False, "Выбери тип приёма пищи"

    if not planned_date:
        return False, "Укажи дату"

    # Проверяем введённую дату и преобразуем её для базы данных.
    try:
        parsed_date = datetime.strptime(
            planned_date.strip(), "%d.%m.%Y"
        )

        date_for_db = parsed_date.strftime("%Y-%m-%d")

    except ValueError:
        return False, "Введи дату в формате ДД.ММ.ГГГГ"

    try:
        with get_connection() as connection:

            # Проверяем, что такой рецепт существует.
            recipe = connection.execute(
                "SELECT id FROM recipes WHERE id = ?",
                (recipe_id,)
            ).fetchone()

            if not recipe:
                return False, "Рецепт не найден"

            # Проверяем, нет ли уже такого блюда
            # у пользователя на эту дату и приём пищи.
            existing = connection.execute(
                """
                SELECT id FROM meal_plans
                WHERE user_id = ?
                  AND planned_date = ?
                  AND meal_type = ?
                """,
                (user_id, date_for_db, meal_type)
            ).fetchone()

            if existing:
                return False, "На это время уже запланировано блюдо"

            # Сохраняем дату в формате ГГГГ-ММ-ДД.
            connection.execute(
                """
                INSERT INTO meal_plans
                    (user_id, recipe_id, planned_date, meal_type)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, recipe_id, date_for_db, meal_type)
            )

        return True, "Блюдо добавлено в план питания"

    except Exception as error:
        return False, f"Ошибка: {error}"


def get_meal_plans(user_id):
    """Возвращает план питания пользователя."""

    with get_connection() as connection:
        plans = connection.execute(
            """
            SELECT
                meal_plans.id,
                recipes.title,
                meal_plans.planned_date,
                meal_plans.meal_type
            FROM meal_plans
            JOIN recipes
                ON recipes.id = meal_plans.recipe_id
            WHERE meal_plans.user_id = ?
            ORDER BY meal_plans.planned_date,
                     meal_plans.meal_type
            """,
            (user_id,)
        ).fetchall()

    return plans


def remove_meal_plan(plan_id, user_id):
    """Удаляет блюдо из плана питания."""

    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM meal_plans
            WHERE id = ? AND user_id = ?
            """,
            (plan_id, user_id)
        )
def get_all_recipes():
    """Возвращает первые 50 рецептов для выбора в плане питания."""
    with get_connection() as connection:
        recipes = connection.execute(
            """
            SELECT id, title
            FROM recipes
            ORDER BY title
            LIMIT 50
            """
        ).fetchall()

    return recipes

def search_recipes(search_text):
    """Ищет рецепты по названию и возвращает максимум 50 результатов."""

    search_text = search_text.strip()

    if not search_text:
        return []

    with get_connection() as connection:

        # Позволяет искать без учёта регистра,
        # в том числе для русских букв.
        connection.create_function(
            "CASEFOLD",
            1,
            lambda value: value.casefold() if value else ""
        )

        recipes = connection.execute(
            """
            SELECT id, title
            FROM recipes
            WHERE CASEFOLD(title) LIKE ?
            ORDER BY title
            LIMIT 50
            """,
            (f"%{search_text.casefold()}%",)
        ).fetchall()

    return recipes
