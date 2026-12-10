
import csv
import ast
import re
from pathlib import Path

from database import get_connection


CSV_PATH = (
    Path(__file__).parent
    / "data"
    / "povarenok_recipes_2021_06_16.csv"
)


def parse_quantity(value):
    """
    Разделяет количество ингредиента на число и единицу измерения
    Если количество отсутствует, возвращает 1 и None
    """

    if value is None or not str(value).strip():
        return 1, None, "1"

    value = str(value).strip()

    match = re.match(
        r"^\s*(\d+(?:[.,]\d+)?)\s*(.*?)\s*$",
        value
    )

    if match:
        quantity = float(match.group(1).replace(",", "."))
        unit = match.group(2).strip() or None
        return quantity, unit, value

    return 1, None, value


def import_recipes(limit=None, batch_size=500):
    imported = 0
    skipped = 0
    processed = 0

    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        with get_connection() as connection:
            def save_progress():
                if processed % batch_size == 0:
                    connection.commit()

                    print(
                        f"Обработано: {processed} | "
                        f"Добавлено: {imported} | "
                        f"Пропущено: {skipped}"
                    )
            
            for row in reader:

                # Ограничиваем количество проверенных строк
                if limit is not None and processed >= limit:
                    break

                processed += 1

                title = row["name"].strip()
                source_url = row["url"].strip()
                ingredients_text = row.get("ingredients")

                try:
                    if not isinstance(ingredients_text, str) or not ingredients_text.strip():
                        raise ValueError("Пустое поле ingredients")

                    ingredients = ast.literal_eval(ingredients_text)

                except (SyntaxError, ValueError, TypeError) as error:
                    print(f"Пропущен рецепт: {title}. Причина: {error}")
                    skipped += 1
                    save_progress()
                    continue

                if not isinstance(ingredients, dict) or not ingredients:
                    print(f"Пропущен рецепт без ингредиентов: {title}")
                    skipped += 1
                    save_progress()
                    continue

                # Проверяем, не импортировали ли рецепт раньше
                existing = connection.execute(
                    "SELECT id FROM recipes WHERE source_url = ?",
                    (source_url,)
                ).fetchone()

                if existing:
                    skipped += 1

                else:
                    # Создаём рецепт
                    cursor = connection.execute(
                        """
                        INSERT INTO recipes
                            (title, description, cooking_time, author_id, source_url)
                        VALUES (?, ?, ?, NULL, ?)
                        """,
                        (title, "Импортировано из Поварёнка", 0, source_url)
                    )

                    recipe_id = cursor.lastrowid

                    # Сохраняем ингредиенты
                    for ingredient_name, quantity_text in ingredients.items():

                        ingredient_name = ingredient_name.strip()

                        quantity, unit, original_quantity = parse_quantity(quantity_text)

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
                                (recipe_id, ingredient_id, quantity, unit, quantity_text)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                recipe_id,
                                ingredient_id,
                                quantity,
                                unit,
                                original_quantity
                            )
                        )

                    imported += 1

                # Каждые 500 проверенных строк сохраняем изменения
                save_progress()

    print("Импорт завершён!")
    print("Проверено строк:", processed)
    print("Добавлено рецептов:", imported)
    print("Пропущено рецептов:", skipped)


if __name__ == "__main__":
    import_recipes(limit=None, batch_size=500)
