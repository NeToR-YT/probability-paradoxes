"""Сторінка «Задача про дні народження»."""
from datetime import date, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import birthday as bd

MONTHS = ["січня", "лютого", "березня", "квітня", "травня", "червня",
          "липня", "серпня", "вересня", "жовтня", "листопада", "грудня"]


def day_to_text(d):
    """Номер дня року (0..364) у дату на кшталт «14 лютого»."""
    dt = date(2025, 1, 1) + timedelta(days=int(d))  # 2025 не високосний
    return f"{dt.day} {MONTHS[dt.month - 1]}"


@st.cache_data(show_spinner="Симуляція...")
def curve(n_max, trials, days, seed):
    return bd.simulate_curve(n_max, trials, days, seed)


st.title("🎂 Задача про дні народження")
st.write("Яка найменша кількість людей у групі потрібна, щоб із заданою "
         "ймовірністю хоча б двоє мали спільний день народження?")

tab_sim, tab_group = st.tabs(["📊 Пошук n симуляцією", "👥 Одна група"])

with tab_sim:
    c1, c2, c3, c4 = st.columns(4)
    p = c1.slider("Бажана ймовірність збігу p", 0.05, 0.99, 0.50, 0.01)
    trials = c2.number_input("Симуляцій на кожен розмір групи", 1000,
                             100_000, 10_000, step=1000)
    days = c3.number_input("Днів у році", 2, 1000, 365)
    seed = c4.number_input("Зерно генератора (seed)", 0, 10**9, 42)

    n_exact = bd.exact_min_n(p, days)
    n_max = int(min(max(2 * n_exact, 30), days + 1))
    ns, probs = curve(n_max, int(trials), int(days), int(seed))
    n_sim = bd.sim_min_n(ns, probs, p)
    exact = np.array([bd.exact_prob(n, days) for n in ns])

    m1, m2, m3 = st.columns(3)
    m1.metric("Мінімум людей (симуляція)", n_sim,
              f"{int(trials)} груп на кожне n", delta_color="off",
              delta_arrow="off", border=True)
    m2.metric("Мінімум людей (точна формула)", n_exact,
              "P(n) = 1 - 365·364·...·(365-n+1)/365ⁿ", delta_color="off",
              delta_arrow="off", border=True)
    m3.metric(f"P(збіг) для n = {n_exact}",
              f"{bd.exact_prob(n_exact, days):.4f}",
              f"симуляція: {probs[n_exact - 1]:.4f}", delta_color="off", delta_arrow="off", border=True)
    if n_sim != n_exact:
        st.caption("Симуляція дає випадкову оцінку: біля межі p сусідні n "
                   "можуть помінятися місцями. Більше симуляцій зменшує "
                   "похибку (стандартна похибка ≈ √(p(1-p)/N)).")

    fig = go.Figure()
    fig.add_scatter(x=ns, y=exact, name="Точна формула",
                    line=dict(color="#1f77b4", width=3))
    fig.add_scatter(x=ns, y=probs, name="Симуляція", mode="markers",
                    marker=dict(color="#ff7f0e", size=7))
    fig.add_hline(y=p, line_dash="dash", line_color="gray",
                  annotation_text=f"p = {p:.2f}")
    fig.add_vline(x=n_exact, line_dash="dot", line_color="green",
                  annotation_text=f"n = {n_exact}")
    fig.update_layout(xaxis_title="Кількість людей у групі n",
                      yaxis_title="Ймовірність хоча б одного збігу",
                      yaxis_range=[0, 1.02], height=450,
                      legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, width="stretch")

    table = pd.DataFrame({"n": ns, "Симуляція": probs, "Точно": exact,
                          "Різниця": probs - exact})
    with st.expander("Таблиця ймовірностей для всіх n"):
        st.dataframe(table.style.format({"Симуляція": "{:.4f}",
                                         "Точно": "{:.4f}",
                                         "Різниця": "{:+.4f}"}),
                     hide_index=True, width="stretch")
    st.download_button("⬇️ Завантажити таблицю (CSV)",
                       table.to_csv(index=False).encode("utf-8"),
                       "birthday.csv", "text/csv")

    st.subheader("Відомі значення (365 днів)")
    known = [0.5, 0.7, 0.9, 0.95, 0.99]
    st.dataframe(pd.DataFrame({
        "p": known,
        "Мінімальне n": [bd.exact_min_n(q) for q in known],
        "P(збіг) при цьому n": [round(bd.exact_prob(bd.exact_min_n(q)), 4)
                                for q in known]}),
        hide_index=True)

with tab_group:
    st.write("Генеруємо одну випадкову групу і показуємо, у кого збіглися "
             "дні народження.")
    g1, g2 = st.columns(2)
    n_people = g1.number_input("Людей у групі", 2, 365, 23)
    if g2.button("🎲 Згенерувати групу", type="primary"):
        st.session_state.bd_seed = int(np.random.randint(10**9))
    gseed = st.session_state.get("bd_seed", 6)
    group = bd.random_group(int(n_people), 365, gseed)

    values, counts = np.unique(group, return_counts=True)
    shared = values[counts > 1]
    if len(shared):
        st.success(f"Збіг є! Спільних днів народження: {len(shared)}.")
        for d in shared:
            who = ", ".join(f"Людина {i + 1}"
                            for i in np.nonzero(group == d)[0])
            st.write(f"🎂 **{day_to_text(d)}**: {who}")
    else:
        st.warning("У цій групі всі дні народження різні.")
    st.caption(f"Теоретична ймовірність збігу для {n_people} людей: "
               f"{bd.exact_prob(int(n_people)):.4f}")

    df = pd.DataFrame({"Людина": np.arange(1, n_people + 1),
                       "День народження": [day_to_text(d) for d in group],
                       "Збіг": ["так" if d in shared else "" for d in group]})
    st.dataframe(df.style.apply(
        lambda r: ["background-color:#ffe08a" if r["Збіг"] else ""] * 3,
        axis=1), hide_index=True, height=400)
