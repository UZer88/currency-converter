import json
import requests
from datetime import datetime
from difflib import get_close_matches


def load_rates():
    """Загружает курсы валют из файла rates.json.
    Если файла нет — возвращает начальные курсы.
    """
    default_rates = {
        "RUB": 1.0,
        "USD": 90.0,
        "EUR": 100.0,
        "GBP": 115.0,
        "CNY": 12.5
    }

    try:
        with open('rates.json', 'r', encoding='utf-8') as f:
            rates = json.load(f)
            print(f"Загружено {len(rates)} валют из файла")
            return rates
    except FileNotFoundError:
        print("Файл rates.json не найден. Созданы начальные курсы.")
        return default_rates
    except json.JSONDecodeError:
        print("Ошибка: файл rates.json поврежден. Используются начальные курсы.")
        return default_rates


def save_rates(rates):
    """Сохраняет курсы валют в файл rates.json"""
    try:
        with open('rates.json', 'w', encoding='utf-8') as f:
            json.dump(rates, f, ensure_ascii=False, indent=2)
        print("Курсы сохранены в файл")
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")


def save_to_history(amount, from_curr, to_curr, result):
    """Сохраняет запись о конвертации в файл history.json"""
    # Создаем запись
    record = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "amount": amount,
        "from": from_curr,
        "to": to_curr,
        "result": result
    }

    # Загружаем существующую историю
    try:
        with open('history.json', 'r', encoding='utf-8') as f:
            history = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        history = []

    # Добавляем новую запись
    history.append(record)

    # Сохраняем обратно
    try:
        with open('history.json', 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка при сохранении истории: {e}")


def show_history():
    """Показывает историю конвертаций"""
    print("\n--- История конвертаций ---")

    try:
        with open('history.json', 'r', encoding='utf-8') as f:
            history = json.load(f)

        if not history:
            print("История пуста")
            return

        print("\nДата и время | Сумма | Конвертация | Результат")
        print("-" * 70)

        for record in history:
            print(f"{record['date']} | {record['amount']:.2f} {record['from']} → {record['result']:.2f} {record['to']}")

    except FileNotFoundError:
        print("История пока пуста")
    except json.JSONDecodeError:
        print("Ошибка: файл истории поврежден")


def show_rates(rates):
    """Показывает доступные валюты"""
    print("\nДоступные валюты:")
    for currency, rate in rates.items():
        print(f"  {currency}: 1 {currency} = {rate:.2f} RUB")


def convert(amount, from_currency, to_currency, rates):
    """Конвертирует сумму из одной валюты в другую"""
    if from_currency not in rates or to_currency not in rates:
        return None

    # Сначала переводим в RUB
    amount_in_rub = amount * rates[from_currency]
    # Затем из RUB в целевую валюту
    result = amount_in_rub / rates[to_currency]

    return result


def suggest_currency(wrong_code, rates):
    """Предлагает похожий код валюты, если пользователь ошибся"""
    # Ищем похожие коды среди доступных валют
    suggestions = get_close_matches(wrong_code, rates.keys(), n=1, cutoff=0.6)

    if suggestions:
        print(f"Возможно, вы имели в виду: {suggestions[0]}")
        confirm = input(f"Использовать {suggestions[0]}? (y/n): ").lower()
        if confirm in ['y', 'yes', 'д', 'да']:
            return suggestions[0]

    return None


def add_currency(rates):
    """Добавляет новую валюту в словарь курсов"""
    print("\n--- Добавление новой валюты ---")

    # Запрашиваем код валюты
    while True:
        code = input("Код валюты (3 буквы, например JPY): ").upper()
        if len(code) != 3:
            print("Код должен состоять из 3 букв")
            continue
        if not code.isalpha():
            print("Код должен содержать только буквы")
            continue
        if code in rates:
            print(f"Валюта {code} уже существует")
            continue
        break

    # Запрашиваем курс
    while True:
        try:
            rate = float(input(f"Курс {code} к RUB (сколько RUB стоит 1 {code}): "))
            if rate <= 0:
                print("Курс должен быть положительным числом")
                continue
            break
        except ValueError:
            print("Ошибка: введите число")

    # Добавляем валюту
    rates[code] = rate
    print(f"\n✅ Валюта {code} добавлена! 1 {code} = {rate:.2f} RUB")

    return rates


def delete_currency(rates):
    """Удаляет валюту из словаря курсов"""
    print("\n--- Удаление валюты ---")

    # Показываем список валют с номерами
    currency_list = list(rates.keys())

    print("\nДоступные валюты:")
    for i, currency in enumerate(currency_list, start=1):
        print(f"{i}. {currency} (1 {currency} = {rates[currency]:.2f} RUB)")

    # Запрашиваем выбор
    while True:
        try:
            choice = int(input(f"\nВыберите номер валюты для удаления (1-{len(currency_list)}): "))
            if 1 <= choice <= len(currency_list):
                break
            else:
                print(f"Пожалуйста, введите число от 1 до {len(currency_list)}")
        except ValueError:
            print("Пожалуйста, введите число")

    selected_currency = currency_list[choice - 1]

    # Защита от удаления RUB
    if selected_currency == "RUB":
        print("\n❌ Нельзя удалить базовую валюту RUB!")
        return rates

    # Подтверждение удаления
    confirm = input(f"\nВы уверены, что хотите удалить {selected_currency}? (y/n): ").lower()
    if confirm not in ['y', 'yes', 'д', 'да']:
        print("Удаление отменено")
        return rates

    # Удаляем валюту
    del rates[selected_currency]
    print(f"\n✅ Валюта {selected_currency} удалена!")

    # Сохраняем изменения
    save_rates(rates)

    return rates


def update_rates_from_api(rates):
    """Обновляет курсы валют из API exchangerate.host"""
    print("\n--- Обновление курсов валют ---")
    print("Запрос к API...")

    try:
        # Получаем список валют для запроса (исключаем RUB)
        symbols = [c for c in rates.keys() if c != "RUB"]

        if not symbols:
            print("Нет валют для обновления")
            return rates

        # Запрашиваем курсы относительно RUB
        url = "https://api.exchangerate.host/latest"
        params = {
            "base": "RUB",
            "symbols": ",".join(symbols)
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not data.get("success", False):
            print("Ошибка: API вернул ошибку")
            return rates

        # Обновляем курсы
        api_rates = data.get("rates", {})
        updated = 0
        not_found = []

        for currency in symbols:
            if currency in api_rates:
                rates[currency] = api_rates[currency]
                updated += 1
            else:
                not_found.append(currency)

        # RUB всегда 1.0
        rates["RUB"] = 1.0

        print(f"✅ Обновлено {updated} курсов валют")
        if not_found:
            print(f"⚠️ Не найдены в API: {', '.join(not_found)}")
        print(f"Дата обновления: {data.get('date', 'неизвестна')}")

        # Сохраняем обновленные курсы
        save_rates(rates)

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")

    return rates


def show_menu():
    """Показывает главное меню"""
    print("\n" + "=" * 40)
    print("МЕНЮ:")
    print("1. Конвертировать валюту")
    print("2. Показать доступные валюты")
    print("3. Добавить новую валюту")
    print("4. Показать историю")
    print("5. Обновить курсы из API")
    print("6. Удалить валюту")
    print("7. Выйти")
    print("=" * 40)


def main():
    """Основная функция программы"""
    # Загружаем курсы при запуске
    rates = load_rates()

    print("=" * 40)
    print("     Конвертер валют")
    print("=" * 40)

    while True:
        show_menu()
        choice = input("Выберите действие (1-7): ")

        if choice == '1':
            # Конвертация
            print("\n--- Конвертация валют ---")
            show_rates(rates)

            try:
                amount = float(input("\nСумма: "))
                if amount <= 0:
                    print("Сумма должна быть положительной")
                    continue
            except ValueError:
                print("Ошибка: введите число")
                continue

            from_curr = input("Из какой валюты (код): ").upper()
            to_curr = input("В какую валюту (код): ").upper()

            # Проверка и предложение исправления для исходной валюты
            if from_curr not in rates:
                suggestion = suggest_currency(from_curr, rates)
                if suggestion:
                    from_curr = suggestion
                else:
                    print(f"Валюта {from_curr} не найдена")
                    continue

            # Проверка и предложение исправления для целевой валюты
            if to_curr not in rates:
                suggestion = suggest_currency(to_curr, rates)
                if suggestion:
                    to_curr = suggestion
                else:
                    print(f"Валюта {to_curr} не найдена")
                    continue

            result = convert(amount, from_curr, to_curr, rates)

            if result is None:
                print(f"Ошибка: одна из валют ({from_curr}, {to_curr}) не найдена")
                continue

            print(f"\n{amount:.2f} {from_curr} = {result:.2f} {to_curr}")

            # Сохраняем в историю
            save_to_history(amount, from_curr, to_curr, result)

        elif choice == '2':
            # Показать валюты
            show_rates(rates)

        elif choice == '3':
            # Добавить валюту
            rates = add_currency(rates)
            save_rates(rates)

        elif choice == '4':
            # Показать историю
            show_history()

        elif choice == '5':
            # Обновить курсы из API
            rates = update_rates_from_api(rates)

        elif choice == '6':
            # Удалить валюту
            rates = delete_currency(rates)

        elif choice == '7':
            # Выход
            print("\nДо свидания!")
            break

        else:
            print("Ошибка: введите число от 1 до 7")


if __name__ == "__main__":
    main()