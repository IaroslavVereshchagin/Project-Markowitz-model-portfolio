import numpy as np

def find_best_portfolio(results, weights_list):
    best_index = np.argmax(results[2])
    best_vol = results[0, best_index]
    best_return = results[1, best_index]
    best_weights = weights_list[best_index]
    return best_weights, best_vol, best_return

# 3. Функция принимает матрицу результатов симуляции и список всех сгенерированных долей.
# 4. Находим индекс портфеля с самым высоким коэффициентом Шарпа (строка с индексом 2).
# 5-7. Достаём его риск, ожидаемую доходность и оптимальные проценты вложений для каждой акции.
