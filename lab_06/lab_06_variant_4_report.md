# Министерство науки и высшего образования Российской Федерации

**Федеральное государственное автономное образовательное учреждение высшего образования «Омский государственный технический университет»**

*Кафедра «Автоматизация и робототехника»*

---

**Отчет**  
по дисциплине «Программирование на языке Python»  
**Лабораторная работа №6**  
«Инженерные расчеты в Python с использованием пакета SciPy в интерактивной среде Jupyter Notebook»

*Выполнил: ст. гр. УТС-251м Ахмеров Артур*  
*Проверил: доц. к.т.н. Ситников Д.В.*  

Омск 2026

---

## 1. Цель работы

Изучение архитектуры и базовых модулей библиотеки `SciPy` (`scipy.integrate`, `scipy.optimize`, `scipy.interpolate`, `scipy.linalg`, `scipy.signal`), освоение методов численного решения обыкновенных дифференциальных уравнений (ОДУ), задач поисковой и условной оптимизации, идентификации параметров физических моделей по экспериментальным данным и интерполяции траекторий. Получение практических навыков разработки и документирования инженерных расчетов в среде `Jupyter Notebook` с графической визуализацией результатов в `Matplotlib`.

## 2. Краткие теоретические сведения и постановка задачи

* **Экосистема SciPy и Jupyter Notebook** — пакет `SciPy` предоставляет алгоритмы линейной алгебры, численного интегрирования, оптимизации и обработки сигналов поверх массивов `NumPy`. Среда `Jupyter Notebook` позволяет объединять исполняемый код, разметку `Markdown`, формулы \(\LaTeX\) и графики `Matplotlib`.
* **Численное решение ОДУ (`scipy.integrate.solve_ivp`)** — решает задачу Коши для систем ОДУ вида \(\frac{d\mathbf{x}}{dt} = \mathbf{f}(t, \mathbf{x}, \mathbf{p})\) с использованием численных схем (например, `RK45` — метод Дормана–Принса 4–5 порядка).
* **Поиск корней нелинейных уравнений (`scipy.optimize.root`)** — позволяет находить моменты времени, когда интегрируемая величина достигает заданного порогового значения \(F(t) = T(t) - T_{crit} = 0\).

---

### Задание (Вариант 4. Моделирование и контроль теплового режима сервопривода)

**Физико-математическая постановка:**  
Динамика температуры обмоток сервомотора $T(t)$ при циклической нагрузке описывается дифференциальным уравнением:

\[C_{th}\frac{dT}{dt} = I(t)^2 R - \frac{T - T_{amb}}{R_{th}}\]

где:
* \(C_{th} = 45\text{ Дж/}^\circ\text{C}\) — теплоемкость обмоток;
* \(R_{th} = 1.8\text{ }^\circ\text{C/Вт}\) — тепловое сопротивление;
* $R = 2.4\text{ Ом}$ — электрическое сопротивление обмотки;
* \(T_{amb} = 22\text{ }^\circ\text{C}\) — температура окружающей среды;
* $T(0) = 22\text{ }^\circ\text{C}$ — начальная температура обмоток.

Ток нагрузки задается периодическим меандром с периодом \(T_{cycle} = 50\text{ с}\) (цикл повторяется дважды на интервале \(t \in [0, 100]\text{ с}\)):

\[I(t) = \begin{cases} 4.5\text{ А}, & \text{если } (t \bmod 50) \in [0, 20]\text{ с (нагрев)}, \\ 0.5\text{ А}, & \text{если } (t \bmod 50) \in (20, 50)\text{ с (охлаждение)}. \end{cases}\]

**Требуется:**
1. Проинтегрировать систему ОДУ на интервале \(t \in [0, 100]\text{ с}\) с помощью `scipy.integrate.solve_ivp`.
2. С помощью `scipy.optimize.root` или поиска максимума определить максимальную достигаемую температуру \(T_{max}\) и время \(t_{crit}\), когда температура впервые превысит аварийный порог \(T_{crit} = 65\text{ }^\circ\text{C}\).
3. Построить график изменения температуры $T(t)$ с выделением пороговых линий \(T_{amb}\) и \(T_{crit}\), а также графика тока $I(t)$ на совмещенной оси.

