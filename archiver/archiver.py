import os
import threading
import zipfile
import customtkinter as ctk
import pyzipper

from tkinter import filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD

from database import Database


class Архиватор(TkinterDnD.Tk):

    def __init__(self, user_id):
        super().__init__()

        self.user_id = user_id
        self.db = Database()

        self.title("Архиватор")
        self.geometry("950x700")

        self.files = []

        self.build_ui()

    def build_ui(self):

        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Архиватор",
            font=("Arial", 30, "bold")
        )
        self.title_label.pack(pady=20)

        self.drop_area = ctk.CTkTextbox(
            self.main_frame,
            height=120
        )
        self.drop_area.pack(fill="x", padx=20, pady=10)

        self.drop_area.insert("0.0", "Перетащите файлы сюда")
        self.drop_area.configure(state="disabled")

        self.drop_area.drop_target_register(DND_FILES)
        self.drop_area.dnd_bind("<<Drop>>", self.drop)

        self.select_btn = ctk.CTkButton(
            self.main_frame,
            text="Выбрать файлы",
            command=self.select_files
        )
        self.select_btn.pack(pady=10)

        self.password_entry = ctk.CTkEntry(
            self.main_frame,
            placeholder_text="Пароль для архива",
            show="*"
        )
        self.password_entry.pack(fill="x", padx=20, pady=10)

        self.archive_btn = ctk.CTkButton(
            self.main_frame,
            text="Создать архив",
            command=self.create_archive
        )
        self.archive_btn.pack(pady=10)

        self.extract_btn = ctk.CTkButton(
            self.main_frame,
            text="Распаковать архив",
            command=self.extract_archive
        )
        self.extract_btn.pack(pady=10)

        self.view_btn = ctk.CTkButton(
            self.main_frame,
            text="Просмотр архива",
            command=self.view_archive
        )
        self.view_btn.pack(pady=10)

        self.history_btn = ctk.CTkButton(
            self.main_frame,
            text="История",
            command=self.show_history
        )
        self.history_btn.pack(pady=10)

        self.progress = ctk.CTkProgressBar(self.main_frame)
        self.progress.pack(fill="x", padx=20, pady=20)
        self.progress.set(0)

        self.files_frame = ctk.CTkScrollableFrame(
            self.main_frame,
            height=260
        )
        self.files_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    def refresh_files_view(self):

        for widget in self.files_frame.winfo_children():
            widget.destroy()

        for file in self.files:

            filename = os.path.basename(file)

            ext = os.path.splitext(filename)[1].lower()

            icon = "📄"

            if ext in [".png", ".jpg", ".jpeg", ".gif"]:
                icon = "🖼️"
            elif ext in [".mp4", ".mov", ".avi"]:
                icon = "🎬"
            elif ext in [".mp3", ".wav"]:
                icon = "🎵"
            elif ext in [".zip", ".rar", ".7z"]:
                icon = "🗜️"
            elif ext == ".pdf":
                icon = "📕"
            elif ext in [".py", ".js", ".cpp", ".html"]:
                icon = "💻"

            card = ctk.CTkFrame(
                self.files_frame,
                corner_radius=15
            )
            card.pack(fill="x", pady=5, padx=5)

            label = ctk.CTkLabel(
                card,
                text=f"{icon}  {filename}",
                anchor="w",
                font=("Arial", 15)
            )
            label.pack(side="left", padx=15, pady=12)

            delete_btn = ctk.CTkButton(
                card,
                text="Удалить",
                width=90,
                fg_color="#b22222",
                hover_color="#8b1a1a",
                command=lambda f=file: self.remove_file(f)
            )
            delete_btn.pack(side="right", padx=10, pady=10)

    def remove_file(self, file):

        if file in self.files:
            self.files.remove(file)

        self.refresh_files_view()

    def drop(self, event):

        paths = self.tk.splitlist(event.data)

        for path in paths:
            if path not in self.files:
                self.files.append(path)

        self.refresh_files_view()

    def select_files(self):

        files = filedialog.askopenfilenames()

        for file in files:
            if file not in self.files:
                self.files.append(file)

        self.refresh_files_view()

    def create_archive(self):

        if not self.files:
            messagebox.showerror(
                "Ошибка",
                "Выберите файлы"
            )
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".zip",
            filetypes=[("ZIP", "*.zip")]
        )

        if not save_path:
            return

        password = self.password_entry.get()

        threading.Thread(
            target=self.compress_files,
            args=(save_path, password),
            daemon=True
        ).start()

    def compress_files(self, save_path, password):

        try:

            with pyzipper.AESZipFile(
                save_path,
                'w',
                compression=zipfile.ZIP_DEFLATED,
                encryption=pyzipper.WZ_AES
            ) as zf:

                if password:
                    zf.setpassword(password.encode())

                total = len(self.files)

                for index, file in enumerate(self.files):

                    zf.write(file, os.path.basename(file))

                    progress = (index + 1) / total
                    self.progress.set(progress)

            self.db.save_history(
                self.user_id,
                os.path.basename(save_path),
                "Создание архива",
                len(self.files)
            )

            messagebox.showinfo(
                "Успех",
                "Архив успешно создан"
            )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def extract_archive(self):

        archive = filedialog.askopenfilename(
            filetypes=[("ZIP", "*.zip")]
        )

        if not archive:
            return

        extract_dir = filedialog.askdirectory()

        if not extract_dir:
            return

        password = self.password_entry.get()

        threading.Thread(
            target=self.extract_process,
            args=(archive, extract_dir, password),
            daemon=True
        ).start()

    def extract_process(self, archive, extract_dir, password):

        try:

            with pyzipper.AESZipFile(archive) as zf:

                if password:
                    zf.setpassword(password.encode())

                names = zf.namelist()

                total = len(names)

                for index, file in enumerate(names):

                    zf.extract(file, extract_dir)

                    progress = (index + 1) / total
                    self.progress.set(progress)

            self.db.save_history(
                self.user_id,
                os.path.basename(archive),
                "Распаковка",
                len(names)
            )

            messagebox.showinfo(
                "Успех",
                "Архив успешно распакован"
            )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def view_archive(self):

        archive = filedialog.askopenfilename(
            filetypes=[("ZIP", "*.zip")]
        )

        if not archive:
            return

        try:

            with pyzipper.AESZipFile(archive) as zf:

                preview = ctk.CTkToplevel(self)

                preview.title("Содержимое архива")
                preview.geometry("600x500")

                scroll = ctk.CTkScrollableFrame(preview)
                scroll.pack(fill="both", expand=True, padx=20, pady=20)

                for file in zf.namelist():

                    item = ctk.CTkLabel(
                        scroll,
                        text=f"🗂️  {file}",
                        anchor="w",
                        font=("Arial", 15)
                    )
                    item.pack(fill="x", pady=5)

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def show_history(self):

        history_window = ctk.CTkToplevel(self)

        history_window.title("История")
        history_window.geometry("700x500")

        box = ctk.CTkTextbox(history_window)
        box.pack(fill="both", expand=True, padx=20, pady=20)

        history = self.db.get_history(self.user_id)

        for item in history:

            archive_name = item[0]
            operation = item[1]
            count = item[2]
            date = item[3]

            box.insert(
                "end",
                f"{date} | {operation} | {archive_name} | Файлов: {count}\n"
            )