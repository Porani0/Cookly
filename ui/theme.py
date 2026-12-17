"""Цветовая палитра и базовые виджеты Cookly."""
from kivy.uix.label import Label as KivyLabel
from kivy.uix.textinput import TextInput as KivyTextInput

COLORS = {
    "background": (1.0, 0.95, 0.95, 1),  # Молочно-розовый
    "primary": (0.80, 0.45, 0.56, 1),    # Приглушённый розовый
    "secondary": (0.96, 0.83, 0.87, 1),  # Светло-розовый
    "text": (0.35, 0.24, 0.28, 1),       # Тёмный розово-коричневый
    "white": (1.0, 0.98, 0.98, 1),       # Почти белый
    "muted": (0.58, 0.43, 0.48, 1)       # Приглушённый текст
}


class Label(KivyLabel):
    """Метка с читаемым тёмным текстом по умолчанию."""

    def __init__(self, **kwargs):
        kwargs.setdefault("color", COLORS["text"])
        super().__init__(**kwargs)


class TextInput(KivyTextInput):
    """Поле ввода с контрастными цветами Cookly."""

    def __init__(self, **kwargs):
        kwargs.setdefault("foreground_color", COLORS["text"])
        kwargs.setdefault("hint_text_color", COLORS["muted"])
        kwargs.setdefault("cursor_color", COLORS["primary"])
        kwargs.setdefault("background_color", COLORS["white"])
        super().__init__(**kwargs)


