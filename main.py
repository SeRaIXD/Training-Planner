import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# Файл для хранения данных
DATA_FILE = "trainings.json"

class TrainingPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner (План тренировок)")
        self.root.geometry("700x500")

        # Загрузка данных
        self.trainings = self.load_data()

        self.setup_ui()
        self.update_table()

    def setup_ui(self):
        # Фрейм для формы добавления тренировок
        form_frame = tk.LabelFrame(self.root, text="Добавить тренировку", padx=10, pady=10)
        form_frame.pack(pady=10, fill="x", padx=10)

        # Поле даты
        tk.Label(form_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky="w", pady=5)
        self.date_entry = tk.Entry(form_frame, width=20)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        # Поле типа тренировки
        tk.Label(form_frame, text="Тип тренировки:").grid(row=1, column=0, sticky="w", pady=5)
        self.type_var = tk.StringVar()
        self.type_combo = ttk.Combobox(
            form_frame,
            textvariable=self.type_var,
            values=["Бег", "Йога", "Силовая", "Плавание", "Велоспорт", "Кроссфит"],
            state="readonly",
            width=17
        )
        self.type_combo.grid(row=1, column=1, padx=5, pady=5)

        # Поле длительности
        tk.Label(form_frame, text="Длительность (мин):").grid(row=2, column=0, sticky="w", pady=5)
        self.duration_entry = tk.Entry(form_frame, width=20)
        self.duration_entry.grid(row=2, column=1, padx=5, pady=5)

        # Кнопка добавления
        self.add_btn = tk.Button(form_frame, text="Добавить тренировку", command=self.add_training)
        self.add_btn.grid(row=3, column=0, columnspan=2, pady=10)

        # Фрейм для фильтрации
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(pady=10, fill="x", padx=10)

        # Фильтр по типу
        tk.Label(filter_frame, text="По типу:").grid(row=0, column=0, sticky="w")
        self.filter_type_var = tk.StringVar(value="Все типы")
        types = ["Все типы"] + list(set(t["type"] for t in self.trainings))
        self.filter_type_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_type_var,
            values=types,
            state="readonly",
            width=15
        )
        self.filter_type_combo.grid(row=0, column=1, padx=5)
        self.filter_type_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())

        # Фильтр по дате
        tk.Label(filter_frame, text="По дате (ДД.ММ.ГГГГ):").grid(row=0, column=2, sticky="w", padx=(20, 5))
        self.filter_date_entry = tk.Entry(filter_frame, width=15)
        self.filter_date_entry.grid(row=0, column=3, padx=5)
        self.filter_date_entry.bind("<KeyRelease>", lambda e: self.apply_filter())

        # Таблица тренировок
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("date", "type", "duration")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")

        self.tree.column("date", width=120)
        self.tree.column("type", width=150)
        self.tree.column("duration", width=120)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def validate_date(self, date_str):
        """Проверка формата даты ДД.ММ.ГГГГ"""
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
            return True
        except ValueError:
            return False

    def add_training(self):
        """Добавление новой тренировки"""
        date = self.date_entry.get().strip()
        training_type = self.type_var.get().strip()
        duration_str = self.duration_entry.get().strip()

        # Валидация ввода
        if not date:
            messagebox.showerror("Ошибка", "Поле 'Дата' не может быть пустым!")
            return

        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте формат ДД.ММ.ГГГГ!")
            return

        if not training_type:
            messagebox.showerror("Ошибка", "Выберите тип тренировки!")
            return

        if not duration_str:
            messagebox.showerror("Ошибка", "Поле 'Длительность' не может быть пустым!")
            return

        try:
            duration = int(duration_str)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом!")
            return

        # Добавление тренировки
        new_training = {
            "date": date,
            "type": training_type,
            "duration": duration
        }
        self.trainings.append(new_training)

        # Сохранение данных
        self.save_data()

        # Обновление интерфейса
        self.update_table()
        self.clear_form()

        messagebox.showinfo("Успех", "Тренировка успешно добавлена!")

    def clear_form(self):
        """Очистка формы после добавления"""
        self.date_entry.delete(0, tk.END)
        self.type_var.set("")
        self.duration_entry.delete(0, tk.END)

    def update_table(self, filtered_trainings=None):
        """Обновление таблицы тренировок"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Данные для отображения
        trainings_to_show = filtered_trainings if filtered_trainings is not None else self.trainings


        # Заполнение таблицы
        for training in trainings_to_show:
            self.tree.insert("", "end", values=(
                training["date"],
                training["type"],
                training["duration"]
            ))

    def apply_filter(self):
        """Применение фильтров"""
        filter_type = self.filter_type_var.get()
        filter_date = self.filter_date_entry.get().strip()

        filtered = self.trainings

        # Фильтрация по типу
        if filter_type != "Все типы":
            filtered = [t for t in filtered if t["type"] == filter_type]

        # Фильтрация по дате
        if filter_date:
            filtered = [t for t in filtered if t["date"] == filter_date]

        self.update_table(filtered)



if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()
