
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label as KivyLabel
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput as KivyTextInput
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.scrollview import ScrollView
# from kivy.core.window import Window
from kivy.uix.widget import Widget
from kivy.uix.spinner import Spinner, SpinnerOption

from database import init_db
from auth import register_user, login_user
from datetime import datetime
import webbrowser


# Цветовая палитра Cookly розови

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


class CooklyApp(App):
    def build(self):
        init_db()
        add_demo_recipes()

        manager = ScreenManager()

        manager.add_widget(
            LoginScreen(name="login")
            )
        manager.add_widget(
            RegisterScreen(name="register")
            )
        manager.add_widget(
            HomeScreen(name="home")
            )
        manager.add_widget(
            PantryScreen(name="pantry")
            )
        manager.add_widget(
            RecipesScreen(name="recipes")
            )
        manager.add_widget(
            CreateRecipeScreen(name="create_recipe")
            )
        manager.add_widget(
            ShoppingScreen(name="shopping")
            )
        manager.add_widget(
            MealPlanningScreen(name="meal_planning")
            )
        return manager


from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner

'''блок импортов'''
from pantry import get_pantry, add_product, remove_product, format_quantity
from recipes import (
    find_recipes, add_demo_recipes, create_recipe,
    get_my_recipes, delete_recipe
)
from shopping import (
    add_shopping_item,
    get_shopping_list,
    toggle_purchased,
    remove_shopping_item
)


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

class CooklySpinnerOption(SpinnerOption):
    background_normal = ""
    background_down = ""
    background_color = (1, 1, 1, 1)
    color = (0.45, 0.30, 0.36, 1)

class RecipesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.user_id = None

        # Главный вертикальный контейнер экрана.
        layout = BoxLayout(
            orientation="vertical",
            padding=16,
            spacing=10,
            size_hint=(1, 1)            
        )

        # Заголовок экрана.
        layout.add_widget(Label(
            text="Подходящие рецепты",
            font_size=26,
            size_hint_y=None,
            height=50
        ))

        # Поле поиска рецептов.
        self.search_input = TextInput(
            hint_text="Поиск рецепта...",
            multiline=False,
            size_hint_y=None,
            height=45
        )

        layout.add_widget(self.search_input)       

        # Поиск не по нажатию Enter.
        self.search_input.bind(text=self.refresh_recipes)

        # Здесь будут отображаться найденные рецепты.
        scroll = ScrollView()

        self.recipe_list = BoxLayout(
            orientation="vertical",
            spacing=12,
            size_hint_y=None
        )

        # Контейнер автоматически увеличивается
        # по высоте, когда в нём появляются новые элементы.
        self.recipe_list.bind(
            minimum_height=self.recipe_list.setter("height")
        )

        scroll.add_widget(self.recipe_list)
        layout.add_widget(scroll)

        # Кнопка обновления списка.
        refresh_button = create_rounded_button(
            "Обновить рецепты",
            self.refresh_recipes,
            "primary"
        )
        layout.add_widget(refresh_button)

        # Возврат в главное меню.
        back_button = create_rounded_button(
            "Назад",
            self.go_home,
            "secondary"
        )
        layout.add_widget(back_button)

        self.add_widget(layout)

        set_screen_background(self)

    def open_for_user(self, user_id):
        # Запоминаем ID вошедшего пользователя.
        self.user_id = user_id

    # Загружаем рецепты.
    def on_enter(self):
        if self.user_id is not None:
            self.refresh_recipes()


    def refresh_recipes(self, instance=None, value=None):
        # Очищаем список перед повторной загрузкой.
        self.recipe_list.clear_widgets()

        # Получаем поисковый запрос.
        search_query = self.search_input.text.strip().lower()

        # 1. Ищем рецепты по всей базе данных.
        from recipes import search_recipes_full

        if search_query:
            search_results = search_recipes_full(search_query)

            self.recipe_list.add_widget(Label(
                text="Результаты поиска",
                font_size=19,
                bold=True,
                color=COLORS["primary"],
                size_hint_y=None,
                height=48
            ))

            if not search_results:
                self.recipe_list.add_widget(Label(
                    text="По твоему запросу ничего не найдено",
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=45
                ))

            for recipe in search_results:

                card = BoxLayout(
                    orientation="vertical",
                    padding=12,
                    spacing=5,
                    size_hint_y=None,
                    height=220
                )

                with card.canvas.before:
                    Color(*COLORS["white"])
                    card_background = RoundedRectangle(
                        pos=card.pos,
                        size=card.size,
                        radius=[14]
                    )

                card.bind(
                    pos=lambda instance, value, bg=card_background:
                    setattr(bg, "pos", value),
                    size=lambda instance, value, bg=card_background:
                    setattr(bg, "size", value)
                )

                # Название рецепта.
                card.add_widget(Label(
                    text=recipe["title"],
                    font_size=18,
                    bold=True,
                    color=COLORS["primary"],
                    size_hint_y=None,
                    height=30
                ))

                # Описание.
                card.add_widget(Label(
                    text=recipe["description"],
                    font_size=14,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=30
                ))

                # Время приготовления.
                cooking_time = recipe["cooking_time"]

                card.add_widget(Label(
                    text=(
                        f"Время приготовления: {cooking_time} мин."
                        if cooking_time
                        else "Время приготовления не указано"
                    ),
                    font_size=13,
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=22
                ))

                # Ингредиенты.
                card.add_widget(Label(
                    text="Ингредиенты: " + recipe["ingredients"],
                    font_size=13,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=40
                ))

                actions = BoxLayout(
                    size_hint_y=None,
                    height=42,
                    spacing=8
                )

                open_button = create_rounded_button(
                    "Открыть рецепт",
                    lambda instance, current_id=recipe["id"]:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 1

                shopping_button = create_rounded_button(
                    "Добавить в покупки",
                    lambda instance, current_id=recipe["id"]:
                    self.add_recipe_to_shopping(current_id),
                    "secondary"
                )
                shopping_button.size_hint_x = 1

                actions.add_widget(open_button)
                actions.add_widget(shopping_button)
                card.add_widget(actions)

                self.recipe_list.add_widget(card)

            # Во время поиска показываем только результаты поиска.
            return

        # 1. Рецепты, которые подходят по продуктам в холодильнике.
        recipes = find_recipes(self.user_id)

        # Заголовок первого раздела.
        self.recipe_list.add_widget(Label(
            text="Можно приготовить из продуктов холодильника",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        if not recipes:
            self.recipe_list.add_widget(Label(
                text="Пока нет подходящих рецептов. Добавь продукты в холодильник!",
                font_size=15,
                color=COLORS["muted"],
                halign="center",
                size_hint_y=None,
                height=60
            ))

        else:
            for recipe in recipes:

                if search_query and search_query not in recipe["title"].lower():
                    continue

                # Создаём карточку рецепта.
                card = BoxLayout(
                    orientation="vertical",
                    padding=12,
                    spacing=5,
                    size_hint_y=None,
                    height=255
                )

                # Добавляем бело-розовый фон с закруглёнными углами.
                with card.canvas.before:
                    Color(*COLORS["white"])
                    card_background = RoundedRectangle(
                        pos=card.pos,
                        size=card.size,
                        radius=[14]
                    )

                # Фон должен повторять размер и положение карточки.
                card.bind(
                    pos=lambda instance, value, bg=card_background:
                    setattr(bg, "pos", value),
                    size=lambda instance, value, bg=card_background:
                    setattr(bg, "size", value)
                )

                # Название рецепта.
                card.add_widget(Label(
                    text=recipe["title"],
                    font_size=19,
                    bold=True,
                    color=COLORS["primary"],
                    size_hint_y=None,
                    height=30
                ))

                # Описание рецепта.
                description_label = Label(
                    text=recipe["description"] or "",
                    font_size=14,
                    color=COLORS["text"],
                    size_hint_y=None,
                    height=25
                )
                card.add_widget(description_label)

                # Время приготовления.
                card.add_widget(Label(
                    text=f'Время приготовления: {recipe["cooking_time"]} мин.',
                    font_size=14,
                    color=COLORS["muted"],
                    size_hint_y=None,
                    height=25
                ))

                # Проверяем, каких продуктов не хватает.
                missing = recipe["missing"]

                if missing:
                    status_text = "Не хватает: " + ", ".join(missing)
                    status_color = COLORS["muted"]
                else:
                    status_text = "Все продукты есть! Можно готовить."
                    status_color = COLORS["primary"]

                card.add_widget(Label(
                    text=status_text,
                    font_size=14,
                    color=status_color,
                    size_hint_y=None,
                    height=40
                ))

                # Кнопки действий с подходящим рецептом.
                # Если все продукты есть, показываем только одну кнопку
                # на всю ширину карточки. Если не хватает продуктов —
                # показываем обе кнопки.
                actions = BoxLayout(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=42,
                    spacing=8
                )

                open_button = create_rounded_button(
                    "Открыть рецепт",
                    lambda instance, current_id=recipe["id"]:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 1
                actions.add_widget(open_button)

                if missing:
                    add_missing_button = create_rounded_button(
                        "Добавить недостающие",
                        lambda instance, current_recipe=recipe:
                        self.add_missing_to_shopping(current_recipe),
                        "secondary"
                    )
                    add_missing_button.size_hint_x = 1
                    actions.add_widget(add_missing_button)

                    # Адаптация под размер окна:
                    # на узком экране кнопки становятся вертикальными,
                    # на широком — располагаются в одну строку.
                    def adapt_action_buttons(instance, width):
                        if width < 560:
                            instance.orientation = "vertical"
                            instance.height = 92
                        else:
                            instance.orientation = "horizontal"
                            instance.height = 42

                    actions.bind(width=adapt_action_buttons)
                    adapt_action_buttons(actions, actions.width)

                    # Карточка увеличивается, если кнопки расположены
                    # друг под другом, чтобы ничего не обрезалось.
                    def adapt_card_height(instance, height):
                        card.height = 255 + (50 if height > 42 else 0)

                    actions.bind(height=adapt_card_height)
                    adapt_card_height(actions, actions.height)

                card.add_widget(actions)

                # Добавляем готовую карточку в список.
                self.recipe_list.add_widget(card)

            

        # 2. Отдельный раздел: собственные рецепты пользователя.
        self.recipe_list.add_widget(Label(
            text="Мои рецепты",
            font_size=19,
            bold=True,
            color=COLORS["primary"],
            size_hint_y=None,
            height=48
        ))

        my_recipes = get_my_recipes(self.user_id)

        if not my_recipes:
            self.recipe_list.add_widget(Label(
                text="Ты ещё не создала собственных рецептов.",
                font_size=15,
                color=COLORS["muted"],
                size_hint_y=None,
                height=45
            ))

        else:
            for recipe_id, title, description, cooking_time in my_recipes:

                if search_query and search_query not in title.lower():
                    continue
                # Строка собственного рецепта.
                row = BoxLayout(
                    padding=8,
                    spacing=8,
                    size_hint_y=None,
                    height=72
                )

                # Светлая карточка для собственного рецепта.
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

                # Название собственного рецепта.
                row.add_widget(Label(
                    text=title,
                    color=COLORS["text"],
                    font_size=15,
                    halign="left",
                    valign="middle"
                ))

                # Просмотр подробной информации о собственном рецепте.
                open_button = create_rounded_button(
                    "Открыть",
                    lambda instance, current_id=recipe_id:
                    self.open_recipe_details(current_id),
                    "primary"
                )
                open_button.size_hint_x = 0.3

                # Удаление собственного рецепта.
                delete_button = create_rounded_button(
                    "Удалить",
                    lambda instance, current_id=recipe_id:
                    self.confirm_delete_my_recipe(current_id),
                    "secondary"
                )
                delete_button.size_hint_x = 0.3

                row.add_widget(open_button)
                row.add_widget(delete_button)
                self.recipe_list.add_widget(row)


    def confirm_delete_my_recipe(self, recipe_id):
        show_confirmation(
            "Удаление рецепта",
            "Удалить этот рецепт?\nОн также будет удалён из плана питания.",
            lambda: self.delete_my_recipe(recipe_id)
        )

    def delete_my_recipe(self, recipe_id):
        success, message = delete_recipe(recipe_id, self.user_id)

        show_message(
            "Мои рецепты",
            message,
            "success" if success else "error"
        )


        if success:
            self.refresh_recipes()

            # Удалённый рецепт мог находиться в плане питания.
            meal_screen = self.manager.get_screen("meal_planning")
            meal_screen.refresh_recipes()
            meal_screen.refresh_plans()


    def open_recipe_details(self, recipe_id):
        """Открывает подробную информацию о рецепте."""

        show_recipe_details(
            recipe_id,
            on_add_to_shopping=lambda: self.add_recipe_to_shopping(recipe_id)
        )

    def add_recipe_to_shopping(self, recipe_id):
        """Добавляет ингредиенты выбранного рецепта в список покупок."""

        from recipes import get_recipe_details

        details = get_recipe_details(recipe_id)
        if not details:
            show_message("Рецепты", "Рецепт не найден", "error")
            return

        added = 0
        errors = []

        for ingredient in details["ingredients"]:
            success, message = add_shopping_item(
                self.user_id,
                ingredient["name"],
                1
            )
            if success:
                added += 1
            else:
                errors.append(message)

        self.manager.get_screen("shopping").refresh_items()

        message = f"Добавлено ингредиентов: {added}"
        if errors:
            message += "\n" + "\n".join(errors)
            message_type = "warning" if added else "error"
        else:
            message_type = "success"

        show_message("Список покупок", message, message_type)

    def add_missing_to_shopping(self, recipe):
        if self.user_id is None:
            return

        missing = recipe["missing"]

        if not missing:
            return

        added = 0
        errors = []

        # Добавляем каждый недостающий ингредиент.
        for ingredient_name in missing:
            success, message = add_shopping_item(
                self.user_id,
                ingredient_name,
                1
            )

            if success:
                added += 1
            else:
                errors.append(message)

        # Обновляем список покупок только один раз.
        shopping_screen = self.manager.get_screen("shopping")
        shopping_screen.refresh_items()

        # Формируем общее сообщение.
        message = f"Добавлено продуктов: {added}"

        if errors:
            message += "\nОшибки:\n" + "\n".join(errors)
            message_type = "warning" if added > 0 else "error"
        else:
            message_type = "success"

        # Показываем только одно уведомление.
        show_message(
            "Список покупок",
            message,
            message_type
        )

    def go_home(self, instance): 
        self.manager.current = "home"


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

if __name__ == "__main__":
    CooklyApp().run()
