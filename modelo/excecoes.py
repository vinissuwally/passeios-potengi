class AgenciaError(Exception):
    pass


class ValorInvalidoError(AgenciaError):
    def __init__(self, valor):
        self.valor = valor
        super().__init__(f"Valor inválido: {valor}")


class QuantidadeInvalidaError(AgenciaError):
    def __init__(self, quantidade):
        self.quantidade = quantidade
        super().__init__(f"Quantidade inválida: {quantidade}")


class LotacaoExcedidaError(AgenciaError):
    def __init__(self, pessoas):
        self.pessoas = pessoas
        super().__init__(
            f"Lotação excedida no Passeio de barco: {pessoas} pessoas (máximo 8)"
        )


class PasseioDuplicadoError(AgenciaError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Já existe um passeio com o código {codigo}")


class PasseioNaoEncontradoError(AgenciaError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Passeio não encontrado: {codigo}")


class ReservaVaziaError(AgenciaError):
    def __init__(self):
        super().__init__("A reserva não possui passeios")
