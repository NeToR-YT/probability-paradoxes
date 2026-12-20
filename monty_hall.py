"""Парадокс Монті Голла: симуляція і теоретичні ймовірності.

Правила гри (класичний варіант, n дверей):
  1) за одними з n дверей автомобіль, за рештою кози;
  2) гравець вибирає одні двері;
  3) ведучий, який ЗНАЄ, де автомобіль, відкриває n - 2 інші двері з козами,
     тож закритими лишаються двері гравця і ще одні;
  4) гравець або лишає свій вибір, або переходить на інші закриті двері.
"""
import numpy as np


def theory(n_doors=3):
    """Теоретичні ймовірності виграшу: (залишити, змінити).

    Залишити: виграє лише тоді, коли з першого разу вгадав, P = 1/n.
    Змінити: виграє завжди, коли спершу НЕ вгадав, P = (n - 1)/n.
    """
    return 1 / n_doors, (n_doors - 1) / n_doors


def simulate(n_games, n_doors=3, seed=None):
    """Розігрує n_games ігор одночасно (векторно через NumPy).

    Повертає словник масивів довжини n_games:
      prize   номер дверей з автомобілем (0..n-1)
      choice  перший вибір гравця
      other   друга закрита двері, на які можна перейти
      win_stay, win_switch  виграш при кожній стратегії (True/False)
    """
    rng = np.random.default_rng(seed)
    prize = rng.integers(0, n_doors, n_games)
    choice = rng.integers(0, n_doors, n_games)

    # Якщо гравець не вгадав, ведучий мусить лишити закритими саме двері
    # з автомобілем, тож other = prize.
    # Якщо вгадав, ведучий лишає закритими випадкові інші двері:
    # r від 0 до n-2, і зсуваємо на 1, щоб не потрапити на choice.
    r = rng.integers(0, n_doors - 1, n_games)
    random_other = r + (r >= choice)
    other = np.where(choice == prize, random_other, prize)

    return {
        "prize": prize,
        "choice": choice,
        "other": other,
        "win_stay": choice == prize,
        "win_switch": other == prize,
    }


def running_frequency(wins):
    """Частота виграшів після 1, 2, ..., N ігор (для графіка збіжності)."""
    return np.cumsum(wins) / np.arange(1, len(wins) + 1)


def confidence_interval(p_hat, n, z=1.96):
    """95 % довірчий інтервал для ймовірності: p ± z·sqrt(p(1 - p)/n)."""
    half = z * np.sqrt(p_hat * (1 - p_hat) / n)
    return p_hat - half, p_hat + half
