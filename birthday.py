"""Задача про дні народження: точна формула і симуляція.

Питання: яка найменша кількість людей n, щоб ймовірність того, що хоча б
двоє мають спільний день народження, була не меншою за задану p?
Вважаємо, що всі дні року рівноймовірні і незалежні (365 днів, без 29.02).
"""
import numpy as np


def exact_prob(n, days=365):
    """Точна ймовірність збігу в групі з n людей.

    Через протилежну подію «всі дні різні»:
      P(всі різні) = 365/365 · 364/365 · ... · (365 - n + 1)/365
      P(збіг) = 1 - P(всі різні)
    """
    if n > days:
        return 1.0
    k = np.arange(n)
    return 1 - np.prod((days - k) / days)


def exact_min_n(p, days=365):
    """Найменше n, для якого точна ймовірність збігу >= p."""
    n = 1
    while exact_prob(n, days) < p:
        n += 1
    return n


def simulate_prob(n, trials, days=365, rng=None):
    """Оцінка ймовірності збігу для групи з n людей методом Монте-Карло.

    Генеруємо trials груп по n випадкових днів, сортуємо кожну групу:
    якщо два сусідні дні однакові, у групі є збіг.
    Частка таких груп і є оцінкою ймовірності.
    """
    rng = rng if rng is not None else np.random.default_rng()
    if n < 2:
        return 0.0
    bdays = np.sort(rng.integers(0, days, size=(trials, n)), axis=1)
    has_match = (np.diff(bdays, axis=1) == 0).any(axis=1)
    return has_match.mean()


def simulate_curve(n_max, trials, days=365, seed=None):
    """Ймовірності збігу (симуляція) для груп від 1 до n_max людей."""
    rng = np.random.default_rng(seed)
    ns = np.arange(1, n_max + 1)
    probs = np.array([simulate_prob(n, trials, days, rng) for n in ns])
    return ns, probs


def sim_min_n(ns, probs, p):
    """Перше n із симуляції, де оцінена ймовірність досягла p (або None)."""
    idx = np.nonzero(probs >= p)[0]
    return int(ns[idx[0]]) if len(idx) else None


def random_group(n, days=365, seed=None):
    """Одна випадкова група: масив днів народження (0..days-1)."""
    rng = np.random.default_rng(seed)
    return rng.integers(0, days, n)
