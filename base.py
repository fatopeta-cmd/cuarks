from cuarks import Electron, Hadron, Quark


class Atomo:
    def __init__(self, hadrones: list[Hadron], electrones: list[Electron]):
        self.protones = [h for h in hadrones if h.nombre == "Proton"]
        self.neutrones = [h for h in hadrones if h.nombre == "Neutron"]
        self.electrones = electrones

        self.z = len(self.protones)
        self.masa = len(hadrones)
        self.carga_neta = sum(h.carga_total for h in hadrones) + sum(
            e.carga for e in electrones
        )
        self.valencia = self._calcular_valencia()

    def _calcular_valencia(self) -> int:
        e_restantes = len(self.electrones)
        for capacidad in (2, 8, 8):
            if e_restantes <= capacidad:
                return e_restantes
            e_restantes -= capacidad
        return e_restantes

    def __repr__(self) -> str:
        estado = "Neutro" if self.carga_neta == 0 else f"Ion ({self.carga_neta})"
        return (
            f"[{self.__class__.__name__}-{self.masa} | Z={self.z} | "
            f"Valencia: {self.valencia}e- | {estado}]"
        )

_CACHE_ATOMOS = {}


def ensamblar_particulas(p: int, n: int, e: int):
  clave = (p, n, e)
  if clave not in _CACHE_ATOMOS:
    hadrones = [
        Hadron(
            [Quark("up", "rojo"), Quark("up", "verde"), Quark("down", "azul")]
        )
        for _ in range(p)
    ] + [
        Hadron(
            [Quark("up", "rojo"), Quark("down", "verde"), Quark("down", "azul")]
        )
        for _ in range(n)
    ]
    electrones = [Electron() for _ in range(e)]
    _CACHE_ATOMOS[clave] = (hadrones, electrones)
  return _CACHE_ATOMOS[clave]
