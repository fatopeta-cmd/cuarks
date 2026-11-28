from boro import Boro
from enlace import EnlaceCovalente
from fosforo import Fosforo
from silicio import Silicio


class RedCristalina:
    def __init__(self, filas: int, columnas: int):
        self.filas = filas
        self.columnas = columnas
        # Arranca como un cristal de Silicio puro (intrinseco)
        self.grilla = [[Silicio() for _ in range(columnas)] for _ in range(filas)]
        self.enlaces: list[EnlaceCovalente] = []
        self.electrones_libres: list[tuple[int, int]] = []
        self.huecos: list[tuple[int, int]] = []
        self._reconstruir_red()

    def dopar(self, fila: int, col: int, dopante: str):
        """Reemplaza un Silicio por Boro ('P') o Fosforo ('N') en la posicion dada."""
        dopante = dopante.upper()
        if dopante == "B":
            self.grilla[fila][col] = Boro()
        elif dopante == "P":
            self.grilla[fila][col] = Fosforo()
        elif dopante == "SI":
            self.grilla[fila][col] = Silicio()
        else:
            raise ValueError("Dopante invalido. Usa 'B' (Tipo P) o 'P' (Tipo N).")
        self._reconstruir_red()

    def _reconstruir_red(self):
        self.enlaces.clear()
        self.electrones_libres.clear()
        self.huecos.clear()

        for f in range(self.filas):
            for c in range(self.columnas):
                atomo = self.grilla[f][c]

                # Analizar portadores segun valencia del atomo en la red de 4 enlaces
                if atomo.valencia == 5:
                    self.electrones_libres.append((f, c))
                elif atomo.valencia == 3:
                    self.huecos.append((f, c))

                # Enlazar con vecino derecho y vecino inferior para no duplicar enlaces
                if c + 1 < self.columnas:
                    enlace = EnlaceCovalente(atomo, self.grilla[f][c + 1])
                    if atomo.valencia == 3 or self.grilla[f][c + 1].valencia == 3:
                        enlace.tiene_hueco = True
                    self.enlaces.append(enlace)

                if f + 1 < self.filas:
                    enlace = EnlaceCovalente(atomo, self.grilla[f + 1][c])
                    self.enlaces.append(enlace)

    def mostrar_mapa(self):
        print(f"\n=== RED CRISTALINA ({self.filas}x{self.columnas}) ===")
        for f in range(self.filas):
            fila_str = " -- ".join(f"[{self.grilla[f][c].simbolo:^2}]" for c in range(self.columnas))
            print(fila_str)
        print(f"Total enlaces covalentes: {len(self.enlaces)}")
        print(f"Electrones libres (Tipo N): {len(self.electrones_libres)} en {self.electrones_libres}")
        print(f"Huecos disponibles (Tipo P): {len(self.huecos)} en {self.huecos}")


if __name__ == "__main__":
    # Creamos una oblea de 3x4 de Silicio puro
    oblea = RedCristalina(3, 4)

    # Dopamos el lado izquierdo con Boro (Tipo P) y el derecho con Fosforo (Tipo N) -> Union P-N!
    oblea.dopar(1, 0, "B")
    oblea.dopar(1, 3, "P")

    oblea.mostrar_mapa()
