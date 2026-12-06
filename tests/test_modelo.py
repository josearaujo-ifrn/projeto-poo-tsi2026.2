"""Testes das regras de negócio do modelo, sem iniciar a interface gráfica."""
import unittest
from datetime import datetime, timedelta

from modelo.bilheteria import Bilheteria
from modelo.compradores import Comprador
from modelo.compras import Compra
from modelo.eventos import Evento
from modelo.excecoes import (
    CancelamentoNaoPermitidoError,
    CpfInvalidoError,
    EmailInvalidoError,
    LimiteMeiaEntradaError,
    LimitePorCompraError,
    SetorLotadoError,
)
from modelo.ingressos import IngressoInteira, IngressoMeia, IngressoVIP
from modelo.setores import Setor


class TestModeloEventos(unittest.TestCase):
    def setUp(self) -> None:
        self.bilheteria = Bilheteria()
        self.evento = Evento(
            "Show de Teste", "Natal/RN", datetime.now() + timedelta(days=5)
        )
        self.setor = Setor("Pista", 10, 100.00)
        self.evento.adicionar_setor(self.setor)
        self.comprador = Comprador(
            "Pessoa Teste", "12345678901", "teste@example.com"
        )
        self.bilheteria.adicionar_evento(self.evento)
        self.bilheteria.adicionar_comprador(self.comprador)

    def test_bilheteria_aceita_varios_eventos(self) -> None:
        segundo = Evento(
            "Palestra", "Mossoró/RN", datetime.now() + timedelta(days=10)
        )
        self.bilheteria.adicionar_evento(segundo)
        self.assertEqual(len(self.bilheteria.eventos), 2)

    def test_precos_polimorficos(self) -> None:
        self.assertEqual(IngressoInteira(self.setor).calcular_preco(100), 100.00)
        self.assertEqual(IngressoMeia(self.setor).calcular_preco(100), 50.00)
        self.assertEqual(IngressoVIP(self.setor).calcular_preco(100), 150.00)
        self.assertEqual(IngressoMeia(self.setor).calcular_preco(1.01), 0.51)

    def test_limite_de_meia_entrada(self) -> None:
        for _ in range(4):
            self.setor.adicionar_ingresso(IngressoMeia(self.setor))
        with self.assertRaises(LimiteMeiaEntradaError):
            self.setor.adicionar_ingresso(IngressoMeia(self.setor))

    def test_lotacao_do_setor(self) -> None:
        setor_pequeno = Setor("Mezanino", 1, 80.00)
        setor_pequeno.adicionar_ingresso(IngressoInteira(setor_pequeno))
        with self.assertRaises(SetorLotadoError):
            setor_pequeno.adicionar_ingresso(IngressoInteira(setor_pequeno))

    def test_limite_de_seis_ingressos_por_compra(self) -> None:
        compra = Compra(self.comprador, self.evento)
        for _ in range(6):
            compra.comprar_ingresso(IngressoInteira(self.setor))
        with self.assertRaises(LimitePorCompraError):
            compra.comprar_ingresso(IngressoInteira(self.setor))

    def test_relatorio_da_bilheteria(self) -> None:
        compra = Compra(self.comprador, self.evento)
        compra.comprar_ingresso(IngressoInteira(self.setor))
        compra.comprar_ingresso(IngressoMeia(self.setor))
        compra.comprar_ingresso(IngressoVIP(self.setor))
        self.bilheteria.fazer_compra(compra)

        resumo = self.bilheteria.calcular_receita(self.evento)
        self.assertEqual(resumo.quantidade_total, 3)
        self.assertEqual(resumo.quantidade_inteira, 1)
        self.assertEqual(resumo.quantidade_meia, 1)
        self.assertEqual(resumo.quantidade_vip, 1)
        self.assertEqual(resumo.receita_total, 300.00)
        self.assertEqual(resumo.setores[0].vendidos, 3)
        self.assertEqual(resumo.setores[0].disponiveis, 7)
        self.assertAlmostEqual(resumo.setores[0].ocupacao_percentual, 30.0)

    def test_cancelamento_devolve_ingressos_ao_setor(self) -> None:
        compra = Compra(self.comprador, self.evento)
        compra.comprar_ingresso(IngressoInteira(self.setor))
        compra.comprar_ingresso(IngressoMeia(self.setor))
        self.bilheteria.fazer_compra(compra)
        self.assertEqual(self.setor.vagas_disponiveis, 8)

        self.bilheteria.cancelar_compra(compra)
        self.assertTrue(compra.esta_cancelada)
        self.assertEqual(self.setor.vagas_disponiveis, 10)
        self.assertEqual(self.bilheteria.calcular_receita(self.evento).quantidade_total, 0)

    def test_cancelamento_com_menos_de_24_horas_e_bloqueado(self) -> None:
        evento_proximo = Evento(
            "Evento Próximo", "Natal/RN", datetime.now() + timedelta(hours=23)
        )
        setor = Setor("Pista", 10, 50)
        evento_proximo.adicionar_setor(setor)
        compra = Compra(self.comprador, evento_proximo)
        compra.comprar_ingresso(IngressoInteira(setor))
        with self.assertRaises(CancelamentoNaoPermitidoError):
            compra.cancelar_compra()

    def test_validacoes_de_comprador(self) -> None:
        with self.assertRaises(CpfInvalidoError):
            Comprador("Nome Válido", "123", "a@example.com")
        with self.assertRaises(EmailInvalidoError):
            Comprador("Nome Válido", "12345678901", "@.")


if __name__ == "__main__":
    unittest.main()
