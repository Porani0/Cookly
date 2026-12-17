"""Общие визуальные элементы, используемые на разных экранах."""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, RoundedRectangle
from .theme import COLORS, Label

def set_screen_background(screen):
    """Устанавливает нежно-розовый фон экрана."""

    with screen.canvas.before:
        Color(*COLORS["background"])
        background = Rectangle(
            pos=screen.pos,
            size=screen.size
        )

    def update_background(instance, value):
        background.pos = instance.pos
        background.size = instance.size

    screen.bind(pos=update_background, size=update_background)


def create_app_button(text, callback=None, kind="primary"):
    """Создаёт кнопку в едином стиле Cookly."""

    button_colors = {
        "primary": COLORS["primary"],
        "secondary": COLORS["secondary"],
        "light": COLORS["white"]
    }

    text_colors = {
        "primary": COLORS["white"],
        "secondary": COLORS["text"],
        "light": COLORS["primary"]
    }

    button = Button(
        text=text,
        size_hint_y=None,
        height=52,
        background_normal="",
        background_down="",
        background_color=button_colors[kind],
        color=text_colors[kind],
        font_size=16,
        bold=True
    )

    if callback is not None:
        button.bind(on_press=callback)

    return button


def create_rounded_button(text, callback=None, kind="primary"):
    """Создаёт кнопку с закруглёнными углами."""

    button_colors = {
        "primary": COLORS["primary"],
        "secondary": COLORS["secondary"],
        "light": COLORS["white"]
    }

    text_colors = {
        "primary": COLORS["white"],
        "secondary": COLORS["text"],
        "light": COLORS["primary"]
    }

    button = Button(
        text=text,
        size_hint_y=None,
        height=44,
        background_normal="",
        background_down="",
        background_color=(0, 0, 0, 0),
        color=text_colors[kind],
        font_size=13,
        bold=True,
        border=(0, 0, 0, 0)
    )

    with button.canvas.before:
        Color(*button_colors[kind])
        background = RoundedRectangle(
            pos=button.pos,
            size=button.size,
            radius=[(14, 14)] * 4
        )

    def update_background(instance, value):
        background.pos = button.pos
        background.size = button.size

    button.bind(
        pos=update_background,
        size=update_background
    )

    if callback is not None:
        button.bind(on_press=callback)

    return button


def style_rounded_spinner(spinner, kind="secondary"):
    """Оформляет выпадающий список в розовом стиле."""

    spinner_colors = {
        "primary": COLORS["primary"],
        "secondary": COLORS["secondary"],
        "light": COLORS["white"]
    }

    spinner.background_normal = ""
    spinner.background_down = ""
    spinner.background_color = (0, 0, 0, 0)
    spinner.color = COLORS["text"]
    spinner.font_size = 14
    spinner.bold = True

    with spinner.canvas.before:
        Color(*spinner_colors[kind])
        background = RoundedRectangle(
            pos=spinner.pos,
            size=spinner.size,
            radius=[(14, 14)] * 4
        )

    def update_background(instance, value):
        background.pos = spinner.pos
        background.size = spinner.size

    spinner.bind(
        pos=update_background,
        size=update_background
    )


def style_rounded_input(text_input):
    """Оформляет поле ввода в нежно-розовом стиле."""

    text_input.background_normal = ""
    text_input.background_active = ""
    text_input.background_color = (0, 0, 0, 0)

    text_input.foreground_color = COLORS["text"]
    text_input.hint_text_color = COLORS["muted"]
    text_input.cursor_color = COLORS["primary"]
    text_input.padding = [12, 12, 12, 12]

    with text_input.canvas.before:
        Color(*COLORS["white"])
        background = RoundedRectangle(
            pos=text_input.pos,
            size=text_input.size,
            radius=[(14, 14)] * 4
        )

    def update_background(instance, value):
        background.pos = text_input.pos
        background.size = text_input.size

    text_input.bind(
        pos=update_background,
        size=update_background
    )


def create_home_card(title, description, callback, kind="secondary"):
    """Создаёт интерактивную карточку главного экрана."""

    card_colors = {
        "primary": {
            "normal": COLORS["primary"],
            "hover": (0.86, 0.53, 0.63, 1),
            "pressed": (0.70, 0.36, 0.47, 1)
        },
        "secondary": {
            "normal": COLORS["secondary"],
            "hover": (0.98, 0.88, 0.91, 1),
            "pressed": (0.91, 0.76, 0.81, 1)
        }
    }

    text_color = (
        COLORS["white"] if kind == "primary"
        else COLORS["text"]
    )

    colors = card_colors[kind]

    card = Button(
        size_hint_y=None,
        height=105,
        background_normal="",
        background_down="",
        background_color=(0, 0, 0, 0),
        border=(0, 0, 0, 0)
    )

    with card.canvas.before:
        background_color = Color(*colors["normal"])
        background = RoundedRectangle(
            pos=card.pos,
            size=card.size,
            radius=[(18, 18)] * 4
        )

    def update_background(instance, value):
        background.pos = card.pos
        background.size = card.size

    card.bind(pos=update_background, size=update_background)

    content = BoxLayout(
        orientation="vertical",
        padding=14,
        spacing=5,
        size_hint=(None, None)
    )

    def update_content(instance, value):
        content.pos = card.pos
        content.size = card.size

    card.bind(pos=update_content, size=update_content)
    card.add_widget(content)

    title_label = Label(
        text=title,
        font_size=18,
        bold=True,
        color=text_color,
        halign="left",
        valign="middle",
        size_hint_y=None,
        height=35
    )

    title_label.bind(
        size=lambda instance, value: setattr(
            instance, "text_size", value
        )
    )

    description_label = Label(
        text=description,
        font_size=13,
        color=text_color,
        halign="left",
        valign="top"
    )

    description_label.bind(
        size=lambda instance, value: setattr(
            instance, "text_size", value
        )
    )

    content.add_widget(title_label)
    content.add_widget(description_label)

    is_hovered = False
    is_pressed = False

    def on_press(instance):
        background_color.rgba = colors["pressed"]


    def on_release(instance):
        background_color.rgba = colors["normal"]

  # Window.bind(mouse_pos=on_mouse_move)
    card.bind(on_press=on_press)
    card.bind(on_release=on_release)
    card.bind(on_press=callback)

    return card


