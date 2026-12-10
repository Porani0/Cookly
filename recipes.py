
from database import get_connection



def add_demo_recipes():
    """
    Добавляет несколько примеров рецептов.
    Повторный запуск не создаёт дубликаты.
    """

    demo_recipes = [
        {
            "title": "Омлет с сыром",
            "description": "Простой и вкусный омлет на завтрак.",
            "cooking_time": 15,
            "ingredients": ["Яйца", "Молоко", "Сыр"]
        },
        {
            "title": "Макароны с томатами",
            "description": "Макароны с томатным соусом и сыром.",
            "cooking_time": 25,
            "ingredients": ["Макароны", "Томаты", "Сыр"]
        },
        {
            "title": "Овощной салат",
            "description": "Свежий салат из овощей.",
            "cooking_time": 10,
            "ingredients": ["Огурцы", "Помидоры", "Зелень"]
        },
        {
            "title": "Яичница",
            "description": "Быстрый завтрак из яиц.",
            "cooking_time": 7,
            "ingredients": ["Яйца", "Масло"]
        }
    ]

    with get_connection() as connection:
        for recipe in demo_recipes:

            # Проверяем, существует ли уже такой рецепт.
            existing = connection.execute(
                "SELECT id FROM recipes WHERE title = ?",
                (recipe["title"],)
            ).fetchone()

            if existing:
                continue

            # Добавляем рецепт в таблицу recipes.
            cursor = connection.execute(
                """
                INSERT INTO recipes
                    (title, description, cooking_time)
                VALUES (?, ?, ?)
                """,
                (
                    recipe["title"],
                    recipe["description"],
                    recipe["cooking_time"]
                )
            )

            recipe_id = cursor.lastrowid

            # Добавляем ингредиенты рецепта.
            for ingredient_name in recipe["ingredients"]:

                ingredient = connection.execute(
                    """
                    SELECT id FROM ingredients
                    WHERE name = ? COLLATE NOCASE
                    """,
                    (ingredient_name,)
                ).fetchone()

                if ingredient:
                    ingredient_id = ingredient[0]
                else:
                    ingredient_cursor = connection.execute(
                        "INSERT INTO ingredients (name) VALUES (?)",
                        (ingredient_name,)
                    )
                    ingredient_id = ingredient_cursor.lastrowid

                connection.execute(
                    """
                    INSERT INTO recipe_ingredients
                        (recipe_id, ingredient_id, quantity)
                    VALUES (?, ?, ?)
                    """,
                    (recipe_id, ingredient_id, 1)
                )



