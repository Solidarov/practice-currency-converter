import sys
import requests

from config import console, API_BASE


def fetch_currencies() -> dict[str, str]:
    """Завантажує список доступних валют з API.

    Returns:
        Словник {код_валюти: назва_валюти}, наприклад {"USD": "US Dollar"}.

    Raises:
        SystemExit: Якщо не вдалося з'єднатися з API.
    """
    try:
        response = requests.get(f"{API_BASE}/currencies", timeout=10)
        response.raise_for_status()
        data = response.json()

        currencies = {}
        for item in data:
            currencies[item["iso_code"]] = item["name"]

        return currencies

    except requests.ConnectionError:
        console.print(
            "\n[error]✗ Помилка з'єднання.[/error] Перевірте підключення до інтернету."
        )
        sys.exit(1)
    except requests.Timeout:
        console.print("\n[error]✗ Таймаут запиту.[/error] Спробуйте пізніше.")
        sys.exit(1)
    except requests.RequestException as e:
        console.print(f"\n[error]✗ Помилка API:[/error] {e}")
        sys.exit(1)


def fetch_rate(base: str, quote: str) -> float | None:
    """Отримує курс валютної пари з API.

    Args:
        base: Код вихідної валюти (наприклад, "USD").
        quote: Код цільової валюти (наприклад, "EUR").

    Returns:
        Курс обміну як float, або None у разі помилки.
    """
    try:
        response = requests.get(f"{API_BASE}/rate/{base}/{quote}", timeout=10)
        response.raise_for_status()
        data = response.json()
        return float(data["rate"])

    except requests.ConnectionError:
        console.print(
            "\n[error]✗ Помилка з'єднання.[/error] Перевірте підключення до інтернету."
        )
        return None
    except requests.Timeout:
        console.print("\n[error]✗ Таймаут запиту.[/error] Спробуйте пізніше.")
        return None
    except (requests.RequestException, KeyError, ValueError) as e:
        console.print(f"\n[error]✗ Помилка отримання курсу:[/error] {e}")
        return None
