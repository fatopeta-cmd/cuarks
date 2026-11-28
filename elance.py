from atomo import Atomo


class EnlaceCovalente:
    def __init__(self, atomo_a: Atomo, atomo_b: Atomo):
        self.atomo_a = atomo_a
        self.atomo_b = atomo_b
        self.electrones_compartidos = 2
        self.tiene_hueco = False

    def __repr__(self) -> str:
        estado = "Hueco (+)" if self.tiene_hueco else "Completo (2e-)"
        return f"Enlace({self.atomo_a.simbolo} <-> {self.atomo_b.simbolo} | {estado})"
