from .ingressos import Ingresso
from .compradores import Comprador
from .eventos import Evento
from .excecoes import LimitePorCompraError, EventoEncerradoError, SetorNaoEncontradoError, CancelamentoNaoPermitidoError, IngressoJaAdicionadoError, CompraJaCanceladaError
from datetime import datetime, timedelta

class Compra:
    def __init__(self, comprador: Comprador, evento: Evento) -> None:
        self._comprador = comprador
        self._evento = evento
        self._ingressos: list[Ingresso] = []
        self._compra_cancelada = False

    @property
    def comprador(self) -> Comprador:
        return self._comprador

    @property
    def evento(self) -> Evento:
        return self._evento

    @property
    def ingressos(self) -> tuple:
        return tuple(self._ingressos)

    @property
    def esta_cancelada(self) -> bool:
        return self._compra_cancelada

    @property
    def quantidade_ingressos(self) -> int:
        return len(self._ingressos)

    def comprar_ingresso(self, ingresso: Ingresso) -> None:
        if ingresso in self._ingressos: 
            raise IngressoJaAdicionadoError("Esse ingresso já foi comprado.")
        if self.quantidade_ingressos >= 6:
            raise LimitePorCompraError("Limite de compra excedido.")
        if self.evento.ja_aconteceu:
            raise EventoEncerradoError("Esse evento já foi encerrado.")
        if ingresso.setor not in self._evento.setores:
            raise SetorNaoEncontradoError("O ingresso não pertence a esse setor.")
        if self.esta_cancelada:
            raise CompraJaCanceladaError("A compra já foi cancelada.")
        ingresso.setor.adicionar_ingresso(ingresso)    
        self._ingressos.append(ingresso)

    def cancelar_compra(self) -> None:
        if self.esta_cancelada:
            raise CancelamentoNaoPermitidoError("Essa compra já foi cancelada.")
        if self._evento.ja_aconteceu:
            raise CancelamentoNaoPermitidoError("O evento já aconteceu, nao é possivel cancelar.")
        if self._evento.data_hora - datetime.now() < timedelta(hours=24):
            raise CancelamentoNaoPermitidoError("O cancelamento não é permitido até 24 horas antes do evento.")
        for ingresso in self._ingressos:
            ingresso.setor.remover_ingresso(ingresso)
        
        self._compra_cancelada = True

    def calcular_total(self) -> float:
        valor_total = 0.0
        for ingresso in self._ingressos:
            valor_total += ingresso.calcular_preco(ingresso.setor.preco_base)
        return valor_total