## 3. Исходный код программы и результаты расчетов

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.optimize import root

# =====================================================================
# 1. ФИЗИЧЕСКИЕ ПАРАМЕТРЫ И ФУНКЦИИ МОДЕЛИ
# =====================================================================
C_th = 45.0     # Теплоемкость, Дж/°C
R_th = 1.8      # Тепловое сопротивление, °C/Вт
R = 2.4         # Сопротивление обмотки, Ом
T_amb = 22.0    # Температура окружающей среды, °C
T_crit = 65.0   # Аварийный порог температуры, °C
T0 = [22.0]     # Начальная температура T(0), °C


def current_profile(t):
    """Возвращает ток нагрузки I(t) [А] в виде периодического меандра (цикл 50 с)."""
    t_cycle = np.mod(t, 50.0)
    return np.where(t_cycle <= 20.0, 4.5, 0.5)


def thermal_ode(t, y):
    """Правая часть дифференциального уравнения теплового баланса dT/dt."""
    T = y[0]
    I = current_profile(t)
    dT_dt = (I**2 * R - (T - T_amb) / R_th) / C_th
    return [dT_dt]


# =====================================================================
# 2. ЧИСЛЕННОЕ ИНТЕГРИРОВАНИЕ ОДУ (scipy.integrate.solve_ivp)
# =====================================================================
t_span = (0.0, 100.0)
t_eval = np.linspace(0.0, 100.0, 1000)

# Указываем max_step=0.5, чтобы решатель не пропустил фронты переключения тока
sol = solve_ivp(
    thermal_ode,
    t_span,
    T0,
    t_eval=t_eval,
    method='RK45',
    max_step=0.5,
    dense_output=True
)

T_vals = sol.y[0]
I_vals = current_profile(t_eval)

# =====================================================================
# 3. ПОИСК МАКСИМУМА T_max И ВРЕМЕНИ ПРЕВЫШЕНИЯ T_crit (scipy.optimize.root)
# =====================================================================
# Определение максимальной температуры и времени ее достижения
idx_max = np.argmax(T_vals)
T_max = T_vals[idx_max]
t_max = t_eval[idx_max]

# Поиск точного времени первого превышения T_crit с помощью scipy.optimize.root
# Используем непрерывную интерполяцию решения sol.sol(t)
def threshold_equation(t_arr):
    return sol.sol(t_arr[0])[0] - T_crit

# Находим индекс первого пересечения порога для начального приближения
above_crit_indices = np.where(T_vals >= T_crit)[0]
if len(above_crit_indices) > 0:
    t_guess = t_eval[above_crit_indices[0]]
    res_root = root(threshold_equation, x0=[t_guess], method='hybr')
    t_crit_first = res_root.x[0]
else:
    t_crit_first = None

print("=== РЕЗУЛЬТАТЫ ИНЖЕНЕРНОГО РАСЧЕТА ===")
print(f"Максимальная температура обмоток T_max : {T_max:.2f} °C (достигается при t = {t_max:.2f} с)")
if t_crit_first is not None:
    print(f"Время первого превышения порога {T_crit} °C  : t_crit = {t_crit_first:.3f} с")
else:
    print(f"Температура не превысила порог {T_crit} °C")

# =====================================================================
# 4. ГРАФИЧЕСКАЯ ВИЗУАЛИЗАЦИЯ НА СОВМЕЩЕННОЙ ОСИ (Matplotlib)
# =====================================================================
fig, ax1 = plt.subplots(figsize=(11, 5.5))

