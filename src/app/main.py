from main_window import App
from persistance import init_db


def main():
    init_db()

    root = App()
    root.mainloop()


if __name__ == "__main__":
    main()
