from __future__ import annotations
from abc import ABC, abstractmethod
from uuid import uuid4
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .setores import Setor

class Ingresso(ABC):
    def __init__(self, setor: Setor) -> None:
        self.codigo = str(uuid4())
        self.setor = setor
        self.eh_meia_entrada = False
        self.eh_inteira = False
        self.eh_vip = False
    
    @abstractmethod
    def calcular_preco(self, preco_base: float) -> float:
        """As subclasses irão implementar o método."""

class IngressoInteira(Ingresso):
    def __init__(self, setor: Setor) -> None:
        super().__init__(setor)
        self.eh_inteira = True

    def calcular_preco(self, preco_base: float) -> float:
        return preco_base

class IngressoMeia(Ingresso):
    def __init__(self, setor: Setor) -> None:
        super().__init__(setor)
        self.eh_meia_entrada = True

    def calcular_preco(self, preco_base: float) -> float:
        return preco_base * 0.5

class IngressoVIP(Ingresso):
    def __init__(self, setor: Setor) -> None:
        super().__init__(setor)
        self.eh_vip = True
    
    def calcular_preco(self, preco_base: float) -> float:
        return preco_base * 1.5