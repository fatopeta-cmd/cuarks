from semiconductor import MaterialSemiconductor


class NMOS:
    """Conduce (cierra el circuito) cuando la Compuerta (Gate) recibe 1 (Alto)."""
    def __init__(self):
        self.sustrato = MaterialSemiconductor("P")
        self.source = MaterialSemiconductor("N")
        self.drain = MaterialSemiconductor("N")

    def evaluar(self, gate: int, entrada: int) -> int | None:
        # Si gate == 1 se forma el canal N y deja pasar la señal de entrada
        return entrada if gate == 1 else None


class PMOS:
    """Conduce (cierra el circuito) cuando la Compuerta (Gate) recibe 0 (Bajo)."""
    def __init__(self):
        self.sustrato = MaterialSemiconductor("N")
        self.source = MaterialSemiconductor("P")
        self.drain = MaterialSemiconductor("P")

    def evaluar(self, gate: int, entrada: int) -> int | None:
        # Si gate == 0 se forma el canal P y deja pasar la señal de entrada
        return entrada if gate == 0 else None
