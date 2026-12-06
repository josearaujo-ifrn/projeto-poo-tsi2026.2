"""Interface principal PySide6 do Tema 3 — Eventos com ingresso."""
from __future__ import annotations
import sqlite3
import traceback
from datetime import datetime
from typing import Any, Callable
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QDateTimeEdit, QDoubleSpinBox, QFormLayout,
    QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QTabWidget, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)
from dados.banco_dados import BancoDados
from modelo.compradores import Comprador
from modelo.compras import Compra
from modelo.eventos import Evento
from modelo.excecoes import IngressoError
from modelo.ingressos import IngressoInteira, IngressoMeia, IngressoVIP
from modelo.setores import Setor
class JanelaPrincipal(QMainWindow):
    """Janela que recebe o objeto Bilheteria e o serviço de persistência."""
    def __init__(self, bilheteria: Any, banco: BancoDados) -> None:
        super().__init__()
        self.bilheteria = bilheteria
        self.banco = banco
        self._evento_id: int | None = None
        self._setor_id: int | None = None
        self._comprador_id: int | None = None
        self._compra_id: int | None = None
        self.carrinho: list[dict[str, Any]] = []
        self._carrinho_evento_id: int | None = None
        self.setWindowTitle("Sistema de Bilheteria — Eventos com Ingressos")
        self.resize(1180, 780)
        self.setMinimumSize(980, 650)
        self._montar_interface()
        self._atualizar_telas()
    # ----------------------------- Componentes ----------------------------
    @staticmethod
    def _botao(texto: str, acao: Callable[[], None]) -> QPushButton:
        botao = QPushButton(texto)
        botao.clicked.connect(acao)
        return botao

    @staticmethod
    def _tabela(colunas: list[str]) -> QTableWidget:
        tabela = QTableWidget(0, len(colunas))
        tabela.setHorizontalHeaderLabels(colunas)
        tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.verticalHeader().setVisible(False)
        tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        return tabela

    @staticmethod
    def _campo_data() -> QDateTimeEdit:
        campo = QDateTimeEdit(QDateTime.currentDateTime())
        campo.setDisplayFormat("dd/MM/yyyy HH:mm")
        campo.setCalendarPopup(True)
        campo.setMinimumDateTime(QDateTime.currentDateTime())
        return campo

    @staticmethod
    def _dinheiro(valor: float) -> str:
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def _combo_id(combo: QComboBox) -> int | None:
        valor = combo.currentData()
        return int(valor) if valor is not None else None

    def _montar_interface(self) -> None:
        central = QWidget()
        layout = QVBoxLayout(central)
        titulo = QLabel("BILHETERIA • EVENTOS COM INGRESSOS")
        titulo.setObjectName("titulo")
        subtitulo = QLabel("Cadastros, vendas, cancelamentos e relatório de arrecadação")
        subtitulo.setObjectName("subtitulo")
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        self.abas = QTabWidget()
        layout.addWidget(self.abas)
        self.setCentralWidget(central)
        self._aba_eventos()
        self._aba_compradores()
        self._aba_vendas()
        self._aba_compras()
        self._aba_bilheteria()
        self.setStyleSheet("""
            QWidget { font-size: 12px; }
            QLabel#titulo { font-size: 21px; font-weight: 700; color: #17365D; padding-top: 5px; }
            QLabel#subtitulo { color: #526477; padding-bottom: 7px; }
            QGroupBox { font-weight: 600; margin-top: 8px; padding-top: 8px; }
            QPushButton { padding: 7px 12px; }
            QTableWidget { gridline-color: #D9E1F2; }
            QHeaderView::section { font-weight: 600; padding: 5px; }
        """)

    def _aba_eventos(self) -> None:
        pagina = QWidget()
        principal = QHBoxLayout(pagina)
        esquerda, direita = QVBoxLayout(), QVBoxLayout()

        grupo_evento = QGroupBox("Dados do evento")
        form = QFormLayout(grupo_evento)
        self.ev_nome = QLineEdit()
        self.ev_local = QLineEdit()
        self.ev_data = self._campo_data()
        form.addRow("Nome:", self.ev_nome)
        form.addRow("Local:", self.ev_local)
        form.addRow("Data e hora:", self.ev_data)
        botoes = QHBoxLayout()
        botoes.addWidget(self._botao("Salvar evento", lambda: self._seguro(self._salvar_evento)))
        botoes.addWidget(self._botao("Limpar", self._limpar_evento))
        botoes.addWidget(self._botao("Excluir", lambda: self._seguro(self._excluir_evento)))
        form.addRow(botoes)
        esquerda.addWidget(grupo_evento)

        grupo_lista = QGroupBox("Eventos cadastrados")
        lista = QVBoxLayout(grupo_lista)
        self.tab_eventos = self._tabela(["ID", "Evento", "Local", "Data e hora"])
        self.tab_eventos.itemSelectionChanged.connect(lambda: self._seguro(self._evento_selecionado))
        lista.addWidget(self.tab_eventos)
        esquerda.addWidget(grupo_lista, 1)

        grupo_setor = QGroupBox("Setores do evento selecionado")
        sf = QFormLayout(grupo_setor)
        self.st_nome = QLineEdit()
        self.st_capacidade = QSpinBox()
        self.st_capacidade.setRange(1, 1_000_000)
        self.st_preco = QDoubleSpinBox()
        self.st_preco.setRange(0.01, 1_000_000)
        self.st_preco.setDecimals(2)
        self.st_preco.setPrefix("R$ ")
        sf.addRow("Nome do setor:", self.st_nome)
        sf.addRow("Capacidade:", self.st_capacidade)
        sf.addRow("Preço base:", self.st_preco)
        sb = QHBoxLayout()
        sb.addWidget(self._botao("Salvar setor", lambda: self._seguro(self._salvar_setor)))
        sb.addWidget(self._botao("Limpar", self._limpar_setor))
        sb.addWidget(self._botao("Excluir", lambda: self._seguro(self._excluir_setor)))
        sf.addRow(sb)
        direita.addWidget(grupo_setor)

        setores_lista = QGroupBox("Setores cadastrados")
        sl = QVBoxLayout(setores_lista)
        self.tab_setores = self._tabela(["ID", "Setor", "Capacidade", "Vendidos", "Preço base"])
        self.tab_setores.itemSelectionChanged.connect(lambda: self._seguro(self._setor_selecionado))
        sl.addWidget(self.tab_setores)
        direita.addWidget(setores_lista, 1)

        principal.addLayout(esquerda, 3)
        principal.addLayout(direita, 2)
        self.abas.addTab(pagina, "Eventos e setores")

    def _aba_compradores(self) -> None:
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        grupo = QGroupBox("Cadastro de comprador")
        form = QFormLayout(grupo)
        self.co_nome, self.co_cpf, self.co_email = QLineEdit(), QLineEdit(), QLineEdit()
        self.co_cpf.setPlaceholderText("Somente os 11 números")
        self.co_cpf.setMaxLength(11)
        form.addRow("Nome:", self.co_nome)
        form.addRow("CPF:", self.co_cpf)
        form.addRow("E-mail:", self.co_email)
        botoes = QHBoxLayout()
        botoes.addWidget(self._botao("Salvar comprador", lambda: self._seguro(self._salvar_comprador)))
        botoes.addWidget(self._botao("Limpar", self._limpar_comprador))
        botoes.addWidget(self._botao("Excluir", lambda: self._seguro(self._excluir_comprador)))
        form.addRow(botoes)
        layout.addWidget(grupo)
        self.tab_compradores = self._tabela(["ID", "Nome", "CPF", "E-mail"])
        self.tab_compradores.itemSelectionChanged.connect(lambda: self._seguro(self._comprador_selecionado))
        layout.addWidget(self.tab_compradores, 1)
        self.abas.addTab(pagina, "Compradores")

    def _aba_vendas(self) -> None:
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        grupo = QGroupBox("Nova venda")
        form = QFormLayout(grupo)
        self.v_evento, self.v_comprador = QComboBox(), QComboBox()
        self.v_setor, self.v_tipo = QComboBox(), QComboBox()
        self.v_tipo.addItem("Inteira", "inteira")
        self.v_tipo.addItem("Meia-entrada", "meia")
        self.v_tipo.addItem("VIP", "vip")
        self.v_evento.currentIndexChanged.connect(lambda _=0: self._seguro(self._atualizar_setores_venda))
        form.addRow("Evento:", self.v_evento)
        form.addRow("Comprador:", self.v_comprador)
        form.addRow("Setor:", self.v_setor)
        form.addRow("Tipo de ingresso:", self.v_tipo)
        linha = QHBoxLayout()
        linha.addWidget(self._botao("Adicionar ao carrinho", lambda: self._seguro(self._adicionar_carrinho)))
        linha.addWidget(self._botao("Remover selecionado", lambda: self._seguro(self._remover_carrinho)))
        linha.addWidget(self._botao("Esvaziar carrinho", lambda: self._seguro(self._limpar_carrinho)))
        form.addRow(linha)
        layout.addWidget(grupo)
        self.tab_carrinho = self._tabela(["Tipo", "Setor", "Preço"])
        layout.addWidget(self.tab_carrinho, 1)
        rodape = QHBoxLayout()
        self.lbl_carrinho = QLabel("0/6 ingressos • Total: R$ 0,00")
        rodape.addWidget(self.lbl_carrinho)
        rodape.addStretch()
        rodape.addWidget(self._botao("Finalizar compra", lambda: self._seguro(self._finalizar_compra)))
        layout.addLayout(rodape)
        self.abas.addTab(pagina, "Venda de ingressos")

    def _aba_compras(self) -> None:
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        layout.addWidget(QLabel("Histórico de compras. Compras canceladas permanecem registradas."))
        self.tab_compras = self._tabela(["ID", "Comprador", "Evento", "Ingressos", "Total", "Situação"])
        self.tab_compras.itemSelectionChanged.connect(lambda: self._seguro(self._compra_selecionada))
        layout.addWidget(self.tab_compras, 1)
        botoes = QHBoxLayout()
        botoes.addStretch()
        botoes.addWidget(self._botao("Cancelar compra selecionada", lambda: self._seguro(self._cancelar_compra)))
        layout.addLayout(botoes)
        self.abas.addTab(pagina, "Compras e cancelamentos")

    def _aba_bilheteria(self) -> None:
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        linha = QHBoxLayout()
        self.r_evento = QComboBox()
        self.r_evento.currentIndexChanged.connect(lambda _=0: self._seguro(self._gerar_relatorio))
        linha.addWidget(QLabel("Evento:"))
        linha.addWidget(self.r_evento, 1)
        linha.addWidget(self._botao("Atualizar relatório", lambda: self._seguro(self._gerar_relatorio)))
        layout.addLayout(linha)
        self.lbl_resumo = QLabel("Ingressos: 0 • Inteira: 0 • Meia: 0 • VIP: 0 • Receita: R$ 0,00")
        self.lbl_resumo.setObjectName("titulo")
        layout.addWidget(self.lbl_resumo)
        self.tab_relatorio = self._tabela(["Setor", "Capacidade", "Vendidos", "Disponíveis", "Ocupação"])
        layout.addWidget(self.tab_relatorio, 1)
        self.abas.addTab(pagina, "Bilheteria e relatórios")
    # -------------------------- Proteção de ações -------------------------
    def _seguro(self, acao: Callable[[], None]) -> None:
        try:
            acao()
        except (ValueError, IngressoError, sqlite3.Error) as erro:
            texto = str(erro)
            if "UNIQUE constraint failed: compradores.cpf" in texto:
                texto = "Esse CPF já está cadastrado para outro comprador."
            elif "UNIQUE constraint failed: setores.evento_id, setores.nome" in texto:
                texto = "Já existe um setor com esse nome neste evento."
            elif "FOREIGN KEY constraint failed" in texto:
                texto = "O registro está relacionado a outros dados e não pode ser removido."
            QMessageBox.warning(self, "Não foi possível concluir", texto)
        except Exception as erro:
            traceback.print_exc()
            QMessageBox.critical(self, "Erro inesperado", f"A operação não foi concluída.\n\n{erro}")

    def _recarregar_modelo(self) -> None:
        self.bilheteria = self.banco.carregar_modelo()

    def _confirmar(self, texto: str) -> bool:
        return QMessageBox.question(self, "Confirmar operação", texto) == QMessageBox.StandardButton.Yes
    # ------------------------------- Eventos ------------------------------
    def _salvar_evento(self) -> None:
        nome, local = self.ev_nome.text().strip(), self.ev_local.text().strip()
        data = datetime.strptime(self.ev_data.dateTime().toString("yyyy-MM-dd HH:mm:ss"), "%Y-%m-%d %H:%M:%S")
        Evento(nome, local, data)  # valida os dados com o modelo do colega
        if self._evento_id is None:
            evento = Evento(nome, local, data)
            self.bilheteria.adicionar_evento(evento)
            try:
                self._evento_id = self.banco.adicionar_evento(nome, local, data)
            except Exception:
                self._recarregar_modelo()
                raise
            mensagem = "Evento cadastrado com sucesso."
        else:
            self.banco.atualizar_evento(self._evento_id, nome, local, data)
            mensagem = "Evento atualizado com sucesso."
        self._recarregar_modelo()
        self._limpar_evento()
        self._atualizar_telas()
        QMessageBox.information(self, "Eventos", mensagem)

    def _excluir_evento(self) -> None:
        if self._evento_id is None:
            raise ValueError("Selecione um evento para excluir.")
        if self._confirmar("Deseja realmente excluir o evento selecionado?"):
            evento = self.banco.eventos_modelo[self._evento_id]
            self.bilheteria.remover_evento(evento)
            try:
                self.banco.remover_evento(self._evento_id)
            except Exception:
                self._recarregar_modelo()
                raise
            self._recarregar_modelo()
            self._evento_id = self._setor_id = None
            self._atualizar_telas()

    def _evento_selecionado(self) -> None:
        linha = self.tab_eventos.currentRow()
        if linha < 0:
            return
        self._evento_id = int(self.tab_eventos.item(linha, 0).text())
        self._setor_id = None
        self._limpar_setor()
        dados = next((e for e in self.banco.listar_eventos() if e["id"] == self._evento_id), None)
        if dados:
            self.ev_nome.setText(dados["nome"])
            self.ev_local.setText(dados["local"])
            self.ev_data.setDateTime(QDateTime.fromString(dados["data_hora"], Qt.DateFormat.ISODate))
            self._atualizar_tabela_setores()

    def _limpar_evento(self) -> None:
        self._evento_id = None
        self.tab_eventos.clearSelection()
        self.ev_nome.clear()
        self.ev_local.clear()
        self.ev_data.setDateTime(QDateTime.currentDateTime())
        self.ev_data.setMinimumDateTime(QDateTime.currentDateTime())
        self._setor_id = None
        self._limpar_setor()
        self.tab_setores.setRowCount(0)
    # -------------------------------- Setores ------------------------------
    def _salvar_setor(self) -> None:
        if self._evento_id is None:
            raise ValueError("Cadastre ou selecione um evento antes de cadastrar setores.")
        nome, capacidade, preco = self.st_nome.text().strip(), self.st_capacidade.value(), self.st_preco.value()
        Setor(nome, capacidade, preco)
        if self._setor_id is None:
            setor = Setor(nome, capacidade, preco)
            self.banco.eventos_modelo[self._evento_id].adicionar_setor(setor)
            try:
                self.banco.adicionar_setor(self._evento_id, nome, capacidade, preco)
            except Exception:
                self._recarregar_modelo()
                raise
            mensagem = "Setor cadastrado com sucesso."
        else:
            self.banco.atualizar_setor(self._setor_id, nome, capacidade, preco)
            mensagem = "Setor atualizado com sucesso."
        self._recarregar_modelo()
        self._atualizar_telas()
        self._limpar_setor()
        QMessageBox.information(self, "Setores", mensagem)

    def _excluir_setor(self) -> None:
        if self._setor_id is None:
            raise ValueError("Selecione um setor para excluir.")
        if self._confirmar("Deseja realmente excluir o setor selecionado?"):
            setor = self.banco.setores_modelo[self._setor_id]
            self.banco.eventos_modelo[self._evento_id].remover_setor(setor)
            try:
                self.banco.remover_setor(self._setor_id)
            except Exception:
                self._recarregar_modelo()
                raise
            self._recarregar_modelo()
            self._setor_id = None
            self._atualizar_telas()
            self._limpar_setor()

    def _setor_selecionado(self) -> None:
        linha = self.tab_setores.currentRow()
        if linha < 0:
            return
        self._setor_id = int(self.tab_setores.item(linha, 0).text())
        setor = next((s for s in self.banco.listar_setores(self._evento_id or -1)
                      if s["id"] == self._setor_id), None)
        if setor:
            self.st_nome.setText(setor["nome"])
            self.st_capacidade.setValue(setor["capacidade"])
            self.st_preco.setValue(setor["preco_base"])

    def _limpar_setor(self) -> None:
        self._setor_id = None
        self.tab_setores.clearSelection()
        self.st_nome.clear()
        self.st_capacidade.setValue(1)
        self.st_preco.setValue(0.01)

    def _atualizar_tabela_setores(self) -> None:
        self.tab_setores.setRowCount(0)
        if self._evento_id is None:
            return
        for setor in self.banco.listar_setores(self._evento_id):
            linha = self.tab_setores.rowCount()
            self.tab_setores.insertRow(linha)
            valores = [setor["id"], setor["nome"], setor["capacidade"], setor["vendidos"],
                       self._dinheiro(setor["preco_base"])]
            for coluna, valor in enumerate(valores):
                self.tab_setores.setItem(linha, coluna, QTableWidgetItem(str(valor)))
    # ----------------------------- Compradores ----------------------------
    def _salvar_comprador(self) -> None:
        nome, cpf, email = self.co_nome.text(), self.co_cpf.text(), self.co_email.text()
        Comprador(nome, cpf, email)
        if self._comprador_id is None:
            comprador = Comprador(nome, cpf, email)
            self.bilheteria.adicionar_comprador(comprador)
            try:
                self.banco.adicionar_comprador(nome, cpf, email)
            except Exception:
                self._recarregar_modelo()
                raise
            mensagem = "Comprador cadastrado com sucesso."
        else:
            self.banco.atualizar_comprador(self._comprador_id, nome, cpf, email)
            mensagem = "Comprador atualizado com sucesso."
        self._recarregar_modelo()
        self._atualizar_telas()
        self._limpar_comprador()
        QMessageBox.information(self, "Compradores", mensagem)

    def _excluir_comprador(self) -> None:
        if self._comprador_id is None:
            raise ValueError("Selecione um comprador para excluir.")
        if self._confirmar("Deseja realmente excluir o comprador selecionado?"):
            self.banco.remover_comprador(self._comprador_id)
            self._recarregar_modelo()
            self._comprador_id = None
            self._atualizar_telas()
            self._limpar_comprador()

    def _comprador_selecionado(self) -> None:
        linha = self.tab_compradores.currentRow()
        if linha < 0:
            return
        self._comprador_id = int(self.tab_compradores.item(linha, 0).text())
        comprador = next((c for c in self.banco.listar_compradores()
                          if c["id"] == self._comprador_id), None)
        if comprador:
            self.co_nome.setText(comprador["nome"])
            self.co_cpf.setText(comprador["cpf"])
            self.co_email.setText(comprador["email"])

    def _limpar_comprador(self) -> None:
        self._comprador_id = None
        self.tab_compradores.clearSelection()
        self.co_nome.clear()
        self.co_cpf.clear()
        self.co_email.clear()
    # -------------------------------- Vendas -------------------------------
    def _atualizar_setores_venda(self) -> None:
        self.v_setor.clear()
        evento_id = self._combo_id(self.v_evento)
        if evento_id is None:
            return
        for setor in self.banco.listar_setores(evento_id):
            disponiveis = setor["capacidade"] - setor["vendidos"]
            self.v_setor.addItem(
                f"{setor['nome']} — {disponiveis} vaga(s) — {self._dinheiro(setor['preco_base'])}",
                setor["id"],
            )

    def _adicionar_carrinho(self) -> None:
        evento_id = self._combo_id(self.v_evento)
        if evento_id is None or self._combo_id(self.v_comprador) is None:
            raise ValueError("Cadastre e selecione um evento e um comprador.")
        if self.carrinho and self._carrinho_evento_id != evento_id:
            raise ValueError("Os ingressos do carrinho devem pertencer ao mesmo evento. Esvazie o carrinho para trocar de evento.")
        setor_id = self._combo_id(self.v_setor)
        if setor_id is None:
            raise ValueError("O evento selecionado ainda não possui setores.")
        if len(self.carrinho) >= 6:
            raise ValueError("O limite é de 6 ingressos por compra.")
        tipo = str(self.v_tipo.currentData())
        setor = self.banco.setores_modelo[setor_id]
        classes = {"inteira": IngressoInteira, "meia": IngressoMeia, "vip": IngressoVIP}
        preco = classes[tipo](setor).calcular_preco(setor.preco_base)
        if not self.carrinho:
            self._carrinho_evento_id = evento_id
        self.carrinho.append({"setor_id": setor_id, "tipo": tipo, "preco": preco})
        self._atualizar_carrinho()

    def _atualizar_carrinho(self) -> None:
        self.tab_carrinho.setRowCount(0)
        total = 0.0
        nomes = {"inteira": "Inteira", "meia": "Meia-entrada", "vip": "VIP"}
        setores = {item["id"]: item["nome"] for evento in self.banco.listar_eventos()
                   for item in self.banco.listar_setores(evento["id"])}
        for item in self.carrinho:
            linha = self.tab_carrinho.rowCount()
            self.tab_carrinho.insertRow(linha)
            self.tab_carrinho.setItem(linha, 0, QTableWidgetItem(nomes[item["tipo"]]))
            self.tab_carrinho.setItem(linha, 1, QTableWidgetItem(setores.get(item["setor_id"], "Setor")))
            self.tab_carrinho.setItem(linha, 2, QTableWidgetItem(self._dinheiro(item["preco"])))
            total += item["preco"]
        self.lbl_carrinho.setText(f"{len(self.carrinho)}/6 ingressos • Total: {self._dinheiro(total)}")

    def _remover_carrinho(self) -> None:
        linha = self.tab_carrinho.currentRow()
        if linha >= 0:
            self.carrinho.pop(linha)
            self._atualizar_carrinho()

    def _limpar_carrinho(self) -> None:
        self.carrinho.clear()
        self._carrinho_evento_id = None
        self._atualizar_carrinho()

    def _finalizar_compra(self) -> None:
        evento_id, comprador_id = self._combo_id(self.v_evento), self._combo_id(self.v_comprador)
        if evento_id is None or comprador_id is None:
            raise ValueError("Selecione o evento e o comprador.")
        if not self.carrinho:
            raise ValueError("Adicione pelo menos um ingresso ao carrinho.")
        if self._carrinho_evento_id != evento_id:
            raise ValueError("O carrinho pertence a outro evento. Esvazie-o e monte a compra novamente.")
        compra = Compra(self.banco.compradores_modelo[comprador_id],
                        self.banco.eventos_modelo[evento_id])
        classes = {"inteira": IngressoInteira, "meia": IngressoMeia, "vip": IngressoVIP}
        try:
            for item in self.carrinho:
                ingresso = classes[item["tipo"]](self.banco.setores_modelo[item["setor_id"]])
                compra.comprar_ingresso(ingresso)
            self.bilheteria.fazer_compra(compra)
            dados = [{"setor_id": item["setor_id"], "tipo": item["tipo"],
                      "codigo": ingresso.codigo}
                     for item, ingresso in zip(self.carrinho, compra.ingressos)]
            total = compra.calcular_total()
            codigos_txt = "\n".join(f"• {d['tipo'].upper()}: {d['codigo']}" for d in dados)
            compra_id = self.banco.registrar_compra(comprador_id, evento_id, dados)
        except Exception:
            self._recarregar_modelo()
            raise
        self._limpar_carrinho()
        self._recarregar_modelo()
        self._atualizar_telas()
        QMessageBox.information(
            self,
            "Compra realizada",
            f"Compra nº {compra_id} registrada.\nTotal: {self._dinheiro(total)}\n\nCódigos dos ingressos:\n{codigos_txt}",
        )
    # ------------------------- Compras e cancelamentos --------------------
    def _compra_selecionada(self) -> None:
        linha = self.tab_compras.currentRow()
        self._compra_id = int(self.tab_compras.item(linha, 0).text()) if linha >= 0 else None

    def _cancelar_compra(self) -> None:
        if self._compra_id is None:
            raise ValueError("Selecione uma compra para cancelar.")
        compra = self.banco.compras_modelo.get(self._compra_id)
        if compra is None:
            raise ValueError("A compra não foi encontrada no modelo.")
        if not self._confirmar("Deseja cancelar esta compra? Os ingressos voltarão a ficar disponíveis."):
            return
        try:
            self.bilheteria.cancelar_compra(compra)
            self.banco.cancelar_compra(self._compra_id)
        except Exception:
            self._recarregar_modelo()
            raise
        self._recarregar_modelo()
        self._atualizar_telas()
        QMessageBox.information(self, "Compras", "Compra cancelada. A capacidade do setor foi liberada.")
    # ------------------------------- Relatório ----------------------------
    def _gerar_relatorio(self) -> None:
        evento_id = self._combo_id(self.r_evento)
        if evento_id is None:
            self.lbl_resumo.setText("Cadastre um evento para consultar a bilheteria.")
            self.tab_relatorio.setRowCount(0)
            return
        dados = self.banco.obter_relatorio(evento_id)
        self.lbl_resumo.setText(
            f"Ingressos: {dados['quantidade']} • Inteira: {dados['inteira']} • "
            f"Meia: {dados['meia']} • VIP: {dados['vip']} • Receita: {self._dinheiro(dados['receita'])}"
        )
        self.tab_relatorio.setRowCount(0)
        for setor in dados["setores"]:
            vendidos = setor["vendidos"]
            capacidade = setor["capacidade"]
            disponiveis = capacidade - vendidos
            ocupacao = vendidos / capacidade * 100 if capacidade else 0.0
            linha = self.tab_relatorio.rowCount()
            self.tab_relatorio.insertRow(linha)
            valores = [setor["nome"], capacidade, vendidos, disponiveis, f"{ocupacao:.1f}%"]
            for coluna, valor in enumerate(valores):
                self.tab_relatorio.setItem(linha, coluna, QTableWidgetItem(str(valor)))
    # --------------------------- Atualização geral ------------------------
    @staticmethod
    def _preencher_combo(combo: QComboBox, itens: list[dict[str, Any]],
                         rotulo: Callable[[dict[str, Any]], str]) -> None:
        anterior = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        for item in itens:
            combo.addItem(rotulo(item), item["id"])
        indice = combo.findData(anterior) if anterior is not None else -1
        combo.setCurrentIndex(indice if indice >= 0 else (0 if combo.count() else -1))
        combo.blockSignals(False)

    def _atualizar_telas(self) -> None:
        eventos = self.banco.listar_eventos()
        self.tab_eventos.setRowCount(0)
        for evento in eventos:
            linha = self.tab_eventos.rowCount()
            self.tab_eventos.insertRow(linha)
            valores = [evento["id"], evento["nome"], evento["local"],
                       self.banco._data(evento["data_hora"]).strftime("%d/%m/%Y %H:%M")]
            for coluna, valor in enumerate(valores):
                self.tab_eventos.setItem(linha, coluna, QTableWidgetItem(str(valor)))
        if eventos and self._evento_id is not None:
            linha_atual = next(
                (i for i in range(len(eventos))
                if eventos[i]["id"] == self._evento_id),
                None
            )

            if linha_atual is not None:
                self.tab_eventos.selectRow(linha_atual)

        else:
            self._limpar_evento()

        compradores = self.banco.listar_compradores()
        self._comprador_id = None
        self.tab_compradores.setRowCount(0)
        for comprador in compradores:
            linha = self.tab_compradores.rowCount()
            self.tab_compradores.insertRow(linha)
            for coluna, chave in enumerate(("id", "nome", "cpf", "email")):
                self.tab_compradores.setItem(linha, coluna, QTableWidgetItem(str(comprador[chave])))
        compras = self.banco.listar_compras()
        self._compra_id = None
        self.tab_compras.setRowCount(0)
        for compra in compras:
            linha = self.tab_compras.rowCount()
            self.tab_compras.insertRow(linha)
            valores = [compra["id"], compra["comprador"], compra["evento"], compra["quantidade"],
                       self._dinheiro(compra["total"]), "Cancelada" if compra["cancelada"] else "Ativa"]
            for coluna, valor in enumerate(valores):
                self.tab_compras.setItem(linha, coluna, QTableWidgetItem(str(valor)))
        self._preencher_combo(self.v_evento, eventos, lambda e: e["nome"])
        self._preencher_combo(self.v_comprador, compradores, lambda c: f"{c['nome']} — {c['cpf']}")
        self._preencher_combo(self.r_evento, eventos, lambda e: e["nome"])
        self._atualizar_setores_venda()
        self._atualizar_carrinho()
        self._gerar_relatorio()
