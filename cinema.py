import sys
import json
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# -------------------------- БАЗА ДАННЫХ --------------------------
def init_db():
    conn = sqlite3.connect('cinema.db')
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT,
            blocked INTEGER
        );
        CREATE TABLE IF NOT EXISTS theaters (
            id INTEGER PRIMARY KEY,
            name TEXT,
            location TEXT,
            status TEXT
        );
        CREATE TABLE IF NOT EXISTS screens (
            id INTEGER PRIMARY KEY,
            name TEXT,
            rows INTEGER,
            cols INTEGER,
            theater_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS seats (
            id INTEGER PRIMARY KEY,
            row_num INTEGER,
            col_num INTEGER,
            screen_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY,
            title TEXT,
            genre TEXT,
            duration INTEGER,
            rating REAL,
            description TEXT
        );
        CREATE TABLE IF NOT EXISTS showtimes (
            id INTEGER PRIMARY KEY,
            movie_id INTEGER,
            theater_id INTEGER,
            screen_id INTEGER,
            start_time TEXT,
            price REAL
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            showtime_id INTEGER,
            seats TEXT,
            booking_time TEXT
        );
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            movie_id INTEGER
        );
    ''')
    # Добавить тестового админа
    c.execute("SELECT * FROM users WHERE role='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (name, email, password, role, blocked) VALUES (?,?,?,?,?)",
                  ('Admin', 'admin@admin.com', 'admin123', 'admin', 0))
        c.execute("INSERT INTO theaters (name, location, status) VALUES (?,?,?)",
                  ('Киноцентр', 'Москва', 'approved'))
        theater_id = c.lastrowid
        c.execute("INSERT INTO screens (name, rows, cols, theater_id) VALUES (?,?,?,?)",
                  ('Зал 1', 5, 6, theater_id))
        screen_id = c.lastrowid
        for r in range(1, 6):
            for c_ in range(1, 7):
                c.execute("INSERT INTO seats (row_num, col_num, screen_id) VALUES (?,?,?)",
                          (r, c_, screen_id))
        c.execute("INSERT INTO movies (title, genre, duration, rating, description) VALUES (?,?,?,?,?)",
                  ('Дюна: Часть вторая', 'Фантастика', 166, 8.5, 'Эпическое продолжение'))
        movie_id = c.lastrowid
        start = datetime.now().replace(hour=18, minute=0).strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO showtimes (movie_id, theater_id, screen_id, start_time, price) VALUES (?,?,?,?,?)",
                  (movie_id, theater_id, screen_id, start, 15.0))
    conn.commit()
    conn.close()

# -------------------------- СТИЛИ (QSS) --------------------------
STYLE = """
QMainWindow { background-color: #f4f6f9; }
QLabel#title { font-size: 24px; font-weight: bold; color: #2c3e50; padding: 10px; }
QPushButton { background-color: #3498db; color: white; border: none; border-radius: 5px; padding: 8px 16px; font-weight: bold; }
QPushButton:hover { background-color: #2980b9; }
QPushButton:pressed { background-color: #1c6ea4; }
QPushButton#danger { background-color: #e74c3c; }
QPushButton#danger:hover { background-color: #c0392b; }
QPushButton#success { background-color: #2ecc71; }
QPushButton#success:hover { background-color: #27ae60; }
QTableWidget { gridline-color: #ddd; background-color: white; alternate-background-color: #f9f9f9; selection-background-color: #3498db; }
QHeaderView::section { background-color: #34495e; color: white; padding: 5px; border: none; }
QTabWidget::pane { border: 1px solid #ccc; background: white; border-radius: 5px; }
QTabBar::tab { background: #ecf0f1; padding: 8px 16px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; }
QTabBar::tab:selected { background: #3498db; color: white; }
QLineEdit, QTextEdit, QComboBox { padding: 6px; border: 1px solid #ddd; border-radius: 4px; }
"""

# -------------------------- ГЛАВНОЕ ОКНО --------------------------
class CinemaApp(QMainWindow):
    def __init__(self):
        super().__init__()
        init_db()
        self.setWindowTitle("Система управления кинотеатром")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet(STYLE)
        self.current_user = None
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        self.show_login()

    def show_login(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        title = QLabel("🎬 Добро пожаловать в CinemaSystem")
        title.setObjectName("title")
        layout.addWidget(title)

        form = QFormLayout()
        self.login_email = QLineEdit()
        self.login_email.setPlaceholderText("email@example.com")
        self.login_password = QLineEdit()
        self.login_password.setEchoMode(QLineEdit.Password)
        form.addRow("Email:", self.login_email)
        form.addRow("Пароль:", self.login_password)
        layout.addLayout(form)

        btn_login = QPushButton("Войти")
        btn_login.clicked.connect(self.do_login)
        btn_register = QPushButton("Регистрация")
        btn_register.clicked.connect(self.show_register)
        layout.addWidget(btn_login)
        layout.addWidget(btn_register)

        widget.setLayout(layout)
        self.stacked_widget.addWidget(widget)
        self.stacked_widget.setCurrentWidget(widget)

    def do_login(self):
        email = self.login_email.text()
        pwd = self.login_password.text()
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name, role, blocked FROM users WHERE email=? AND password=?", (email, pwd))
        user = c.fetchone()
        conn.close()
        if user and not user[3]:
            self.current_user = {'id': user[0], 'name': user[1], 'role': user[2]}
            if user[2] == 'admin':
                self.show_admin_panel()
            else:
                self.show_user_panel()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверные данные или аккаунт заблокирован")

    def show_register(self):
        widget = QWidget()
        layout = QVBoxLayout()
        title = QLabel("Регистрация нового пользователя")
        title.setObjectName("title")
        layout.addWidget(title)

        form = QFormLayout()
        self.reg_name = QLineEdit()
        self.reg_email = QLineEdit()
        self.reg_password = QLineEdit()
        self.reg_password.setEchoMode(QLineEdit.Password)
        form.addRow("Имя:", self.reg_name)
        form.addRow("Email:", self.reg_email)
        form.addRow("Пароль:", self.reg_password)
        layout.addLayout(form)

        btn_reg = QPushButton("Зарегистрироваться")
        btn_reg.clicked.connect(self.do_register)
        btn_back = QPushButton("Назад")
        btn_back.clicked.connect(self.show_login)
        layout.addWidget(btn_reg)
        layout.addWidget(btn_back)

        widget.setLayout(layout)
        self.stacked_widget.addWidget(widget)
        self.stacked_widget.setCurrentWidget(widget)

    def do_register(self):
        name = self.reg_name.text()
        email = self.reg_email.text()
        pwd = self.reg_password.text()
        if not name or not email or not pwd:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (name, email, password, role, blocked) VALUES (?,?,?,?,?)",
                      (name, email, pwd, 'user', 0))
            conn.commit()
            QMessageBox.information(self, "Успех", "Регистрация пройдена. Войдите.")
            self.show_login()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Email уже существует")
        finally:
            conn.close()

    # ------------------- АДМИН ПАНЕЛЬ -------------------
    def show_admin_panel(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_users_tab(), "👥 Пользователи")
        self.tabs.addTab(self.create_theaters_tab(), "🏢 Театры и залы")
        self.tabs.addTab(self.create_movies_tab(), "🎬 Фильмы")
        self.tabs.addTab(self.create_showtimes_tab(), "📅 Сеансы")
        self.tabs.addTab(self.create_stats_tab(), "📊 Статистика")

        main_widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Администратор: {self.current_user['name']}"))
        layout.addWidget(self.tabs)
        btn_logout = QPushButton("Выйти")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout)
        main_widget.setLayout(layout)
        self.stacked_widget.addWidget(main_widget)
        self.stacked_widget.setCurrentWidget(main_widget)

    def create_users_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(["ID", "Имя", "Email", "Заблокирован"])
        layout.addWidget(self.users_table)

        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_users)
        layout.addWidget(btn_refresh)

        btn_block = QPushButton("Заблокировать выбранного")
        btn_block.clicked.connect(self.block_user)
        btn_block.setObjectName("danger")
        btn_unblock = QPushButton("Разблокировать")
        btn_unblock.clicked.connect(self.unblock_user)
        layout.addWidget(btn_block)
        layout.addWidget(btn_unblock)

        tab.setLayout(layout)
        self.load_users()
        return tab

    def load_users(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name, email, blocked FROM users")
        users = c.fetchall()
        conn.close()
        self.users_table.setRowCount(len(users))
        for i, (uid, name, email, blocked) in enumerate(users):
            self.users_table.setItem(i, 0, QTableWidgetItem(str(uid)))
            self.users_table.setItem(i, 1, QTableWidgetItem(name))
            self.users_table.setItem(i, 2, QTableWidgetItem(email))
            self.users_table.setItem(i, 3, QTableWidgetItem("Да" if blocked else "Нет"))

    def block_user(self):
        row = self.users_table.currentRow()
        if row < 0:
            return
        uid = int(self.users_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("UPDATE users SET blocked=1 WHERE id=? AND role!='admin'", (uid,))
        conn.commit()
        conn.close()
        self.load_users()

    def unblock_user(self):
        row = self.users_table.currentRow()
        if row < 0:
            return
        uid = int(self.users_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("UPDATE users SET blocked=0 WHERE id=?", (uid,))
        conn.commit()
        conn.close()
        self.load_users()

    def create_theaters_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.theaters_table = QTableWidget()
        self.theaters_table.setColumnCount(4)
        self.theaters_table.setHorizontalHeaderLabels(["ID", "Название", "Локация", "Статус"])
        layout.addWidget(self.theaters_table)

        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_theaters)
        layout.addWidget(btn_refresh)

        btn_approve = QPushButton("Одобрить выбранный театр")
        btn_approve.clicked.connect(self.approve_theater)
        btn_reject = QPushButton("Отклонить")
        btn_reject.clicked.connect(self.reject_theater)
        layout.addWidget(btn_approve)
        layout.addWidget(btn_reject)

        # Добавление зала
        add_screen_group = QGroupBox("Добавить зал в театр")
        form = QFormLayout()
        self.screen_theater = QComboBox()
        self.screen_name = QLineEdit()
        self.screen_rows = QSpinBox()
        self.screen_rows.setRange(1, 20)
        self.screen_cols = QSpinBox()
        self.screen_cols.setRange(1, 30)
        form.addRow("Театр:", self.screen_theater)
        form.addRow("Название зала:", self.screen_name)
        form.addRow("Ряды:", self.screen_rows)
        form.addRow("Места в ряду:", self.screen_cols)
        add_screen_group.setLayout(form)
        btn_add_screen = QPushButton("Создать зал")
        btn_add_screen.clicked.connect(self.add_screen)
        layout.addWidget(add_screen_group)
        layout.addWidget(btn_add_screen)

        tab.setLayout(layout)
        self.load_theaters()
        self.load_theater_combo()
        return tab

    def load_theaters(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name, location, status FROM theaters")
        theaters = c.fetchall()
        conn.close()
        self.theaters_table.setRowCount(len(theaters))
        for i, (tid, name, loc, status) in enumerate(theaters):
            self.theaters_table.setItem(i, 0, QTableWidgetItem(str(tid)))
            self.theaters_table.setItem(i, 1, QTableWidgetItem(name))
            self.theaters_table.setItem(i, 2, QTableWidgetItem(loc))
            self.theaters_table.setItem(i, 3, QTableWidgetItem(status))

    def load_theater_combo(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name FROM theaters")
        theaters = c.fetchall()
        conn.close()
        self.screen_theater.clear()
        for tid, name in theaters:
            self.screen_theater.addItem(f"{name} ({tid})", tid)

    def approve_theater(self):
        row = self.theaters_table.currentRow()
        if row < 0:
            return
        tid = int(self.theaters_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("UPDATE theaters SET status='approved' WHERE id=?", (tid,))
        conn.commit()
        conn.close()
        self.load_theaters()

    def reject_theater(self):
        row = self.theaters_table.currentRow()
        if row < 0:
            return
        tid = int(self.theaters_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("UPDATE theaters SET status='rejected' WHERE id=?", (tid,))
        conn.commit()
        conn.close()
        self.load_theaters()

    def add_screen(self):
        theater_id = self.screen_theater.currentData()
        name = self.screen_name.text()
        rows = self.screen_rows.value()
        cols = self.screen_cols.value()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название зала")
            return
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("INSERT INTO screens (name, rows, cols, theater_id) VALUES (?,?,?,?)",
                  (name, rows, cols, theater_id))
        screen_id = c.lastrowid
        for r in range(1, rows+1):
            for c_ in range(1, cols+1):
                c.execute("INSERT INTO seats (row_num, col_num, screen_id) VALUES (?,?,?)",
                          (r, c_, screen_id))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Успех", "Зал добавлен")
        self.screen_name.clear()

    def create_movies_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.movies_table = QTableWidget()
        self.movies_table.setColumnCount(5)
        self.movies_table.setHorizontalHeaderLabels(["ID", "Название", "Жанр", "Длит.", "Рейтинг"])
        layout.addWidget(self.movies_table)

        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_movies)
        layout.addWidget(btn_refresh)

        add_form = QGroupBox("Добавить фильм")
        form_layout = QFormLayout()
        self.movie_title = QLineEdit()
        self.movie_genre = QLineEdit()
        self.movie_duration = QSpinBox()
        self.movie_duration.setRange(30, 300)
        self.movie_rating = QDoubleSpinBox()
        self.movie_rating.setRange(0, 10)
        self.movie_rating.setSingleStep(0.1)
        self.movie_desc = QTextEdit()
        form_layout.addRow("Название:", self.movie_title)
        form_layout.addRow("Жанр:", self.movie_genre)
        form_layout.addRow("Длительность (мин):", self.movie_duration)
        form_layout.addRow("Рейтинг:", self.movie_rating)
        form_layout.addRow("Описание:", self.movie_desc)
        add_form.setLayout(form_layout)
        layout.addWidget(add_form)

        btn_add = QPushButton("Добавить фильм")
        btn_add.clicked.connect(self.add_movie)
        layout.addWidget(btn_add)

        tab.setLayout(layout)
        self.load_movies()
        return tab

    def load_movies(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, title, genre, duration, rating FROM movies")
        movies = c.fetchall()
        conn.close()
        self.movies_table.setRowCount(len(movies))
        for i, (mid, title, genre, dur, rating) in enumerate(movies):
            self.movies_table.setItem(i, 0, QTableWidgetItem(str(mid)))
            self.movies_table.setItem(i, 1, QTableWidgetItem(title))
            self.movies_table.setItem(i, 2, QTableWidgetItem(genre))
            self.movies_table.setItem(i, 3, QTableWidgetItem(str(dur)))
            self.movies_table.setItem(i, 4, QTableWidgetItem(str(rating)))

    def add_movie(self):
        title = self.movie_title.text()
        genre = self.movie_genre.text()
        duration = self.movie_duration.value()
        rating = self.movie_rating.value()
        desc = self.movie_desc.toPlainText()
        if not title or not genre:
            QMessageBox.warning(self, "Ошибка", "Заполните название и жанр")
            return
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("INSERT INTO movies (title, genre, duration, rating, description) VALUES (?,?,?,?,?)",
                  (title, genre, duration, rating, desc))
        conn.commit()
        conn.close()
        self.load_movies()
        self.movie_title.clear()
        self.movie_genre.clear()
        self.movie_desc.clear()
        QMessageBox.information(self, "Успех", "Фильм добавлен")

    def create_showtimes_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.showtimes_table = QTableWidget()
        self.showtimes_table.setColumnCount(6)
        self.showtimes_table.setHorizontalHeaderLabels(["ID", "Фильм", "Театр", "Зал", "Время", "Цена"])
        layout.addWidget(self.showtimes_table)

        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_showtimes)
        layout.addWidget(btn_refresh)

        add_group = QGroupBox("Назначить сеанс")
        form = QFormLayout()
        self.st_movie = QComboBox()
        self.st_theater = QComboBox()
        self.st_screen = QComboBox()
        self.st_time = QDateTimeEdit()
        self.st_time.setDateTime(QDateTime.currentDateTime())
        self.st_price = QDoubleSpinBox()
        self.st_price.setRange(0, 1000)
        form.addRow("Фильм:", self.st_movie)
        form.addRow("Театр:", self.st_theater)
        form.addRow("Зал:", self.st_screen)
        form.addRow("Время:", self.st_time)
        form.addRow("Цена:", self.st_price)
        add_group.setLayout(form)
        layout.addWidget(add_group)

        btn_add_show = QPushButton("Добавить сеанс")
        btn_add_show.clicked.connect(self.add_showtime)
        layout.addWidget(btn_add_show)

        self.load_movies_combo()
        self.load_theaters_combo()
        self.st_theater.currentIndexChanged.connect(self.load_screens_combo)
        tab.setLayout(layout)
        self.load_showtimes()
        return tab

    def load_movies_combo(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, title FROM movies")
        movies = c.fetchall()
        conn.close()
        self.st_movie.clear()
        for mid, title in movies:
            self.st_movie.addItem(title, mid)

    def load_theaters_combo(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name FROM theaters WHERE status='approved'")
        theaters = c.fetchall()
        conn.close()
        self.st_theater.clear()
        for tid, name in theaters:
            self.st_theater.addItem(name, tid)

    def load_screens_combo(self):
        theater_id = self.st_theater.currentData()
        if not theater_id:
            return
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name FROM screens WHERE theater_id=?", (theater_id,))
        screens = c.fetchall()
        conn.close()
        self.st_screen.clear()
        for sid, name in screens:
            self.st_screen.addItem(name, sid)

    def load_showtimes(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute('''SELECT s.id, m.title, t.name, sc.name, s.start_time, s.price 
                     FROM showtimes s
                     JOIN movies m ON s.movie_id=m.id
                     JOIN theaters t ON s.theater_id=t.id
                     JOIN screens sc ON s.screen_id=sc.id''')
        showtimes = c.fetchall()
        conn.close()
        self.showtimes_table.setRowCount(len(showtimes))
        for i, (sid, movie, theater, screen, start, price) in enumerate(showtimes):
            self.showtimes_table.setItem(i, 0, QTableWidgetItem(str(sid)))
            self.showtimes_table.setItem(i, 1, QTableWidgetItem(movie))
            self.showtimes_table.setItem(i, 2, QTableWidgetItem(theater))
            self.showtimes_table.setItem(i, 3, QTableWidgetItem(screen))
            self.showtimes_table.setItem(i, 4, QTableWidgetItem(start))
            self.showtimes_table.setItem(i, 5, QTableWidgetItem(str(price)))

    def add_showtime(self):
        movie_id = self.st_movie.currentData()
        theater_id = self.st_theater.currentData()
        screen_id = self.st_screen.currentData()
        start_time = self.st_time.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        price = self.st_price.value()
        if not screen_id:
            QMessageBox.warning(self, "Ошибка", "Выберите зал")
            return
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("INSERT INTO showtimes (movie_id, theater_id, screen_id, start_time, price) VALUES (?,?,?,?,?)",
                  (movie_id, theater_id, screen_id, start_time, price))
        conn.commit()
        conn.close()
        self.load_showtimes()
        QMessageBox.information(self, "Успех", "Сеанс добавлен")

    def create_stats_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.stats_label = QLabel()
        layout.addWidget(self.stats_label)
        btn_refresh = QPushButton("Обновить статистику")
        btn_refresh.clicked.connect(self.load_stats)
        layout.addWidget(btn_refresh)
        tab.setLayout(layout)
        self.load_stats()
        return tab

    def load_stats(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM bookings")
        total_bookings = c.fetchone()[0]
        c.execute('''SELECT SUM(price * (LENGTH(seats)-LENGTH(REPLACE(seats,',',''))+1)) 
                     FROM bookings b JOIN showtimes s ON b.showtime_id=s.id''')
        total_revenue = c.fetchone()[0] or 0
        conn.close()
        self.stats_label.setText(f"📊 Общее количество бронирований: {total_bookings}\n💰 Общая выручка: {total_revenue:.2f} руб.")

    # ------------------- ПОЛЬЗОВАТЕЛЬСКАЯ ПАНЕЛЬ -------------------
    def show_user_panel(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_user_movies_tab(), "🎬 Фильмы")
        self.tabs.addTab(self.create_user_theaters_tab(), "🏢 Театры")
        self.tabs.addTab(self.create_user_bookings_tab(), "🎟️ Мои билеты")
        self.tabs.addTab(self.create_user_favorites_tab(), "❤️ Избранное")

        main_widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Пользователь: {self.current_user['name']}"))
        layout.addWidget(self.tabs)
        btn_logout = QPushButton("Выйти")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout)
        main_widget.setLayout(layout)
        self.stacked_widget.addWidget(main_widget)
        self.stacked_widget.setCurrentWidget(main_widget)

    def create_user_movies_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.user_movies_table = QTableWidget()
        self.user_movies_table.setColumnCount(4)
        self.user_movies_table.setHorizontalHeaderLabels(["ID", "Название", "Жанр", "Рейтинг"])
        self.user_movies_table.cellDoubleClicked.connect(self.show_movie_details)
        layout.addWidget(self.user_movies_table)

        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_user_movies)
        layout.addWidget(btn_refresh)

        btn_fav = QPushButton("Добавить в избранное")
        btn_fav.clicked.connect(self.add_favorite)
        layout.addWidget(btn_fav)

        btn_book = QPushButton("Забронировать билеты")
        btn_book.clicked.connect(self.start_booking)
        layout.addWidget(btn_book)

        tab.setLayout(layout)
        self.load_user_movies()
        return tab

    def load_user_movies(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, title, genre, rating FROM movies")
        movies = c.fetchall()
        conn.close()
        self.user_movies_table.setRowCount(len(movies))
        for i, (mid, title, genre, rating) in enumerate(movies):
            self.user_movies_table.setItem(i, 0, QTableWidgetItem(str(mid)))
            self.user_movies_table.setItem(i, 1, QTableWidgetItem(title))
            self.user_movies_table.setItem(i, 2, QTableWidgetItem(genre))
            self.user_movies_table.setItem(i, 3, QTableWidgetItem(str(rating)))

    def show_movie_details(self, row, col):
        movie_id = int(self.user_movies_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT title, genre, duration, rating, description FROM movies WHERE id=?", (movie_id,))
        movie = c.fetchone()
        conn.close()
        if movie:
            text = f"Название: {movie[0]}\nЖанр: {movie[1]}\nДлительность: {movie[2]} мин\nРейтинг: {movie[3]}\nОписание: {movie[4]}"
            QMessageBox.information(self, "Информация о фильме", text)

    def add_favorite(self):
        row = self.user_movies_table.currentRow()
        if row < 0:
            return
        movie_id = int(self.user_movies_table.item(row, 0).text())
        user_id = self.current_user['id']
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO favorites (user_id, movie_id) VALUES (?,?)", (user_id, movie_id))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Успех", "Фильм добавлен в избранное")

    def start_booking(self):
        row = self.user_movies_table.currentRow()
        if row < 0:
            return
        movie_id = int(self.user_movies_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute('''SELECT s.id, t.name, sc.name, s.start_time, s.price 
                     FROM showtimes s
                     JOIN theaters t ON s.theater_id=t.id
                     JOIN screens sc ON s.screen_id=sc.id
                     WHERE s.movie_id=? AND t.status='approved' AND datetime(s.start_time) > datetime('now')''', (movie_id,))
        showtimes = c.fetchall()
        conn.close()
        if not showtimes:
            QMessageBox.information(self, "Нет сеансов", "Нет доступных сеансов для этого фильма")
            return
        # Диалог выбора сеанса
        items = [f"{st[1]} - {st[2]} - {st[3]} - {st[4]} руб." for st in showtimes]
        choice, ok = QInputDialog.getItem(self, "Выбор сеанса", "Доступные сеансы:", items, 0, False)
        if ok and choice:
            idx = items.index(choice)
            showtime_id = showtimes[idx][0]
            self.show_seat_selector(showtime_id)

    def show_seat_selector(self, showtime_id):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT screen_id, price FROM showtimes WHERE id=?", (showtime_id,))
        screen_id, price = c.fetchone()
        c.execute("SELECT rows, cols FROM screens WHERE id=?", (screen_id,))
        rows, cols = c.fetchone()
        c.execute("SELECT seats FROM bookings WHERE showtime_id=?", (showtime_id,))
        booked = []
        for row in c.fetchall():
            booked.extend(json.loads(row[0]))
        conn.close()

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Выбор мест - цена {price} руб.")
        dialog.setModal(True)
        layout = QVBoxLayout()

        screen_label = QLabel("ЭКРАН")
        screen_label.setAlignment(Qt.AlignCenter)
        screen_label.setStyleSheet("background-color: #343a40; color: white; padding: 10px; margin: 10px; border-radius: 5px;")
        layout.addWidget(screen_label)

        grid_layout = QGridLayout()
        selected_seats = []

        buttons = {}
        for r in range(1, rows+1):
            row_label = QLabel(f"Ряд {r}")
            row_label.setAlignment(Qt.AlignCenter)
            grid_layout.addWidget(row_label, r, 0)
            for c_ in range(1, cols+1):
                btn = QPushButton(str(c_))
                btn.setFixedSize(40, 40)
                btn.setCheckable(True)
                coords = [r, c_]
                if coords in booked:
                    btn.setEnabled(False)
                    btn.setStyleSheet("background-color: #dc3545; color: white;")
                else:
                    btn.toggled.connect(lambda checked, b=btn, pos=coords: self.toggle_seat(checked, pos, selected_seats, b))
                grid_layout.addWidget(btn, r, c_)
                buttons[(r,c_)] = btn

        layout.addLayout(grid_layout)

        btn_confirm = QPushButton("Подтвердить бронирование")
        btn_confirm.clicked.connect(lambda: self.confirm_booking(showtime_id, selected_seats, dialog))
        layout.addWidget(btn_confirm)

        dialog.setLayout(layout)
        dialog.exec_()

    def toggle_seat(self, checked, pos, selected_seats, btn):
        if checked:
            selected_seats.append(pos)
            btn.setStyleSheet("background-color: #ffc107; color: black;")
        else:
            selected_seats.remove(pos)
            btn.setStyleSheet("")

    def confirm_booking(self, showtime_id, seats, dialog):
        if not seats:
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы одно место")
            return
        total_price = len(seats) * 15.0  # позже можно реальную цену из showtime
        reply = QMessageBox.question(self, "Подтверждение", f"Выбрано мест: {len(seats)}. Итого: {total_price} руб. Подтвердить?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = sqlite3.connect('cinema.db')
            c = conn.cursor()
            c.execute("SELECT price FROM showtimes WHERE id=?", (showtime_id,))
            price = c.fetchone()[0]
            seats_json = json.dumps(seats)
            booking_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO bookings (user_id, showtime_id, seats, booking_time) VALUES (?,?,?,?)",
                      (self.current_user['id'], showtime_id, seats_json, booking_time))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Успех", "Бронирование успешно!")
            dialog.accept()

    def create_user_theaters_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.theaters_user_table = QTableWidget()
        self.theaters_user_table.setColumnCount(3)
        self.theaters_user_table.setHorizontalHeaderLabels(["ID", "Название", "Локация"])
        layout.addWidget(self.theaters_user_table)
        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_user_theaters)
        layout.addWidget(btn_refresh)
        tab.setLayout(layout)
        self.load_user_theaters()
        return tab

    def load_user_theaters(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("SELECT id, name, location FROM theaters WHERE status='approved'")
        theaters = c.fetchall()
        conn.close()
        self.theaters_user_table.setRowCount(len(theaters))
        for i, (tid, name, loc) in enumerate(theaters):
            self.theaters_user_table.setItem(i, 0, QTableWidgetItem(str(tid)))
            self.theaters_user_table.setItem(i, 1, QTableWidgetItem(name))
            self.theaters_user_table.setItem(i, 2, QTableWidgetItem(loc))

    def create_user_bookings_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.bookings_table = QTableWidget()
        self.bookings_table.setColumnCount(5)
        self.bookings_table.setHorizontalHeaderLabels(["ID", "Фильм", "Время", "Места", "Цена"])
        layout.addWidget(self.bookings_table)
        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_user_bookings)
        layout.addWidget(btn_refresh)
        btn_ticket = QPushButton("Скачать билет (PDF)")
        btn_ticket.clicked.connect(self.download_ticket)
        layout.addWidget(btn_ticket)
        tab.setLayout(layout)
        self.load_user_bookings()
        return tab

    def load_user_bookings(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute('''SELECT b.id, m.title, s.start_time, b.seats, s.price
                     FROM bookings b
                     JOIN showtimes s ON b.showtime_id=s.id
                     JOIN movies m ON s.movie_id=m.id
                     WHERE b.user_id=?''', (self.current_user['id'],))
        bookings = c.fetchall()
        conn.close()
        self.bookings_table.setRowCount(len(bookings))
        for i, (bid, title, start, seats_json, price) in enumerate(bookings):
            seats = json.loads(seats_json)
            seats_str = ", ".join([f"{r}-{c}" for r,c in seats])
            total_price = len(seats) * price
            self.bookings_table.setItem(i, 0, QTableWidgetItem(str(bid)))
            self.bookings_table.setItem(i, 1, QTableWidgetItem(title))
            self.bookings_table.setItem(i, 2, QTableWidgetItem(start))
            self.bookings_table.setItem(i, 3, QTableWidgetItem(seats_str))
            self.bookings_table.setItem(i, 4, QTableWidgetItem(f"{total_price:.2f} руб."))

    def download_ticket(self):
        row = self.bookings_table.currentRow()
        if row < 0:
            return
        booking_id = int(self.bookings_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute('''SELECT m.title, t.name, t.location, sc.name, s.start_time, b.seats, s.price
                     FROM bookings b
                     JOIN showtimes s ON b.showtime_id=s.id
                     JOIN movies m ON s.movie_id=m.id
                     JOIN theaters t ON s.theater_id=t.id
                     JOIN screens sc ON s.screen_id=sc.id
                     WHERE b.id=?''', (booking_id,))
        booking = c.fetchone()
        conn.close()
        if not booking:
            return
        title, theater_name, location, screen_name, start_time, seats_json, price = booking
        seats = json.loads(seats_json)
        seats_str = ", ".join([f"{r} ряд {c} место" for r,c in seats])
        total = len(seats) * price

        # Создаём PDF (используя reportlab, но можно и текстовый файл)
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        c = canvas.Canvas(tmp.name, pagesize=A4)
        c.drawString(100, 800, f"БИЛЕТ В КИНО № {booking_id}")
        c.drawString(100, 770, f"Фильм: {title}")
        c.drawString(100, 740, f"Театр: {theater_name} ({location})")
        c.drawString(100, 710, f"Зал: {screen_name}")
        c.drawString(100, 680, f"Время: {start_time}")
        c.drawString(100, 650, f"Места: {seats_str}")
        c.drawString(100, 620, f"Цена: {total:.2f} руб.")
        c.save()
        tmp.close()
        QDesktopServices.openUrl(QUrl.fromLocalFile(tmp.name))

    def create_user_favorites_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.fav_table = QTableWidget()
        self.fav_table.setColumnCount(3)
        self.fav_table.setHorizontalHeaderLabels(["ID", "Название", "Жанр"])
        layout.addWidget(self.fav_table)
        btn_refresh = QPushButton("Обновить")
        btn_refresh.clicked.connect(self.load_favorites)
        layout.addWidget(btn_refresh)
        btn_remove = QPushButton("Удалить из избранного")
        btn_remove.clicked.connect(self.remove_favorite)
        layout.addWidget(btn_remove)
        tab.setLayout(layout)
        self.load_favorites()
        return tab

    def load_favorites(self):
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute('''SELECT m.id, m.title, m.genre FROM favorites f
                     JOIN movies m ON f.movie_id=m.id
                     WHERE f.user_id=?''', (self.current_user['id'],))
        favs = c.fetchall()
        conn.close()
        self.fav_table.setRowCount(len(favs))
        for i, (mid, title, genre) in enumerate(favs):
            self.fav_table.setItem(i, 0, QTableWidgetItem(str(mid)))
            self.fav_table.setItem(i, 1, QTableWidgetItem(title))
            self.fav_table.setItem(i, 2, QTableWidgetItem(genre))

    def remove_favorite(self):
        row = self.fav_table.currentRow()
        if row < 0:
            return
        movie_id = int(self.fav_table.item(row, 0).text())
        conn = sqlite3.connect('cinema.db')
        c = conn.cursor()
        c.execute("DELETE FROM favorites WHERE user_id=? AND movie_id=?", (self.current_user['id'], movie_id))
        conn.commit()
        conn.close()
        self.load_favorites()

    def logout(self):
        self.current_user = None
        self.stacked_widget.clear()
        self.show_login()

# -------------------------- ЗАПУСК --------------------------
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = CinemaApp()
    window.show()
    sys.exit(app.exec_())