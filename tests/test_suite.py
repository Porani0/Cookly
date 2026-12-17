import sys, unittest, tempfile, sqlite3, ast
from pathlib import Path
from unittest.mock import MagicMock, patch
from types import SimpleNamespace as NS
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import auth, database, pantry, recipes, shopping, meal_planning as meal

class Unit(unittest.TestCase):
    def test_U01_hash(self):
        """Хеш отличается от пароля, соль уникальна, верный пароль принимается."""
        a,b=auth.hash_password('secret'),auth.hash_password('secret')
        self.assertNotEqual(a,b); self.assertNotEqual(a,'secret'); self.assertTrue(auth.verify_password('secret',a))

    def test_U02_wrong_hash(self):
        """Неверный пароль и повреждённый хеш отклоняются."""
        self.assertFalse(auth.verify_password('wrong',auth.hash_password('secret'))); self.assertFalse(auth.verify_password('secret','bad'))

    def test_U03_registration_validation(self):
        """Пустые поля и короткий пароль отклоняются без БД."""
        with patch.object(auth,'get_connection') as db:
            for u,p in [(' ','secret'),('user',''),('user','12345')]:
                with self.subTest(u=u,p=p): self.assertFalse(auth.register_user(u,p)[0])
            db.assert_not_called()

    def test_U04_registration_success(self):
        """Регистрация нормализует логин и передаёт хеш в INSERT."""
        with patch.object(auth,'get_connection') as db, patch.object(auth,'hash_password',return_value='hash'):
            self.assertTrue(auth.register_user(' user ','123456')[0]); self.assertEqual(db.return_value.__enter__.return_value.execute.call_args.args[1],('user','hash'))

    def test_U05_duplicate(self):
        """Ошибка уникальности преобразуется в отказ регистрации."""
        with patch.object(auth,'get_connection') as db, patch.object(auth,'hash_password',return_value='hash'):
            db.return_value.__enter__.return_value.execute.side_effect=sqlite3.IntegrityError
            self.assertFalse(auth.register_user('user','123456')[0])

    def test_U06_login(self):
        """Вход возвращает ID и логин только при успешной проверке пароля."""
        with patch.object(auth,'get_connection') as db, patch.object(auth,'verify_password') as verify:
            cursor=db.return_value.__enter__.return_value.execute.return_value
            cursor.fetchone.return_value=(7,'user','hash'); verify.return_value=True
            self.assertEqual(auth.login_user(' user ','secret'),{'id':7,'username':'user'})
            verify.return_value=False; self.assertIsNone(auth.login_user('user','wrong'))
            cursor.fetchone.return_value=None; self.assertIsNone(auth.login_user('unknown','secret'))

    def test_U07_product_validation(self):
        """Холодильник и покупки отклоняют пустое имя, нечисловое и неположительное количество."""
        for module,fn in [(pantry,pantry.add_product),(shopping,shopping.add_shopping_item)]:
            with patch.object(module,'get_connection') as db:
                for name,q in [(' ',1),('Milk','abc'),('Milk',0),('Milk',-1)]:
                    with self.subTest(module=module.__name__,name=name,q=q): self.assertFalse(fn(1,name,q)[0])
                db.assert_not_called()

    def test_U08_quantity(self):
        """Целое количество отображается без дробной части, дробное сохраняется."""
        self.assertEqual(pantry.format_quantity(2.0),'2'); self.assertEqual(pantry.format_quantity(2.5),'2.5')

    def test_U09_recipe_validation(self):
        """Рецепт проверяет название, время и формат ингредиентов."""

        with patch.object(recipes, 'get_connection') as db:

            invalid_cases = [
                ('', 10, [('a', 1)]),
                ('a', 'x', [('a', 1)]),
                ('a', 0, [('a', 1)]),
                ('a', 10, []),
                ('a', 10, [('', 1)]),
                ('a', 10, [('a', -1)]),
                ('a', 10, [('a', 1, '', '', 'extra')])
            ]

            for title, time, items in invalid_cases:
                with self.subTest(title=title, time=time, items=items):
                    result = recipes.create_recipe(
                        1, title, '', time, items
                    )
                    self.assertFalse(result[0])

            db.assert_not_called()

    def test_U10_plan_validation(self):
        """План отклоняет неизвестный приём пищи, пустую и невозможную дату."""
        with patch.object(meal,'get_connection') as db:
            for date,kind in [('01.01.2027','Полдник'),('','Обед'),('31.02.2027','Обед')]: self.assertFalse(meal.add_meal_plan(1,1,date,kind)[0])
            db.assert_not_called()

    def test_U11_plan_branches(self):
        """План проверяет рецепт, занятость слота и сохраняет дату ISO."""
        with patch.object(meal,'get_connection') as db:
            execute=db.return_value.__enter__.return_value.execute
            fetch=execute.return_value.fetchone
            for rows,expected in [([None],False),([(1,),(2,)],False),([(1,),None],True)]:
                fetch.side_effect=rows; self.assertEqual(meal.add_meal_plan(1,1,'01.02.2027','Обед')[0],expected)
            self.assertEqual(execute.call_args.args[1],(1,1,'2027-02-01','Обед'))

    def test_U12_empty_search(self):
        """Пустой поиск возвращает пустой список без БД."""
        for module,fn in [(meal,meal.search_recipes),(recipes,recipes.search_recipes_full)]:
            with patch.object(module,'get_connection') as db: self.assertEqual(fn('  '),[]); db.assert_not_called()

    def test_U13_recipe_mapping(self):
        """Подбор формирует число доступных продуктов и список недостающих."""
        with patch.object(recipes,'get_connection') as db:
            db.return_value.__enter__.return_value.execute.return_value.fetchall.side_effect=[[(1,'Soup','',10,3,2)],[(1,'Salt')]]
            result=recipes.find_recipes(1)[0]; self.assertEqual((result['total'],result['available'],result['missing']),(3,2,['Salt']))

    def test_U14_purchase_branches(self):
        """Отметка покупки добавляет продукт, снятие отметки не удаляет его, чужая запись отклоняется."""
        with patch.object(shopping,'get_connection') as db:
            execute=db.return_value.__enter__.return_value.execute
            for row,expected,count in [(None,False,1),((2,3,0),True,3),((2,3,1),True,2)]:
                execute.reset_mock(); execute.return_value.fetchone.return_value=row
                self.assertEqual(shopping.toggle_purchased(1,1)[0],expected); self.assertEqual(execute.call_count,count)
                if count==3: self.assertIn('INSERT INTO user_ingredients',execute.call_args_list[1].args[0])

