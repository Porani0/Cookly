"""Точка входа Cookly: инициализация базы и сборка экранов."""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from database import init_db
from recipes import add_demo_recipes

from ui.theme import COLORS, Label, TextInput
from ui.widgets import (
    set_screen_background, create_app_button, create_rounded_button,
    style_rounded_spinner, style_rounded_input, create_home_card
)
from ui.dialogs import style_popup, show_message, show_confirmation, show_recipe_details
from ui.screens.login_screen import LoginScreen
from ui.screens.register_screen import RegisterScreen
from ui.screens.home_screen import HomeScreen
from ui.screens.pantry_screen import PantryScreen
from ui.screens.recipes_screen import CooklySpinnerOption, RecipesScreen
from ui.screens.create_recipe_screen import CreateRecipeScreen
from ui.screens.shopping_screen import ShoppingScreen
from ui.screens.meal_planning_screen import MealPlanningScreen


class CooklyApp(App):
    def build(self):
        # Подготавливаем базу данных и добавляем демонстрационные рецепты.
        init_db()
        add_demo_recipes()

        # ScreenManager хранит экраны и переключает их по имени.
        manager = ScreenManager()
        manager.add_widget(LoginScreen(name="login"))
        manager.add_widget(RegisterScreen(name="register"))
        manager.add_widget(HomeScreen(name="home"))
        manager.add_widget(PantryScreen(name="pantry"))
        manager.add_widget(RecipesScreen(name="recipes"))
        manager.add_widget(CreateRecipeScreen(name="create_recipe"))
        manager.add_widget(ShoppingScreen(name="shopping"))
        manager.add_widget(MealPlanningScreen(name="meal_planning"))
        return manager


if __name__ == "__main__":
    CooklyApp().run()
