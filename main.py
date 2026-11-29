"""Application entry point for EEE Engineering Toolkit."""

from eee_toolkit.gui import EngineeringToolkit


def main() -> None:
    app = EngineeringToolkit()
    app.mainloop()


if __name__ == "__main__":
    main()
