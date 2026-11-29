from __future__ import annotations # a classe setor é declarada depois, e causa erro em ingresso, esse import "evita" esse erro
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
from uuid import uuid4

# Exceções Personalizadas:
class IngressoError(Exception):
    """No método da classe a exceção será personalizada e aplicada."""

class SetorLotadoError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class LimiteMeiaEntradaError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class LimitePorCompraError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class EventoEncerradoError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class CancelamentoNaoPermitidoError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class IngressoNaoEncontradoError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class SetorNaoEncontradoError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

class RemocaoNaoPermitidaError(IngressoError):
    """No método da classe a exceção será personalizada e aplicada."""

# Classes Principais:
class Ingresso(ABC):
    def __init__(self, setor: Setor) -> None:
        self.codigo = str(uuid4()) # a funcao uuid4 gera um codigo aleatorio de uns 30 digitos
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

class Setor:
    def __init__(self, nome: str, capacidade: int, preco_base: float) -> None:
        self.nome = nome
        self._ingressos_vendidos: list[Ingresso] = [] # joguei pra cima pq nos testes dava attribute error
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
            raise ValueError("A capacidade deve ser um número maior que 0.")
        if capacidade < len(self._ingressos_vendidos):
            raise ValueError("A capacidade deve ser um número maior que a quantidade de ingressos vendidos.")
        self._capacidade = capacidade

    @property
    def preco_base(self) -> float:
        return self._preco_base

    @preco_base.setter
    def preco_base(self, preco_base: float) -> None:
        if preco_base <= 0:
            raise ValueError("O preço base deve ser um número maior que 0.")
        self._preco_base = preco_base

    @property
    def ingressos_vendidos(self) -> tuple:
        return tuple(self._ingressos_vendidos) # tupla é imutavel, se for lista, podem mudar os itens dela

    @property
    def vagas_disponiveis(self) -> int:
        return self._capacidade - len(self._ingressos_vendidos)

    @property
    def ta_lotado(self) -> bool:
        return self.vagas_disponiveis == 0

    @property
    def limite_meia_entrada(self) -> int:
        return int(self._capacidade * 0.4) # limite de 40% p meia entrada, se der float, retorna int por meio de int()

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
            raise ValueError("Esse ingresso já foi adicionado antes.")
        
        self._ingressos_vendidos.append(ingresso)

    def remover_ingresso(self, ingresso: Ingresso) -> None:
        if ingresso not in self._ingressos_vendidos:
            raise IngressoNaoEncontradoError("O ingresso não foi encontrado.")
        self._ingressos_vendidos.remove(ingresso)

class Evento:
    def __init__(self, nome: str, local: str, data_hora: datetime) -> None:
        self.nome = nome
        self.local = local
        self.data_hora = data_hora
        self._setores: list[Setor] = []

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str) -> None:
        if nome.strip() == "":
            raise ValueError("O nome não deve estar vazio.")
        self._nome = nome.strip()

    @property
    def local(self) -> str:
        return self._local

    @local.setter
    def local(self, local: str) -> None:
        if local.strip() == "":
            raise ValueError("O local não deve estar vazio.")
        self._local = local.strip()

    @property
    def data_hora(self) -> datetime:
        return self._data_hora

    @data_hora.setter
    def data_hora(self, data_hora: datetime) -> None:
        if data_hora < datetime.now():
            raise ValueError("A hora já passou.")
        self._data_hora = data_hora

    @property
    def setores(self) -> tuple:
        return tuple(self._setores)

    @property
    def ja_aconteceu(self) -> bool:
        return self.data_hora <= datetime.now()

    @property
    def tem_ingressos_vendidos(self) -> bool:
        for setor in self._setores:
            if len(setor.ingressos_vendidos) > 0:
                return True
        return False

    def adicionar_setor(self, setor: Setor) -> None:
        if setor in self._setores:
            raise ValueError("Esse setor já está adicionado.")
        self._setores.append(setor)

    def remover_setor(self, setor: Setor) -> None:
        if setor not in self._setores:
            raise SetorNaoEncontradoError("Esse setor não está adicionado.")
        if len(setor.ingressos_vendidos) > 0: # setor com ingressos vendidos nao pode ser excluido
            raise RemocaoNaoPermitidaError("O Setor possui ingressos vendidos, não é possivel remover.")
        self._setores.remove(setor)

