import numpy as np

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

# 3. Функция принимает годовую доходность (y_profit), матрицу рисков (y_risk) и число симуляций (5000).
# 5. Создаём таблицу 3x5000 для записи риска, доходности и коэффициента Шарпа каждого варианта.
# 8. Запускаем цикл на 5000 повторений для перебора разных пропорций вложений.
# 9-10. Генерируем случайные доли и делим на их сумму, чтобы в сумме всегда получалось 100% капитала.
# 13-15. По формулам Марковица считаем доходность портфеля, общий риск и коэффициент Шарпа.
