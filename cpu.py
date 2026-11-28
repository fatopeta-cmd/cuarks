from alu import Full_Adder, Full_Subtractor
from compuertas import CompuertaNOT as NOT
from compuertas import CompuertaOR as OR
from compuertas import MUX2a1
from memoria import FlipFlopD, RAM_512KB, Registro8Bits


class RegistroNBits:
  """Registro genérico de N bits (19 bits para el Program Counter)."""

  def __init__(self, n_bits: int):
    self.n_bits = n_bits
    self.flip_flops = [FlipFlopD() for _ in range(n_bits)]
    self.muxes = [MUX2a1() for _ in range(n_bits)]

  def evaluar(self, datos: list[int], load: int, clk: int) -> list[int]:
    salida = []
    for i in range(self.n_bits):
      actual = self.flip_flops[i].slave.q
      elegido = self.muxes[i].evaluar(actual, datos[i], load)
      estado = self.flip_flops[i].evaluar(elegido, clk)
      salida.append(estado.q)
    return salida

  def leer(self) -> list[int]:
    return [ff.slave.q for ff in self.flip_flops]


class SumadorNBits:
  """Sumador de N bits (19 bits) encadenando Full_Adder de alu.py."""

  def __init__(self, n_bits: int):
    self.n_bits = n_bits
    self.sumadores = [Full_Adder() for _ in range(n_bits)]

  def sumar(self, a: list[int], b: list[int]) -> list[int]:
    resultado = [0 for _ in range(self.n_bits)]

    carry = 0
    for i in range(self.n_bits - 1, -1, -1):
      res = self.sumadores[i].evaluar(a[i], b[i], carry)
      resultado[i] = res.s
      carry = res.cout
    return resultado


class MUX4a1_8Bits:
  """Multiplexor de 4 entradas de 8 bits hecho con MUX2a1 de compuertas."""

  def __init__(self):
    self.mux_nivel1_a = [MUX2a1() for _ in range(8)]
    self.mux_nivel1_b = [MUX2a1() for _ in range(8)]
    self.mux_nivel2 = [MUX2a1() for _ in range(8)]

  def evaluar(
      self,
      e0: list[int],
      e1: list[int],
      e2: list[int],
      e3: list[int],
      sel: tuple[int, int],
  ) -> list[int]:
    sel1, sel0 = sel
    salida = []
    for i in range(8):
      par_a = self.mux_nivel1_a[i].evaluar(e0[i], e1[i], sel0)
      par_b = self.mux_nivel1_b[i].evaluar(e2[i], e3[i], sel0)
      bit_final = self.mux_nivel2[i].evaluar(par_a, par_b, sel1)
      salida.append(bit_final)
    return salida


class ALU8Bits:
  """Encadena 8 Full_Adder y 8 Full_Subtractor de alu.py."""

  def __init__(self):
    self.sumadores = [Full_Adder() for _ in range(8)]
    self.restadores = [Full_Subtractor() for _ in range(8)]

  def sumar(self, a: list[int], b: list[int]) -> list[int]:
    resultado = list((0, 0, 0, 0, 0, 0, 0, 0))
    carry = 0
    for i in range(7, -1, -1):
      res = self.sumadores[i].evaluar(a[i], b[i], carry)
      resultado[i] = res.s
      carry = res.cout
    return resultado

  def restar(self, a: list[int], b: list[int]) -> list[int]:
    resultado = list((0, 0, 0, 0, 0, 0, 0, 0))
    borrow = 0
    for i in range(7, -1, -1):
      res = self.restadores[i].evaluar(a[i], b[i], borrow)
      resultado[i] = res.s
      borrow = res.cout
    return resultado


