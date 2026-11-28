from fractions import Fraction


class Quark:
    def __init__(self, sabor: str, color: str):
        sabor = sabor.lower()
        if sabor == "up":
            self.sabor = "Up"
            self.carga = Fraction(2, 3)
        elif sabor == "down":
            self.sabor = "Down"
            self.carga = Fraction(-1, 3)
        else:
            raise ValueError("Solo usamos quarks 'up' o 'down' para materia estable.")

        if color.lower() not in ("rojo", "verde", "azul"):
            raise ValueError("El color cuantico debe ser rojo, verde o azul.")
        self.color = color.lower()

    def __repr__(self) -> str:
        return f"Quark({self.sabor}, {self.carga}, {self.color})"


class Hadron:
    def __init__(self, quarks: list[Quark]):
        if len(quarks) != 3:
            raise ValueError("Un barion estable necesita exactamente 3 quarks.")

        colores = {q.color for q in quarks}
        if colores != {"rojo", "verde", "azul"}:
            raise ValueError(
                "Inestable: los 3 quarks deben formar blanco (rojo + verde + azul)."
            )

        self.quarks = quarks
        self.carga_total = sum(q.carga for q in quarks)
        sabores = sorted(q.sabor for q in quarks)

        if sabores == ["Down", "Up", "Up"]:
            self.nombre = "Proton"
        elif sabores == ["Down", "Down", "Up"]:
            self.nombre = "Neutron"
        else:
            self.nombre = "Barion Exotico Inestable"

    def __repr__(self) -> str:
        signo = "+" if self.carga_total > 0 else ""
        return f"[{self.nombre} | Carga: {signo}{self.carga_total}]"


class Electron:
    def __init__(self):
        self.nombre = "Electron"
        self.carga = Fraction(-1, 1)

    def __repr__(self) -> str:
        return "[Electron | Carga: -1]"


if __name__ == "__main__":
    print("=== CAPA 1: CREANDO MATERIA DESDE QUARKS ===")

    proton = Hadron(
        [
            Quark("up", "rojo"),
            Quark("up", "verde"),
            Quark("down", "azul"),
        ]
    )

    neutron = Hadron(
        [
            Quark("up", "rojo"),
            Quark("down", "verde"),
            Quark("down", "azul"),
        ]
    )

    electron = Electron()

    print(f"Creado: {proton}")
    print(f"Creado: {neutron}")
    print(f"Creado: {electron}")
    print(
        f"Carga total de un atomo de Hidrogeno (1 Proton + 1 Electron): "
        f"{proton.carga_total + electron.carga}"
    )
