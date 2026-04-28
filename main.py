import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

class PasswordGeneratorApp:
    def __init__(self, master):
        self.master = master
        master.title("Генератор случайных паролей")
        master.geometry("600x500")
        master.resizable(False, False)

        # --- ПАРАМЕТРЫ ---
        self.filename = "password_history.json"
        self.password_history = []

        # --- ВИДЖЕТЫ НАСТРОЕК ---
        settings_frame = tk.LabelFrame(master, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(padx=10, pady=10, fill=tk.X)

        # Длина пароля (Ползунок)
        tk.Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky=tk.W)
        self.length_var = tk.IntVar(value=12)
        self.length_slider = tk.Scale(settings_frame, from_=4, to=32, orient=tk.HORIZONTAL,
                                      variable=self.length_var, length=250)
        self.length_slider.grid(row=0, column=1, columnspan=2)

        # Чекбоксы символов
        self.use_digits = tk.BooleanVar(value=True)
        self.use_letters = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)

        tk.Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits).grid(row=1, column=0, sticky=tk.W)
        tk.Checkbutton(settings_frame, text="Буквы (a-zA-Z)", variable=self.use_letters).grid(row=2, column=0, sticky=tk.W)
        tk.Checkbutton(settings_frame, text="Спецсимволы (!@#$)", variable=self.use_symbols).grid(row=3, column=0, sticky=tk.W)

        # Кнопка генерации
        self.generate_btn = tk.Button(master, text="Сгенерировать пароль", 
                                      command=self.generate_password, font=('Arial', 12))
        self.generate_btn.pack(pady=15)

        # Поле вывода пароля
        self.password_entry = tk.Entry(master, width=40, font=('Arial', 14), state='readonly')
        self.password_entry.pack(pady=5)

        # --- ИСТОРИЯ ---
        history_frame = tk.LabelFrame(master, text="История сгенерированных паролей", padx=5, pady=5)
        history_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.history_tree = ttk.Treeview(history_frame, columns=("password", "length", "chars"), show="headings")
        
        self.history_tree.heading("password", text="Пароль")
        self.history_tree.heading("length", text="Длина")
        self.history_tree.heading("chars", text="Символы")

        self.history_tree.column("password", width=250)
        self.history_tree.column("length", width=50)
        self.history_tree.column("chars", width=150)
        
        self.history_tree.pack(fill=tk.BOTH, expand=True)

         # Загрузка истории при старте
         self.load_history()

    def generate_password(self):
         # Валидация: хотя бы один тип символов выбран
         if not (self.use_digits.get() or self.use_letters.get() or self.use_symbols.get()):
             messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов для генерации!")
             return

         length = self.length_var.get()
         
         # Набор символов для генерации
         chars = ""
         if self.use_letters.get():
             chars += "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
         if self.use_digits.get():
             chars += "0123456789"
         if self.use_symbols.get():
             chars += "!@#$%^&*()_+-=[]{}|;:,.<>?/"

         # Генерация пароля
         password = ''.join(random.choices(chars, k=length))
         
         # Отображение и сохранение в историю
         self.password_entry.config(state='normal')
         self.password_entry.delete(0, tk.END)
         self.password_entry.insert(0, password)
         self.password_entry.config(state='readonly')
         
         chars_desc = ", ".join([t for t,v in {
             "Буквы": self.use_letters.get(),
             "Цифры": self.use_digits.get(),
             "Спецсимволы": self.use_symbols.get()
         }.items() if v])

         entry = {
             "password": password,
             "length": length,
             "chars": chars_desc,
             "timestamp": random.randint(1, 1000) # Простой идентификатор для уникальности
         }
         
         self.password_history.insert(0, entry) # Добавляем в начало списка
         if len(self.password_history) > 50: # Ограничиваем историю до 50 записей
             self.password_history.pop()
             
         self.refresh_history_table()

    def refresh_history_table(self):
         for i in self.history_tree.get_children():
             self.history_tree.delete(i)
         
         for entry in self.password_history:
             self.history_tree.insert("", "end", values=(entry['password'], entry['length'], entry['chars']))

    def save_history(self):
         try:
             with open(self.filename, 'w', encoding='utf-8') as f:
                 json.dump(self.password_history, f, ensure_ascii=False, indent=4)
             messagebox.showinfo("Успех", "История сохранена в файл.")
         except Exception as e:
             messagebox.showerror("Ошибка записи", f"Не удалось сохранить историю: {e}")

    def load_history(self):
         if os.path.exists(self.filename):
             try:
                 with open(self.filename, 'r', encoding='utf-8') as f:
                     data = json.load(f)
                     if isinstance(data, list):
                         self.password_history = data
                         messagebox.showinfo("Успех", "История успешно загружена.")
                         self.refresh_history_table()
                     else:
                         messagebox.showwarning("Предупреждение", "Файл истории имеет неверный формат.")
             except (json.JSONDecodeError, IOError) as e:
                 messagebox.showerror("Ошибка чтения", f"Не удалось прочитать файл истории: {e}")
                 # Если файл поврежден, создаем новый пустой список
                 self.password_history = []


if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
