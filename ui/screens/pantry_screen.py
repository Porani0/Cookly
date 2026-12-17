"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from .theme import COLORS, Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from .dialogs import show_confirmation
from pantry import get_pantry, add_product, remove_product, format_quantity

class PantryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_id = None

        layout = BoxLayout(
            orientation="vertical",
            padding=16,
            spacing=10
        )

        layout.add_widget(Label(
            text="Мой холодильник",
            font_size=26,
            size_hint_y=None,
            height=45
        ))

        form = BoxLayout(
            size_hint_y=None,
            height=48,
            spacing=8
        )

        self.product_name = TextInput(
            hint_text="Например, молоко",
            multiline=False
        )

        self.product_quantity = TextInput(
            hint_text="Количество",
            text="1",
            multiline=False,
            input_filter="float",
            size_hint_x=0.35
        )

        add_button = create_rounded_button(
            "Добавить",
            self.add_item,
            "primary"
        )

        form.add_widget(self.product_name)
        form.add_widget(self.product_quantity)
        form.add_widget(add_button)
        layout.add_widget(form)

        self.status = Label(
            text="",
            size_hint_y=None,
            height=35
        )
        layout.add_widget(self.status)

        scroll = ScrollView()

        self.product_list = GridLayout(
            cols=1,
            spacing=8,
            size_hint_y=None
        )
        self.product_list.bind(
            minimum_height=self.product_list.setter("height")
        )

        scroll.add_widget(self.product_list)
        layout.add_widget(scroll)

        back_button = create_rounded_button(
            "Назад",
            self.go_home,
            "secondary"
        )
        layout.add_widget(back_button)

        self.add_widget(layout)

        set_screen_background(self)

    def open_for_user(self, user_id):
        self.user_id = user_id
        self.refresh_products()

    def refresh_products(self):
        # Получаем продукты пользователя из базы данных.
        products = get_pantry(self.user_id)

        # Очищаем список перед обновлением.
        self.product_list.clear_widgets()

        # Заголовок раздела.
        self.product_list.add_widget(Label(
            text="Продукты в холодильнике",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        if not products:
            # Сообщение, если холодильник пуст.
            self.product_list.add_widget(Label(
                text="Пока продуктов нет ♡\nДобавь первые продукты!",
                font_size=15,
                color=COLORS["muted"],
                halign="center",
                size_hint_y=None,
                height=75
            ))

        else:
            # Перебираем все продукты пользователя.
            for ingredient_id, name, quantity in products:

                # Создаём карточку продукта.
                row = BoxLayout(
                    orientation="horizontal",
                    padding=10,
                    spacing=10,
                    size_hint_y=None,
                    height=65
                )

                # Добавляем светлый закруглённый фон.
                with row.canvas.before:
                    Color(*COLORS["white"])
                    row_background = RoundedRectangle(
                        pos=row.pos,
                        size=row.size,
                        radius=[12]
                    )

                # Обновляем фон при изменении размера карточки.
                row.bind(
                    pos=lambda instance, value, bg=row_background:
                    setattr(bg, "pos", value),
                    size=lambda instance, value, bg=row_background:
                    setattr(bg, "size", value)
                )

                # Название и количество продукта.
                product_label = Label(
                    text=f"{name}: {format_quantity(quantity)}",
                    color=COLORS["text"],
                    font_size=15,
                    halign="left",
                    valign="middle"
                )

                product_label.bind(
                    size=lambda instance, value:
                    setattr(instance, "text_size", value)
                )

                row.add_widget(product_label)

                # Кнопка удаления продукта.
                delete_button = create_rounded_button(
                    "Удалить",
                    lambda instance, item_id=ingredient_id:
                    self.confirm_delete_item(item_id),
                    "secondary"
                )

                delete_button.size_hint_x = 0.35

                row.add_widget(delete_button)

                # Добавляем карточку в список.
                self.product_list.add_widget(row)


    def add_item(self, instance):
        if self.user_id is None:
            return

        success, message = add_product(
            self.user_id,
            self.product_name.text,
            self.product_quantity.text
        )

        self.status.text = message

        if success:
            self.product_name.text = ""
            self.product_quantity.text = "1"
            self.refresh_products()

    def confirm_delete_item(self, ingredient_id):
        show_confirmation(
            "Удаление продукта",
            "Удалить этот продукт из холодильника?",
            lambda: self.delete_item(ingredient_id)
        )

    def delete_item(self, ingredient_id):
        remove_product(self.user_id, ingredient_id)
        self.status.text = "Продукт удалён"
        self.refresh_products()

    def go_home(self, instance):
        self.manager.current = "home"


