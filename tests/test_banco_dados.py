"""Testes de persistência SQLite usando um banco temporário."""
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from dados.banco_dados import BancoDados


class TestPersistenciaSQLite(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.caminho = Path(self.tempdir.name) / "teste.db"
        self.banco = BancoDados(self.caminho)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_persistencia_de_varios_eventos_e_relatorio(self) -> None:
        data_evento = datetime.now() + timedelta(days=5)
        evento_a = self.banco.adicionar_evento(
            "Show A", "Natal/RN", data_evento
        )
        evento_b = self.banco.adicionar_evento(
            "Palestra B", "Mossoró/RN", data_evento + timedelta(days=2)
        )
        setor = self.banco.adicionar_setor(evento_a, "Pista", 10, 100.00)
        comprador = self.banco.adicionar_comprador(
            "Pessoa Teste", "12345678901", "teste@example.com"
        )
        self.banco.registrar_compra(
            comprador,
            evento_a,
            [{
                "setor_id": setor,
                "tipo": "inteira",
                "codigo": "codigo-teste-1",
                "preco": 100.00,
            }],
        )

        outro_banco = BancoDados(self.caminho)
        eventos = outro_banco.listar_eventos()
        self.assertEqual(len(eventos), 2)
        self.assertEqual({evento["id"] for evento in eventos}, {evento_a, evento_b})
        relatorio = outro_banco.obter_relatorio(evento_a)
        self.assertEqual(relatorio["quantidade"], 1)
        self.assertEqual(relatorio["inteira"], 1)
        self.assertEqual(relatorio["receita"], 100.00)

        modelo = outro_banco.carregar_modelo()
        resumo = modelo.calcular_receita(outro_banco.eventos_modelo[evento_a])
        self.assertEqual(resumo.quantidade_total, 1)
        self.assertEqual(resumo.receita_total, 100.00)


if __name__ == "__main__":
    unittest.main()
