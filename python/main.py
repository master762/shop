from shoe_shop.database import init_database
from shoe_shop.ui.app import ShoeShopApp, configure_treeview_style


def main() -> None:
    init_database()
    configure_treeview_style()
    app = ShoeShopApp()
    app.mainloop()


if __name__ == "__main__":
    main()