def find_recipes(user_id):
    """
    Ищет рецепты, для которых не хватает
    максимум двух ингредиентов.
    """

    with get_connection() as connection:

        # Запрос №1: находим подходящие рецепты
        recipes = connection.execute(
            """
            SELECT
                r.id,
                r.title,
                r.description,
                r.cooking_time,

                COUNT(ri.ingredient_id) AS total_ingredients,

                SUM(
                    CASE
                        WHEN ui.ingredient_id IS NOT NULL THEN 1
                        ELSE 0
                    END
                ) AS available_ingredients

            FROM recipes r

            JOIN recipe_ingredients ri
                ON ri.recipe_id = r.id

            LEFT JOIN user_ingredients ui
                ON ui.ingredient_id = ri.ingredient_id
                AND ui.user_id = ?

            GROUP BY r.id

            HAVING
                COUNT(ri.ingredient_id) -
                SUM(
                    CASE
                        WHEN ui.ingredient_id IS NOT NULL THEN 1
                        ELSE 0
                    END
                ) <= 2

            ORDER BY
                total_ingredients - available_ingredients ASC,
                CASE
                    WHEN r.cooking_time = 0 THEN 1
                    ELSE 0
                END ASC,
                r.cooking_time ASC

            LIMIT 100
            """,
            (user_id,)
        ).fetchall()

        # Если рецептов нет, возвращаем пустой список
        if not recipes:
            return []

        # Собираем ID всех найденных рецептов
        recipe_ids = [recipe[0] for recipe in recipes]

        # Создаём нужное количество знаков вопроса для SQL-запроса
        placeholders = ",".join("?" for _ in recipe_ids)

        # Запрос №2: сразу находим недостающие ингредиенты всех рецептов
        missing_rows = connection.execute(
            f"""
            SELECT
                ri.recipe_id,
                i.name

            FROM recipe_ingredients ri

            JOIN ingredients i
                ON i.id = ri.ingredient_id

            LEFT JOIN user_ingredients ui
                ON ui.ingredient_id = ri.ingredient_id
                AND ui.user_id = ?

            WHERE ri.recipe_id IN ({placeholders})
                AND ui.ingredient_id IS NULL
            """,
            (user_id, *recipe_ids)
        ).fetchall()

        # Создаём словарь: ID рецепта -> список недостающих ингредиентов
        missing_by_recipe = {
            recipe_id: [] for recipe_id in recipe_ids
        }

        for recipe_id, ingredient_name in missing_rows:
            missing_by_recipe[recipe_id].append(ingredient_name)

        # Формируем результат для экрана приложения
        result = []

        for recipe in recipes:
            recipe_id = recipe[0]

            result.append({
                "id": recipe[0],
                "title": recipe[1],
                "description": recipe[2],
                "cooking_time": recipe[3],
                "total": recipe[4],
                "available": recipe[5],
                "missing": missing_by_recipe[recipe_id]
            })

    return result


def create_recipe(user_id, title, description, cooking_time, ingredients):
    """
    Создаёт рецепт и сохраняет его ингредиенты,
    количества и единицы измерения.

    Поддерживаемые форматы:
    ("Яйца", 2)
    ("Молоко", 100, "мл")
    ("Соль", 1, "", "по вкусу")
    """

    title = title.strip()
    description = description.strip()

    if not title:
        return False, "Введи название рецепта"

    try:
        cooking_time = int(cooking_time)
    except (ValueError, TypeError):
        return False, "Время должно быть целым числом"

    if cooking_time <= 0:
        return False, "Время должно быть больше нуля"

    if not ingredients:
        return False, "Добавь хотя бы один ингредиент"

    prepared_ingredients = []

    for item in ingredients:
        if len(item) == 2:
            name, quantity = item
            unit = ""
            quantity_text = ""

        elif len(item) == 3:
            name, quantity, unit = item
            quantity_text = ""

        elif len(item) == 4:
            name, quantity, unit, quantity_text = item

        else:
            return False, "Некорректный формат ингредиента"

        name = name.strip()
        unit = str(unit).strip()
        quantity_text = str(quantity_text).strip()

        if not name:
            return False, "Название ингредиента не может быть пустым"

        try:
            quantity = float(quantity)
        except (ValueError, TypeError):
            if not quantity_text:
                quantity_text = str(quantity).strip()
            quantity = 1

        if quantity <= 0:
            return False, f"Количество для {name} должно быть больше нуля"

        prepared_ingredients.append(
            (name, quantity, unit, quantity_text)
        )

    try:
        with get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO recipes
                    (title, description, cooking_time, author_id)
                VALUES (?, ?, ?, ?)
                """,
                (title, description, cooking_time, user_id)
            )

            recipe_id = cursor.lastrowid

            for name, quantity, unit, quantity_text in prepared_ingredients:

                ingredient = connection.execute(
                    """
                    SELECT id FROM ingredients
                    WHERE name = ? COLLATE NOCASE
                    """,
                    (name,)
                ).fetchone()

                if ingredient:
                    ingredient_id = ingredient[0]
                else:
                    ingredient_cursor = connection.execute(
                        """
                        INSERT INTO ingredients (name)
                        VALUES (?)
                        """,
                        (name,)
                    )
                    ingredient_id = ingredient_cursor.lastrowid

                connection.execute(
                    """
                    INSERT INTO recipe_ingredients
                        (recipe_id, ingredient_id, quantity, unit, quantity_text)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        recipe_id,
                        ingredient_id,
                        quantity,
                        unit,
                        quantity_text
                    )
                )

        return True, "Рецепт успешно создан!"

    except Exception as error:
        return False, f"Ошибка сохранения: {error}"



