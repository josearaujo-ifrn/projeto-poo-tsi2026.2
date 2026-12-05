from .eventos import Evento
from .compradores import Comprador
from .compras import Compra
from .excecoes import EventoJaAdicionadoError, RemocaoNaoPermitidaError, CpfJaCadastradoError, CompradorNaoEncontradoError, EventoNaoEncontradoError, CompraJaAdicionadaError, CompraNaoEncontradaError, QuantidadeInvalidaError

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
            raise EventoJaAdicionadoError("Esse evento já foi adicionado.")
        self._eventos.append(evento)

    def remover_evento(self, evento: Evento) -> None:
        if evento not in self._eventos:
            raise RemocaoNaoPermitidaError("Esse evento não está adicionado.")
        if evento.tem_ingressos_vendidos:
            raise RemocaoNaoPermitidaError("Não é possivel remover eventos com ingressos vendidos.")
        self._eventos.remove(evento)

    def adicionar_comprador(self, comprador: Comprador) -> None:
        for comprador_cadastrado in self._compradores:
            if comprador.cpf == comprador_cadastrado.cpf:
                raise CpfJaCadastradoError("Esse comprador possui um CPF já usado por outro comprador.")
        self._compradores.append(comprador)

    def fazer_compra(self, compra: Compra) -> None:
        if compra in self._compras:
            raise CompraJaAdicionadaError("Essa compra já foi feita.")
        if compra.comprador not in self._compradores:
            raise CompradorNaoEncontradoError("Esse comprador não foi adicionado.")
        if compra.evento not in self._eventos:
            raise EventoNaoEncontradoError("Esse evento não foi adicionado.")
        if compra.quantidade_ingressos == 0:
            raise QuantidadeInvalidaError("A compra deve ter no mínimo 1 ingresso.")
        self._compras.append(compra)

    def cancelar_compra(self, compra: Compra) -> None:
        if compra not in self._compras:
            raise CompraNaoEncontradaError("Essa compra não foi feita.")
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