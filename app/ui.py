import questionary
from rich.panel import Panel
from rich.text import Text

from config import console
from api import fetch_currencies, fetch_rate


def select_currency(
    prompt: str,
    currencies: dict[str, str],
    default: str | None = None,
) -> str | None:
    """Інтерактивний вибір валюти з автодоповненням.

    Args:
        prompt: Текст запиту для користувача.
        currencies: Словник доступних валют {код: назва}.
        default: Код валюти за замовчуванням.

    Returns:
        Код обраної валюти або None, якщо користувач скасував вибір.
    """
    choices = [f"{code} — {name}" for code, name in sorted(currencies.items())]

    default_choice = None
    if default and default in currencies:
        default_choice = f"{default} — {currencies[default]}"

    answer = questionary.autocomplete(
        prompt,
        choices=choices,
        default=default_choice or "",
        validate=lambda text: (
            True
            if text in choices
            else "Оберіть валюту зі списку (почніть вводити код або назву)"
        ),
        style=questionary.Style(
            [
                ("qmark", "fg:cyan bold"),
                ("question", "fg:white bold"),
                ("answer", "fg:green bold"),
                ("pointer", "fg:cyan bold"),
                ("highlighted", "fg:cyan bold"),
                ("selected", "fg:green"),
            ]
        ),
    ).ask()

    if answer is None:
        return None

    return answer.split(" — ")[0]


def get_amount() -> float | None:
    """Запитує суму у користувача з валідацією.

    Returns:
        Введена сума як float, або None якщо користувач скасував введення.
    """

    def validate_amount(text: str) -> bool | str:
        try:
            value = float(text.replace(",", "."))
            if value <= 0:
                return "Сума повинна бути більше 0"
            return True
        except ValueError:
            return "Введіть числове значення (наприклад: 100 або 99.50)"

    answer = questionary.text(
        "Введіть суму:",
        validate=validate_amount,
        style=questionary.Style(
            [
                ("qmark", "fg:cyan bold"),
                ("question", "fg:white bold"),
                ("answer", "fg:green bold"),
            ]
        ),
    ).ask()

    if answer is None:
        return None

    return float(answer.replace(",", "."))


def display_result(amount: float, from_cur: str, to_cur: str, rate: float) -> None:
    """Виводить результат конвертації у красивому форматі.

    Args:
        amount: Вхідна сума.
        from_cur: Код вихідної валюти.
        to_cur: Код цільової валюти.
        rate: Курс обміну.
    """
    result = amount * rate

    result_text = Text()
    result_text.append(f"  {amount:,.2f} ", style="bold white")
    result_text.append(from_cur, style="bold cyan")
    result_text.append("  =  ", style="dim white")
    result_text.append(f"{result:,.2f} ", style="bold green")
    result_text.append(to_cur, style="bold cyan")
    result_text.append("\n")

    rate_text = Text()
    rate_text.append(f"  Курс: 1 {from_cur} = ", style="dim white")
    rate_text.append(f"{rate:.6g}", style="magenta")
    rate_text.append(f" {to_cur}", style="dim white")

    combined = Text()
    combined.append_text(result_text)
    combined.append_text(rate_text)

    console.print()
    console.print(
        Panel(
            combined,
            title="[bold cyan]Результат[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


def show_header() -> None:
    """Відображає заголовок програми."""
    header = Text()
    header.append("Конвертер Валют", style="bold cyan")
    header.append("\n")
    header.append("Актуальні курси від 84 центральних банків", style="dim white")

    console.print()
    console.print(
        Panel(
            header,
            border_style="bright_cyan",
            padding=(1, 2),
        )
    )
    console.print()


def main() -> None:
    """Точка входу — головний цикл програми."""
    show_header()

    # Завантаження списку валют
    console.print("[info]Завантаження списку валют...[/info]")
    currencies = fetch_currencies()
    console.print(f"[success]✓ Завантажено {len(currencies)} валют[/success]\n")

    # Початкові значення
    current_from = current_to = None
    current_amount: float | None = None

    while True:
        #  Вибір вихідної валюти
        from_cur = select_currency(
            "Оберіть вихідну валюту (FROM):",
            currencies,
            default=current_from,
        )
        if from_cur is None:
            console.print("\n[warning]До побачення![/warning]")
            break

        #  Вибір цільової валюти
        to_cur = select_currency(
            "Оберіть цільову валюту (TO):",
            currencies,
            default=current_to,
        )
        if to_cur is None:
            console.print("\n[warning]До побачення![/warning]")
            break

        # Перевірка на однакові валюти
        if from_cur == to_cur:
            console.print(
                "\n[warning]⚠ Вихідна та цільова валюти однакові. "
                "Оберіть різні валюти.[/warning]\n"
            )
            continue

        #  Введення суми
        amount = get_amount()
        if amount is None:
            console.print("\n[warning]До побачення![/warning]")
            break

        # Зберігаємо поточні значення
        current_from = from_cur
        current_to = to_cur
        current_amount = amount

        #  Отримання курсу та вивід результату
        console.print("\n[info]Отримання курсу...[/info]")
        rate = fetch_rate(current_from, current_to)

        if rate is None:
            console.print(
                "[error]Не вдалося отримати курс. Спробуйте ще раз.[/error]\n"
            )
            continue

        display_result(current_amount, current_from, current_to, rate)
        console.print()

        #  Меню після конвертації
        while True:
            action = questionary.select(
                "Що далі?",
                choices=[
                    "1) Поміняти валюти місцями (swap)",
                    "2) Нова конвертація",
                    "0) Вийти",
                ],
                style=questionary.Style(
                    [
                        ("qmark", "fg:cyan bold"),
                        ("question", "fg:white bold"),
                        ("pointer", "fg:cyan bold"),
                        ("highlighted", "fg:cyan bold"),
                        ("selected", "fg:green"),
                    ]
                ),
            ).ask()

            if action is None or action.startswith("0"):
                console.print("\n[warning] До побачення![/warning]")
                return

            if action.startswith("2"):
                # Нова конвертація — повертаємось до головного циклу
                console.print()
                break

            if action.startswith("1"):
                # Swap: міняємо валюти місцями
                current_from, current_to = current_to, current_from

                console.print(f"\n[info]Swap: {current_from} → {current_to}[/info]")
                console.print("[info]Отримання курсу...[/info]")

                rate = fetch_rate(current_from, current_to)
                if rate is None:
                    console.print(
                        "[error]Не вдалося отримати курс. Спробуйте ще раз.[/error]\n"
                    )
                    continue

                display_result(current_amount, current_from, current_to, rate)
                console.print()
