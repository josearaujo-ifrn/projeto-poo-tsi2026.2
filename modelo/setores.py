from __future__ import annotations
from .excecoes import SetorLotadoError, LimiteMeiaEntradaError, IngressoNaoEncontradoError, CapacidadeInvalidaError, PrecoInvalidoError, IngressoJaAdicionadoError
from typing import TYPE_CHECKING 
if TYPE_CHECKING:
    from .ingressos import Ingresso 

class Setor:
    def __init__(self, nome: str, capacidade: int, preco_base: float) -> None:
        self.nome = nome
        self._ingressos_vendidos: list[Ingresso] = []
        self.capacidade = capacidade
        self.preco_base = preco_base

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str) -> None:
        if nome.strip() == "":
            raise ValueError("O nome não deve estar vazio.")
        self._nome = nome.strip()

    @property
    def capacidade(self) -> int:
        return self._capacidade

    @capacidade.setter
    def capacidade(self, capacidade: int) -> None:
        if capacidade <= 0:
            raise CapacidadeInvalidaError("A capacidade deve ser um número maior que 0.")
        if capacidade < len(self._ingressos_vendidos):
            raise CapacidadeInvalidaError("A capacidade deve ser um número maior que a quantidade de ingressos vendidos.")
        self._capacidade = capacidade

    @property
    def preco_base(self) -> float:
        return self._preco_base

    @preco_base.setter
    def preco_base(self, preco_base: float) -> None:
        if preco_base <= 0:
            raise PrecoInvalidoError("O preço base deve ser um número maior que 0.")
        self._preco_base = preco_base

    @property
    def ingressos_vendidos(self) -> tuple:
        return tuple(self._ingressos_vendidos)

    @property
    def vagas_disponiveis(self) -> int:
        return self._capacidade - len(self._ingressos_vendidos)

    @property
    def ta_lotado(self) -> bool:
        return self.vagas_disponiveis == 0

    @property
    def limite_meia_entrada(self) -> int:
        return int(self._capacidade * 0.4)

    @property
    def quantidades_meia_entrada_vendidas(self) -> int:
        quantidade = 0

        for ingresso in self._ingressos_vendidos:
            if ingresso.eh_meia_entrada:
                quantidade += 1

        return quantidade

    def adicionar_ingresso(self, ingresso: Ingresso) -> None:
        if self.ta_lotado:
            raise SetorLotadoError("O setor está lotado.")
        
        if ingresso.eh_meia_entrada:
            if self.quantidades_meia_entrada_vendidas >= self.limite_meia_entrada:
                raise LimiteMeiaEntradaError("O setor está com limite de meia entrada.")
        
        if ingresso in self._ingressos_vendidos:
            raise IngressoJaAdicionadoError("Esse ingresso já foi adicionado antes.")
        
        self._ingressos_vendidos.append(ingresso)

    def remover_ingresso(self, ingresso: Ingresso) -> None:
        if ingresso not in self._ingressos_vendidos:
            raise IngressoNaoEncontradoError("O ingresso não foi encontrado.")
        self._ingressos_vendidos.remove(ingresso)