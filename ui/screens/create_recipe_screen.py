"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from .theme import Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from recipes import create_recipe

class CreateRecipeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.user_id = None

        layout = BoxLayout(
            orientation="vertical",
            padding=16,
            spacing=10
        )

        layout.add_widget(Label(
            text="Создание рецепта",
            font_size=26,
            size_hint_y=None,
            height=45
        ))

        self.title_input = TextInput(
            hint_text="Название рецепта",
            multiline=False,
            size_hint_y=None,
            height=48
        )
        layout.add_widget(self.title_input)

        self.description_input = TextInput(
            hint_text="Описание рецепта",
            multiline=True,
            size_hint_y=None,
            height=80
        )
        layout.add_widget(self.description_input)

        self.time_input = TextInput(
            hint_text="Время приготовления в минутах",
            multiline=False,
            input_filter="int",
            size_hint_y=None,
            height=48
        )
        layout.add_widget(self.time_input)


        self.ingredients_input = TextInput(
            hint_text=(
                "Ингредиенты — каждый с новой строки:\n"
                "Яйца: 2 шт.\n"
                "Молоко: 200 мл\n"
                "Сыр: 100 г\n"
                "Соль: по вкусу"
            ),
            multiline=True
        )

        layout.add_widget(self.ingredients_input)

        self.status = Label(
            text="",
            size_hint_y=None,
            height=45
        )
        layout.add_widget(self.status)

        save_button = create_rounded_button(
            "Сохранить рецепт",
            self.save_recipe,
            "primary"
        )
        layout.add_widget(save_button)

        back_button = create_rounded_button(
            "Назад",
            self.go_back,
            "secondary"
        )
        layout.add_widget(back_button)

        self.add_widget(layout)
        set_screen_background(self)

    def open_for_user(self, user_id):
        self.user_id = user_id

    def save_recipe(self, instance):
        if self.user_id is None:
            self.status.text = "Сначала войди в аккаунт"
            return


        # Получаем строки с ингредиентами.
        lines = self.ingredients_input.text.strip().splitlines()

        ingredients = []

        # Разбираем каждую строку.
        for line in lines:
            if not line.strip():
                continue

            if ":" not in line:
                self.status.text = (
                    "Используй формат: Название: количество единица"
                )
                return

            name, value = line.split(":", 1)

            name = name.strip()
            value = value.strip()

            if not name or not value:
                self.status.text = "Заполни название и количество ингредиента"
                return

            parts = value.split(maxsplit=1)

            try:
                quantity = float(parts[0].replace(",", "."))
                unit = parts[1] if len(parts) > 1 else ""
                quantity_text = ""

                ingredients.append(
                    (name, quantity, unit, quantity_text)
                )

            except ValueError:
                # Например, «по вкусу».
                ingredients.append(
                    (name, 1, "", value)
                )


        # Передаём данные функции сохранения.
        success, message = create_recipe(
            self.user_id,
            self.title_input.text,
            self.description_input.text,
            self.time_input.text,
            ingredients
        )

        self.status.text = message

        if success:
            # Очищаем форму после успешного сохранения.
            self.title_input.text = ""
            self.description_input.text = ""
            self.time_input.text = ""
            self.ingredients_input.text = ""

            # Обновляем список подходящих рецептов.
            recipes_screen = self.manager.get_screen("recipes")
            recipes_screen.refresh_recipes()

            # Переходим к списку рецептов.
            self.manager.current = "recipes"

    def go_back(self, instance):
        self.manager.current = "home"


