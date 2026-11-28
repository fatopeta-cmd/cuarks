from transistor import NMOS, PMOS

# Instancias físicas compartidas (1 NMOS y 1 PMOS reales fabricados desde quarks)
_PMOS_BASE = PMOS()
_NMOS_BASE = NMOS()


class CompuertaNAND:
  """Construida con tecnologia CMOS real: 2 PMOS en paralelo + 2 NMOS en serie."""

  def __init__(self):
    self.p1 = _PMOS_BASE
    self.p2 = _PMOS_BASE
    self.n1 = _NMOS_BASE
    self.n2 = _NMOS_BASE

  def evaluar(self, a: int, b: int) -> int:
    arriba_1 = self.p1.evaluar(gate=a, entrada=1)
    arriba_2 = self.p2.evaluar(gate=b, entrada=1)

    paso_n2 = self.n2.evaluar(gate=b, entrada=0)
    abajo = (
        self.n1.evaluar(gate=a, entrada=paso_n2)
        if paso_n2 is not None
        else None
    )

    if arriba_1 == 1 or arriba_2 == 1:
      return 1
    if abajo == 0:
      return 0
    raise RuntimeError("Cortocircuito o estado flotante en la compuerta.")


class CompuertaNOT:
  """1 NAND con ambas entradas puenteadas: NOT(A) = NAND(A, A)."""

  def __init__(self):
    self.nand = CompuertaNAND()

  def evaluar(self, a: int) -> int:
    return self.nand.evaluar(a, a)


class CompuertaAND:
  """1 NAND + 1 NOT: AND(A, B) = NOT(NAND(A, B))."""

  def __init__(self):
    self.nand = CompuertaNAND()
    self.inv = CompuertaNOT()

  def evaluar(self, a: int, b: int) -> int:
    return self.inv.evaluar(self.nand.evaluar(a, b))


class CompuertaOR:

  def __init__(self):
    self.nand = CompuertaNAND()
    self.inv = CompuertaNOT()

  def evaluar(self, a: int, b: int) -> int:
    return self.nand.evaluar(self.inv.evaluar(a), self.inv.evaluar(b))


class CompuertaXOR:

  def __init__(self):
    self.nand = CompuertaNAND()
    self.inv = CompuertaNOT()

  def evaluar(self, a: int, b: int) -> int:
    return self.nand.evaluar(
        self.nand.evaluar(a, self.inv.evaluar(b)),
        self.nand.evaluar(self.inv.evaluar(a), b),
    )


class MUX2a1:
  """Multiplexor 2 a 1 con compuertas: sel=0 elige a, sel=1 elige b."""

  def __init__(self):
    self.a1 = CompuertaAND()
    self.a2 = CompuertaAND()
    self.o = CompuertaOR()
    self.inv = CompuertaNOT()

  def evaluar(self, a: int, b: int, sel: int) -> int:
    parte_a = self.a1.evaluar(a, self.inv.evaluar(sel))
    parte_b = self.a2.evaluar(b, sel)
    return self.o.evaluar(parte_a, parte_b)


if __name__ == "__main__":
  or_g = CompuertaOR()
  and_g = CompuertaAND()
  xor_g = CompuertaXOR()
  print(
      f"OR(1,0):{or_g.evaluar(1,0)}, AND(1,1):{and_g.evaluar(1,1)},"
      f" XOR(1,0):{xor_g.evaluar(1,0)}."
  )
