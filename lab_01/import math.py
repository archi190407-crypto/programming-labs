import math
import tkinter as tk
from tkinter import ttk, messagebox

class Robot:
    """Модель мобильного робота на плоскости."""
    def __init__(self, name, max_speed=1.0):
        self.name = name
        self.max_speed = max_speed
        self.reset()

    def reset(self):
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0 # курс, рад
        self._speed = 0.0
        self._battery = 100.0 # заряд, %

    @property
    def speed(self):
        return self._speed

    @speed.setter
    def speed(self, value):
        if not 0.0 <= value <= self.max_speed:
            raise ValueError(f"Скорость должна быть в диапазоне 0...{self.max_speed} м/с")
        self._speed = value

    @property
    def battery(self):
        return self._battery

    def energy_rate(self):
        """Расход заряда, %/с (переопределяется в потомках)."""
        return 0.2 + 1.0 * self._speed

    def turn(self, angle_deg):
        self.theta = (self.theta + math.radians(angle_deg)) % (2 * math.pi)

    def step(self, dt=0.1):
        """Один шаг моделирования."""
        if self._battery <= 0.0:
            self._speed = 0.0
            return
        self.x += self._speed * math.cos(self.theta) * dt
        self.y += self._speed * math.sin(self.theta) * dt
        self._battery = max(0.0, self._battery - self.energy_rate() * dt)

    def __str__(self):
        return (f"{self.name}: x={self.x:.2f} м, y={self.y:.2f} м, "
                f"курс={math.degrees(self.theta):.0f}°, v={self._speed:.2f} м/с")

class HeavyRobot(Robot):
    """Грузовой робот: расход энергии растёт с массой груза."""
    def __init__(self, name, payload=10.0, max_speed=1.0):
        super().__init__(name, max_speed)
        self.payload = payload

    def energy_rate(self):
        return super().energy_rate() * (1 + 0.05 * self.payload)

class RobotApp(tk.Tk):
    """Главное окно приложения."""
    SCALE = 40 # пикселей на метр
    SIZE = 400 # размер холста, пикс.
    DT = 0.1 # шаг моделирования, с

    def __init__(self, robot):
        super().__init__()
        self.title("Панель управления мобильной платформой")
        self.resizable(False, False)
        self.robot = robot
        self.trail = []
        self.running = False
        self.info = tk.StringVar()
        self.speed_var = tk.DoubleVar(value=0.0)
        self._build_widgets()
        self._redraw()
        self.after(int(self.DT * 1000), self._tick)

    def _build_widgets(self):
        self.canvas = tk.Canvas(self, width=self.SIZE, height=self.SIZE, bg="white")
        self.canvas.grid(row=0, column=0, padx=5, pady=5)

        panel = ttk.LabelFrame(self, text="Управление")
        panel.grid(row=0, column=1, sticky="n", padx=5, pady=5)

        ttk.Label(panel, text="Скорость, м/с:").pack(anchor="w")
        ttk.Scale(panel, from_=0.0, to=self.robot.max_speed, variable=self.speed_var,
                  command=self._on_speed).pack(fill="x", pady=3)

        ttk.Button(panel, text="Влево 15°", command=lambda: self._turn(15)).pack(fill="x", pady=2)
        ttk.Button(panel, text="Вправо 15°", command=lambda: self._turn(-15)).pack(fill="x", pady=2)
        ttk.Button(panel, text="Старт / Пауза", command=self._toggle).pack(fill="x", pady=2)
        ttk.Button(panel, text="Сброс", command=self._reset).pack(fill="x", pady=2)

        ttk.Label(panel, text="Заряд батареи:").pack(anchor="w", pady=(8, 0))
        self.bar = ttk.Progressbar(panel, maximum=100, length=140)
        self.bar.pack(fill="x")

        ttk.Label(self, textvariable=self.info).grid(row=1, column=0, columnspan=2)

    # ----- обработчики событий -----
    def _on_speed(self, value):
        try:
            self.robot.speed = float(value)
        except ValueError as err:
            messagebox.showerror("Ошибка", str(err))

    def _turn(self, angle):
        self.robot.turn(angle)
        self._redraw()

    def _toggle(self):
        self.running = not self.running

    def _reset(self):
        self.running = False
        self.robot.reset()
        self.speed_var.set(0.0)
        self.trail.clear()
        self._redraw()

    def _tick(self):
        """Таймер моделирования."""
        if self.running:
            self.robot.step(self.DT)
            self.trail.append((self.robot.x, self.robot.y))
            del self.trail[:-500] # хранить последние 500 точек
            self._redraw()

        if self.robot.battery <= 0.0:
            self.running = False
            messagebox.showwarning("Внимание", "Батарея разряжена")

        self.after(int(self.DT * 1000), self._tick)

    # ----- отрисовка -----
    def _to_px(self, x, y):
        c = self.SIZE / 2
        return c + x * self.SCALE, c - y * self.SCALE

    def _redraw(self):
        cv, r = self.canvas, self.robot
        cv.delete("all")
        c = self.SIZE / 2

        cv.create_line(0, c, self.SIZE, c, fill="#ccc")
        cv.create_line(c, 0, c, self.SIZE, fill="#ccc")

        if len(self.trail) > 1:
            pts = [v for p in self.trail for v in self._to_px(*p)]
            cv.create_line(*pts, fill="blue")

        px, py = self._to_px(r.x, r.y)
        cv.create_oval(px - 8, py - 8, px + 8, py + 8, fill="orange", outline="black")
        cv.create_line(px, py, px + 16 * math.cos(r.theta), py - 16 * math.sin(r.theta), width=2, fill="red")

        self.bar["value"] = r.battery
        self.info.set(f"{r} заряд={r.battery:.1f} %")

def main():
    robot = HeavyRobot("AGV-1", payload=5.0, max_speed=2.0)
    app = RobotApp(robot)
    app.mainloop()

if __name__ == "__main__":
    main()
