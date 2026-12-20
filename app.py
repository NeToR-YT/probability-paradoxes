"""Головний файл. Запуск: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="Ймовірнісні парадокси", page_icon="🎲",
                   layout="wide")

pages = [
    st.Page("monty_hall_page.py", title="Парадокс Монті Голла",
            icon="🚪", default=True),
    st.Page("birthday_page.py", title="Задача про дні народження",
            icon="🎂"),
    st.Page("theory_page.py", title="Теорія і формули", icon="📘"),
]
nav = st.navigation(pages)

with st.sidebar:
    st.caption("Комп'ютерні проєкти з теорії ймовірностей (3 рівень), "
               "задачі №2 і №3.")
    st.caption("Кіяшко Олексій, група 1П-23")

nav.run()
