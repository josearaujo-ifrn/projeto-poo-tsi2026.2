import sys
from PySide6.QtWidgets import QApplication
from interface.janela_principal import JanelaPrincipal


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    janela = JanelaPrincipal()
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()