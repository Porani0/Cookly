"""Всплывающие окна и сообщения Cookly."""
import webbrowser
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from .theme import COLORS
from .widgets import create_rounded_button
from recipes import get_recipe_details

def style_popup(popup):
    """Применяет оформление Cookly к всплывающему окну."""

    popup.background = ""
    popup.background_color = COLORS["white"]
    popup.title_color = COLORS["primary"]
    popup.separator_color = COLORS["secondary"]


def show_message(title, message, message_type="info"):
    """Показывает всплывающее уведомление в стиле Cookly."""

    colors = {
        "success": (0.15, 0.55, 0.25, 1),
        "error": (0.8, 0.2, 0.2, 1),
        "warning": (0.8, 0.55, 0.1, 1),
        "info": COLORS["text"]
    }

    content = BoxLayout(
        orientation="vertical",
        spacing=12,
        padding=16
    )

    message_label = Label(
        text=message,
        color=colors.get(message_type, colors["info"]),
        halign="center",
        valign="middle"
    )
    message_label.bind(
        size=lambda instance, value:
        setattr(instance, "text_size", (value[0] - 12, value[1]))
    )
    content.add_widget(message_label)

    close_button = create_rounded_button(
        "Понятно",
        kind="primary"
    )
    close_button.size_hint_y = None
    close_button.height = 44
    content.add_widget(close_button)

    popup = Popup(
        title=title,
        content=content,
        size_hint=(0.86, 0.34)
    )
    style_popup(popup)
    close_button.bind(on_press=lambda instance: popup.dismiss())
    popup.open()


def show_confirmation(title, message, action):
    """Показывает стилизованное подтверждение действия."""

    content = BoxLayout(
        orientation="vertical",
        spacing=12,
        padding=14
    )

    message_label = Label(
        text=message,
        color=COLORS["text"],
        halign="center",
        valign="middle"
    )
    message_label.bind(
        size=lambda instance, value:
        setattr(instance, "text_size", (value[0] - 12, value[1]))
    )
    content.add_widget(message_label)

    buttons = BoxLayout(
        size_hint_y=None,
        height=44,
        spacing=10
    )

    cancel_button = create_rounded_button(
        "Отмена",
        kind="secondary"
    )
    confirm_button = create_rounded_button(
        "Удалить",
        kind="primary"
    )
    buttons.add_widget(cancel_button)
    buttons.add_widget(confirm_button)
    content.add_widget(buttons)

    popup = Popup(
        title=title,
        content=content,
        size_hint=(0.86, 0.36),
        auto_dismiss=False
    )
    style_popup(popup)

    cancel_button.bind(on_press=lambda instance: popup.dismiss())

    def confirm(instance):
        popup.dismiss()
        action()

    confirm_button.bind(on_press=confirm)
    popup.open()


def show_recipe_details(recipe_id, on_add_to_shopping=None):
    """Показывает название, описание, время и ингредиенты рецепта."""

    from recipes import get_recipe_details

    recipe = get_recipe_details(recipe_id)
    if not recipe:
        show_message("Рецепт", "Не удалось загрузить информацию о рецепте", "error")
        return

    content = BoxLayout(
        orientation="vertical",
        spacing=10,
        padding=14
    )

    scroll = ScrollView(do_scroll_x=False)
    details_layout = BoxLayout(
        orientation="vertical",
        spacing=8,
        size_hint_y=None
    )
    details_layout.bind(
        minimum_height=details_layout.setter("height")
    )

    details_layout.add_widget(Label(
        text=recipe["title"],
        font_size=21,
        bold=True,
        color=COLORS["primary"],
        size_hint_y=None,
        height=38
    ))

    description = recipe["description"] or "Описание отсутствует"
    description_label = Label(
        text=description,
        color=COLORS["text"],
        halign="left",
        valign="top",
        size_hint_y=None
    )
    description_label.bind(
        width=lambda instance, value:
        setattr(instance, "text_size", (value, None)),
        texture_size=lambda instance, value:
        setattr(instance, "height", value[1] + 8)
    )
    details_layout.add_widget(description_label)

    time_text = (
        f'Время приготовления: {recipe["cooking_time"]} мин.'
        if recipe["cooking_time"]
        else "Время приготовления не указано"
    )
    details_layout.add_widget(Label(
        text=time_text,
        color=COLORS["muted"],
        size_hint_y=None,
        height=28
    ))

    details_layout.add_widget(Label(
        text="Ингредиенты",
        font_size=17,
        bold=True,
        color=COLORS["primary"],
        size_hint_y=None,
        height=32
    ))

    if recipe["ingredients"]:
        for item in recipe["ingredients"]:
            if item["quantity_text"]:
                amount = item["quantity_text"]
            else:
                amount = f'{item["quantity"]:g} {item["unit"]}'.strip()

            details_layout.add_widget(Label(
                text=f'• {item["name"]} — {amount}',
                color=COLORS["text"],
                halign="left",
                size_hint_y=None,
                height=28
            ))
    else:
        details_layout.add_widget(Label(
            text="Ингредиенты не указаны",
            color=COLORS["muted"],
            size_hint_y=None,
            height=28
        ))

    scroll.add_widget(details_layout)
    content.add_widget(scroll)

    buttons = BoxLayout(
        size_hint_y=None,
        height=44,
        spacing=8
    )

    close_button = create_rounded_button("Закрыть", kind="secondary")
    buttons.add_widget(close_button)

    # Ссылка на оригинальный рецепт.
    if recipe.get("source_url"):
        source_button = create_rounded_button(
            "Открыть оригинал на Поварёнке",
            kind="primary"
        )
        buttons.add_widget(source_button)

        source_button.bind(
            on_press=lambda instance: webbrowser.open(
                recipe["source_url"]
            )
        )

    if on_add_to_shopping is not None:
        shopping_button = create_rounded_button(
            "Добавить в покупки",
            kind="primary"
        )
        buttons.add_widget(shopping_button)

    content.add_widget(buttons)

    popup = Popup(
        title="Информация о рецепте",
        content=content,
        size_hint=(0.92, 0.82)
    )
    style_popup(popup)

    close_button.bind(on_press=lambda instance: popup.dismiss())

    if on_add_to_shopping is not None:
        shopping_button.bind(
            on_press=lambda instance: (
                popup.dismiss(),
                on_add_to_shopping()
            )
        )

    popup.open()


