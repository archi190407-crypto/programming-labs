# Министерство науки и высшего образования Российской Федерации

### Федеральное государственное автономное образовательное учреждение высшего образования «Омский государственный технический университет»

**Кафедра «Автоматизация и робототехника»**

Отчет  
по дисциплине «Программирование на языке Python»  
Лабораторная работа №5  
«Объектно-ориентированное программирование (ООП) в приложении с оконным интерфейсом»

Выполнил: ст. гр. УТС-251т Ахмеров Артур  
Проверил: доц., к.т.н. Ситников Д.В.  

Омск 2026

---

## 1. Цель работы

Изучение основ объектно-ориентированного программирования в Python (классы, инкапсуляция, наследование, полиморфизм) и получение практических навыков разработки настольного приложения с графическим интерфейсом на библиотеке `Tkinter` для моделирования и контроля мехатронного объекта.

## 2. Краткие теоретические сведения

* **Классы и объекты** — класс описывает шаблон объекта: набор атрибутов и методов. Метод `__init__` вызывается при создании экземпляра и задаёт его начальное состояние, а специальный метод `__str__` формирует строковое представление объекта.
* **Инкапсуляция** — сокрытие внутреннего состояния объекта и контроль доступа к нему через свойства (`@property` и `@attr.setter`) с проверкой корректности присваиваемых значений.
* **Наследование и полиморфизм** — наследование позволяет создать класс-потомок с расширенным поведением и обращением к базовому классу через `super()`. Полиморфизм обеспечивает переопределение методов базового класса в потомках при сохранении единого интерфейса вызова.
* **Оконный интерфейс на Tkinter** — событийно-ориентированная библиотека с главным циклом обработки событий `mainloop()`. Периодическое моделирование во времени организуется методом `after(мс, функция)` без блокировки интерфейса, а логика предметной области полностью отделяется от виджетов.

> **Задание**  
> **Вариант 4. Конвейерная линия:** Разработать приложение моделирования сортировочного конвейера.
> * **Классы модели:** `Item` (масса, тип изделия), `Conveyor` (скорость, очередь деталей, шаг движения), `SortingConveyor` (потомок с автоматической отбраковкой деталей по допустимому диапазону масс).
> * **Окно приложения (`ConveyorApp`):** кнопки «Добавить деталь», «Старт / Стоп», «Сброс линии», выбор типа изделия (`Combobox`), ввод массы (`Entry`), ползунок скорости (`Scale`), счётчики принятых и отбракованных деталей (`Label`), журнал событий (`Text`) и анимация движения деталей на `Canvas`.

## 3. Диаграмма классов

```text
+-----------------------------------+
|               Item                |
+-----------------------------------+
| - _mass: float                    |
| + item_type: str                  |
| + x: float                        |
+-----------------------------------+
| + mass (property / setter)        |
| + __str__(): str                  |
+-----------------------------------+
                 ▲
                 | использует (очередь items)
                 |
+-----------------------------------+
|             Conveyor              |
+-----------------------------------+
| + LENGTH: float = 460.0           |
| - _speed: float                   |
| + items: list[Item]               |
| + accepted_count: int             |
| + rejected_count: int             |
+-----------------------------------+
| + speed (property / setter)       |
| + add_item(item: Item): None      |
| + process_exit(item: Item): str   |
| + step(dt: float): list[str]      |
| + reset(): None                   |
| + __str__(): str                  |
+-----------------------------------+
                 △
                 | наследует (super)
                 |
+-----------------------------------+
|          SortingConveyor          |
+-----------------------------------+
| + min_mass: float                 |
| + max_mass: float                 |
+-----------------------------------+
| + is_valid_mass(item: Item): bool |
| + process_exit(item: Item): str   |  <-- полиморфное переопределение
+-----------------------------------+
```

## 4. Макет окна и используемые виджеты

В приложении реализовано отделение логики модели от графического интерфейса (`ConveyorApp(tk.Tk)`):
* `tk.Canvas` — рабочая область визуализации ленты конвейера, роликов, линии весового датчика и движущихся деталей (зелёные — в допуске, жёлтые — брак).
* `ttk.LabelFrame` — панель пульта оператора.
* `ttk.Combobox` — выбор типа изделия (`Корпус`, `Вал`, `Крышка`, `Шестерня`).
* `ttk.Entry` — ввод массы подаваемой детали (с проверкой через `try/except` и диалогом `messagebox.showerror`).
* `ttk.Button` — кнопки управления (`Добавить деталь`, `Старт / Стоп`, `Сброс линии`).
* `ttk.Scale` — плавная регулировка скорости движения конвейерной ленты.
* `ttk.Label` — строка состояния со счётчиками принятых и отбракованных изделий.
* `tk.Text` — многострочный журнал событий конвейера.

## 5. Исходный код программы

### Файл приложения `lab5_variant04.py`

