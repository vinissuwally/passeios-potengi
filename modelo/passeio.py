import math
from abc import ABC, abstractmethod
from modelo.excecoes import ValorInvalidoError, QuantidadeInvalidaError, LotacaoExcedidaError


class Passeio(ABC):
    def __init__(self, codigo, nome, preco):
        if ";" in codigo or ";" in nome:
            raise ValorInvalidoError("o caractere ';' não é permitido")
        self.__codigo = codigo
        self.__nome = nome
        self.__preco = 0
        self.set_preco(preco)

    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_preco(self):
        return self.__preco

    def set_preco(self, novo):
        if not isinstance(novo, (int, float)) or isinstance(novo, bool) or not math.isfinite(novo) or novo <= 0:
            raise ValorInvalidoError(novo)
        self.__preco = float(novo)

    @abstractmethod
    def calcular_valor(self, pessoas):
        pass

    @abstractmethod
    def tipo(self):
        pass

    def para_linha(self):
        return f"{self.__codigo};{self.__nome};{self.__preco};{self.tipo()}"

    def __str__(self):
        return f"{self.__codigo} - {self.__nome} (R$ {self.__preco:.2f})"


class Trilha(Passeio):
    def calcular_valor(self, pessoas):
        if not isinstance(pessoas, int) or isinstance(pessoas, bool) or pessoas < 1:
            raise QuantidadeInvalidaError(pessoas)
        return self.get_preco() * pessoas

    def tipo(self):
        return "trilha"


class PasseioBarco(Passeio):
    LOTACAO = 8

    def calcular_valor(self, pessoas):
        if not isinstance(pessoas, int) or isinstance(pessoas, bool) or pessoas < 1:
            raise QuantidadeInvalidaError(pessoas)
        if pessoas > self.LOTACAO:
            raise LotacaoExcedidaError(pessoas)
        return self.get_preco()

    def tipo(self):
        return "barco"
