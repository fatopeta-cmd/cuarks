from base import Atomo, ensamblar_particulas


class Boro(Atomo):
    def __init__(self, neutrones: int = 6, electrones: int = 5):
        hadrones, lista_e = ensamblar_particulas(p=5, n=neutrones, e=electrones)
        super().__init__(hadrones, lista_e)
        self.simbolo = "B"
        self.tipo_dopaje = "P"  # Aceptador (genera hueco)


if __name__ == "__main__":
    b = Boro()
    print(b)
