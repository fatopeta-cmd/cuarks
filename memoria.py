from dataclasses import dataclass
from compuertas import CompuertaAND as AND
from compuertas import CompuertaNAND
from compuertas import CompuertaNOT as NOT
from compuertas import CompuertaOR as OR
from compuertas import MUX2a1


def ram():
	return 28

@dataclass
class EstadoFlipFlop:
  q: int
  q_neg: int


class DLatch:
  """Latch D transparente cuando clk=1, memoriza cuando clk=0."""

  def __init__(self):
    self.nand1 = CompuertaNAND()
    self.nand2 = CompuertaNAND()
    self.nand3 = CompuertaNAND()
    self.nand4 = CompuertaNAND()
    self.inv = NOT()
    self.q = 0
    self.q_neg = 1

  def evaluar(self, d: int, clk: int) -> EstadoFlipFlop:
    s_neg = self.nand1.evaluar(d, clk)
    r_neg = self.nand2.evaluar(self.inv.evaluar(d), clk)

    for _ in range(2):
      self.q = self.nand3.evaluar(s_neg, self.q_neg)
      self.q_neg = self.nand4.evaluar(r_neg, self.q)

    return EstadoFlipFlop(q=self.q, q_neg=self.q_neg)


class FlipFlopD:
  """Flip-Flop D Master-Slave disparado por flanco de subida (0 -> 1)."""

  def __init__(self):
    self.master = DLatch()
    self.slave = DLatch()
    self.inv = NOT()

  def evaluar(self, d: int, clk: int) -> EstadoFlipFlop:
    estado_master = self.master.evaluar(d, self.inv.evaluar(clk))
    return self.slave.evaluar(estado_master.q, clk)


class Registro8Bits:
  """Almacena 1 Byte (8 bits) usando 8 Flip-Flops D."""

  def __init__(self):
    self.flip_flops = [FlipFlopD() for _ in range(8)]
    self.muxes = [MUX2a1() for _ in range(8)]
    self.and_reset = [AND() for _ in range(8)]
    self.inv = NOT()

  def evaluar(
      self, datos: list[int], load: int, reset: int, clk: int
  ) -> list[int]:
    salida = []
    not_reset = self.inv.evaluar(reset)

    for i in range(8):
      estado_actual = self.flip_flops[i].slave.q
      bit_elegido = self.muxes[i].evaluar(estado_actual, datos[i], load)
      bit_final = self.and_reset[i].evaluar(bit_elegido, not_reset)
      estado = self.flip_flops[i].evaluar(bit_final, clk)
      salida.append(estado.q)

    return salida

  def leer(self) -> list[int]:
    return [ff.slave.q for ff in self.flip_flops]


class RAM_512KB:
  """Memoria RAM de 524.288 Bytes (bus de 19 bits) para soportar VRAM de 700x600."""

  CAPACIDAD_BYTES = 1<<28  # 2^19 bytes = 512 KB
  BITS_DIRECCION = 28

  def __init__(self):
    self.celdas: dict[int, Registro8Bits] = {}

  def _direccion_a_indice(self, direccion: list[int]) -> int:
    indice = 0
    for bit in direccion:
      indice = (indice << 1) | bit
    return indice

  def evaluar(
      self,
      direccion: list[int],
      datos: list[int],
      write_enable: int,
      reset: int,
      clk: int,
  ) -> list[int]:
    if len(direccion) != self.BITS_DIRECCION:
      raise ValueError(
          f"RAM_512KB requiere exactamente {self.BITS_DIRECCION} bits de"
          " direccion."
      )

    if reset == 1:
      self.celdas.clear()
      return list((0, 0, 0, 0, 0, 0, 0, 0))

    idx = self._direccion_a_indice(direccion)
    if not (0 <= idx < self.CAPACIDAD_BYTES):
      raise IndexError(f"Direccion {idx} fuera del rango de 512 KB.")

    if idx not in self.celdas:
      self.celdas[idx] = Registro8Bits()

    return self.celdas[idx].evaluar(datos, load=write_enable, reset=0, clk=clk)
