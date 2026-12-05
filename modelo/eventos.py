from datetime import datetime
from .setores import Setor
from .excecoes import SetorNaoEncontradoError, RemocaoNaoPermitidaError, NomeInvalidoError, LocalInvalidoError, DataInvalidaError, SetorJaAdicionadoError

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
            raise NomeInvalidoError("O nome não deve estar vazio.")
        self._nome = nome.strip()

    @property
    def local(self) -> str:
        return self._local

    @local.setter
    def local(self, local: str) -> None:
        if local.strip() == "":
            raise LocalInvalidoError("O local não deve estar vazio.")
        self._local = local.strip()

    @property
    def data_hora(self) -> datetime:
        return self._data_hora

    @data_hora.setter
    def data_hora(self, data_hora: datetime) -> None:
        if data_hora < datetime.now():
            raise DataInvalidaError("A hora já passou.")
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
            raise SetorJaAdicionadoError("Esse setor já está adicionado.")
        self._setores.append(setor)

    def remover_setor(self, setor: Setor) -> None:
        if setor not in self._setores:
            raise SetorNaoEncontradoError("Esse setor não está adicionado.")
        if len(setor.ingressos_vendidos) > 0:
            raise RemocaoNaoPermitidaError("O Setor possui ingressos vendidos, não é possivel remover.")
        self._setores.remove(setor)