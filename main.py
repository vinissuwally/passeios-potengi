"""Ponto de entrada do sistema Passeio Potengi."""
import sys

from PyQt5.QtWidgets import QApplication

from telas.janela_agencia import JanelaAgencia


if __name__ == "__main__":
    app = QApplication(sys.argv)
    janela = JanelaAgencia()
    janela.show()
    sys.exit(app.exec_())
