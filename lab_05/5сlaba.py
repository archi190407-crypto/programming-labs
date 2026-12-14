"""Лабораторная работа №5 (Вариант 4): Моделирование сортировочной конвейерной линии."""

import tkinter as tk
from tkinter import ttk, messagebox


class Item:
    """Модель изделия (детали), поступающего на конвейерную ленту."""

    def __init__(self, mass, item_type="Деталь"):
        self.mass = mass
        self.item_type = item_type
        self.x = 20.0  # текущая координата на ленте, пикс.

    @property
    def mass(self):
        """Возвращает массу изделия в килограммах."""
        return self._mass

    @mass.setter
    def mass(self, value):
        """Проверяет корректность массы изделия при задании."""
        if value <= 0 or value > 100:
            raise ValueError("Масса детали должна быть в диапазоне (0; 100] кг.")
        self._mass = float(value)

    def __str__(self):
        return f"{self.item_type} ({self.mass:.2f} кг)"


class Conveyor:
    """Базовая модель конвейерной линии с очередью деталей."""

    LENGTH = 460.0  # длина рабочей зоны ленты, пикс.

    def __init__(self, speed=80.0):
        self.speed = speed
        self.items = []
        self.accepted_count = 0
        self.rejected_count = 0

    @property
    def speed(self):
        """Текущая скорость движения ленты, пикс./с."""
        return self._speed

    @speed.setter
    def speed(self, value):
        if not 0.0 <= value <= 300.0:
            raise ValueError("Скорость конвейера должна быть в пределах 0...300 пикс./с.")
        self._speed = float(value)

    def add_item(self, item):
        """Добавляет новую деталь в начало конвейерной ленты."""
        self.items.append(item)

    def process_exit(self, item):
        """Обрабатывает сход детали с ленты (переопределяется в потомках)."""
        self.accepted_count += 1
        return f"Принято: {item}"

    def step(self, dt=0.05):
        """Выполняет один шаг перемещения деталей по ленте."""
        events = []
        remaining = []
        for item in self.items:
            item.x += self._speed * dt
            if item.x >= self.LENGTH:
                events.append(self.process_exit(item))
            else:
                remaining.append(item)
        self.items = remaining
        return events

    def reset(self):
        """Очищает ленту и обнуляет счетчики."""
        self.items.clear()
        self.accepted_count = 0
        self.rejected_count = 0

    def __str__(self):
        return (
            f"Конвейер (v={self.speed:.0f} пикс./с): на ленте={len(self.items)}, "
            f"принято={self.accepted_count}, брак={self.rejected_count}"
        )


class SortingConveyor(Conveyor):
    """Сортировочный конвейер с автоматической отбраковкой по допустимому диапазону масс."""

    def __init__(self, speed=80.0, min_mass=1.0, max_mass=5.0):
        super().__init__(speed)
        self.min_mass = min_mass
        self.max_mass = max_mass

    def is_valid_mass(self, item):
        """Проверяет попадание массы изделия в нормативный допуск."""
        return self.min_mass <= item.mass <= self.max_mass

    def process_exit(self, item):
        """Переопределенный метод сортировки: отбраковывает детали вне допуска по массе."""
        if self.is_valid_mass(item):
            self.accepted_count += 1
            return f"[ГОДЕН] {item}"
        self.rejected_count += 1
        return f"[БРАК]  {item} (вне допуска {self.min_mass}..{self.max_mass} кг)"


