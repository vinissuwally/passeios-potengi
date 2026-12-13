import tempfile
from pathlib import Path

import modelo.agencia
from modelo.agencia import Agencia
from modelo.passeio import Trilha, PasseioBarco
from modelo.excecoes import AgenciaError


if __name__ == "__main__":
    # Usa uma pasta temporária para não mexer nos dados reais.
    modelo.agencia.BASE_DIR = Path(tempfile.mkdtemp())
    agencia = Agencia("Potengi Aventura")

    trilha1 = Trilha("T01", "Trilha da Serra", 35)
    trilha2 = Trilha("T02", "Trilha do Rio", 25)
    barco = PasseioBarco("B01", "Passeio de Barco", 180)

    agencia.cadastrar_passeio(trilha1)
    agencia.cadastrar_passeio(trilha2)
    agencia.cadastrar_passeio(barco)

    print("Passeios cadastrados:")
    for passeio in agencia.listar_passeios():
        print(passeio)

    reserva = agencia.nova_reserva()
    reserva.responsavel = "Paula Nunes"
    reserva.data = "01/12/2026 08:15"
    reserva.adicionar_item(trilha1, 2)
    reserva.adicionar_item(barco, 4)
    reserva.definir_pagamento("Pix")

    print("Total da reserva:", reserva.total())
    agencia.registrar_reserva(reserva)
    print("Total faturado:", agencia.total_faturado())

    try:
        barco.calcular_valor(9)
    except AgenciaError as erro:
        print("Erro tratado:", erro)
