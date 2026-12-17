"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import SpinnerOption
from kivy.graphics import Color, RoundedRectangle
from .theme import COLORS, Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from .dialogs import show_confirmation, show_message, show_recipe_details
from recipes import find_recipes, get_my_recipes, delete_recipe, search_recipes_full, get_recipe_details
from shopping import add_shopping_item

class CooklySpinnerOption(SpinnerOption):
    background_normal = ""
    background_down = ""
    background_color = (1, 1, 1, 1)
    color = (0.45, 0.30, 0.36, 1)


class RecipesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.user_id = None

        # Главный вертикальный контейнер экрана.
        layout = BoxLayout(
            orientation="vertical",
            padding=16,
            spacing=10,
            size_hint=(1, 1)            
        )

        # Заголовок экрана.
        layout.add_widget(Label(
            text="Подходящие рецепты",
            font_size=26,
            size_hint_y=None,
            height=50
        ))

        # Поле поиска рецептов.
        self.search_input = TextInput(
            hint_text="Поиск рецепта...",
            multiline=False,
            size_hint_y=None,
            height=45
        )

        layout.add_widget(self.search_input)       

        # Поиск не по нажатию Enter.
        self.search_input.bind(text=self.refresh_recipes)

        # Здесь будут отображаться найденные рецепты.
        scroll = ScrollView()

        self.recipe_list = BoxLayout(
            orientation="vertical",
            spacing=12,
            size_hint_y=None
        )

        # Контейнер автоматически увеличивается
        # по высоте, когда в нём появляются новые элементы.
        self.recipe_list.bind(
            minimum_height=self.recipe_list.setter("height")
        )

        scroll.add_widget(self.recipe_list)
        layout.add_widget(scroll)

        # Кнопка обновления списка.
        refresh_button = create_rounded_button(
            "Обновить рецепты",
            self.refresh_recipes,
            "primary"
        )
        layout.add_widget(refresh_button)

        # Возврат в главное меню.
        back_button = create_rounded_button(
            "Назад",
            self.go_home,
            "secondary"
        )
        layout.add_widget(back_button)

        self.add_widget(layout)

        set_screen_background(self)

    def open_for_user(self, user_id):
        # Запоминаем ID вошедшего пользователя.
        self.user_id = user_id

    # Загружаем рецепты.
    def on_enter(self):
        if self.user_id is not None:
            self.refresh_recipes()


    def refresh_recipes(self, instance=None, value=None):
        # Очищаем список перед повторной загрузкой.
        self.recipe_list.clear_widgets()

        # Получаем поисковый запрос.
        search_query = self.search_input.text.strip().lower()

        # 1. Ищем рецепты по всей базе данных.
        from recipes import search_recipes_full

        if search_query:
            search_results = search_recipes_full(search_query)

            self.recipe_list.add_widget(Label(
                text="Результаты поиска",
                font_size=19,
                bold=True,
                color=COLORS["primary"],
                size_hint_y=None,
                height=48
            ))

            if not search_results:
                self.recipe_list.add_widget(Label(
                    text="По твоему запросу ничего не найдено",
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=45
                ))

            for recipe in search_results:

                card = BoxLayout(
                    orientation="vertical",
                    padding=12,
                    spacing=5,
                    size_hint_y=None,
                    height=220
                )

                with card.canvas.before:
                    Color(*COLORS["white"])
                    card_background = RoundedRectangle(
                        pos=card.pos,
                        size=card.size,
                        radius=[14]
                    )

                card.bind(
                    pos=lambda instance, value, bg=card_background:
                    setattr(bg, "pos", value),
                    size=lambda instance, value, bg=card_background:
                    setattr(bg, "size", value)
                )

                # Название рецепта.
                card.add_widget(Label(
                    text=recipe["title"],
                    font_size=18,
                    bold=True,
                    color=COLORS["primary"],
                    size_hint_y=None,
                    height=30
                ))

                # Описание.
                card.add_widget(Label(
                    text=recipe["description"],
                    font_size=14,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=30
                ))

                # Время приготовления.
                cooking_time = recipe["cooking_time"]

                card.add_widget(Label(
                    text=(
                        f"Время приготовления: {cooking_time} мин."
                        if cooking_time
                        else "Время приготовления не указано"
                    ),
                    font_size=13,
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=22
                ))

                # Ингредиенты.
                card.add_widget(Label(
                    text="Ингредиенты: " + recipe["ingredients"],
                    font_size=13,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=40
                ))

                actions = BoxLayout(
                    size_hint_y=None,
                    height=42,
                    spacing=8
                )

                open_button = create_rounded_button(
                    "Открыть рецепт",
                    lambda instance, current_id=recipe["id"]:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 1

                shopping_button = create_rounded_button(
                    "Добавить в покупки",
                    lambda instance, current_id=recipe["id"]:
                    self.add_recipe_to_shopping(current_id),
                    "secondary"
                )
                shopping_button.size_hint_x = 1

                actions.add_widget(open_button)
                actions.add_widget(shopping_button)
                card.add_widget(actions)

                self.recipe_list.add_widget(card)

            # Во время поиска показываем только результаты поиска.
            return

        # 1. Рецепты, которые подходят по продуктам в холодильнике.
        recipes = find_recipes(self.user_id)

        # Заголовок первого раздела.
        self.recipe_list.add_widget(Label(
            text="Можно приготовить из продуктов холодильника",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        if not recipes:
            self.recipe_list.add_widget(Label(
                text="Пока нет подходящих рецептов. Добавь продукты в холодильник!",
                font_size=15,
                color=COLORS["muted"],
                halign="center",
                size_hint_y=None,
                height=60
            ))

        else:
            for recipe in recipes:

                if search_query and search_query not in recipe["title"].lower():
                    continue

                # Создаём карточку рецепта.
                card = BoxLayout(
                    orientation="vertical",
                    padding=12,
                    spacing=5,
                    size_hint_y=None,
                    height=255
                )

                # Добавляем бело-розовый фон с закруглёнными углами.
                with card.canvas.before:
                    Color(*COLORS["white"])
                    card_background = RoundedRectangle(
                        pos=card.pos,
                        size=card.size,
                        radius=[14]
                    )

                # Фон должен повторять размер и положение карточки.
                card.bind(
                    pos=lambda instance, value, bg=card_background:
                    setattr(bg, "pos", value),
                    size=lambda instance, value, bg=card_background:
                    setattr(bg, "size", value)
                )

                # Название рецепта.
                card.add_widget(Label(
                    text=recipe["title"],
                    font_size=19,
                    bold=True,
                    color=COLORS["primary"],
                    size_hint_y=None,
                    height=30
                ))

                # Описание рецепта.
                description_label = Label(
                    text=recipe["description"] or "",
                    font_size=14,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=25
                )
                card.add_widget(description_label)

                # Время приготовления.
                card.add_widget(Label(
                    text=f'Время приготовления: {recipe["cooking_time"]} мин.',
                    font_size=14,
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=25
                ))

                # Проверяем, каких продуктов не хватает.
                missing = recipe["missing"]

                if missing:
                    status_text = "Не хватает: " + ", ".join(missing)
                    status_color = COLORS["muted"]
                else:
                    status_text = "Все продукты есть! Можно готовить."
                    status_color = COLORS["primary"]

                card.add_widget(Label(
                    text=status_text,
                    font_size=14,
                    color=status_color,
                    size_hint_y=None,
                    height=40
                ))

                # Кнопки действий с подходящим рецептом.
                # Если все продукты есть, показываем только одну кнопку
                # на всю ширину карточки. Если не хватает продуктов —
                # показываем обе кнопки.
                actions = BoxLayout(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=42,
                    spacing=8
                )

                open_button = create_rounded_button(
                    "Открыть рецепт",
                    lambda instance, current_id=recipe["id"]:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 1
                actions.add_widget(open_button)

                if missing:
                    add_missing_button = create_rounded_button(
                        "Добавить недостающие",
                        lambda instance, current_recipe=recipe:
                        self.add_missing_to_shopping(current_recipe),
                        "secondary"
                    )
                    add_missing_button.size_hint_x = 1
                    actions.add_widget(add_missing_button)

                    # Адаптация под размер окна:
                    # на узком экране кнопки становятся вертикальными,
                    # на широком — располагаются в одну строку.
                    def adapt_action_buttons(instance, width):
                        if width < 560:
                            instance.orientation = "vertical"
                            instance.height = 92
                        else:
                            instance.orientation = "horizontal"
                            instance.height = 42

                    actions.bind(width=adapt_action_buttons)
                    adapt_action_buttons(actions, actions.width)

                    # Карточка увеличивается, если кнопки расположены
                    # друг под другом, чтобы ничего не обрезалось.
                    def adapt_card_height(instance, height):
                        card.height = 255 + (50 if height > 42 else 0)

                    actions.bind(height=adapt_card_height)
                    adapt_card_height(actions, actions.height)

                card.add_widget(actions)

                # Добавляем готовую карточку в список.
                self.recipe_list.add_widget(card)

            

        # 2. Отдельный раздел: собственные рецепты пользователя.
        self.recipe_list.add_widget(Label(
            text="Мои рецепты",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        my_recipes = get_my_recipes(self.user_id)

        if not my_recipes:
            self.recipe_list.add_widget(Label(
                text="Ты ещё не создала собственных рецептов.",
                font_size=15,
                color=COLORS["muted"],
                size_hint_y=None,
                height=45
            ))

        else:
            for recipe_id, title, description, cooking_time in my_recipes:

                if search_query and search_query not in title.lower():
                    continue
                # Строка собственного рецепта.
                row = BoxLayout(
                    padding=8,
                    spacing=8,
                    size_hint_y=None,
                    height=72
                )

                # Светлая карточка для собственного рецепта.
                with row.canvas.before:
                    Color(*COLORS["white"])
                    row_background = RoundedRectangle(
                        pos=row.pos,
                        size=row.size,
                        radius=[12]
                    )

                    row.bind(
                        pos=lambda instance, value, bg=row_background:
                        setattr(bg, "pos", value),
                        size=lambda instance, value, bg=row_background:
                        setattr(bg, "size", value)
                    )

                # Название собственного рецепта.
                row.add_widget(Label(
                    text=title,
                    color=COLORS["text"],
                    font_size=15,
                    halign="left",
                    valign="middle"
                ))

                # Просмотр подробной информации о собственном рецепте.
                open_button = create_rounded_button(
                    "Открыть",
                    lambda instance, current_id=recipe_id:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 0.3

                # Удаление собственного рецепта.
                delete_button = create_rounded_button(
                    "Удалить",
                    lambda instance, current_id=recipe_id:
                    self.confirm_delete_my_recipe(current_id),
                    "secondary"
                )
                delete_button.size_hint_x = 0.3

                row.add_widget(open_button)
                row.add_widget(delete_button)
                self.recipe_list.add_widget(row)


    def confirm_delete_my_recipe(self, recipe_id):
        show_confirmation(
            "Удаление рецепта",
            "Удалить этот рецепт?\nОн также будет удалён из плана питания.",
            lambda: self.delete_my_recipe(recipe_id)
        )

    def delete_my_recipe(self, recipe_id):
        success, message = delete_recipe(recipe_id, self.user_id)

        show_message(
            "Мои рецепты",
            message,
            "success" if success else "error"
        )


        if success:
            self.refresh_recipes()

            # Удалённый рецепт мог находиться в плане питания.
            meal_screen = self.manager.get_screen("meal_planning")
            meal_screen.refresh_recipes()
            meal_screen.refresh_plans()


    def open_recipe_details(self, recipe_id):
        """Открывает подробную информацию о рецепте."""

        show_recipe_details(
            recipe_id,
            on_add_to_shopping=lambda: self.add_recipe_to_shopping(recipe_id)
        )

    def add_recipe_to_shopping(self, recipe_id):
        """Добавляет ингредиенты выбранного рецепта в список покупок."""

        from recipes import get_recipe_details

        details = get_recipe_details(recipe_id)
        if not details:
            show_message("Рецепты", "Рецепт не найден", "error")
            return

        added = 0
        errors = []

        for ingredient in details["ingredients"]:
            success, message = add_shopping_item(
                self.user_id,
                ingredient["name"],
                1
            )
            if success:
                added += 1
            else:
                errors.append(message)

        self.manager.get_screen("shopping").refresh_items()

        message = f"Добавлено ингредиентов: {added}"
        if errors:
            message += "\n" + "\n".join(errors)
            message_type = "warning" if added else "error"
        else:
            message_type = "success"

        show_message("Список покупок", message, message_type)

    def add_missing_to_shopping(self, recipe):
        if self.user_id is None:
            return

        missing = recipe["missing"]

        if not missing:
            return

        added = 0
        errors = []

        # Добавляем каждый недостающий ингредиент.
        for ingredient_name in missing:
            success, message = add_shopping_item(
                self.user_id,
                ingredient_name,
                1
            )

            if success:
                added += 1
            else:
                errors.append(message)

        # Обновляем список покупок только один раз.
        shopping_screen = self.manager.get_screen("shopping")
        shopping_screen.refresh_items()

        # Формируем общее сообщение.
        message = f"Добавлено продуктов: {added}"

        if errors:
            message += "\nОшибки:\n" + "\n".join(errors)
            message_type = "warning" if added > 0 else "error"
        else:
            message_type = "success"

        # Показываем только одно уведомление.
        show_message(
            "Список покупок",
            message,
            message_type
        )

    def go_home(self, instance): 
        self.manager.current = "home"


