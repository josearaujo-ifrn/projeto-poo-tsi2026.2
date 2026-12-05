"""Ponto de entrada: execute com `python main.py`."""
import sys
import traceback

from PySide6.QtWidgets import QApplication, QMessageBox
from dados.banco_dados import BancoDados


def main() -> int:
    app = QApplication(sys.argv)
    try:
        from interface.janela_principal import JanelaPrincipal
        banco = BancoDados()
        bilheteria = banco.carregar_modelo()
        janela = JanelaPrincipal(bilheteria, banco)
        janela.show()
        return app.exec()
    except Exception as erro:
        traceback.print_exc()
        QMessageBox.critical(None, "Falha ao iniciar", f"Não foi possível iniciar o sistema.\n\n{erro}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
