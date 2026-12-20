"""Сторінка «Парадокс Монті Голла»: симуляція + гра вручну."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import monty_hall as mh

st.title("🚪 Парадокс Монті Голла")
st.write("Порівняння стратегій **«залишити вибір»** і **«змінити вибір»** "
         "методом Монте-Карло.")

tab_sim, tab_play = st.tabs(["📊 Симуляція", "🎮 Зіграй сам"])


@st.cache_data(show_spinner=False)
def run(n_games, n_doors, seed):
    """Кешуємо результат, щоб графіки не перераховувались при кожному кліку."""
    return mh.simulate(n_games, n_doors, seed)


# ---------------------------------------------------------------- симуляція
with tab_sim:
    c1, c2, c3 = st.columns(3)
    n_games = c1.number_input("Кількість ігор", 100, 1_000_000, 10_000,
                              step=1000)
    n_doors = c2.slider("Кількість дверей", 3, 10, 3)
    seed = c3.number_input("Зерно генератора (seed)", 0, 10**9, 42,
                           help="Однакове зерно дає однакові результати.")

    res = run(int(n_games), n_doors, int(seed))
    p_stay = res["win_stay"].mean()
    p_switch = res["win_switch"].mean()
    t_stay, t_switch = mh.theory(n_doors)
    ci_stay = mh.confidence_interval(p_stay, n_games)
    ci_switch = mh.confidence_interval(p_switch, n_games)

    m1, m2, m3 = st.columns(3)
    m1.metric("Залишити вибір: виграші", f"{p_stay:.4f}",
              f"{p_stay - t_stay:+.4f} від теорії {t_stay:.4f}",
              delta_color="off", delta_arrow="off", border=True)
    m2.metric("Змінити вибір: виграші", f"{p_switch:.4f}",
              f"{p_switch - t_switch:+.4f} від теорії {t_switch:.4f}",
              delta_color="off", delta_arrow="off", border=True)
    m3.metric("Зміна вигідніша у", f"{p_switch / p_stay:.2f} раза",
              f"теорія: {n_doors - 1} раза", delta_color="off", delta_arrow="off", border=True)

    st.subheader("Підсумкова таблиця")
    summary = pd.DataFrame({
        "Стратегія": ["Залишити", "Змінити"],
        "Виграшів": [int(res["win_stay"].sum()), int(res["win_switch"].sum())],
        "Частота (симуляція)": [p_stay, p_switch],
        "Теорія": [t_stay, t_switch],
        "95 % довірчий інтервал": [f"[{ci_stay[0]:.4f}; {ci_stay[1]:.4f}]",
                                   f"[{ci_switch[0]:.4f}; {ci_switch[1]:.4f}]"],
        "Теорія в інтервалі": ["так" if ci_stay[0] <= t_stay <= ci_stay[1]
                               else "ні",
                               "так" if ci_switch[0] <= t_switch
                               <= ci_switch[1] else "ні"],
    })
    st.dataframe(summary, hide_index=True, width="stretch",
                 column_config={
                     "Частота (симуляція)": st.column_config.NumberColumn(
                         format="%.4f"),
                     "Теорія": st.column_config.NumberColumn(format="%.4f")})

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Збіжність частоти до ймовірності")
        # Для великої кількості ігор малюємо ~2000 точок на лог-шкалі,
        # щоб графік не гальмував.
        idx = np.unique(np.geomspace(1, n_games, 2000).astype(int)) - 1
        x = idx + 1
        fig = go.Figure()
        fig.add_scatter(x=x, y=mh.running_frequency(res["win_stay"])[idx],
                        name="Залишити", line=dict(color="#d62728"))
        fig.add_scatter(x=x, y=mh.running_frequency(res["win_switch"])[idx],
                        name="Змінити", line=dict(color="#2ca02c"))
        fig.add_hline(y=t_stay, line_dash="dash", line_color="#d62728",
                      annotation_text=f"1/{n_doors}")
        fig.add_hline(y=t_switch, line_dash="dash", line_color="#2ca02c",
                      annotation_text=f"{n_doors - 1}/{n_doors}")
        fig.update_layout(xaxis_type="log", xaxis_title="Кількість ігор",
                          yaxis_title="Частка виграшів", yaxis_range=[0, 1],
                          height=420, legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Порівняння")
        bar = go.Figure()
        bar.add_bar(x=["Залишити", "Змінити"], y=[p_stay, p_switch],
                    name="Симуляція", marker_color=["#d62728", "#2ca02c"],
                    text=[f"{p_stay:.3f}", f"{p_switch:.3f}"],
                    textposition="outside")
        bar.add_scatter(x=["Залишити", "Змінити"], y=[t_stay, t_switch],
                        mode="markers", name="Теорія",
                        marker=dict(symbol="line-ew-open", size=40,
                                    color="black", line_width=3))
        bar.update_layout(yaxis_range=[0, 1.05], height=420,
                          yaxis_title="Ймовірність виграшу",
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(bar, width="stretch")

    st.subheader("Перші 20 ігор")
    k = min(20, n_games)
    first = pd.DataFrame({
        "Гра": np.arange(1, k + 1),
        "Автомобіль за дверима": res["prize"][:k] + 1,
        "Вибір гравця": res["choice"][:k] + 1,
        "Лишились закритими": [f"{min(c, o) + 1} і {max(c, o) + 1}"
                               for c, o in zip(res["choice"][:k],
                                               res["other"][:k])],
        "Залишити": np.where(res["win_stay"][:k], "🚗 виграш", "🐐"),
        "Змінити": np.where(res["win_switch"][:k], "🚗 виграш", "🐐"),
    })
    st.dataframe(first, hide_index=True, width="stretch")

    full = pd.DataFrame({k_: v + 1 if k_ in ("prize", "choice", "other")
                         else v for k_, v in res.items()})
    st.download_button("⬇️ Завантажити всі ігри (CSV)",
                       full.to_csv(index_label="game").encode("utf-8"),
                       "monty_hall.csv", "text/csv")

# ---------------------------------------------------------------- гра
with tab_play:
    st.write("Виберіть двері. Ведучий відкриє одні з козою, після чого "
             "можна залишити вибір або змінити його.")
    ss = st.session_state
    if "mh_stage" not in ss:
        ss.mh_stage = "choose"
        ss.mh_prize = int(np.random.randint(3))
        ss.mh_stats = {"stay": [0, 0], "switch": [0, 0]}  # [виграші, ігри]

    def new_round():
        ss.mh_stage = "choose"
        ss.mh_prize = int(np.random.randint(3))

    def pick(d):
        ss.mh_choice = d
        # ведучий відкриває двері з козою, відмінні від вибору гравця
        goats = [i for i in range(3) if i != d and i != ss.mh_prize]
        ss.mh_opened = int(np.random.choice(goats))
        ss.mh_stage = "decide"

    def decide(switch):
        final = 3 - ss.mh_choice - ss.mh_opened if switch else ss.mh_choice
        ss.mh_final = final
        ss.mh_switched = switch
        key = "switch" if switch else "stay"
        ss.mh_stats[key][1] += 1
        ss.mh_stats[key][0] += int(final == ss.mh_prize)
        ss.mh_stage = "result"

    cols = st.columns(3)
    for d in range(3):
        with cols[d]:
            if ss.mh_stage == "choose":
                face = "🚪"
            elif ss.mh_stage == "decide":
                face = "🐐" if d == ss.mh_opened else "🚪"
            else:
                face = "🚗" if d == ss.mh_prize else "🐐"
            mark = ""
            if ss.mh_stage != "choose" and d == ss.mh_choice:
                mark = " ← ваш перший вибір"
            st.markdown(f"<div style='font-size:90px;text-align:center'>"
                        f"{face}</div><p style='text-align:center'>"
                        f"<b>Двері {d + 1}</b>{mark}</p>",
                        unsafe_allow_html=True)
            if ss.mh_stage == "choose":
                st.button(f"Вибрати двері {d + 1}", key=f"pick{d}",
                          on_click=pick, args=(d,), width="stretch")

    if ss.mh_stage == "decide":
        other = 3 - ss.mh_choice - ss.mh_opened
        st.info(f"Ведучий відкрив двері {ss.mh_opened + 1}: там коза. "
                f"Залишити двері {ss.mh_choice + 1} чи змінити на "
                f"двері {other + 1}?")
        b1, b2 = st.columns(2)
        b1.button("Залишити вибір", on_click=decide, args=(False,),
                  width="stretch")
        b2.button("Змінити вибір", on_click=decide, args=(True,),
                  width="stretch", type="primary")
    elif ss.mh_stage == "result":
        won = ss.mh_final == ss.mh_prize
        how = "змінили" if ss.mh_switched else "залишили"
        msg = (f"Ви {how} вибір і відкрили двері {ss.mh_final + 1}. "
               f"Автомобіль був за дверима {ss.mh_prize + 1}.")
        (st.success if won else st.error)(("🎉 Виграш! " if won else
                                           "Коза. ") + msg)
        st.button("Нова гра", on_click=new_round, type="primary")

    st.divider()
    st.subheader("Ваша статистика")
    s = ss.mh_stats
    rows = []
    for key, name, th in (("stay", "Залишити", 1 / 3),
                          ("switch", "Змінити", 2 / 3)):
        w, g = s[key]
        rows.append({"Стратегія": name, "Ігор": g, "Виграшів": w,
                     "Частота": f"{w / g:.3f}" if g else "-",
                     "Теорія": f"{th:.3f}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    if st.button("Скинути статистику"):
        ss.mh_stats = {"stay": [0, 0], "switch": [0, 0]}
        st.rerun()
