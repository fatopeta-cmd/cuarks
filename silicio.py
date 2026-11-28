from base import Atomo, ensamblar_particulas


class Silicio(Atomo):
    def __init__(self, neutrones: int = 14, electrones: int = 14):
        hadrones, lista_e = ensamblar_particulas(p=14, n=neutrones, e=electrones)
        super().__init__(hadrones, lista_e)
        self.simbolo = "Si"
        self.tipo_dopaje = "Intrinseco"


if __name__ == "__main__":
    si = Silicio()
    print(si)
