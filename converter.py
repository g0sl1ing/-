import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime
class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("600x500")
        self.history = self.load_history()
        self.setup_ui()
        self.load_currencies()
    def setup_ui(self):
        input_frame = ttk.Frame(self.root)
        input_frame.pack(pady=10, padx=20, fill="x")
        history_frame = ttk.LabelFrame(self.root, text="История конвертаций")
        history_frame.pack(pady=10, padx=20, fill="both", expand=True)
        ttk.Label(input_frame, text="Из:").grid(row=0, column=0, padx=5, pady=5)
        self.from_currency = ttk.Combobox(input_frame, width=10)
        self.from_currency.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(input_frame, text="В:").grid(row=0, column=2, padx=5, pady=5)
        self.to_currency = ttk.Combobox(input_frame, width=10)
        self.to_currency.grid(row=0, column=3, padx=5, pady=5)
        ttk.Label(input_frame, text="Сумма:").grid(row=1, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)
        convert_btn = ttk.Button(input_frame, text="Конвертировать", command=self.convert_currency)
        convert_btn.grid(row=1, column=2, columnspan=2, padx=5, pady=5, sticky="ew")
        columns = ("Дата", "Из", "В", "Сумма", "Результат")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=100)
        self.history_tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_history_table()
    def load_currencies(self):
        currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'RUB', 'UAH']
        self.from_currency['values'] = currencies
        self.to_currency['values'] = currencies
        self.from_currency.set('USD')
        self.to_currency.set('EUR')
    def get_exchange_rate(self, from_curr, to_curr):
        API_KEY = "YOUR_API_KEY"
        url = f"https://api.exchangerate-api.com/v4/latest/{from_curr}"
        try:
            response = requests.get(url)
            data = response.json()
            if response.status_code == 200 and to_curr in data['rates']:
                return data['rates'][to_curr]
            else:
                raise Exception("Ошибка получения курса")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить курс: {e}")
            return None
    def convert_currency(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число")
            return
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        if not from_curr or not to_curr:
            messagebox.showerror("Ошибка", "Выберите валюты")
            return
        rate = self.get_exchange_rate(from_curr, to_curr)
        if rate is not None:
            result = amount * rate
            conversion = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "from": from_curr,
                "to": to_curr,
                "amount": amount,
                "result": round(result, 2)
            }
            self.history.append(conversion)
            self.save_history()
            self.update_history_table()
            messagebox.showinfo("Результат", f"{amount} {from_curr} = {result:.2f} {to_curr}")
    def save_history(self):
        with open("conversion_history.json", "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)
    def load_history(self):
        if os.path.exists("conversion_history.json"):
            with open("conversion_history.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    def update_history_table(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for record in reversed(self.history[-10:]):  # Последние 10 записей
            self.history_tree.insert("", "end", values=(
                record["date"],
                record["from"],
                record["to"],
                record["amount"],
                record["result"]
            ))
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
