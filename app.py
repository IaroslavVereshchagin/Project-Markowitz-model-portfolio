import streamlit as st
import pandas as pd
import numpy as np
import requests
import matplotlib.pyplot as plt

st.set_page_config(page_title="Markowitz Portfolio AI", layout="wide")

if "users" not in st.session_state:
    st.session_state.users = {
        "iaroslav": "1580",
        "investor": "2026"
    }

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("Интеллектуальный помощник инвестора (Модель Марковица)")
    tab1, tab2 = st.tabs(["Вход в аккаунт", "Регистрация"])
    
    with tab1:
        login = st.text_input("Логин", key="login_input")
        password = st.text_input("Пароль", type="password", key="pass_input")
        if st.button("Войти"):
            if login in st.session_state.users and st.session_state.users[login] == password:
                st.session_state.logged_in = True
                st.session_state.user = login
                st.rerun()
            else:
                st.error("Неверный логин или пароль")
                
    with tab2:
        new_login = st.text_input("Придумайте логин", key="reg_login")
        new_pass = st.text_input("Придумайте пароль", type="password", key="reg_pass")
        if st.button("Создать аккаунт"):
            if not new_login or not new_pass:
                st.warning("Заполните оба поля")
            elif new_login in st.session_state.users:
                st.error("Такой пользователь уже существует")
            else:
                st.session_state.users[new_login] = new_pass
                st.success("Аккаунт создан! Теперь войдите во вкладке «Вход в аккаунт».")
    st.stop()

def get_moex_data(paper, day_start="2025-01-01"):
    parts = [
        "https://iss." + "moex.com", "iss", "history", "engines", "stock",
        "markets", "shares", "boards", "TQBR", "securities", f"{paper}.json"
    ]
    link = "/".join(parts)
    params = {"from": day_start, "iss.meta": "off", "history.columns": "TRADEDATE,CLOSE"}
    response = requests.get(link, params=params, verify=False)
    raw_json = response.json()
    rows = raw_json["history"]["data"]
    table = pd.DataFrame(rows, columns=["Date", "Close"])
    table = table.dropna()
    table.set_index("Date", inplace=True)
    return table["Close"]

def make_portfolio_table(list_papers, day_start):
    main_table = pd.DataFrame()
    for paper in list_papers:
        main_table[paper] = get_moex_data(paper, day_start)
    return main_table.dropna()

def portfel(main_table):
    steps = main_table.pct_change().dropna()
    y_profit = steps.mean().values * 252
    y_risk = steps.cov().values * 252
    return y_profit, y_risk

def generate_portfolios(y_profit, y_risk, num_portfolios=5000):
    num_assets = len(y_profit)
    results = np.zeros((3, num_portfolios))
    weights_list = []

    for i in range(num_portfolios):
        weights = np.random.random(num_assets)
        weights = weights / np.sum(weights)
        weights_list.append(weights)

        p_return = np.sum(y_profit * weights)
        p_vol = np.sqrt(np.dot(weights.T, np.dot(y_risk, weights)))
        sharpe = p_return / p_vol

        results[0, i] = p_vol
        results[1, i] = p_return
        results[2, i] = sharpe

    return results, weights_list

def find_best_portfolio(results, weights_list):
    best_index = np.argmax(results[2])
    best_vol = results[0, best_index]
    best_return = results[1, best_index]
    best_weights = weights_list[best_index]
    return best_weights, best_vol, best_return

st.sidebar.write(f"Пользователь: **{st.session_state.user}**")
if st.session_state.user == "iaroslav":
    st.sidebar.success("Статус: Администратор проекта")
    with st.sidebar.expander("Панель администратора"):
        st.write("Зарегистрированные пользователи:")
        st.write(list(st.session_state.users.keys()))

if st.sidebar.button("Выйти"):
    st.session_state.logged_in = False
    st.rerun()

st.title("Оптимизация инвестиционного портфеля (Модель Марковица)")

available_stocks = {
    "Сбербанк (SBER)": "SBER",
    "Лукойл(LKOH)": "LKOH",
    "Яндекс (YDEX)": "YDEX",
    "Т-Технологии (T)": "T",
    "Газпром (GAZP)": "GAZP",
    "Роснефть (ROSN)": "ROSN",
    "Норникель (GMKN)": "GMKN",
    "Полюс Золото (PLZL)": "PLZL",
    "Озон (OZON)": "OZON",
    "Аэрофлот (AFLT)": "AFLT",
    "МТС (MTSS)": "MTSS",
    "Магнит (MGNT)": "MGNT",
    "НОВАТЭК (NVTK)": "NVTK",
    "Северсталь (CHMF)": "CHMF",
    "ВТБ (VTBR)": "VTBR"
}

selected_names = st.multiselect(
    "Выберите акции Московской биржи (минимум 2):",
    list(available_stocks.keys()),
    default=list(available_stocks.keys())[:3]
)

budget = st.number_input("Ваш инвестиционный бюджет (руб.):", min_value=1000, value=100000, step=5000)

if st.button("Рассчитать идеальный портфель"):
    if len(selected_names) < 2:
        st.warning("Выберите хотя бы 2 компании для диверсификации.")
    else:
        with st.spinner("Загружаем реальные котировки с Мосбиржи..."):
            tickers = [available_stocks[name] for name in selected_names]
            main_table = make_portfolio_table(tickers, "2025-01-01")
            y_profit, y_risk = portfel(main_table)
            results, weights_list = generate_portfolios(y_profit, y_risk)
            best_weights, best_vol, best_return = find_best_portfolio(results, weights_list)

        col1, col2 = st.columns(2)
        col1.metric("Ожидаемая годовая доходность", f"{best_return * 100:.2f}%")
        col2.metric("Годовой риск (волатильность)", f"{best_vol * 100:.2f}%")

        st.subheader("Рекомендуемое распределение капитала")
        allocation = pd.DataFrame({
            "Компания": selected_names,
            "Доля в портфеле (%)": np.round(best_weights * 100, 2),
            "Сумма вложения (руб.)": np.round(best_weights * budget, 2)
        })
        st.table(allocation)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        ax1.pie(best_weights, labels=tickers, autopct="%1.1f%%", startangle=90)
        ax1.set_title("Структура оптимального портфеля")

        scatter = ax2.scatter(results[0, :] * 100, results[1, :] * 100, c=results[2, :], cmap="viridis", alpha=0.5)
        ax2.scatter(best_vol * 100, best_return * 100, color="red", s=100, label="Оптимальный портфель")
        ax2.set_xlabel("Риск (%)")
        ax2.set_ylabel("Доходность (%)")
        ax2.set_title("Эффективная граница (5000 портфелей)")
        ax2.legend()
        plt.colorbar(scatter, ax=ax2, label="Коэффициент Шарпа")

        st.pyplot(fig)

        if st.session_state.user == "iaroslav":
            with st.expander("Данные котировок MOEX (просмотр администратора)"):
                st.dataframe(main_table.tail(10))
