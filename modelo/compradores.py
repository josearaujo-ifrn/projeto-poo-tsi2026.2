from .excecoes import NomeInvalidoError, CpfInvalidoError, EmailInvalidoError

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
            raise NomeInvalidoError("O nome não deve estar vazio.")
        if len(nome) < 3:
            raise NomeInvalidoError("O nome deve ter ao menos 3 letras.")
        self._nome = nome.strip()

    @property
    def cpf(self) -> str:
        return self._cpf

    @cpf.setter
    def cpf(self, cpf: str) -> None:
        if cpf.strip() == "":
            raise CpfInvalidoError("O CPF não deve estar vazio.")
        if len(cpf.strip()) != 11 or not cpf.isdigit():
            raise CpfInvalidoError("O CPF deve ter 11 números.")
        self._cpf = cpf.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, email: str) -> None:
        if email.strip() == "":
            raise EmailInvalidoError("O email não deve estar vazio.")
        if "@" not in email or "." not in email:
            raise EmailInvalidoError("O Email digitado está inválido.")
        self._email = email.strip()

    def __str__(self):
        return f"Nome: {self._nome} | CPF: {self._cpf} | Email: {self._email}"