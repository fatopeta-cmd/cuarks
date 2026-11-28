from compuertas import CompuertaAND as AND
from compuertas import CompuertaOR as OR
from compuertas import CompuertaXOR as XOR
from compuertas import CompuertaNOT as NOT
from dataclasses import dataclass

@dataclass
class ResultadoBit:
    s: int
    cout: int
@dataclass
class ResultadoDivision:
  cociente: list[int]
  residuo: list[int]
  error_cero: int  # 1 si se intenta dividir por 0
class Full_Adder:
    def __init__(self):
        self.a = AND()
        self.o = OR()
        self.x = XOR()

    def evaluar(self, a: int, b: int, cin: int) -> ResultadoBit:
        xor1 = self.x.evaluar(a, b)
        xor2 = self.x.evaluar(xor1, cin)
        and1 = self.a.evaluar(a, b)
        and2 = self.a.evaluar(xor1, cin)
        or1 = self.o.evaluar(and1, and2)
        return ResultadoBit(s=xor2, cout=or1)

class Full_Subtractor:
    """Implementado mediante complemento a dos sobre el Full_Adder."""
    def __init__(self):
        self.fa = Full_Adder()
        self.inv = NOT()

    def evaluar(self, a: int, b: int, b_in: int) -> ResultadoBit:
        # A - B - b_in = A + NOT(B) + NOT(b_in)
        res = self.fa.evaluar(a, self.inv.evaluar(b), self.inv.evaluar(b_in))
        # El borrow_out es el complemento del carry_out resultante
        borrow_out = self.inv.evaluar(res.cout)
        return ResultadoBit(s=res.s, cout=borrow_out)
class Half_Adder:

  def __init__(self):
    self.a = AND()
    self.x = XOR()

  def evaluar(self, a: int, b: int) -> ResultadoBit:
    s = self.x.evaluar(a, b)
    c = self.a.evaluar(a, b)
    return ResultadoBit(s=s, cout=c)


class Binary_Multiplier:

  def __init__(self):
    self.a = AND()
    self.h = Half_Adder()

  def evaluar(self, A: list[int], B: list[int]) -> list[int]:
    # A = [A1, A0], B = [B1, B0]
    A1, A0 = A[0], A[1]
    B1, B0 = B[0], B[1]

    # Productos parciales (compuertas AND)
    p0 = self.a.evaluar(A0, B0)
    a1b0 = self.a.evaluar(A1, B0)
    a0b1 = self.a.evaluar(A0, B1)
    a1b1 = self.a.evaluar(A1, B1)

    # Suma de columnas con Half Adders (accediendo a .s y .cout)
    ha1 = self.h.evaluar(a1b0, a0b1)
    ha2 = self.h.evaluar(a1b1, ha1.cout)

    return [ha2.cout, ha2.s, ha1.s, p0]
class MUX2a1:
  """Multiplexor 2 a 1 con compuertas: si sel=0 elige a, si sel=1 elige b."""

  def __init__(self):
    self.a1 = AND()
    self.a2 = AND()
    self.o = OR()
    self.inv = NOT()

  def evaluar(self, a: int, b: int, sel: int) -> int:
    # (a AND NOT(sel)) OR (b AND sel)
    parte_a = self.a1.evaluar(a, self.inv.evaluar(sel))
    parte_b = self.a2.evaluar(b, sel)
    return self.o.evaluar(parte_a, parte_b)


class SubtractorCell:
  """Celda unitaria de división: resta y restaura si hay préstamo (borrow)."""

  def __init__(self):
    self.fs = Full_Subtractor()
    self.mux = MUX2a1()

  def evaluar(
      self, dividendo: int, divisor: int, b_in: int, restore_sel: int
  ) -> tuple[int, int]:
    res = self.fs.evaluar(dividendo, divisor, b_in)
    # Si restore_sel (el borrow final de la fila) es 1, devuelve el dividendo original
    bit_final = self.mux.evaluar(res.s, dividendo, restore_sel)
    return bit_final, res.cout

class Binary_Divisor:

  def __init__(self):
    self.fs = Full_Subtractor()
    self.mux = MUX2a1()
    self.inv = NOT()
    self.or_gate = OR()

  def _es_cero(self, bits: list[int]) -> int:
    """Devuelve 1 si todos los bits son 0 (usando compuertas OR y NOT)."""
    acum = 0
    for b in bits:
      acum = self.or_gate.evaluar(acum, b)
    return self.inv.evaluar(acum)

  def _restar_fila(
      self, parcial: list[int], divisor: list[int]
  ) -> tuple[list[int], int]:
    """Resta divisor de parcial y restaura si el resultado es negativo."""
    n = len(divisor)
    resta_temp = [0] * n
    borrow = 0

    # 1. Restamos bit a bit de derecha a izquierda (LSB a MSB)
    for i in range(n - 1, -1, -1):
      res = self.fs.evaluar(parcial[i], divisor[i], borrow)
      resta_temp[i] = res.s
      borrow = res.cout

    # 2. Si borrow == 1, la resta fue negativa -> restauramos con MUX
    nuevo_parcial = [0] * n
    for i in range(n):
      nuevo_parcial[i] = self.mux.evaluar(resta_temp[i], parcial[i], borrow)

    # El bit del cociente es NOT(borrow) (1 si cupo, 0 si no cupo)
    bit_cociente = self.inv.evaluar(borrow)
    return nuevo_parcial, bit_cociente

  def evaluar(
      self, dividendo: list[int], divisor: list[int]
  ) -> ResultadoDivision:
    n = len(dividendo)
    # Validación de división por cero con compuertas
    if self._es_cero(divisor) == 1:
      return ResultadoDivision(cociente=[0] * n, residuo=[0] * n, error_cero=1)

    # El registro acumulador (residuo parcial) empieza en 0
    acumulador = [0] * n
    cociente = [0] * n

    # Recorremos el dividendo de izquierda a derecha (MSB a LSB)
    for i in range(n):
      # Desplazamos el acumulador a la izquierda y bajamos el siguiente bit del dividendo
      acumulador = acumulador[1:] + [dividendo[i]]

      # Intentamos restar el divisor
      acumulador, q_bit = self._restar_fila(acumulador, divisor)
      cociente[i] = q_bit

    return ResultadoDivision(
        cociente=cociente, residuo=acumulador, error_cero=0
    )


if __name__ == "__main__":
	a = 1
	b = 1
	ma = Full_Adder().evaluar(a,b,0)
	me = Full_Subtractor().evaluar(a,b,0) 
	mu = Binary_Multiplier().evaluar([1,0],[1,0])
	di = Binary_Divisor().evaluar([1,1],[1,0])
	print(f"1+1:{ma.cout}{ma.s}, 1-1:{me.cout}{me.s}, 10*10:{mu[0]}{mu[1]}{mu[2]}{mu[3]}, 11/10:{di.cociente}resto:{di.residuo}")