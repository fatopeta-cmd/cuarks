from boro import Boro
from fosforo import Fosforo
from silicio import Silicio


class MaterialSemiconductor:
    def __init__(self, tipo: str):
        self.tipo = tipo.upper()
        # Una muestra minima representativa de la red dopada
        if self.tipo == "P":
            self.atomos = [Silicio(), Silicio(), Boro()]
            self.portadores = "Huecos (+)"
        elif self.tipo == "N":
            self.atomos = [Silicio(), Silicio(), Fosforo()]
            self.portadores = "Electrones (-)"
        else:
            raise ValueError("El material debe ser 'P' o 'N'.")

    def __repr__(self) -> str:
        return f"[Material Tipo {self.tipo} | Portadores: {self.portadores}]"
