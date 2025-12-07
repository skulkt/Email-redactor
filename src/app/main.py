from app import App
from persistance.db_context import init_db


def main():
    init_db()

    root = App()
    root.mainloop()


if __name__ == "__main__":
    main()
