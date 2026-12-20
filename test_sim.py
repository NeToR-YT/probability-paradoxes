"""Автотести: симуляції мають збігатися з теорією."""
import numpy as np

import birthday as bd
import monty_hall as mh


def test_monty_hall_three_doors():
    res = mh.simulate(200_000, 3, seed=1)
    assert abs(res["win_stay"].mean() - 1 / 3) < 0.005
    assert abs(res["win_switch"].mean() - 2 / 3) < 0.005


def test_monty_hall_strategies_complementary():
    # для 3 дверей рівно одна стратегія виграє в кожній грі
    res = mh.simulate(10_000, 3, seed=2)
    assert np.all(res["win_stay"] != res["win_switch"])
    # ведучий ніколи не лишає закритими ті самі двері, що вибрав гравець
    assert np.all(res["other"] != res["choice"])


def test_monty_hall_n_doors():
    res = mh.simulate(200_000, 5, seed=3)
    assert abs(res["win_switch"].mean() - 4 / 5) < 0.005


def test_birthday_exact():
    assert bd.exact_min_n(0.5) == 23
    assert bd.exact_min_n(0.99) == 57
    assert abs(bd.exact_prob(23) - 0.5073) < 1e-4


def test_birthday_simulation():
    rng = np.random.default_rng(4)
    assert abs(bd.simulate_prob(23, 100_000, rng=rng) - 0.5073) < 0.01
