"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from .theme import COLORS, Label
from .widgets import create_home_card, create_rounded_button, set_screen_background

class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Устанавливаем фон главного экрана.
        set_screen_background(self)

        self.layout = BoxLayout(
            orientation="vertical",
            padding=24,
            spacing=14
        )

        # Название приложения.
        title = Label(
            text="Cookly",
            font_size=36,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=65
        )
        self.layout.add_widget(title)

        # Приветствие пользователя.
        self.welcome = Label(
            text="Добро пожаловать!",
            font_size=24,
            bold=True,
            color=COLORS["text"],
            size_hint_y=None,
            height=45
        )
        self.layout.add_widget(self.welcome)

        # Небольшая подпись.
        subtitle = Label(
            text="Готовим вкусное вместе!",
            font_size=16,
            color=COLORS["muted"],
            size_hint_y=None,
            height=35
        )
        self.layout.add_widget(subtitle)

                
        # Карточка рецептов.
        self.layout.add_widget(create_home_card(
            "Рецепты",
            "Найди вкусное блюдо из продуктов в холодильнике.",
            lambda instance: setattr(self.manager, "current", "recipes"),
            "primary"
        ))

        # Карточка создания рецепта.
        self.layout.add_widget(create_home_card(
            "Создать рецепт",
            "Добавь собственный рецепт в коллекцию.",
            lambda instance: setattr(self.manager, "current", "create_recipe")
        ))

        # Карточка холодильника.
        self.layout.add_widget(create_home_card(
            "Мой холодильник",
            "Посмотри, какие продукты у тебя есть.",
            lambda instance: setattr(self.manager, "current", "pantry")
        ))

        # Карточка покупок.
        self.layout.add_widget(create_home_card(
            "Список покупок",
            "Собери всё необходимое для любимых блюд.",
            lambda instance: setattr(self.manager, "current", "shopping")
        ))

        # Карточка планирования.
        self.layout.add_widget(create_home_card(
            "План питания",
            "Спланируй завтраки, обеды и ужины.",
            lambda instance: setattr(self.manager, "current", "meal_planning")
        ))

        # Выход из аккаунта.
        logout_button = create_rounded_button(
            "Выйти из аккаунта",
            self.logout,
            "light"
        )
        self.layout.add_widget(logout_button)
        self.layout.size_hint_y = None
        self.layout.bind(
            minimum_height=self.layout.setter("height")
        )

        scroll = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True
        )

        scroll.add_widget(self.layout)
        self.add_widget(scroll)
    def set_username(self, username):
        self.welcome.text = f"Привет, {username}!"

    def logout(self, instance):
        self.manager.current = "login"