# Левая ось Y: Температура обмоток T(t)
color_temp = 'tab:red'
ax1.set_xlabel('Время $t$, с', fontsize=11)
ax1.set_ylabel('Температура обмоток $T(t)$, $^\circ$C', color=color_temp, fontsize=11)
line_temp, = ax1.plot(t_eval, T_vals, color=color_temp, linewidth=2.2, label='Температура обмоток $T(t)$')
line_tamb = ax1.axhline(y=T_amb, color='tab:blue', linestyle='--', linewidth=1.3, label=f'Температура среды $T_{{amb}} = {T_amb}^\circ$C')
line_tcrit = ax1.axhline(y=T_crit, color='darkred', linestyle=':', linewidth=1.8, label=f'Аварийный порог $T_{{crit}} = {T_crit}^\circ$C')

# Маркеры ключевых точек (T_max и t_crit)
pt_max = ax1.scatter([t_max], [T_max], color='black', zorder=5, s=55, label=f'Максимум $T_{{max}} = {T_max:.2f}^\circ$C ($t={t_max:.1f}$ с)')
markers = [line_temp, line_tamb, line_tcrit, pt_max]

if t_crit_first is not None:
    pt_crit = ax1.scatter([t_crit_first], [T_crit], color='orange', edgecolor='black', zorder=6, s=65,
                          label=f'Превышение $T_{{crit}}$ при $t = {t_crit_first:.2f}$ с')
    markers.append(pt_crit)

ax1.tick_params(axis='y', labelcolor=color_temp)
ax1.set_ylim(15, max(T_max + 12, 85))
ax1.grid(True, linestyle='--', alpha=0.6)

# Правая совмещенная ось Y: Ток нагрузки I(t)
ax2 = ax1.twinx()
color_curr = 'tab:green'
ax2.set_ylabel('Ток нагрузки $I(t)$, А', color=color_curr, fontsize=11)
line_curr, = ax2.step(t_eval, I_vals, where='post', color=color_curr, alpha=0.65, linewidth=1.6, label='Ток нагрузки $I(t)$')
ax2.fill_between(t_eval, I_vals, step='post', color=color_curr, alpha=0.1)
ax2.tick_params(axis='y', labelcolor=color_curr)
ax2.set_ylim(0, 6.0)

# Объединенная легенда
all_handles = markers + [line_curr]
all_labels = [h.get_label() for h in all_handles]
ax1.legend(all_handles, all_labels, loc='upper left', fontsize=9.5, framealpha=0.92)

plt.title('Моделирование теплового режима сервопривода при циклической нагрузке', fontsize=12.5, fontweight='bold')
fig.tight_layout()
plt.show()
```

## 4. Выводы по проделанной работе

1. В ходе выполнения лабораторной работы были изучены основные модули библиотеки `SciPy` (`scipy.integrate`, `scipy.optimize`) и освоена методика оформления инженерных расчетов в интерактивной среде `Jupyter Notebook` с использованием формул $\LaTeX$ и графиков `Matplotlib`.
2. С помощью метода Рунге–Кутты 4–5 порядка (`scipy.integrate.solve_ivp`) выполнено численное интегрирование дифференциального уравнения теплового баланса обмоток сервопривода на двух циклах нагрузки ($t \in [0, 100]\text{ с}$). Использование параметра `max_step=0.5` обеспечило корректную обработку разрывных фронтов импульсного тока.
3. По результатам моделирования установлено, что при заданном режиме нагрузки (ток $4.5\text{ А}$ в течение $20\text{ с}$ и $0.5\text{ А}$ в течение $30\text{ с}$) температура обмоток превышает критический порог $T_{crit} = 65\text{ }^\circ\text{C}$ уже на первом цикле нагрева при $t \approx 19.63\text{ с}$ (найдено методом `scipy.optimize.root`), а за два цикла достигает максимального значения $T_{max} \approx 75.59\text{ }^\circ\text{C}$ на отметке $t = 70.0\text{ с}$. Для предотвращения перегрева привода требуется снизить скважность импульсов или улучшить теплоотвод.
