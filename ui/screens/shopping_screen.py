"""Экран(ы) приложения Cookly."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from .theme import COLORS, Label, TextInput
from .widgets import create_rounded_button, set_screen_background
from .dialogs import show_confirmation
from shopping import add_shopping_item, get_shopping_list, toggle_purchased, remove_shopping_item

class ShoppingScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.user_id = None

        layout = BoxLayout(
            orientation="vertical",
            padding=16,
            spacing=10
        )

        layout.add_widget(Label(
            text="Список покупок",
            font_size=26,
            size_hint_y=None,
            height=45
        ))

        # Поля для добавления продукта.
        form = BoxLayout(
            size_hint_y=None,
            height=48,
            spacing=8
        )

        self.product_name = TextInput(
            hint_text="Название продукта",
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

        # Прокручиваемая область со списком.
        scroll = ScrollView()

        self.item_list = GridLayout(
            cols=1,
            spacing=8,
            size_hint_y=None
        )

        self.item_list.bind(
            minimum_height=self.item_list.setter("height")
        )

        scroll.add_widget(self.item_list)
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
        self.refresh_items()

    def refresh_items(self):
        # Получаем покупки из базы данных.
        items = get_shopping_list(self.user_id)

        # Очищаем список перед обновлением.
        self.item_list.clear_widgets()

        # Заголовок раздела.
        self.item_list.add_widget(Label(
            text="Мои покупки",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        if not items:
            # Сообщение, если список пуст.
            self.item_list.add_widget(Label(
                text="Список покупок пока пуст ♡\nДобавь что-нибудь вкусное!",
                font_size=15,
                color=COLORS["muted"],
                halign="center",
                size_hint_y=None,
                height=75
            ))
            return

        for item_id, name, quantity, purchased in items:

            # Создаём карточку покупки.
            row = BoxLayout(
                orientation="horizontal",
                padding=10,
                spacing=8,
                size_hint_y=None,
                height=68
            )

            # Светлый закруглённый фон карточки.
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

            # Показываем статус продукта.
            if purchased:
                product_text = f"[s]{name}: {quantity}[/s]"
                text_color = COLORS["muted"]
            else:
                product_text = f"{name}: {quantity}"
                text_color = COLORS["text"]

            # Название и количество продукта.
            product_label = Label(
                text=product_text,
                markup=True,
                color=text_color,
                font_size=14,
                halign="left",
                valign="middle"
            )

            product_label.bind(
                size=lambda instance, value:
                setattr(instance, "text_size", value)
            )

            row.add_widget(product_label)

            # Кнопка изменения статуса покупки.
            purchase_button = create_rounded_button(
                "Вернуть" if purchased else "Куплено",
                lambda instance, current_id=item_id:
                self.change_status(current_id),
                "secondary" if purchased else "primary"
            )

            purchase_button.size_hint_x = 0.3

            row.add_widget(purchase_button)

            # Кнопка удаления.
            delete_button = create_rounded_button(
                "Удалить",
                lambda instance, current_id=item_id:
                self.confirm_delete_item(current_id),
                "secondary"
            )

            delete_button.size_hint_x = 0.25

            row.add_widget(delete_button)

            # Добавляем карточку в список.
            self.item_list.add_widget(row)


    def add_item(self, instance):
        success, message = add_shopping_item(
            self.user_id,
            self.product_name.text,
            self.product_quantity.text
        )

        self.status.text = message

        if success:
            self.product_name.text = ""
            self.product_quantity.text = "1"
            self.refresh_items()

    def change_status(self, item_id):
        success, message = toggle_purchased(item_id, self.user_id)
        self.status.text = message

        self.refresh_items()

        # Если продукт купили, обновляем экран холодильника,
        # чтобы он сразу появился там без повторного входа.
        pantry_screen = self.manager.get_screen("pantry")
        pantry_screen.refresh_products()

    def confirm_delete_item(self, item_id):
        show_confirmation(
            "Удаление покупки",
            "Удалить этот продукт из списка покупок?",
            lambda: self.delete_item(item_id)
        )

    def delete_item(self, item_id):
        remove_shopping_item(item_id, self.user_id)
        self.status.text = "Продукт удалён"
        self.refresh_items()

    def go_home(self, instance):
        self.manager.current = "home"


