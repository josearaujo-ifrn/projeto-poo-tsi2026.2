"""Persistência SQLite do sistema de eventos com ingresso.

Este módulo não importa PySide6. O pacote modelo/ continua independente
 da interface, conforme a estrutura exigida no projeto.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterator


class BancoDados:
    """Cria o esquema e centraliza as operações de persistência."""

    def __init__(self, caminho: str | Path | None = None) -> None:
        self.caminho = Path(caminho) if caminho else Path(__file__).with_name("bilheteria.db")
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.eventos_modelo: dict[int, Any] = {}
        self.setores_modelo: dict[int, Any] = {}
        self.compradores_modelo: dict[int, Any] = {}
        self.compras_modelo: dict[int, Any] = {}
        self.inicializar()

    @contextmanager
    def conectar(self) -> Iterator[sqlite3.Connection]:
        conexao = sqlite3.connect(self.caminho, timeout=10)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        try:
            yield conexao
            conexao.commit()
        except Exception:
            conexao.rollback()
            raise
        finally:
            conexao.close()

    def inicializar(self) -> None:
        """Cria automaticamente as tabelas, índices e validações."""
        with self.conectar() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS eventos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL CHECK(length(trim(nome)) >= 1),
                    local TEXT NOT NULL CHECK(length(trim(local)) >= 1),
                    data_hora TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS setores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    evento_id INTEGER NOT NULL REFERENCES eventos(id) ON DELETE CASCADE,
                    nome TEXT NOT NULL CHECK(length(trim(nome)) >= 1),
                    capacidade INTEGER NOT NULL CHECK(capacidade > 0),
                    preco_base REAL NOT NULL CHECK(preco_base > 0),
                    UNIQUE(evento_id, nome)
                );
                CREATE TABLE IF NOT EXISTS compradores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL CHECK(length(trim(nome)) >= 3),
                    cpf TEXT NOT NULL UNIQUE CHECK(length(cpf) = 11 AND cpf NOT GLOB '*[^0-9]*'),
                    email TEXT NOT NULL CHECK(instr(email, '@') > 0 AND instr(email, '.') > 0)
                );
                CREATE TABLE IF NOT EXISTS compras (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    comprador_id INTEGER NOT NULL REFERENCES compradores(id) ON DELETE RESTRICT,
                    evento_id INTEGER NOT NULL REFERENCES eventos(id) ON DELETE RESTRICT,
                    data_compra TEXT NOT NULL,
                    cancelada INTEGER NOT NULL DEFAULT 0 CHECK(cancelada IN (0, 1))
                );
                CREATE TABLE IF NOT EXISTS ingressos (
                    codigo TEXT PRIMARY KEY,
                    compra_id INTEGER NOT NULL REFERENCES compras(id) ON DELETE RESTRICT,
                    setor_id INTEGER NOT NULL REFERENCES setores(id) ON DELETE RESTRICT,
                    tipo TEXT NOT NULL CHECK(tipo IN ('inteira', 'meia', 'vip')),
                    preco REAL NOT NULL CHECK(preco > 0)
                );
                CREATE INDEX IF NOT EXISTS idx_setores_evento ON setores(evento_id);
                CREATE INDEX IF NOT EXISTS idx_compras_evento ON compras(evento_id);
                CREATE INDEX IF NOT EXISTS idx_ingressos_setor ON ingressos(setor_id);
                CREATE INDEX IF NOT EXISTS idx_ingressos_compra ON ingressos(compra_id);

                CREATE TRIGGER IF NOT EXISTS validar_ingresso_antes_de_inserir
                BEFORE INSERT ON ingressos
                BEGIN
                    SELECT CASE WHEN
                        (SELECT evento_id FROM compras WHERE id = NEW.compra_id) !=
                        (SELECT evento_id FROM setores WHERE id = NEW.setor_id)
                        THEN RAISE(ABORT, 'O setor não pertence ao evento da compra.') END;
                    SELECT CASE WHEN
                        (SELECT cancelada FROM compras WHERE id = NEW.compra_id) = 1
                        THEN RAISE(ABORT, 'Não é possível adicionar ingresso a uma compra cancelada.') END;
                    SELECT CASE WHEN
                        (SELECT COUNT(*) FROM ingressos WHERE compra_id = NEW.compra_id) >= 6
                        THEN RAISE(ABORT, 'O limite é de 6 ingressos por compra.') END;
                    SELECT CASE WHEN
                        (SELECT COUNT(*) FROM ingressos i JOIN compras c ON c.id = i.compra_id
                         WHERE i.setor_id = NEW.setor_id AND c.cancelada = 0) >=
                        (SELECT capacidade FROM setores WHERE id = NEW.setor_id)
                        THEN RAISE(ABORT, 'O setor está lotado.') END;
                    SELECT CASE WHEN NEW.tipo = 'meia' AND
                        (SELECT COUNT(*) FROM ingressos i JOIN compras c ON c.id = i.compra_id
                         WHERE i.setor_id = NEW.setor_id AND i.tipo = 'meia' AND c.cancelada = 0) >=
                        (SELECT CAST(capacidade * 0.4 AS INTEGER) FROM setores WHERE id = NEW.setor_id)
                        THEN RAISE(ABORT, 'O setor atingiu o limite de meia-entrada.') END;
                END;
            """)

    @staticmethod
    def _linhas(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
        return [dict(linha) for linha in cursor.fetchall()]

    @staticmethod
    def _data(texto: str) -> datetime:
        try:
            return datetime.fromisoformat(texto)
        except ValueError as erro:
            raise ValueError("A data/hora armazenada no evento é inválida.") from erro

    # ------------------------------ Eventos ------------------------------
    def listar_eventos(self) -> list[dict[str, Any]]:
        with self.conectar() as db:
            return self._linhas(db.execute("SELECT * FROM eventos ORDER BY data_hora, nome"))

    def adicionar_evento(self, nome: str, local: str, data_hora: datetime) -> int:
        with self.conectar() as db:
            cursor = db.execute(
                "INSERT INTO eventos(nome, local, data_hora) VALUES (?, ?, ?)",
                (nome.strip(), local.strip(), data_hora.isoformat(timespec="seconds")),
            )
            return int(cursor.lastrowid)

    def atualizar_evento(self, evento_id: int, nome: str, local: str, data_hora: datetime) -> None:
        with self.conectar() as db:
            cursor = db.execute(
                "UPDATE eventos SET nome = ?, local = ?, data_hora = ? WHERE id = ?",
                (nome.strip(), local.strip(), data_hora.isoformat(timespec="seconds"), evento_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("O evento selecionado não foi encontrado.")

    def remover_evento(self, evento_id: int) -> None:
        with self.conectar() as db:
            if db.execute("SELECT 1 FROM compras WHERE evento_id = ? LIMIT 1", (evento_id,)).fetchone():
                raise ValueError("Não é possível remover um evento que possui compras registradas.")
            cursor = db.execute("DELETE FROM eventos WHERE id = ?", (evento_id,))
            if cursor.rowcount != 1:
                raise ValueError("O evento selecionado não foi encontrado.")

    # ------------------------------- Setores ------------------------------
    def listar_setores(self, evento_id: int) -> list[dict[str, Any]]:
        consulta = """
            SELECT s.id, s.evento_id, s.nome, s.capacidade, s.preco_base,
                   COUNT(CASE WHEN c.cancelada = 0 THEN i.codigo END) AS vendidos
            FROM setores s
            LEFT JOIN ingressos i ON i.setor_id = s.id
            LEFT JOIN compras c ON c.id = i.compra_id
            WHERE s.evento_id = ?
            GROUP BY s.id ORDER BY s.nome
        """
        with self.conectar() as db:
            return self._linhas(db.execute(consulta, (evento_id,)))

    def adicionar_setor(self, evento_id: int, nome: str, capacidade: int, preco_base: float) -> int:
        with self.conectar() as db:
            cursor = db.execute(
                "INSERT INTO setores(evento_id, nome, capacidade, preco_base) VALUES (?, ?, ?, ?)",
                (evento_id, nome.strip(), capacidade, preco_base),
            )
            return int(cursor.lastrowid)

    def atualizar_setor(self, setor_id: int, nome: str, capacidade: int, preco_base: float) -> None:
        with self.conectar() as db:
            ativos = db.execute("""
                SELECT COUNT(*) AS total,
                       COUNT(CASE WHEN i.tipo = 'meia' THEN 1 END) AS meias
                FROM ingressos i JOIN compras c ON c.id = i.compra_id
                WHERE i.setor_id = ? AND c.cancelada = 0
            """, (setor_id,)).fetchone()
            if capacidade < ativos["total"]:
                raise ValueError("A capacidade não pode ser menor que os ingressos vendidos.")
            if int(capacidade * 0.4) < ativos["meias"]:
                raise ValueError("A nova capacidade deixaria o setor abaixo do limite de meia-entrada já vendido.")
            cursor = db.execute(
                "UPDATE setores SET nome = ?, capacidade = ?, preco_base = ? WHERE id = ?",
                (nome.strip(), capacidade, preco_base, setor_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("O setor selecionado não foi encontrado.")

    def remover_setor(self, setor_id: int) -> None:
        with self.conectar() as db:
            if db.execute("SELECT 1 FROM ingressos WHERE setor_id = ? LIMIT 1", (setor_id,)).fetchone():
                raise ValueError("Não é possível remover um setor que possui ingressos registrados.")
            cursor = db.execute("DELETE FROM setores WHERE id = ?", (setor_id,))
            if cursor.rowcount != 1:
                raise ValueError("O setor selecionado não foi encontrado.")

    # ----------------------------- Compradores ----------------------------
    def listar_compradores(self) -> list[dict[str, Any]]:
        with self.conectar() as db:
            return self._linhas(db.execute("SELECT * FROM compradores ORDER BY nome"))

    def adicionar_comprador(self, nome: str, cpf: str, email: str) -> int:
        with self.conectar() as db:
            cursor = db.execute(
                "INSERT INTO compradores(nome, cpf, email) VALUES (?, ?, ?)",
                (nome.strip(), cpf.strip(), email.strip()),
            )
            return int(cursor.lastrowid)

    def atualizar_comprador(self, comprador_id: int, nome: str, cpf: str, email: str) -> None:
        with self.conectar() as db:
            cursor = db.execute(
                "UPDATE compradores SET nome = ?, cpf = ?, email = ? WHERE id = ?",
                (nome.strip(), cpf.strip(), email.strip(), comprador_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("O comprador selecionado não foi encontrado.")

    def remover_comprador(self, comprador_id: int) -> None:
        with self.conectar() as db:
            if db.execute("SELECT 1 FROM compras WHERE comprador_id = ? LIMIT 1", (comprador_id,)).fetchone():
                raise ValueError("Não é possível remover um comprador que possui compras registradas.")
            cursor = db.execute("DELETE FROM compradores WHERE id = ?", (comprador_id,))
            if cursor.rowcount != 1:
                raise ValueError("O comprador selecionado não foi encontrado.")

    # ------------------------------- Compras ------------------------------
    def registrar_compra(self, comprador_id: int, evento_id: int,
                         ingressos: list[dict[str, Any]]) -> int:
        if not ingressos:
            raise ValueError("Adicione pelo menos um ingresso antes de finalizar a compra.")
        if len(ingressos) > 6:
            raise ValueError("O limite é de 6 ingressos por compra.")
        with self.conectar() as db:
            db.execute("BEGIN IMMEDIATE")
            evento = db.execute("SELECT data_hora FROM eventos WHERE id = ?", (evento_id,)).fetchone()
            if evento is None:
                raise ValueError("O evento selecionado não existe mais.")
            if self._data(evento["data_hora"]) <= datetime.now():
                raise ValueError("Não é possível vender ingressos para um evento encerrado.")
            if not db.execute("SELECT 1 FROM compradores WHERE id = ?", (comprador_id,)).fetchone():
                raise ValueError("O comprador selecionado não existe mais.")
            cursor = db.execute(
                "INSERT INTO compras(comprador_id, evento_id, data_compra) VALUES (?, ?, ?)",
                (comprador_id, evento_id, datetime.now().isoformat(timespec="seconds")),
            )
            compra_id = int(cursor.lastrowid)
            for ingresso in ingressos:
                setor = db.execute(
                    "SELECT evento_id, preco_base FROM setores WHERE id = ?", (ingresso["setor_id"],)
                ).fetchone()
                if setor is None or setor["evento_id"] != evento_id:
                    raise ValueError("Um dos setores não pertence ao evento selecionado.")
                tipo = ingresso["tipo"]
                fatores = {"inteira": 1.0, "meia": 0.5, "vip": 1.5}
                if tipo not in fatores:
                    raise ValueError("Tipo de ingresso inválido.")
                preco = float(setor["preco_base"]) * fatores[tipo]
                db.execute(
                    "INSERT INTO ingressos(codigo, compra_id, setor_id, tipo, preco) VALUES (?, ?, ?, ?, ?)",
                    (ingresso["codigo"], compra_id, ingresso["setor_id"], tipo, preco),
                )
            return compra_id

    def cancelar_compra(self, compra_id: int) -> None:
        with self.conectar() as db:
            compra = db.execute("""
                SELECT c.cancelada, e.data_hora
                FROM compras c JOIN eventos e ON e.id = c.evento_id
                WHERE c.id = ?
            """, (compra_id,)).fetchone()
            if compra is None:
                raise ValueError("A compra selecionada não foi encontrada.")
            if compra["cancelada"]:
                raise ValueError("Essa compra já foi cancelada.")
            diferenca = self._data(compra["data_hora"]) - datetime.now()
            if diferenca < timedelta(hours=24):
                raise ValueError("O cancelamento só é permitido até 24 horas antes do evento.")
            db.execute("UPDATE compras SET cancelada = 1 WHERE id = ?", (compra_id,))

    def listar_compras(self) -> list[dict[str, Any]]:
        consulta = """
            SELECT c.id, c.comprador_id, c.evento_id, c.data_compra, c.cancelada,
                   p.nome AS comprador, e.nome AS evento,
                   COUNT(i.codigo) AS quantidade, COALESCE(SUM(i.preco), 0) AS total
            FROM compras c
            JOIN compradores p ON p.id = c.comprador_id
            JOIN eventos e ON e.id = c.evento_id
            LEFT JOIN ingressos i ON i.compra_id = c.id
            GROUP BY c.id ORDER BY c.id DESC
        """
        with self.conectar() as db:
            return self._linhas(db.execute(consulta))

    def obter_relatorio(self, evento_id: int) -> dict[str, Any]:
        with self.conectar() as db:
            tipos = self._linhas(db.execute("""
                SELECT i.tipo, COUNT(*) AS quantidade, COALESCE(SUM(i.preco), 0) AS receita
                FROM ingressos i JOIN compras c ON c.id = i.compra_id
                WHERE c.evento_id = ? AND c.cancelada = 0
                GROUP BY i.tipo
            """, (evento_id,)))
            setores = self._linhas(db.execute("""
                SELECT s.id, s.nome, s.capacidade, s.preco_base,
                       COUNT(CASE WHEN c.cancelada = 0 THEN i.codigo END) AS vendidos
                FROM setores s
                LEFT JOIN ingressos i ON i.setor_id = s.id
                LEFT JOIN compras c ON c.id = i.compra_id
                WHERE s.evento_id = ?
                GROUP BY s.id ORDER BY s.nome
            """, (evento_id,)))
            total_ingressos = sum(item["quantidade"] for item in tipos)
            receita = sum(item["receita"] for item in tipos)
            por_tipo = {item["tipo"]: item["quantidade"] for item in tipos}
            return {
                "inteira": por_tipo.get("inteira", 0),
                "meia": por_tipo.get("meia", 0),
                "vip": por_tipo.get("vip", 0),
                "quantidade": total_ingressos,
                "receita": receita,
                "setores": setores,
            }

    # ----------------------- Reconstrução do modelo -----------------------
    def carregar_modelo(self) -> Any:
        """Reconstrói os objetos de domínio a partir do SQLite.

        A restauração preenche coleções internas porque o modelo entregue pelo
        grupo não possui métodos públicos de hidratação/remoção para todos os
        relacionamentos. As regras de negócio continuam sendo chamadas nas
        operações feitas pelo usuário.
        """
        from modelo_compat import preparar_imports_modelo
        preparar_imports_modelo()
        from modelo.bilheteria import Bilheteria
        from modelo.compradores import Comprador
        from modelo.compras import Compra
        from modelo.eventos import Evento
        from modelo.ingressos import IngressoInteira, IngressoMeia, IngressoVIP
        from modelo.setores import Setor

        bilheteria = Bilheteria()
        self.eventos_modelo, self.setores_modelo = {}, {}
        self.compradores_modelo, self.compras_modelo = {}, {}

        with self.conectar() as db:
            eventos = self._linhas(db.execute("SELECT * FROM eventos ORDER BY id"))
            setores = self._linhas(db.execute("SELECT * FROM setores ORDER BY id"))
            compradores = self._linhas(db.execute("SELECT * FROM compradores ORDER BY id"))
            compras = self._linhas(db.execute("SELECT * FROM compras ORDER BY id"))
            ingressos = self._linhas(db.execute("SELECT * FROM ingressos ORDER BY rowid"))

        for linha in eventos:
            evento = Evento.__new__(Evento)
            evento._nome = linha["nome"]
            evento._local = linha["local"]
            evento._data_hora = self._data(linha["data_hora"])
            evento._setores = []
            bilheteria.adicionar_evento(evento)
            self.eventos_modelo[linha["id"]] = evento

        for linha in setores:
            setor = Setor(linha["nome"], linha["capacidade"], linha["preco_base"])
            self.eventos_modelo[linha["evento_id"]].adicionar_setor(setor)
            self.setores_modelo[linha["id"]] = setor

        for linha in compradores:
            comprador = Comprador(linha["nome"], linha["cpf"], linha["email"])
            bilheteria.adicionar_comprador(comprador)
            self.compradores_modelo[linha["id"]] = comprador

        classe_ingresso = {
            "inteira": IngressoInteira, "meia": IngressoMeia, "vip": IngressoVIP
        }
        ingressos_por_compra: dict[int, list[dict[str, Any]]] = {}
        for linha in ingressos:
            ingressos_por_compra.setdefault(linha["compra_id"], []).append(linha)

        for linha in compras:
            compra = Compra(
                self.compradores_modelo[linha["comprador_id"]],
                self.eventos_modelo[linha["evento_id"]],
            )
            compra._compra_cancelada = bool(linha["cancelada"])
            for dados in ingressos_por_compra.get(linha["id"], []):
                setor = self.setores_modelo[dados["setor_id"]]
                ingresso = classe_ingresso[dados["tipo"]](setor)
                ingresso.codigo = dados["codigo"]
                compra._ingressos.append(ingresso)
                if not compra.esta_cancelada:
                    setor._ingressos_vendidos.append(ingresso)
            bilheteria._compras.append(compra)
            self.compras_modelo[linha["id"]] = compra
        return bilheteria
