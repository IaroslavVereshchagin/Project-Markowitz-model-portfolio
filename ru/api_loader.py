import requests
import pandas as pd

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

# 4. Объявляем функцию получения цен закрытия по тикеру акции начиная с заданной даты.
# 5-9. Формируем полную ссылку к официальному API Московской биржи (режим торгов TQBR).
# 10. Указываем параметры запроса: дату старта, отключение метаданных и колонки даты и цены закрытия.
# 11-13. Отправляем запрос на сервер биржи, переводим ответ в JSON и достаём список строк с котировками.
# 14-17. Создаём таблицу pandas, удаляем пустые значения и делаем дату главным индексом.
