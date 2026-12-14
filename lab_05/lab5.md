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
