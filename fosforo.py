from base import Atomo, ensamblar_particulas


class Fosforo(Atomo):
    def __init__(self, neutrones: int = 16, electrones: int = 15):
        hadrones, lista_e = ensamblar_particulas(p=15, n=neutrones, e=electrones)
        super().__init__(hadrones, lista_e)
        self.simbolo = "P"
        self.tipo_dopaje = "N"  # Donador (aporta 1 electron libre)


if __name__ == "__main__":
    p = Fosforo()
    print(p)
