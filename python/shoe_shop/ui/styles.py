FONT_FAMILY = ("Times New Roman", 14)
FONT_TITLE = ("Times New Roman", 20, "bold")
FONT_HEADER = ("Times New Roman", 16, "bold")
FONT_SMALL_HEADER = ("Times New Roman", 14, "bold")

COLOR_BG = "#FFFFFF"
COLOR_HEADER = "#7FFF00"
COLOR_ADMIN = "#00FA9A"
COLOR_DISCOUNT = "#2E8B57"
COLOR_ERROR = "red"

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 650

PRODUCT_CATEGORIES = ("Кроссовки", "Ботинки", "Сапоги", "Туфли", "Сандалии")
ORDER_STATUSES = ("Новый", "В обработке", "Завершен", "Отменен")


def format_price(value: float) -> str:
    return f"{value:.2f} ₽"