class CPU:
  """Procesador con bus de direcciones de 19 bits (524.288 bytes = 512 KB)."""

  def __init__(self, ram: RAM_512KB):
    self.ram = ram
    self.alu = ALU8Bits()
    self.sumador_pc = SumadorNBits(19)
    self.mux_acc = MUX4a1_8Bits()

    self.or_zero = OR()
    self.not_zero = NOT()

    self.pc = RegistroNBits(19)
    self.ir = Registro8Bits()
    self.acc = Registro8Bits()

    self.halted = False
    self.salida_bus = list((0, 0, 0, 0, 0, 0, 0, 0))

  def _pulso_reloj_8(
      self, reg: Registro8Bits, datos: list[int], load: int = 1, reset: int = 0
  ):
    reg.evaluar(datos, load=load, reset=reset, clk=0)
    reg.evaluar(datos, load=load, reset=reset, clk=1)

  def _pulso_reloj_pc(self, datos_19: list[int], load: int = 1):
    self.pc.evaluar(datos_19, load=load, clk=0)
    self.pc.evaluar(datos_19, load=load, clk=1)

  def _incrementar_pc(self):
    uno_19 = [int(b) for b in f"{1:019b}"]
    siguiente = self.sumador_pc.sumar(self.pc.leer(), uno_19)
    self._pulso_reloj_pc(siguiente, load=1)

  def _evaluar_zero_flag(self) -> int:
    acum = 0
    for bit in self.acc.leer():
      acum = self.or_zero.evaluar(acum, bit)
    return self.not_zero.evaluar(acum)

  def ciclo_instruccion(self):
    if self.halted:
      return

    ceros_8 = list((0, 0, 0, 0, 0, 0, 0, 0))

    # 1. FETCH (3 bytes: [1 bit libre + 3 bits altos dir + 4 bits opcode] + DirMedia + DirBaja)
    byte_opcode = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._pulso_reloj_8(self.ir, byte_opcode, load=1)
    self._incrementar_pc()

    byte_dir_media = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._incrementar_pc()

    byte_dir_baja = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._incrementar_pc()

    # 2. DECODE (Dirección física de 19 bits: 3 bits de byte0 + 8 bits + 8 bits)
    ir_bits = self.ir.leer()
    opcode = tuple(ir_bits[4:])
    dir_19bits = ir_bits[1:4] + byte_dir_media + byte_dir_baja
    dir_decimal = int("".join(map(str, dir_19bits)), 2)

    dato_ram = self.ram.evaluar(
        dir_19bits, ceros_8, write_enable=0, reset=0, clk=0
    )
    res_suma = self.alu.sumar(self.acc.leer(), dato_ram)
    res_resta = self.alu.restar(self.acc.leer(), dato_ram)

    # 3. EXECUTE
    if opcode == (0, 0, 0, 1):  # LOAD dir
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (0, 0)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] LOAD  dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 0, 1, 0):  # ADD dir
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (0, 1)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] ADD   dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 0, 1, 1):  # SUB dir
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (1, 0)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] SUB   dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 1, 0, 0):  # STORE dir
      dato_acc = self.acc.leer()
      self.ram.evaluar(dir_19bits, dato_acc, write_enable=1, reset=0, clk=0)
      self.ram.evaluar(dir_19bits, dato_acc, write_enable=1, reset=0, clk=1)
      print(f"[EXEC] STORE dir={dir_decimal} <- {dato_acc}")

    elif opcode == (0, 1, 0, 1):  # OUT
      self.salida_bus = self.acc.leer()
      valor_dec = int("".join(map(str, self.salida_bus)), 2)
      print(
          f"[EXEC] OUT   --> BUS DE SALIDA: {self.salida_bus} (Decimal:"
          f" {valor_dec})"
      )

    elif opcode == (0, 1, 1, 0):  # JMP dir
      self._pulso_reloj_pc(dir_19bits, load=1)
      print(f"[EXEC] JMP   --> Saltando a direccion {dir_decimal}")

    elif opcode == (0, 1, 1, 1):  # JZ dir
      if self._evaluar_zero_flag() == 1:
        self._pulso_reloj_pc(dir_19bits, load=1)
        print(f"[EXEC] JZ    --> Z=1! Saltando a direccion {dir_decimal}")
      else:
        print("[EXEC] JZ    --> Z=0, continua ejecucion normal")

    elif opcode == (1, 1, 1, 1):  # HLT
      self.halted = True
      print("[EXEC] HLT   --> CPU Detenida.")

  def ejecutar_programa(self, max_ciclos: int = 500):
    ciclos = 0
    while not self.halted and ciclos < max_ciclos:
      self.ciclo_instruccion()
      ciclos += 1


def escribir_ram(ram: RAM_512KB, direccion_int: int, byte: list[int]):
  dir_bits = [int(b) for b in f"{direccion_int:019b}"]
  ram.evaluar(dir_bits, byte, write_enable=1, reset=0, clk=0)
  ram.evaluar(dir_bits, byte, write_enable=1, reset=0, clk=1)