class Comprador:
    def __init__(self, nome: str, cpf: str, email: str) -> None:
        self.nome = nome
        self.cpf = cpf
        self.email = email

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str) -> None:
        if nome.strip() == "":
            raise ValueError("O nome não deve estar vazio.")
        if len(nome) < 3:
            raise ValueError("O nome deve ter ao menos 3 letras.")
        self._nome = nome.strip()

    @property
    def cpf(self) -> str:
        return self._cpf

    @cpf.setter
    def cpf(self, cpf: str) -> None:
        if cpf.strip() == "":
            raise ValueError("O CPF não deve estar vazio.")
        if len(cpf.strip()) != 11 or not cpf.isdigit():
            raise ValueError("O CPF deve ter 11 números.")
        self._cpf = cpf.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, email: str) -> None:
        if email.strip() == "":
            raise ValueError("O email não deve estar vazio.")
        if "@" not in email or "." not in email:
            raise ValueError("O Email digitado está inválido.")
        self._email = email.strip()

    def __str__(self):
        return f"Nome: {self._nome} | CPF: {self._cpf} | Email: {self._email}"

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
            raise ValueError("Esse ingresso já foi comprado.")
        if self.quantidade_ingressos >= 6:
            raise LimitePorCompraError("Limite de compra excedido.")
        if self.evento.ja_aconteceu:
            raise EventoEncerradoError("Esse evento já foi encerrado.")
        if ingresso.setor not in self._evento.setores:
            raise SetorNaoEncontradoError("O ingresso não pertence a esse setor.")
        if self.esta_cancelada:
            raise ValueError("A compra já foi cancelada.")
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

class Bilheteria:
    def __init__(self) -> None:
        self._eventos: list[Evento] = []
        self._compradores: list[Comprador] = []
        self._compras: list[Compra] = []

    @property
    def eventos(self) -> tuple:
        return tuple(self._eventos)

    @property
    def compradores(self) -> tuple:
        return tuple(self._compradores)

    @property
    def compras(self) -> tuple:
        return tuple(self._compras)

    def adicionar_evento(self, evento: Evento) -> None:
        if evento in self._eventos:
            raise ValueError("Esse evento já foi adicionado.")
        self._eventos.append(evento)

    def remover_evento(self, evento: Evento) -> None:
        if evento not in self._eventos:
            raise ValueError("Esse evento não está adicionado.")
        if evento.tem_ingressos_vendidos:
            raise ValueError("Não é possivel remover eventos com ingressos vendidos.")
        self._eventos.remove(evento)

    def adicionar_comprador(self, comprador: Comprador) -> None:
        for comprador_cadastrado in self._compradores:
            if comprador.cpf == comprador_cadastrado.cpf:
                raise ValueError("Esse comprador possui um CPF já usado por outro comprador.")
        self._compradores.append(comprador)

    def fazer_compra(self, compra: Compra) -> None:
        if compra in self._compras:
            raise ValueError("Essa compra já foi feita.")
        if compra.comprador not in self._compradores:
            raise ValueError("Esse comprador não foi adicionado.")
        if compra.evento not in self._eventos:
            raise ValueError("Esse evento não foi adicionado.")
        if compra.quantidade_ingressos == 0:
            raise ValueError("A compra deve ter no mínimo 1 ingresso.")
        self._compras.append(compra)

    def cancelar_compra(self, compra: Compra) -> None:
        if compra not in self._compras:
            raise ValueError("Essa compra não foi feita.")
        compra.cancelar_compra()

    def calcular_receita(self) -> None:
        for evento in self._eventos:
            quantidade_meia = 0
            quantidade_inteira = 0
            quantidade_vip = 0
            receita_total = 0
            print(f"\nEvento: {evento.nome}")
            for setor in evento.setores:
                ocupacao_setor = (setor.capacidade - setor.vagas_disponiveis) / setor.capacidade * 100
                print(f"Nome do setor: {setor.nome} | Capacidade: {setor.capacidade}")
                print(f"Ocupação do setor: {ocupacao_setor:.2f}% | Vagas Disponíveis: {setor.vagas_disponiveis}") # coloquei .2f pra exibir somente 2 numeros depois do ponto
                for ingresso in setor.ingressos_vendidos:
                    if ingresso.eh_inteira:
                        quantidade_inteira += 1
                    elif ingresso.eh_meia_entrada:
                        quantidade_meia += 1
                    elif ingresso.eh_vip:
                        quantidade_vip += 1

                    receita_total += ingresso.calcular_preco(setor.preco_base)

            print(f"Quantidade de Ingressos inteiros: {quantidade_inteira}")
            print(f"Quantidade de Ingressos meia entrada: {quantidade_meia}")
            print(f"Quantidade de Ingressos VIP: {quantidade_vip}")
            print(f"Receita total: R${receita_total}")