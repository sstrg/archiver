import customtkinter as ctk

from tkinter import messagebox

from database import Database
from archiver import Архиватор


class RegisterWindow(ctk.CTkToplevel):

    def __init__(self, parent, db):
        super().__init__(parent)

        self.db = db

        self.title("Регистрация")
        self.geometry("400x350")

        self.label = ctk.CTkLabel(
            self,
            text="Регистрация",
            font=("Arial", 28, "bold")
        )
        self.label.pack(pady=20)

        self.username = ctk.CTkEntry(
            self,
            placeholder_text="Логин",
            height=45
        )
        self.username.pack(fill="x", padx=30, pady=10)

        self.password = ctk.CTkEntry(
            self,
            placeholder_text="Пароль",
            show="*",
            height=45
        )
        self.password.pack(fill="x", padx=30, pady=10)

        self.register_btn = ctk.CTkButton(
            self,
            text="Создать аккаунт",
            height=45,
            command=self.register
        )
        self.register_btn.pack(fill="x", padx=30, pady=20)

    def register(self):

        username = self.username.get()
        password = self.password.get()

        if not username or not password:
            messagebox.showerror(
                "Ошибка",
                "Заполните все поля"
            )
            return

        success = self.db.register_user(
            username,
            password
        )

        if success:
            messagebox.showinfo(
                "Успех",
                "Аккаунт создан"
            )
            self.destroy()
        else:
            messagebox.showerror(
                "Ошибка",
                "Пользователь уже существует"
            )


class LoginWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.db = Database()

        self.title("Вход")
        self.geometry("450x450")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.label = ctk.CTkLabel(
            self,
            text="Архиватор",
            font=("Arial", 34, "bold")
        )
        self.label.pack(pady=30)

        self.username = ctk.CTkEntry(
            self,
            placeholder_text="Логин",
            height=45
        )
        self.username.pack(fill="x", padx=40, pady=10)

        self.password = ctk.CTkEntry(
            self,
            placeholder_text="Пароль",
            show="*",
            height=45
        )
        self.password.pack(fill="x", padx=40, pady=10)

        self.login_btn = ctk.CTkButton(
            self,
            text="Войти",
            height=50,
            command=self.login
        )
        self.login_btn.pack(fill="x", padx=40, pady=15)

        self.register_btn = ctk.CTkButton(
            self,
            text="Регистрация",
            height=50,
            fg_color="#444",
            command=self.open_register
        )
        self.register_btn.pack(fill="x", padx=40)

    def open_register(self):

        RegisterWindow(self, self.db)

    def login(self):

        username = self.username.get()
        password = self.password.get()

        user_id = self.db.login_user(
            username,
            password
        )

        if user_id:

            self.destroy()

            app = Архиватор(user_id)
            app.mainloop()

        else:

            messagebox.showerror(
                "Ошибка",
                "Неверный логин или пароль"
            )