class ConveyorApp(tk.Tk):
    """Главное окно приложения управления сортировочным конвейером."""

    DT = 0.05  # период таймера моделирования, с

    def __init__(self, conveyor):
        super().__init__()
        self.title("Управление конвейерной линией (Вариант 4)")
        self.resizable(False, False)
        self.conveyor = conveyor
        self.running = False

        self.mass_var = tk.StringVar(value="2.5")
        self.type_var = tk.StringVar(value="Корпус")
        self.speed_var = tk.DoubleVar(value=conveyor.speed)
        self.stats_var = tk.StringVar()

        self._build_widgets()
        self._redraw()
        self.after(int(self.DT * 1000), self._tick)

    def _build_widgets(self):
        """Создает и размещает элементы графического интерфейса."""
        self.canvas = tk.Canvas(
            self, width=500, height=210, bg="#f8f9fa",
            highlightthickness=1, highlightbackground="#ccc"
        )
        self.canvas.grid(row=0, column=0, padx=8, pady=8)

        panel = ttk.LabelFrame(self, text="Пульт оператора")
        panel.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=8)

        ttk.Label(panel, text="Тип изделия:").pack(anchor="w", padx=6, pady=(4, 0))
        ttk.Combobox(
            panel,
            textvariable=self.type_var,
            values=["Корпус", "Вал", "Крышка", "Шестерня"],
            state="readonly",
            width=16,
        ).pack(padx=6, pady=2)

        ttk.Label(panel, text="Масса детали (кг):").pack(anchor="w", padx=6, pady=(4, 0))
        ttk.Entry(panel, textvariable=self.mass_var, width=19).pack(padx=6, pady=2)

        ttk.Button(panel, text="Добавить деталь", command=self._on_add_item).pack(fill="x", padx=6, pady=4)
        ttk.Button(panel, text="Старт / Стоп", command=self._on_toggle).pack(fill="x", padx=6, pady=2)
        ttk.Button(panel, text="Сброс линии", command=self._on_reset).pack(fill="x", padx=6, pady=2)

        ttk.Label(panel, text="Скорость ленты:").pack(anchor="w", padx=6, pady=(8, 0))
        ttk.Scale(
            panel,
            from_=20.0,
            to=240.0,
            variable=self.speed_var,
            command=self._on_speed_change,
        ).pack(fill="x", padx=6, pady=2)

        ttk.Label(self, textvariable=self.stats_var, font=("Segoe UI", 10, "bold")).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=8
        )

        self.log_text = tk.Text(self, height=5, width=78, state="disabled", font=("Consolas", 9))
        self.log_text.grid(row=2, column=0, columnspan=2, padx=8, pady=(4, 8))

    def _append_log(self, message):
        """Добавляет строку события в многострочный журнал."""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _on_add_item(self):
        """Обработчик кнопки добавления детали с проверкой корректности ввода."""
        try:
            mass_val = float(self.mass_var.get().replace(",", "."))
            item = Item(mass=mass_val, item_type=self.type_var.get())
            self.conveyor.add_item(item)
            self._append_log(f"Подана деталь: {item}")
            self._redraw()
        except ValueError as err:
            messagebox.showerror("Ошибка ввода", f"Некорректная масса детали:\n{err}")

    def _on_toggle(self):
        """Запускает или останавливает движение конвейера."""
        self.running = not self.running
        state_str = "ЗАПУЩЕН" if self.running else "ОСТАНОВЛЕН"
        self._append_log(f"Состояние линии: {state_str}")

    def _on_reset(self):
        """Останавливает конвейер и сбрасывает статистику."""
        self.running = False
        self.conveyor.reset()
        self._append_log("--- Линия очищена, счетчики сброшены ---")
        self._redraw()

    def _on_speed_change(self, val):
        """Обновляет скорость конвейера при перемещении ползунка."""
        try:
            self.conveyor.speed = float(val)
            self._redraw()
        except ValueError as err:
            messagebox.showerror("Ошибка скорости", str(err))

    def _tick(self):
        """Периодический шаг моделирования по таймеру after()."""
        if self.running:
            events = self.conveyor.step(self.DT)
            for ev in events:
                self._append_log(ev)
            self._redraw()
        self.after(int(self.DT * 1000), self._tick)

    def _redraw(self):
        """Перерисовывает ленту конвейера, датчик сортировки и детали на Canvas."""
        cv = self.canvas
        cv.delete("all")

        # Отрисовка рамы и полотна конвейера
        cv.create_rectangle(20, 120, 460, 145, fill="#495057", outline="#212529")
        cv.create_oval(15, 118, 42, 147, fill="#adb5bd", outline="#212529", width=2)
        cv.create_oval(438, 118, 465, 147, fill="#adb5bd", outline="#212529", width=2)

        # Зона весового датчика и сортировочного толкателя
        cv.create_line(450, 40, 450, 120, fill="#dc3545", dash=(4, 2), width=2)
        cv.create_text(
            415, 30,
            text=f"Допуск: {self.conveyor.min_mass}..{self.conveyor.max_mass} кг",
            fill="#dc3545", font=("Segoe UI", 8, "bold")
        )

        # Отрисовка деталей на ленте
        for item in self.conveyor.items:
            is_ok = self.conveyor.is_valid_mass(item)
            color = "#28a745" if is_ok else "#ffc107"
            size = min(38, max(20, int(18 + item.mass * 2.5)))
            x1, y1 = item.x - size / 2, 120 - size
            x2, y2 = item.x + size / 2, 120
            cv.create_rectangle(x1, y1, x2, y2, fill=color, outline="#212529", width=1.5)
            cv.create_text(item.x, y1 - 9, text=f"{item.mass:.1f}кг", font=("Segoe UI", 8))

        status = "РАБОТА" if self.running else "СТОП"
        self.stats_var.set(
            f"Статус: {status} | Скорость: {self.conveyor.speed:.0f} пикс./с | "
            f"Принято (годных): {self.conveyor.accepted_count} | Отбраковано: {self.conveyor.rejected_count}"
        )


def main():
    """Точка входа в приложение."""
    conveyor = SortingConveyor(speed=100.0, min_mass=1.0, max_mass=5.0)
    app = ConveyorApp(conveyor)
    app.mainloop()


if __name__ == "__main__":
    main()