# Извлекаются оригинальные методы обработчиков без импорта Kivy.
def handler(cls,name,**globals_):
    # После разделения интерфейса каждый экран находится в отдельном модуле ui/screens.
    screen_files = {
        'LoginScreen': 'login_screen.py',
        'RegisterScreen': 'register_screen.py',
        'HomeScreen': 'home_screen.py',
        'PantryScreen': 'pantry_screen.py',
        'RecipesScreen': 'recipes_screen.py',
        'CreateRecipeScreen': 'create_recipe_screen.py',
        'ShoppingScreen': 'shopping_screen.py',
        'MealPlanningScreen': 'meal_planning_screen.py',
    }
    source_path = (
        Path(__file__).resolve().parents[1] / 'ui' / 'screens' / screen_files[cls]
    )
    tree = ast.parse(source_path.read_text(encoding='utf-8-sig'))
    node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls)
    method=next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[method],type_ignores=[]),'main.py','exec'),globals_)
    return globals_[name]

class Interface(unittest.TestCase):
    def setUp(self):
        self.screen=NS(username=NS(text=' user '),password=NS(text='secret'),status=NS(text=''),manager=MagicMock())

    def test_UI01_navigation(self):
        """Открытие регистрации, возврат и выход меняют текущий экран."""
        for cls,name,target in [('LoginScreen','open_register','register'),('RegisterScreen','go_back','login'),('HomeScreen','logout','login')]:
            handler(cls,name)(self.screen,None); self.assertEqual(self.screen.manager.current,target)

    def test_UI02_register(self):
        """Успешная регистрация заполняет логин и возвращает на экран входа; отказ показывает сообщение."""
        for ok in (False,True):
            self.screen.manager.current='register'; fn=MagicMock(return_value=(ok,'message'))
            handler('RegisterScreen','register',register_user=fn)(self.screen,None)
            self.assertEqual(self.screen.status.text,'message'); self.assertEqual(self.screen.manager.current,'login' if ok else 'register')
            if ok: self.assertEqual(self.screen.manager.get_screen.return_value.username.text,'user')

    def test_UI03_login(self):
        """Успешный вход передаёт ID экранам и открывает главную; отказ показывает ошибку."""
        screens={n:MagicMock() for n in ['home','pantry','recipes','create_recipe','shopping','meal_planning']}
        self.screen.manager.get_screen.side_effect=screens.__getitem__
        self.screen.manager.current='login'
        handler('LoginScreen','login',login_user=lambda *a:None)(self.screen,None)
        self.assertEqual(self.screen.manager.current,'login'); self.assertEqual(self.screen.status.text,'Неверный логин или пароль')
        handler('LoginScreen','login',login_user=lambda *a:{'id':7,'username':'user'})(self.screen,None)
        self.assertEqual(self.screen.manager.current,'home'); self.assertEqual(self.screen.status.text,'')
        screens['home'].set_username.assert_called_once_with('user')
        for n in ['pantry','create_recipe','shopping']: screens[n].open_for_user.assert_called_once_with(7)
        for n in ['recipes','meal_planning']: self.assertEqual(screens[n].user_id,7)

