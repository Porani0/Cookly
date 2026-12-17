"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from .theme import COLORS, Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from auth import register_user

class RegisterScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=24,
            spacing=12
        )

        layout.add_widget(Label(
            text="Регистрация СЕРДЕЧКО",
            font_size=28,
            bold=True,
            color=COLORS["primary"]
        ))

        self.username = TextInput(
            hint_text="Придумай логин",
            multiline=False,
            size_hint_y=None,
            height=48
        )
     #   style_rounded_input(self.username)

        self.password = TextInput(
            hint_text="Придумай пароль (от 6 символов)",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=48
        )
       # style_rounded_input(self.password)

        self.status = Label(
            text="",
            color=COLORS["muted"],
            font_size=14
        )

        register_button = create_rounded_button(
            "Зарегистрироваться",
            self.register,
            "primary"
        )

        back_button = create_rounded_button(
            "Назад",
            self.go_back,
            "secondary"
        )
        back_button.bind(
            on_press=self.go_back
        )

        for widget in (
            self.username,
            self.password,
            register_button,
            back_button,
            self.status
        ):
            layout.add_widget(widget)

        self.add_widget(layout)
        set_screen_background(self)

    def register(self, instance):
        success, message = register_user(
            self.username.text,
            self.password.text
        )

        self.status.text = message

        if success:
            self.manager.get_screen(
                "login"
            ).username.text = self.username.text.strip()

            self.manager.current = "login"

    def go_back(self, instance):
        self.manager.current = "login"


