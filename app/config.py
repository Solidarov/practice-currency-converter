from rich.console import Console
from rich.theme import Theme

API_BASE = "https://api.frankfurter.dev/v2"


custom_theme = Theme(
    {
        "info": "cyan",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "rate": "bold magenta",
        "amount": "bold white",
        "cur": "bold cyan",
    }
)

console = Console(theme=custom_theme)
