# Ймовірнісні парадокси (комп'ютерні проєкти, 3 рівень)

Задачі №2 (парадокс Монті Голла) і №3 (задача про дні народження).
Автор: Кіяшко Олексій, група 1П-23.

## Запуск на Windows
Потрібен Python 3.10 або новіший (python.org, при встановленні поставити
галочку «Add Python to PATH»). Далі двічі клікнути `run.bat`
або в терміналі в цій папці:

```
pip install -r requirements.txt
streamlit run app.py
```
Програма відкриється в браузері (http://localhost:8501).

## Публікація посиланням (Streamlit Community Cloud, безкоштовно)
1. Завантажити цю папку в публічний репозиторій GitHub.
2. Зайти на https://share.streamlit.io, увійти через GitHub.
3. «Create app», вибрати репозиторій, Main file path: `app.py`, «Deploy».
Через 1-2 хвилини з'явиться посилання на кшталт
`https://<назва>.streamlit.app`, його і здавати.

## Файли
- `app.py`: головний файл, меню з трьох сторінок
- `monty_hall.py`, `birthday.py`: уся математика (симуляція і точні формули)
- `monty_hall_page.py`, `birthday_page.py`, `theory_page.py`: сторінки інтерфейсу
- `test_sim.py`: автотести, що симуляція збігається з теорією (`python -m pytest`)
- `SHPARGALKA.md`: коротко про рішення і формули
