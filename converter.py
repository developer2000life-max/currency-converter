import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
from datetime import datetime
import os

# Файл для хранения истории
HISTORY_FILE = "history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

class CurrencyConverter:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Currency Converter")
        self.window.geometry("700x500")
        self.window.resizable(False, False)

        # Список валют
        self.currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY", "KZT", "UAH", "BYN", "TRY"]

        # Загружаем курсы
        self.rates = self.get_rates()

        # Создаём интерфейс
        self.create_widgets()

        # Загружаем историю
        self.history = load_history()
        self.update_history_table()

        self.window.mainloop()

    def get_rates(self):
        try:
            url = "https://open.er-api.com/v6/latest/USD"
            response = requests.get(url, timeout=10)
            data = response.json()
            return data.get("rates", {})
        except:
            messagebox.showerror("Ошибка", "Не удалось получить курсы валют. Проверьте интернет.")
            return {}

    def create_widgets(self):
        # Верхняя часть - конвертация
        top_frame = ttk.Frame(self.window, padding=10)
        top_frame.pack(fill=tk.X)

        # Выбор валюты ИЗ
        ttk.Label(top_frame, text="Из валюты:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.from_currency = ttk.Combobox(top_frame, values=self.currencies, width=10, state="readonly")
        self.from_currency.grid(row=0, column=1, padx=5, pady=5)
        self.from_currency.set("USD")

        # Выбор валюты В
        ttk.Label(top_frame, text="В валюту:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.to_currency = ttk.Combobox(top_frame, values=self.currencies, width=10, state="readonly")
        self.to_currency.grid(row=0, column=3, padx=5, pady=5)
        self.to_currency.set("EUR")

        # Поле ввода суммы
        ttk.Label(top_frame, text="Сумма:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.amount_entry = ttk.Entry(top_frame, width=15)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)

        # Кнопка конвертации
        self.convert_btn = ttk.Button(top_frame, text="КОНВЕРТИРОВАТЬ", command=self.convert)
        self.convert_btn.grid(row=1, column=2, columnspan=2, padx=20, pady=5)

        # Результат
        self.result_label = ttk.Label(top_frame, text="", font=("Arial", 12, "bold"))
        self.result_label.grid(row=2, column=0, columnspan=4, pady=10)

        # Разделитель
        ttk.Separator(self.window, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10)

        # Нижняя часть - история
        bottom_frame = ttk.Frame(self.window, padding=10)
        bottom_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(bottom_frame, text="История конвертаций:", font=("Arial", 10, "bold")).pack(anchor=tk.W)

        # Таблица
        columns = ("Дата", "Из", "В", "Сумма", "Результат")
        self.tree = ttk.Treeview(bottom_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Из", text="Из")
        self.tree.heading("В", text="В")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Результат", text="Результат")

        self.tree.column("Дата", width=150)
        self.tree.column("Из", width=80)
        self.tree.column("В", width=80)
        self.tree.column("Сумма", width=100)
        self.tree.column("Результат", width=100)

        self.tree.pack(fill=tk.BOTH, expand=True, pady=5)

        # Скроллбар
        scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

    def convert(self):
        amount_str = self.amount_entry.get().strip()

        # Проверка: сумма должна быть положительным числом
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число!")
            return

        from_cur = self.from_currency.get()
        to_cur = self.to_currency.get()

        if not self.rates:
            messagebox.showerror("Ошибка", "Курсы валют не загружены!")
            return

        if from_cur not in self.rates or to_cur not in self.rates:
            messagebox.showerror("Ошибка", "Выбранная валюта недоступна!")
            return

        # Конвертация через USD
        amount_in_usd = amount / self.rates[from_cur]
        result = amount_in_usd * self.rates[to_cur]
        result = round(result, 2)

        # Показываем результат
        self.result_label.config(text=f"{amount} {from_cur} = {result} {to_cur}")

        # Сохраняем в историю
        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "from": from_cur,
            "to": to_cur,
            "amount": amount,
            "result": result
        }
        self.history.append(record)
        save_history(self.history)
        self.update_history_table()

        # Очищаем поле ввода
        self.amount_entry.delete(0, tk.END)

    def update_history_table(self):
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполняем заново
        for record in self.history:
            self.tree.insert("", tk.END, values=(
                record["date"],
                record["from"],
                record["to"],
                record["amount"],
                record["result"]
            ))

if __name__ == "__main__":
    CurrencyConverter()