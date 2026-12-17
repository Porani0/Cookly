"""Экран(ы) приложения Cookly."""
from datetime import datetime
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from .theme import Label, TextInput
from .widgets import create_rounded_button, set_screen_background, style_rounded_spinner
from .dialogs import show_message
from .recipes_screen import CooklySpinnerOption
from meal_planning import add_meal_plan, get_meal_plans

class MealPlanningScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        set_screen_background(self)

        self.user_id = None
        self.recipe_ids = {}

        self.layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        self.layout.add_widget(
            Label(
                text="Планирование питания",
                font_size=24,
                size_hint_y=None,
                height=50
            )
        )

        # Поле для ввода даты
        self.date_input = TextInput(
            hint_text="Дата (ДД.ММ.ГГГГ)",
            multiline=False,
            size_hint_y=None,
            height=45
        )
        self.layout.add_widget(self.date_input)

        # Выбор типа приёма пищи
        self.meal_spinner = Spinner(
            text="Выбери приём пищи",
            values=("Завтрак", "Обед", "Ужин"),
            size_hint_y=None,
            height=45
        )
        style_rounded_spinner(self.meal_spinner, "secondary")

        self.layout.add_widget(self.meal_spinner)

        # Поле для поиска рецепта
        self.recipe_search = TextInput(
            hint_text="Введи название рецепта",
            multiline=False,
            size_hint_y=None,
            height=45
        )
        self.layout.add_widget(self.recipe_search)

        # Кнопка поиска
        search_button = create_rounded_button(
            "Найти рецепт",
            self.search_recipe,
            "primary"
        )
        self.layout.add_widget(search_button)

        # Поиск также можно запустить клавишей Enter
        self.recipe_search.bind(
            on_text_validate=self.search_recipe
        )

        # Выбор рецепта
        self.recipe_spinner = Spinner(
            text="Выбери рецепт",
            values=(),
            size_hint_y=None,
            height=45,
            background_normal="",
            background_down="",
            background_color=(1, 1, 1, 1),
            option_cls=CooklySpinnerOption,
            color=(0.45, 0.40, 0.42, 1),
        )
        style_rounded_spinner(self.meal_spinner, "secondary")

        self.layout.add_widget(self.recipe_spinner)

        # Кнопка добавления блюда
        add_button = create_rounded_button(
            "Добавить в план",
            self.add_plan,
            "primary"
        )
        self.layout.add_widget(add_button)

        # Список запланированных блюд
        self.scroll = ScrollView()

        self.plans_layout = GridLayout(
            cols=1,
            spacing=8,
            size_hint_y=None
        )
        self.plans_layout.bind(
            minimum_height=self.plans_layout.setter("height")
        )

        self.scroll.add_widget(self.plans_layout)
        self.layout.add_widget(self.scroll)

        # Кнопка возврата
        back_button = create_rounded_button(
            "Назад",
            lambda instance: setattr(
                self.manager, "current", "home"
            ),
            "secondary"
        )
        self.layout.add_widget(back_button)

        self.add_widget(self.layout)

    def open_for_user(self, user_id):
        self.user_id = user_id

    def on_enter(self):
        if self.user_id is not None:
            self.refresh_recipes()
            self.refresh_plans()

    def refresh_recipes(self):
        # Очищаем предыдущие результаты поиска.
        self.recipe_ids = {}

        # Очищаем выпадающий список.
        self.recipe_spinner.values = ()

        # Показываем подсказку.
        self.recipe_spinner.text = "Сначала найди рецепт"

        # Очищаем поле поиска.
        self.recipe_search.text = ""

    def search_recipe(self, instance=None):
        from meal_planning import search_recipes

        # Получаем текст из поля поиска.
        search_text = self.recipe_search.text.strip()

        # Проверяем, что пользователь что-то ввёл.
        if not search_text:
            self.recipe_spinner.text = "Введи название рецепта"
            return

        # Ищем рецепты в базе данных.
        recipes = search_recipes(search_text)

        # Очищаем предыдущие результаты.
        self.recipe_ids = {}

        # Формируем список названий.
        titles = []

        for recipe_id, title in recipes:

            display_title = title

            # Если названия совпадают, добавляем ID,
            # чтобы рецепты не перезаписывали друг друга.
            if display_title in self.recipe_ids:
                display_title = f"{title} (ID {recipe_id})"

            self.recipe_ids[display_title] = recipe_id
            titles.append(display_title)

        # Передаём результаты в выпадающий список.
        self.recipe_spinner.values = tuple(titles)

        if titles:
            self.recipe_spinner.text = (
                f"Найдено рецептов: {len(titles)}. Выбери рецепт"
            )
        else:
            self.recipe_spinner.text = "Ничего не найдено"


    def add_plan(self, instance):
        from meal_planning import add_meal_plan

        date = self.date_input.text.strip()
        meal_type = self.meal_spinner.text
        recipe_title = self.recipe_spinner.text

        success = False

        if recipe_title not in self.recipe_ids:
            message = "Сначала выбери рецепт"
        else:
            recipe_id = self.recipe_ids[recipe_title]

            success, message = add_meal_plan(
                self.user_id,
                recipe_id,
                date,
                meal_type
            )

        # Показываем общее уведомление.
        show_message(
            "План питания",
            message,
            "success" if success else "error"
        )

        if success:
            self.date_input.text = ""
            self.refresh_plans()


    def refresh_plans(self):
        from meal_planning import get_meal_plans

        self.plans_layout.clear_widgets()

        plans = get_meal_plans(self.user_id)

        if not plans:
            self.plans_layout.add_widget(
                Label(
                    text="Пока нет запланированных блюд",
                    size_hint_y=None,
                    height=45
                )
            )
            return

        for plan_id, title, date, meal_type in plans:

                try:
                    display_date = datetime.strptime(
                        date, "%Y-%m-%d"
                    ).strftime("%d.%m.%Y")
                except ValueError:
                    display_date = date
                
                row = BoxLayout(
                size_hint_y=None,
                height=55,
                spacing=5
            )

                row.add_widget(
                    Label(
                        text=f"{display_date} | {meal_type}\n{title}"
                    )
                )

                delete_button = create_rounded_button(
                    "Удалить",
                    lambda instance, current_id=plan_id:
                    self.delete_plan(current_id),
                    "secondary"
                )

                delete_button.size_hint_x = 0.3

                row.add_widget(delete_button)
                self.plans_layout.add_widget(row)

    def delete_plan(self, plan_id):
        from meal_planning import remove_meal_plan

        remove_meal_plan(plan_id, self.user_id)
        self.refresh_plans()


