from modelo.passeio import Trilha, PasseioBarco
from modelo.reserva import Reserva
from pathlib import Path
from modelo.excecoes import (
    AgenciaError,
    PasseioDuplicadoError,
    PasseioNaoEncontradoError,
    ReservaVaziaError,
)

BASE_DIR = Path(__file__).resolve().parent.parent


class Agencia:
    def __init__(self, nome_agencia):
        self.nome_agencia = nome_agencia
        self.__passeios = {}

    def cadastrar_passeio(self, passeio):
        codigo = passeio.get_codigo()
        if codigo in self.__passeios:
            raise PasseioDuplicadoError(codigo)
        self.__passeios[codigo] = passeio
        self.salvar_passeios()

    def buscar_passeio(self, codigo):
        if codigo not in self.__passeios:
            raise PasseioNaoEncontradoError(codigo)
        return self.__passeios[codigo]

    def remover_passeio(self, codigo):
        if codigo not in self.__passeios:
            raise PasseioNaoEncontradoError(codigo)
        del self.__passeios[codigo]
        self.salvar_passeios()

    def listar_passeios(self):
        return list(self.__passeios.values())

    def buscar_por_nome(self, texto):
        texto = texto.lower()
        encontrados = []
        for passeio in self.__passeios.values():
            if texto in passeio.get_nome().lower():
                encontrados.append(passeio)
        return encontrados

    def nova_reserva(self):
        return Reserva(self.qtd_reservas() + 1, "", "")

    def qtd_reservas(self):
        try:
            with open(BASE_DIR / "reservas.txt", "r", encoding="utf-8") as arquivo:
                return sum(1 for linha in arquivo if linha.strip())
        except FileNotFoundError:
            return 0

    def registrar_reserva(self, reserva):
        if len(reserva.itens) == 0:
            raise ReservaVaziaError()
        self.salvar_reserva(reserva)

    def total_faturado(self):
        total = 0
        try:
            with open(BASE_DIR / "reservas.txt", "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    campos = linha.strip().split(";")
                    if len(campos) >= 5:
                        try:
                            total += float(campos[4])
                        except ValueError:
                            continue  # linha corrompida
        except FileNotFoundError:
            pass
        return total

    def salvar_passeios(self):
        with open(BASE_DIR / "passeios.txt", "w", encoding="utf-8") as arquivo:
            for passeio in self.__passeios.values():
                arquivo.write(passeio.para_linha() + "\n")

    def carregar_passeios(self):
        self.__passeios = {}
        tipos = {"trilha": Trilha, "barco": PasseioBarco}
        try:
            with open(BASE_DIR / "passeios.txt", "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    campos = linha.strip().split(";")
                    if len(campos) != 4:
                        continue
                    codigo, nome, preco, tipo = campos
                    if codigo in self.__passeios or tipo not in tipos:
                        continue
                    try:
                        self.__passeios[codigo] = tipos[tipo](codigo, nome, float(preco))
                    except (ValueError, AgenciaError):
                        continue
        except FileNotFoundError:
            pass

    def salvar_reserva(self, reserva):
        with open(BASE_DIR / "reservas.txt", "a", encoding="utf-8") as arquivo:
            arquivo.write(reserva.para_linha() + "\n")
