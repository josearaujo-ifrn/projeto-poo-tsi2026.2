import io
from contextlib import redirect_stdout
from datetime import datetime

from PySide6.QtCore import Qt, QDateTime
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QGroupBox,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QDoubleSpinBox,
    QDateTimeEdit,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QTextEdit,
    QLabel,
    QAbstractItemView,
)

from modelo.bilheteria import Bilheteria
from modelo.eventos import Evento
from modelo.setores import Setor
from modelo.compradores import Comprador
from modelo.compras import Compra
from modelo.ingressos import IngressoInteira, IngressoMeia, IngressoVIP
from modelo.excecoes import IngressoError


class JanelaPrincipal(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.bilheteria = Bilheteria()
        self.carrinho_atual: list[tuple[Setor, str]] = []

        self.setWindowTitle("Sistema de Gestão de Bilheteria e Eventos")
        self.resize(1020, 680)

        self._configurar_ui()
        self._atualizar_tudo()

    def _configurar_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout_principal = QVBoxLayout(central)

        titulo = QLabel("Bilheteria & Gestão de Eventos")
        titulo.setStyleSheet("font-size: 20px; font-weight: bold; padding: 6px 0;")
        layout_principal.addWidget(titulo)

        self.abas = QTabWidget()
        layout_principal.addWidget(self.abas)

        self._criar_aba_eventos_setores()
        self._criar_aba_compradores()
        self._criar_aba_compras()
        self._criar_aba_relatorio()

    # =========================================================================
    # ABA 1: EVENTOS E SETORES (F1, F2, F5)
    # =========================================================================
    def _criar_aba_eventos_setores(self) -> None:
        aba = QWidget()
        layout = QVBoxLayout(aba)

        linha_forms = QHBoxLayout()

        # Formulário de Evento
        grupo_evento = QGroupBox("Cadastrar Novo Evento")
        form_evento = QFormLayout(grupo_evento)

        self.input_evento_nome = QLineEdit()
        self.input_evento_nome.setPlaceholderText("Ex: Rock in Rio 2026")
        self.input_evento_local = QLineEdit()
        self.input_evento_local.setPlaceholderText("Ex: Arena das Dunas")
        self.input_evento_data = QDateTimeEdit()
        self.input_evento_data.setDateTime(QDateTime.currentDateTime().addDays(7))
        self.input_evento_data.setDisplayFormat("dd/MM/yyyy HH:mm")
        self.input_evento_data.setCalendarPopup(True)

        btn_add_evento = QPushButton("Cadastrar Evento")
        btn_add_evento.clicked.connect(self._cadastrar_evento)

        form_evento.addRow("Nome:", self.input_evento_nome)
        form_evento.addRow("Local:", self.input_evento_local)
        form_evento.addRow("Data e Hora:", self.input_evento_data)
        form_evento.addRow(btn_add_evento)

        # Formulário de Setor
        grupo_setor = QGroupBox("Adicionar Setor ao Evento")
        form_setor = QFormLayout(grupo_setor)

        self.combo_evento_setor = QComboBox()
        self.input_setor_nome = QLineEdit()
        self.input_setor_nome.setPlaceholderText("Ex: Pista Premium / Camarote")
        self.input_setor_capacidade = QSpinBox()
        self.input_setor_capacidade.setRange(1, 100000)
        self.input_setor_capacidade.setValue(100)
        self.input_setor_preco = QDoubleSpinBox()
        self.input_setor_preco.setRange(0.01, 50000.0)
        self.input_setor_preco.setPrefix("R$ ")
        self.input_setor_preco.setValue(120.0)

        btn_add_setor = QPushButton("Adicionar Setor")
        btn_add_setor.clicked.connect(self._adicionar_setor)

        form_setor.addRow("Evento:", self.combo_evento_setor)
        form_setor.addRow("Nome do Setor:", self.input_setor_nome)
        form_setor.addRow("Capacidade:", self.input_setor_capacidade)
        form_setor.addRow("Preço Base:", self.input_setor_preco)
        form_setor.addRow(btn_add_setor)

        linha_forms.addWidget(grupo_evento)
        linha_forms.addWidget(grupo_setor)
        layout.addLayout(linha_forms)

        # Tabela de Eventos e Setores
        grupo_lista = QGroupBox("Eventos e Setores Cadastrados")
        layout_lista = QVBoxLayout(grupo_lista)

        self.tabela_eventos = QTableWidget(0, 7)
        self.tabela_eventos.setHorizontalHeaderLabels([
            "Evento", "Local", "Data/Hora", "Setor", "Preço Base", "Vagas / Cap.", "Meias Vendidas / Limite"
        ])
        self.tabela_eventos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabela_eventos.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela_eventos.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout_lista.addWidget(self.tabela_eventos)

        linha_botoes_remocao = QHBoxLayout()
        btn_remover_setor = QPushButton("Remover Setor Selecionado")
        btn_remover_setor.clicked.connect(self._remover_setor_selecionado)
        btn_remover_evento = QPushButton("Remover Evento Selecionado")
        btn_remover_evento.clicked.connect(self._remover_evento_selecionado)

        linha_botoes_remocao.addWidget(btn_remover_setor)
        linha_botoes_remocao.addWidget(btn_remover_evento)
        layout_lista.addLayout(linha_botoes_remocao)

        layout.addWidget(grupo_lista)
        self.abas.addTab(aba, "1. Eventos e Setores")

    # =========================================================================
    # ABA 2: COMPRADORES (F3)
    # =========================================================================
    def _criar_aba_compradores(self) -> None:
        aba = QWidget()
        layout = QVBoxLayout(aba)

        grupo_form = QGroupBox("Cadastrar Novo Comprador")
        form = QFormLayout(grupo_form)

        self.input_comp_nome = QLineEdit()
        self.input_comp_nome.setPlaceholderText("Nome completo (mínimo 3 letras)")
        self.input_comp_cpf = QLineEdit()
        self.input_comp_cpf.setPlaceholderText("Somente 11 números (ex: 12345678901)")
        self.input_comp_cpf.setMaxLength(11)
        self.input_comp_email = QLineEdit()
        self.input_comp_email.setPlaceholderText("exemplo@email.com")

        btn_add_comp = QPushButton("Cadastrar Comprador")
        btn_add_comp.clicked.connect(self._cadastrar_comprador)

        form.addRow("Nome:", self.input_comp_nome)
        form.addRow("CPF:", self.input_comp_cpf)
        form.addRow("E-mail:", self.input_comp_email)
        form.addRow(btn_add_comp)

        layout.addWidget(grupo_form)

        grupo_tabela = QGroupBox("Compradores Cadastrados")
        layout_tabela = QVBoxLayout(grupo_tabela)
        self.tabela_compradores = QTableWidget(0, 3)
        self.tabela_compradores.setHorizontalHeaderLabels(["Nome", "CPF", "E-mail"])
        self.tabela_compradores.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabela_compradores.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout_tabela.addWidget(self.tabela_compradores)

        layout.addWidget(grupo_tabela)
        self.abas.addTab(aba, "2. Compradores")

    # =========================================================================
    # ABA 3: REALIZAR E CANCELAR COMPRAS (F3, F4)
    # =========================================================================
    def _criar_aba_compras(self) -> None:
        aba = QWidget()
        layout = QVBoxLayout(aba)

        linha_superior = QHBoxLayout()

        # Seleção da Compra e Carrinho
        grupo_nova_compra = QGroupBox("Nova Compra de Ingressos (Máx. 6 por compra)")
        form_compra = QFormLayout(grupo_nova_compra)

        self.combo_compra_comprador = QComboBox()
        self.combo_compra_evento = QComboBox()
        self.combo_compra_evento.currentIndexChanged.connect(self._ao_mudar_evento_compra)

        self.combo_compra_setor = QComboBox()
        self.combo_compra_tipo = QComboBox()
        self.combo_compra_tipo.addItems(["Inteira (100%)", "Meia-Entrada (50%)", "VIP (150%)"])

        btn_add_item = QPushButton("Adicionar Ingresso ao Carrinho")
        btn_add_item.clicked.connect(self._adicionar_ao_carrinho)

        form_compra.addRow("Comprador:", self.combo_compra_comprador)
        form_compra.addRow("Evento:", self.combo_compra_evento)
        form_compra.addRow("Setor:", self.combo_compra_setor)
        form_compra.addRow("Tipo de Ingresso:", self.combo_compra_tipo)
        form_compra.addRow(btn_add_item)

        # Carrinho Atual
        grupo_carrinho = QGroupBox("Carrinho da Compra Atual")
        layout_carrinho = QVBoxLayout(grupo_carrinho)

        self.tabela_carrinho = QTableWidget(0, 3)
        self.tabela_carrinho.setHorizontalHeaderLabels(["Setor", "Tipo", "Valor Unitário"])
        self.tabela_carrinho.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabela_carrinho.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout_carrinho.addWidget(self.tabela_carrinho)

        self.lbl_total_carrinho = QLabel("Total Estimado: R$ 0.00 (0/6 ingressos)")
        self.lbl_total_carrinho.setStyleSheet("font-weight: bold;")
        layout_carrinho.addWidget(self.lbl_total_carrinho)

        botoes_carrinho = QHBoxLayout()
        btn_limpar_carrinho = QPushButton("Limpar Carrinho")
        btn_limpar_carrinho.clicked.connect(self._limpar_carrinho)
        btn_finalizar_compra = QPushButton("Finalizar Compra")
        btn_finalizar_compra.setStyleSheet("font-weight: bold;")
        btn_finalizar_compra.clicked.connect(self._finalizar_compra)

        botoes_carrinho.addWidget(btn_limpar_carrinho)
        botoes_carrinho.addWidget(btn_finalizar_compra)
        layout_carrinho.addLayout(botoes_carrinho)

        linha_superior.addWidget(grupo_nova_compra)
        linha_superior.addWidget(grupo_carrinho)
        layout.addLayout(linha_superior)

        # Histórico de Compras e Cancelamento
        grupo_historico = QGroupBox("Histórico de Compras Realizadas")
        layout_hist = QVBoxLayout(grupo_historico)

        self.tabela_compras = QTableWidget(0, 6)
        self.tabela_compras.setHorizontalHeaderLabels([
            "ID", "Comprador", "Evento", "Qtd. Ingressos", "Valor Total", "Status"
        ])
        self.tabela_compras.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabela_compras.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela_compras.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout_hist.addWidget(self.tabela_compras)

        btn_cancelar_compra = QPushButton("Cancelar Compra Selecionada (Até 24h antes do evento)")
        btn_cancelar_compra.clicked.connect(self._cancelar_compra_selecionada)
        layout_hist.addWidget(btn_cancelar_compra)

        layout.addWidget(grupo_historico)
        self.abas.addTab(aba, "3. Venda e Cancelamento")

    # =========================================================================
    # ABA 4: RELATÓRIO FINANCEIRO E OCUPAÇÃO (F6)
    # =========================================================================
    def _criar_aba_relatorio(self) -> None:
        aba = QWidget()
        layout = QVBoxLayout(aba)

        btn_atualizar_relatorio = QPushButton("Gerar / Atualizar Relatório Consolidado")
        btn_atualizar_relatorio.clicked.connect(self._gerar_relatorio)
        layout.addWidget(btn_atualizar_relatorio)

        self.texto_relatorio = QTextEdit()
        self.texto_relatorio.setReadOnly(True)
        self.texto_relatorio.setStyleSheet("font-family: Consolas, monospace; font-size: 13px;")
        layout.addWidget(self.texto_relatorio)

        self.abas.addTab(aba, "4. Relatório Financeiro")

    # =========================================================================
    # AÇÕES E INTEGRAÇÃO COM O MODELO
    # =========================================================================
    def _cadastrar_evento(self) -> None:
        try:
            nome = self.input_evento_nome.text()
            local = self.input_evento_local.text()
            data_hora = self.input_evento_data.dateTime().toPython()

            evento = Evento(nome, local, data_hora)
            self.bilheteria.adicionar_evento(evento)

            self.input_evento_nome.clear()
            self.input_evento_local.clear()
            self._atualizar_tudo()
            QMessageBox.information(self, "Sucesso", f"Evento '{evento.nome}' cadastrado!")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Erro ao Cadastrar Evento", str(erro))

    def _adicionar_setor(self) -> None:
        idx = self.combo_evento_setor.currentIndex()
        if idx < 0:
            QMessageBox.warning(self, "Atenção", "Cadastre e selecione um evento primeiro.")
            return

        try:
            evento = self.bilheteria.eventos[idx]
            nome = self.input_setor_nome.text()
            capacidade = self.input_setor_capacidade.value()
            preco_base = self.input_setor_preco.value()

            setor = Setor(nome, capacidade, preco_base)
            evento.adicionar_setor(setor)

            self.input_setor_nome.clear()
            self._atualizar_tudo()
            QMessageBox.information(self, "Sucesso", f"Setor '{setor.nome}' adicionado ao evento '{evento.nome}'!")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Erro ao Adicionar Setor", str(erro))

    def _remover_setor_selecionado(self) -> None:
        linha = self.tabela_eventos.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione uma linha na tabela para remover o setor.")
            return

        item_evento = self.tabela_eventos.item(linha, 0)
        item_setor = self.tabela_eventos.item(linha, 3)
        evento = item_evento.data(Qt.ItemDataRole.UserRole)
        setor = item_setor.data(Qt.ItemDataRole.UserRole)

        if setor is None:
            QMessageBox.information(self, "Aviso", "Este evento ainda não possui setor nesta linha.")
            return

        try:
            evento.remover_setor(setor)
            self._atualizar_tudo()
            QMessageBox.information(self, "Sucesso", f"Setor '{setor.nome}' removido.")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Remoção Não Permitida", str(erro))

    def _remover_evento_selecionado(self) -> None:
        linha = self.tabela_eventos.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione um evento na tabela para remover.")
            return

        evento = self.tabela_eventos.item(linha, 0).data(Qt.ItemDataRole.UserRole)
        try:
            self.bilheteria.remover_evento(evento)
            self._atualizar_tudo()
            QMessageBox.information(self, "Sucesso", f"Evento '{evento.nome}' removido.")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Remoção Não Permitida", str(erro))

    def _cadastrar_comprador(self) -> None:
        try:
            nome = self.input_comp_nome.text()
            cpf = self.input_comp_cpf.text()
            email = self.input_comp_email.text()

            comprador = Comprador(nome, cpf, email)
            self.bilheteria.adicionar_comprador(comprador)

            self.input_comp_nome.clear()
            self.input_comp_cpf.clear()
            self.input_comp_email.clear()
            self._atualizar_tudo()
            QMessageBox.information(self, "Sucesso", f"Comprador '{comprador.nome}' cadastrado!")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Erro ao Cadastrar Comprador", str(erro))

    def _ao_mudar_evento_compra(self) -> None:
        self._limpar_carrinho()
        self.combo_compra_setor.clear()
        idx = self.combo_compra_evento.currentIndex()
        if idx >= 0 and idx < len(self.bilheteria.eventos):
            evento = self.bilheteria.eventos[idx]
            for setor in evento.setores:
                self.combo_compra_setor.addItem(
                    f"{setor.nome} (R$ {setor.preco_base:.2f} | Vagas: {setor.vagas_disponiveis})",
                    userData=setor,
                )

    def _adicionar_ao_carrinho(self) -> None:
        if len(self.carrinho_atual) >= 6:
            QMessageBox.warning(self, "Limite Atingido", "Cada compra permite no máximo 6 ingressos.")
            return

        setor = self.combo_compra_setor.currentData()
        if setor is None:
            QMessageBox.warning(self, "Atenção", "Selecione um evento e um setor válido.")
            return

        tipo = self.combo_compra_tipo.currentText()
        self.carrinho_atual.append((setor, tipo))
        self._atualizar_carrinho()

    def _limpar_carrinho(self) -> None:
        self.carrinho_atual.clear()
        self._atualizar_carrinho()

    def _atualizar_carrinho(self) -> None:
        self.tabela_carrinho.setRowCount(0)
        total = 0.0

        for setor, tipo in self.carrinho_atual:
            linha = self.tabela_carrinho.rowCount()
            self.tabela_carrinho.insertRow(linha)

            if "Meia" in tipo:
                preco = setor.preco_base * 0.5
            elif "VIP" in tipo:
                preco = setor.preco_base * 1.5
            else:
                preco = setor.preco_base

            total += preco
            self.tabela_carrinho.setItem(linha, 0, QTableWidgetItem(setor.nome))
            self.tabela_carrinho.setItem(linha, 1, QTableWidgetItem(tipo))
            self.tabela_carrinho.setItem(linha, 2, QTableWidgetItem(f"R$ {preco:.2f}"))

        self.lbl_total_carrinho.setText(
            f"Total Estimado: R$ {total:.2f} ({len(self.carrinho_atual)}/6 ingressos)"
        )

    def _finalizar_compra(self) -> None:
        idx_comp = self.combo_compra_comprador.currentIndex()
        idx_evt = self.combo_compra_evento.currentIndex()

        if idx_comp < 0 or idx_evt < 0:
            QMessageBox.warning(self, "Atenção", "Selecione um comprador e um evento.")
            return

        if not self.carrinho_atual:
            QMessageBox.warning(self, "Carrinho Vazio", "Adicione pelo menos 1 ingresso ao carrinho.")
            return

        comprador = self.bilheteria.compradores[idx_comp]
        evento = self.bilheteria.eventos[idx_evt]
        compra = Compra(comprador, evento)

        try:
            for setor, tipo in self.carrinho_atual:
                if "Meia" in tipo:
                    ingresso = IngressoMeia(setor)
                elif "VIP" in tipo:
                    ingresso = IngressoVIP(setor)
                else:
                    ingresso = IngressoInteira(setor)

                compra.comprar_ingresso(ingresso)

            self.bilheteria.fazer_compra(compra)
            self._limpar_carrinho()
            self._atualizar_tudo()
            QMessageBox.information(
                self,
                "Compra Concluída",
                f"Compra registrada com sucesso!\nTotal pago: R$ {compra.calcular_total():.2f}",
            )
        except (IngressoError, ValueError) as erro:
            # Desfaz ingressos já inseridos nos setores caso algum item posterior falhe
            for ing in compra.ingressos:
                if ing in ing.setor.ingressos_vendidos:
                    ing.setor.remover_ingresso(ing)
            QMessageBox.warning(self, "Compra Não Realizada", str(erro))

    def _cancelar_compra_selecionada(self) -> None:
        linha = self.tabela_compras.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione uma compra na tabela para cancelar.")
            return

        compra = self.bilheteria.compras[linha]
        try:
            self.bilheteria.cancelar_compra(compra)
            self._atualizar_tudo()
            QMessageBox.information(self, "Cancelada", "Compra cancelada e vagas devolvidas aos setores.")
        except (IngressoError, ValueError) as erro:
            QMessageBox.warning(self, "Cancelamento Não Permitido", str(erro))

    def _gerar_relatorio(self) -> None:
        if not self.bilheteria.eventos:
            self.texto_relatorio.setPlainText("Nenhum evento cadastrado na bilheteria.")
            return

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.bilheteria.calcular_receita()

        saida = buffer.getvalue().strip()
        self.texto_relatorio.setPlainText(saida if saida else "Sem dados financeiros para exibir.")

    # =========================================================================
    # SINCRONIZAÇÃO DAS TABELAS E COMBOBOXES
    # =========================================================================
    def _atualizar_tudo(self) -> None:
        # Atualiza Combos de Eventos
        self.combo_evento_setor.clear()
        self.combo_compra_evento.blockSignals(True)
        self.combo_compra_evento.clear()
        for evt in self.bilheteria.eventos:
            texto = f"{evt.nome} ({evt.data_hora.strftime('%d/%m/%Y %H:%M')})"
            self.combo_evento_setor.addItem(texto)
            self.combo_compra_evento.addItem(texto)
        self.combo_compra_evento.blockSignals(False)
        self._ao_mudar_evento_compra()

        # Atualiza Combo e Tabela de Compradores
        self.combo_compra_comprador.clear()
        self.tabela_compradores.setRowCount(0)
        for comp in self.bilheteria.compradores:
            self.combo_compra_comprador.addItem(f"{comp.nome} (CPF: {comp.cpf})")
            linha = self.tabela_compradores.rowCount()
            self.tabela_compradores.insertRow(linha)
            self.tabela_compradores.setItem(linha, 0, QTableWidgetItem(comp.nome))
            self.tabela_compradores.setItem(linha, 1, QTableWidgetItem(comp.cpf))
            self.tabela_compradores.setItem(linha, 2, QTableWidgetItem(comp.email))

        # Atualiza Tabela de Eventos e Setores
        self.tabela_eventos.setRowCount(0)
        for evt in self.bilheteria.eventos:
            data_str = evt.data_hora.strftime("%d/%m/%Y %H:%M")
            if not evt.setores:
                linha = self.tabela_eventos.rowCount()
                self.tabela_eventos.insertRow(linha)
                item_evt = QTableWidgetItem(evt.nome)
                item_evt.setData(Qt.ItemDataRole.UserRole, evt)
                item_setor = QTableWidgetItem("(Sem setores)")
                item_setor.setData(Qt.ItemDataRole.UserRole, None)

                self.tabela_eventos.setItem(linha, 0, item_evt)
                self.tabela_eventos.setItem(linha, 1, QTableWidgetItem(evt.local))
                self.tabela_eventos.setItem(linha, 2, QTableWidgetItem(data_str))
                self.tabela_eventos.setItem(linha, 3, item_setor)
                self.tabela_eventos.setItem(linha, 4, QTableWidgetItem("-"))
                self.tabela_eventos.setItem(linha, 5, QTableWidgetItem("-"))
                self.tabela_eventos.setItem(linha, 6, QTableWidgetItem("-"))
            else:
                for setor in evt.setores:
                    linha = self.tabela_eventos.rowCount()
                    self.tabela_eventos.insertRow(linha)
                    item_evt = QTableWidgetItem(evt.nome)
                    item_evt.setData(Qt.ItemDataRole.UserRole, evt)
                    item_setor = QTableWidgetItem(setor.nome)
                    item_setor.setData(Qt.ItemDataRole.UserRole, setor)

                    self.tabela_eventos.setItem(linha, 0, item_evt)
                    self.tabela_eventos.setItem(linha, 1, QTableWidgetItem(evt.local))
                    self.tabela_eventos.setItem(linha, 2, QTableWidgetItem(data_str))
                    self.tabela_eventos.setItem(linha, 3, item_setor)
                    self.tabela_eventos.setItem(linha, 4, QTableWidgetItem(f"R$ {setor.preco_base:.2f}"))
                    self.tabela_eventos.setItem(
                        linha, 5, QTableWidgetItem(f"{setor.vagas_disponiveis} / {setor.capacidade}")
                    )
                    self.tabela_eventos.setItem(
                        linha,
                        6,
                        QTableWidgetItem(
                            f"{setor.quantidades_meia_entrada_vendidas} / {setor.limite_meia_entrada}"
                        ),
                    )

        # Atualiza Tabela de Compras
        self.tabela_compras.setRowCount(0)
        for idx, compra in enumerate(self.bilheteria.compras, start=1):
            linha = self.tabela_compras.rowCount()
            self.tabela_compras.insertRow(linha)
            status = "CANCELADA" if compra.esta_cancelada else "ATIVA"

            self.tabela_compras.setItem(linha, 0, QTableWidgetItem(f"#{idx}"))
            self.tabela_compras.setItem(linha, 1, QTableWidgetItem(compra.comprador.nome))
            self.tabela_compras.setItem(linha, 2, QTableWidgetItem(compra.evento.nome))
            self.tabela_compras.setItem(linha, 3, QTableWidgetItem(str(compra.quantidade_ingressos)))
            self.tabela_compras.setItem(linha, 4, QTableWidgetItem(f"R$ {compra.calcular_total():.2f}"))
            self.tabela_compras.setItem(linha, 5, QTableWidgetItem(status))

        self._gerar_relatorio()