class Integration(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        p=patch.object(database,'DB_PATH',Path(tmp.name)/'test.db'); p.start(); self.addCleanup(p.stop); database.init_db()

    def test_I01_register_persist(self):
        """Регистрация сохраняет нормализованный логин и хеш в реальной SQLite."""
        self.assertTrue(auth.register_user(' user ','123456')[0])
        with database.get_connection() as c: row=c.execute('SELECT username,password_hash FROM users').fetchone()
        c.close(); self.assertEqual(row[0],'user'); self.assertNotEqual(row[1],'123456'); self.assertTrue(auth.verify_password('123456',row[1]))

    def test_I02_duplicate(self):
        """Повторный логин отклоняется, в БД остаётся одна запись."""
        self.assertTrue(auth.register_user('user','123456')[0]); self.assertFalse(auth.register_user('user','abcdef')[0])
        with database.get_connection() as c: count=c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        c.close(); self.assertEqual(count,1)

    def test_I03_login(self):
        """Вход после регистрации работает через новое соединение; неверный пароль и неизвестный логин отклоняются."""
        self.assertTrue(auth.register_user('user','123456')[0]); user=auth.login_user(' user ','123456'); self.assertEqual(user['username'],'user'); self.assertGreater(user['id'],0)
        self.assertIsNone(auth.login_user('user','wrong')); self.assertIsNone(auth.login_user('unknown','123456'))
    def test_I04_invalid_registration(self):
        """Некорректная регистрация не создаёт строк в БД."""
        for u,p in [('','123456'),('user','12345')]: self.assertFalse(auth.register_user(u,p)[0])
        with database.get_connection() as c: count=c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        c.close(); self.assertEqual(count,0)

    def test_I05_business_flow(self):
        """Создание рецепта, подбор, поиск, покупки и план взаимодействуют с SQLite."""
        auth.register_user('user','123456'); uid=auth.login_user('user','123456')['id']
        self.assertTrue(recipes.create_recipe(uid,'Суп','',10,[('Salt',2),('Water',1)])[0]); rid=recipes.get_my_recipes(uid)[0][0]
        self.assertTrue(pantry.add_product(uid,'Salt',1)[0]); self.assertEqual(recipes.find_recipes(uid)[0]['missing'],['Water'])
        self.assertEqual(meal.search_recipes('СУП')[0][0],rid); self.assertEqual(recipes.search_recipes_full('суп')[0]['id'],rid)
        self.assertTrue(shopping.add_shopping_item(uid,'Water',1)[0]); item=shopping.get_shopping_list(uid)[0][0]; self.assertTrue(shopping.toggle_purchased(item,uid)[0]); self.assertEqual(recipes.find_recipes(uid)[0]['missing'],[])
        self.assertTrue(meal.add_meal_plan(uid,rid,'01.02.2027','Обед')[0]); self.assertFalse(meal.add_meal_plan(uid,rid,'01.02.2027','Обед')[0]); self.assertTrue(recipes.delete_recipe(rid,uid)[0]); self.assertEqual(meal.get_meal_plans(uid),[])
