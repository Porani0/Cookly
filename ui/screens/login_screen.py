"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from .theme import COLORS, Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from auth import login_user

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=24,
            spacing=12
        )

        layout.add_widget(Label(
            text="Cookly СЕРДЕЧКО",
            font_size=32,
            bold=True,
            color=COLORS["primary"]
        ))

        self.username = TextInput(
            hint_text="Логин",
            multiline=False,
            size_hint_y=None,
            height=48
        )
     #   style_rounded_input(self.username)

        self.password = TextInput(
            hint_text="Пароль",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=48
        )
     #   style_rounded_input(self.password)

        self.status = Label(
            text="Войди в свой аккаунт",
            color=COLORS["muted"],
            font_size=14
        )

        login_button = create_rounded_button(
            "Войти",
            self.login,
            "primary"
        )

        register_button = create_rounded_button(
            "Создать аккаунт",
            self.open_register,
            "secondary"
        )

        for widget in (
            self.username,
            self.password,
            login_button,
            register_button,
            self.status
        ):
            layout.add_widget(widget)

        self.add_widget(layout)
        set_screen_background(self)

    def login(self, instance):
        user = login_user(
            self.username.text,
            self.password.text
        )

        if user:
            home = self.manager.get_screen("home")
            home.set_username(user["username"])

            pantry = self.manager.get_screen('pantry')
            pantry.open_for_user(user['id'])
            
            recipes = self.manager.get_screen('recipes')
            recipes.user_id = user['id']
            
            create_screen = self.manager.get_screen("create_recipe")
            create_screen.open_for_user(user["id"])
            
            shopping_screen = self.manager.get_screen("shopping")
            shopping_screen.open_for_user(user["id"])

            meal_screen = self.manager.get_screen("meal_planning")
            meal_screen.user_id=user["id"]

            self.manager.current = "home"
            self.status.text = ""
        else:
            self.status.text = "Неверный логин или пароль"

    def open_register(self, instance):
        self.manager.current = "register"


