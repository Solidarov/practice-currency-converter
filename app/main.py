import sys

from ui import main
from config import console

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[warning]До побачення![/warning]")
        sys.exit(0)
