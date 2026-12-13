"""Controlador da interface gráfica do Passeio Potengi."""
from pathlib import Path
from datetime import datetime

from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMainWindow, QMessageBox

from modelo.agencia import Agencia
from modelo.passeio import Trilha, PasseioBarco
from modelo.excecoes import AgenciaError


BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_UI = BASE_DIR / "telas" / "janela_agencia.ui"


class JanelaAgencia(QMainWindow):
    def __init__(self):
        super().__init__()
        self.agencia = Agencia("Potengi Aventura")
        self.reserva_atual = None

        self._carregar_interface()
        self.agencia.carregar_passeios()
        self._conectar_botoes()
        self._atualizar_tudo()
        self._iniciar_reserva()

    def _carregar_interface(self):
        uic.loadUi(str(ARQUIVO_UI), self)

    def _conectar_botoes(self):
        self.btn_menu_inicio.clicked.connect(lambda: self._ir_para(0))
        self.btn_menu_passeios.clicked.connect(lambda: self._ir_para(1))
        self.btn_menu_reservas.clicked.connect(lambda: self._ir_para(2))
        self.btn_atalho_passeios.clicked.connect(lambda: self._ir_para(1))
        self.btn_atalho_reservas.clicked.connect(lambda: self._ir_para(2))

        self.btn_cadastrar.clicked.connect(self.cadastrar_passeio)
        self.txt_busca.textChanged.connect(self.atualizar_lista_passeios)
        self.btn_remover.clicked.connect(self.remover_passeio)

        self.btn_adicionar_item.clicked.connect(self.adicionar_item_reserva)
        self.btn_remover_item.clicked.connect(self.remover_item_reserva)
        self.cmb_pagamento.currentTextChanged.connect(self.atualizar_total_reserva)
        self.cmb_passeio.currentIndexChanged.connect(self.atualizar_limite_pessoas)
        self.btn_finalizar.clicked.connect(self.finalizar_reserva)
        self.btn_cancelar.clicked.connect(self.cancelar_reserva)

    def _ir_para(self, indice):
        self.stk_paginas.setCurrentIndex(indice)

    def _mensagem(self, titulo, texto, tipo="info"):
        caixa = QMessageBox(self)
        caixa.setWindowTitle(titulo)
        caixa.setText(str(texto))
        if tipo == "erro":
            caixa.setIcon(QMessageBox.Critical)
        elif tipo == "aviso":
            caixa.setIcon(QMessageBox.Warning)
        else:
            caixa.setIcon(QMessageBox.Information)
        caixa.exec_()

    def cadastrar_passeio(self):
        codigo = self.txt_codigo.text().strip()
        nome = self.txt_nome.text().strip()
        preco_texto = self.txt_preco.text().strip().replace(",", ".")

        if not codigo or not nome or not preco_texto:
            self._mensagem("Campos obrigatórios", "Preencha código, nome e preço.", "aviso")
            return
        try:
            preco = float(preco_texto)
            if self.rad_trilha.isChecked():
                passeio = Trilha(codigo, nome, preco)
            elif self.rad_barco.isChecked():
                passeio = PasseioBarco(codigo, nome, preco)
            else:
                self._mensagem("Tipo não selecionado", "Selecione Trilha ou Passeio de barco.", "aviso")
                return
            self.agencia.cadastrar_passeio(passeio)
            self.txt_codigo.clear()
            self.txt_nome.clear()
            self.txt_preco.clear()
            self._atualizar_tudo()
            self._mensagem("Sucesso", "Passeio cadastrado!")
        except (ValueError, AgenciaError) as erro:
            self._mensagem("Não foi possível cadastrar", erro, "erro")

    def atualizar_lista_passeios(self):
        self.lst_passeios.clear()
        termo = self.txt_busca.text().strip()
        passeios = self.agencia.buscar_por_nome(termo) if termo else self.agencia.listar_passeios()
        for passeio in passeios:
            tipo = "Trilha" if passeio.tipo() == "trilha" else "Passeio de barco"
            self.lst_passeios.addItem(
                f"{passeio.get_codigo()} | {passeio.get_nome()} | {tipo} | R$ {passeio.get_preco():.2f}"
            )
            item = self.lst_passeios.item(self.lst_passeios.count() - 1)
            item.setData(Qt.UserRole, passeio.get_codigo())

    def remover_passeio(self):
        item = self.lst_passeios.currentItem()
        if item is None:
            self._mensagem("Atenção", "Selecione um passeio para remover.", "aviso")
            return
        codigo = item.data(Qt.UserRole)
        try:
            self.agencia.remover_passeio(codigo)
            self._atualizar_tudo()
            self._mensagem("Sucesso", "Passeio removido.")
        except AgenciaError as erro:
            self._mensagem("Erro", erro, "erro")

    def _iniciar_reserva(self):
        self.reserva_atual = self.agencia.nova_reserva()
        self.lst_itens.clear()
        self.txt_responsavel.clear()
        self.spn_pessoas.setValue(1)
        self.cmb_pagamento.setCurrentText("Pix")
        self.atualizar_total_reserva()

    def _atualizar_combo_passeios(self):
        codigo_atual = self.cmb_passeio.currentData()
        self.cmb_passeio.clear()
        for passeio in self.agencia.listar_passeios():
            self.cmb_passeio.addItem(str(passeio), passeio.get_codigo())
        if codigo_atual:
            indice = self.cmb_passeio.findData(codigo_atual)
            if indice >= 0:
                self.cmb_passeio.setCurrentIndex(indice)
        self.atualizar_limite_pessoas()

    def atualizar_limite_pessoas(self):
        passeio = self._passeio_selecionado()
        self.spn_pessoas.setMaximum(8 if isinstance(passeio, PasseioBarco) else 99)

    def _passeio_selecionado(self):
        codigo = self.cmb_passeio.currentData()
        if not codigo:
            return None
        try:
            return self.agencia.buscar_passeio(codigo)
        except AgenciaError:
            return None

    def adicionar_item_reserva(self):
        passeio = self._passeio_selecionado()
        if passeio is None:
            self._mensagem("Atenção", "Cadastre ou selecione um passeio primeiro.", "aviso")
            return
        try:
            self.reserva_atual.adicionar_item(passeio, self.spn_pessoas.value())
            self._atualizar_itens_reserva()
        except AgenciaError as erro:
            self._mensagem("Não foi possível adicionar", erro, "erro")

    def remover_item_reserva(self):
        indice = self.lst_itens.currentRow()
        if indice < 0:
            self._mensagem("Atenção", "Selecione um item da reserva.", "aviso")
            return
        self.reserva_atual.remover_item(indice)
        self._atualizar_itens_reserva()

    def _atualizar_itens_reserva(self):
        self.lst_itens.clear()
        for item in self.reserva_atual.itens:
            self.lst_itens.addItem(str(item))
        self.atualizar_total_reserva()

    def atualizar_total_reserva(self):
        if self.reserva_atual is None:
            return
        try:
            forma = self.cmb_pagamento.currentText()
            if forma:
                self.reserva_atual.definir_pagamento(forma)
            self.lbl_total.setText(f"R$ {self.reserva_atual.total():.2f}")
        except AgenciaError as erro:
            self.lbl_total.setText("R$ 0,00")
            self.statusbar.showMessage(str(erro), 5000)

    def finalizar_reserva(self):
        responsavel = self.txt_responsavel.text().strip()
        if not responsavel:
            self._mensagem("Campo obrigatório", "Informe o nome do responsável.", "aviso")
            return
        if ";" in responsavel:
            self._mensagem("Atenção", "O nome não pode conter ';'.", "aviso")
            return
        self.reserva_atual.responsavel = responsavel
        self.reserva_atual.data = datetime.now().strftime("%d/%m/%Y %H:%M")
        try:
            self.agencia.registrar_reserva(self.reserva_atual)
            total = self.reserva_atual.total()
            self._atualizar_tudo()
            self._mensagem("Reserva concluída", f"Reserva registrada!\nTotal: R$ {total:.2f}")
            self._iniciar_reserva()
        except AgenciaError as erro:
            self._mensagem("Não foi possível finalizar", erro, "erro")

    def cancelar_reserva(self):
        self._iniciar_reserva()

    def _atualizar_tudo(self):
        self.atualizar_lista_passeios()
        self._atualizar_combo_passeios()
        self.lbl_qtd_passeios.setText(str(len(self.agencia.listar_passeios())))
        self.lbl_qtd_reservas.setText(str(self.agencia.qtd_reservas()))
        faturamento = self.agencia.total_faturado()
        texto = f"R$ {faturamento:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        self.lbl_total_faturado_inicio.setText(texto)
        self.lbl_total_faturado.setText(f"Total faturado: {texto}")