def get_my_recipes(user_id):
    """Возвращает все рецепты, созданные конкретным пользователем."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, description, cooking_time
            FROM recipes
            WHERE author_id = ?
            ORDER BY title
            """,
            (user_id,)
        ).fetchall()
    return rows


def delete_recipe(recipe_id, user_id):
    """
    Удаляет рецепт только в том случае, если он создан этим пользователем.
    Связанные ингредиенты рецепта и планы питания с этим рецептом тоже удаляются.
    """
    try:
        with get_connection() as connection:
            recipe = connection.execute(
                """
                SELECT id
                FROM recipes
                WHERE id = ? AND author_id = ?
                """,
                (recipe_id, user_id)
            ).fetchone()

            if not recipe:
                return False, "Можно удалять только собственные рецепты"

            # Удаляем запланированные записи, ссылающиеся на рецепт,
            # чтобы внешние ключи не мешали удалению.
            connection.execute(
                "DELETE FROM meal_plans WHERE recipe_id = ?",
                (recipe_id,)
            )

            connection.execute(
                "DELETE FROM recipe_ingredients WHERE recipe_id = ?",
                (recipe_id,)
            )

            connection.execute(
                "DELETE FROM recipes WHERE id = ? AND author_id = ?",
                (recipe_id, user_id)
            )

        return True, "Рецепт удалён"

    except Exception as error:
        return False, f"Не удалось удалить рецепт: {error}"


def search_recipes_full(search_text):
    """Ищет рецепты по названию и возвращает полную информацию."""
    search_text = search_text.strip()

    if not search_text:
        return []

    with get_connection() as connection:
        connection.create_function(
            "CASEFOLD",
            1,
            lambda value: value.casefold() if value else ""
        )

        rows = connection.execute(
            """
            SELECT
                r.id,
                r.title,
                r.description,
                r.cooking_time,
                GROUP_CONCAT(i.name, ', ') AS ingredients
            FROM recipes r
            LEFT JOIN recipe_ingredients ri
                ON ri.recipe_id = r.id
            LEFT JOIN ingredients i
                ON i.id = ri.ingredient_id
            WHERE CASEFOLD(r.title) LIKE ?
            GROUP BY r.id
            ORDER BY r.title
            LIMIT 50
            """,
            (f"%{search_text.casefold()}%",)
        ).fetchall()

    return [
        {
            "id": row[0],
            "title": row[1],
            "description": row[2] or "Описание отсутствует",
            "cooking_time": row[3],
            "ingredients": row[4] or "Ингредиенты не указаны"
        }
        for row in rows
    ]


def get_recipe_details(recipe_id):
    """Возвращает подробную информацию о рецепте и его ингредиентах."""

    with get_connection() as connection:

        recipe = connection.execute(
            """
            SELECT id, title, description, cooking_time, source_url
            FROM recipes
            WHERE id = ?
            """,
            (recipe_id,)
        ).fetchone()

        if not recipe:
            return None

        ingredients = connection.execute(
            """
            SELECT
                i.id,
                i.name,
                ri.quantity,
                ri.unit,
                ri.quantity_text
            FROM recipe_ingredients ri
            JOIN ingredients i
                ON i.id = ri.ingredient_id
            WHERE ri.recipe_id = ?
            ORDER BY i.name
            """,
            (recipe_id,)
        ).fetchall()

    return {
        "id": recipe[0],
        "title": recipe[1],
        "description": recipe[2] or "Описание отсутствует",
        "cooking_time": recipe[3],
        "source_url": recipe[4],
        "ingredients": [
            {
                "id": item[0],
                "name": item[1],
                "quantity": item[2],
                "unit": item[3] or "",
                "quantity_text": item[4] or ""
            }
            for item in ingredients
        ]
    }