```python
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
        ttk.Entry(panel, textvariable=self.mass_var, width=18).pack(padx=6, pady=2)

        ttk.Button(panel, text="Добавить деталь", command=self._add_item).pack(fill="x", padx=6, pady=(6, 2))
        self.btn_toggle = ttk.Button(panel, text="Старт", command=self._toggle)
        self.btn_toggle.pack(fill="x", padx=6, pady=2)
        ttk.Button(panel, text="Сброс линии", command=self._reset).pack(fill="x", padx=6, pady=2)

        ttk.Label(panel, text="Скорость ленты:").pack(anchor="w", padx=6, pady=(6, 0))
        ttk.Scale(
            panel, from_=0.0, to=300.0, variable=self.speed_var,
            command=self._on_speed
        ).pack(fill="x", padx=6, pady=2)

        ttk.Label(self, textvariable=self.stats_var, font=("Arial", 10, "bold")).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=10, pady=(0, 6)
        )

        self.log = tk.Text(self, height=7, width=88, state="disabled")
        self.log.grid(row=2, column=0, columnspan=2, padx=8, pady=(0, 8))

    def _log_event(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def _add_item(self):
        try:
            mass = float(self.mass_var.get().replace(",", "."))
            item = Item(mass=mass, item_type=self.type_var.get())
            self.conveyor.add_item(item)
            self._log_event(f"Подана деталь: {item}")
            self._redraw()
        except ValueError as err:
            self._log_event(f"Попытка ввода некорректной массы: {self.mass_var.get()} кг.")
            messagebox.showerror("Ошибка ввода", f"ValueError: {err}")

    def _toggle(self):
        self.running = not self.running
        self.btn_toggle.config(text="Пауза" if self.running else "Старт")
        state_msg = f"Линия запущена (скорость {self.conveyor.speed:.0f} пикс./с)." if self.running else "Линия остановлена оператором."
        self._log_event(state_msg)

    def _reset(self):
        self.running = False
        self.btn_toggle.config(text="Старт")
        self.conveyor.reset()
        self._log_event("Линия сброшена, счетчики обнулены.")
        self._redraw()

    def _on_speed(self, val):
        try:
            self.conveyor.speed = float(val)
        except ValueError as err:
            messagebox.showerror("Ошибка", str(err))

    def _tick(self):
        if self.running:
            events = self.conveyor.step(self.DT)
            for ev in events:
                self._log_event(ev)
            self._redraw()
        self.after(int(self.DT * 1000), self._tick)

    def _redraw(self):
        cv = self.canvas
        cv.delete("all")
        cv.create_rectangle(20, 115, 480, 145, fill="#495057", outline="#212529", width=2)
        for rx in range(35, 480, 45):
            cv.create_oval(rx - 10, 120, rx + 10, 140, fill="#adb5bd", outline="#343a40")
        cv.create_line(460, 35, 460, 115, fill="#dc3545", width=2)
        cv.create_text(415, 25, text="Датчик массы", fill="#dc3545", font=("Arial", 8))
        cv.create_text(95, 20, text=f"Допуск массы: {self.conveyor.min_mass} .. {self.conveyor.max_mass} кг", fill="#495057", font=("Arial", 8))

        for item in self.conveyor.items:
            valid = self.conveyor.is_valid_mass(item)
            fill_col = "#51cf66" if valid else "#fcc419"
            out_col = "#2b8a3e" if valid else "#e67700"
            cv.create_rectangle(item.x - 18, 85, item.x + 18, 115, fill=fill_col, outline=out_col, width=2)
            cv.create_text(item.x, 100, text=f"{item.mass:.1f}кг", font=("Arial", 8))
            cv.create_text(item.x, 75, text=item.item_type, font=("Arial", 8))

        self.stats_var.set(
            f"Принято (годен): {self.conveyor.accepted_count}   |   "
            f"Отбраковано (брак): {self.conveyor.rejected_count}   |   "
            f"На ленте: {len(self.conveyor.items)}"
        )


def main():
    """Точка входа в приложение."""
    conveyor = SortingConveyor(speed=110.0, min_mass=1.0, max_mass=5.0)
    app = ConveyorApp(conveyor)
    app.mainloop()


if __name__ == "__main__":
    main()
```

## 6. Результаты работы

Согласно требованиям методических указаний (раздел 6, п. 7), проведено тестирование программы в штатном и граничном режимах работы.

### 6.1. Штатный режим работы (сортировка деталей по массе)

На ленту поданы изделия различной массы при установленном допуске $1.0 \dots 5.0$ кг. Детали в пределах допуска окрашиваются зелёным цветом и засчитываются в счётчик принятых (`[ГОДЕН]`), а изделия с отклонением массы выделяются жёлтым цветом и отбраковываются при пересечении линии весового датчика (`[БРАК]`):

![Штатный режим работы сортировочного конвейера](lab5_normal.png)

### 6.2. Граничный сценарий (обработка некорректного ввода)

При попытке подать на конвейер деталь с отрицательной или нулевой массой (`-5 кг`) сеттер `@mass.setter` класса `Item` генерирует исключение `ValueError`. Обработчик `_add_item` перехватывает его в блоке `try/except`, фиксирует событие в журнале и выводит модальное окно предупреждения `messagebox.showerror` без аварийного завершения программы:

![Граничный сценарий: обработка ошибки ввода](lab5_error.png)

## 7. Выводы

1. В ходе выполнения лабораторной работы закреплены принципы объектно-ориентированного программирования в Python: реализованы классы предметной области `Item`, `Conveyor` и `SortingConveyor` с инкапсуляцией проверки диапазонов через свойства `@property`, наследованием с вызовом `super()` и полиморфным переопределением метода `process_exit()`.
2. Логика моделирования полностью отделена от графического интерфейса `ConveyorApp(tk.Tk)`, что обеспечивает независимость расчётной модели от библиотеки `Tkinter`.
3. Периодическое обновление положения деталей на холсте `Canvas` реализовано через неблокирующий таймер `after()`, а обработка некорректного пользовательского ввода выполнена с помощью конструкции `try/except` и диалоговых окон `messagebox.showerror`.
