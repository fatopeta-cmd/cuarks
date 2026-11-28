from alu import Full_Adder, Full_Subtractor
from compuertas import CompuertaNOT as NOT
from compuertas import CompuertaOR as OR
from compuertas import MUX2a1
from memoria import FlipFlopD, RAM_512KB, Registro8Bits, ram

RAM = ram()


class RegistroNBits:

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

  def __init__(self):
    self.sumadores = [Full_Adder() for _ in range(8)]
    self.restadores = [Full_Subtractor() for _ in range(8)]

  def sumar(self, a: list[int], b: list[int]) -> list[int]:
    resultado = [0] * 8
    carry = 0
    for i in range(7, -1, -1):
      res = self.sumadores[i].evaluar(a[i], b[i], carry)
      resultado[i] = res.s
      carry = res.cout
    return resultado

  def restar(self, a: list[int], b: list[int]) -> list[int]:
    resultado = [0] * 8
    borrow = 0
    for i in range(7, -1, -1):
      res = self.restadores[i].evaluar(a[i], b[i], borrow)
      resultado[i] = res.s
      borrow = res.cout
    return resultado


class CPU:

  def __init__(self, ram_inst: RAM_512KB):
    self.ram = ram_inst
    self.alu = ALU8Bits()
    self.sumador_pc = SumadorNBits(RAM)
    self.mux_acc = MUX4a1_8Bits()

    self.or_zero = OR()
    self.not_zero = NOT()

    self.pc = RegistroNBits(RAM)
    self.ir = Registro8Bits()
    self.acc = Registro8Bits()

    self.halted = False
    self.salida_bus = [0] * 8

  def _pulso_reloj_8(
      self, reg: Registro8Bits, datos: list[int], load: int = 1, reset: int = 0
  ):
    reg.evaluar(datos, load=load, reset=reset, clk=0)
    reg.evaluar(datos, load=load, reset=reset, clk=1)

  def _pulso_reloj_pc(self, datos_dir: list[int], load: int = 1):
    self.pc.evaluar(datos_dir, load=load, clk=0)
    self.pc.evaluar(datos_dir, load=load, clk=1)

  def _incrementar_pc(self):
    uno_dir = [int(b) for b in f"{1:0{RAM}b}"]
    siguiente = self.sumador_pc.sumar(self.pc.leer(), uno_dir)
    self._pulso_reloj_pc(siguiente, load=1)

  def _evaluar_zero_flag(self) -> int:
    acum = 0
    for bit in self.acc.leer():
      acum = self.or_zero.evaluar(acum, bit)
    return self.not_zero.evaluar(acum)

  def ciclo_instruccion(self):
    if self.halted:
      return

    ceros_8 = [0] * 8

    byte_opcode = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._pulso_reloj_8(self.ir, byte_opcode, load=1)
    self._incrementar_pc()

    byte_dir_1 = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._incrementar_pc()

    byte_dir_2 = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._incrementar_pc()

    byte_dir_3 = self.ram.evaluar(
        self.pc.leer(), ceros_8, write_enable=0, reset=0, clk=0
    )
    self._incrementar_pc()

    ir_bits = self.ir.leer()
    opcode = tuple(ir_bits[4:])
    dir_bits = ir_bits[:4] + byte_dir_1 + byte_dir_2 + byte_dir_3
    dir_decimal = int("".join(map(str, dir_bits)), 2)

    dato_ram = self.ram.evaluar(
        dir_bits, ceros_8, write_enable=0, reset=0, clk=0
    )
    res_suma = self.alu.sumar(self.acc.leer(), dato_ram)
    res_resta = self.alu.restar(self.acc.leer(), dato_ram)

    if opcode == (0, 0, 0, 1):
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (0, 0)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] LOAD  dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 0, 1, 0):
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (0, 1)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] ADD   dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 0, 1, 1):
      entrada_acc = self.mux_acc.evaluar(
          dato_ram, res_suma, res_resta, ceros_8, (1, 0)
      )
      self._pulso_reloj_8(self.acc, entrada_acc, load=1)
      print(f"[EXEC] SUB   dir={dir_decimal} -> ACC={entrada_acc}")

    elif opcode == (0, 1, 0, 0):
      self.ram.evaluar(
          dir_bits, self.acc.leer(), write_enable=1, reset=0, clk=0
      )
      self.ram.evaluar(
          dir_bits, self.acc.leer(), write_enable=1, reset=0, clk=1
      )
      print(f"[EXEC] STORE dir={dir_decimal} <- {self.acc.leer()}")

    elif opcode == (0, 1, 0, 1):
      self.salida_bus = self.acc.leer()
      val_dec = int("".join(map(str, self.salida_bus)), 2)
      print(f"[OUT]  BUS   = {self.salida_bus} (Decimal: {val_dec})")

    elif opcode == (0, 1, 1, 0):
      self._pulso_reloj_pc(dir_bits, load=1)
      print(f"[EXEC] JMP   -> PC={dir_decimal}")

    elif opcode == (0, 1, 1, 1):
      if self._evaluar_zero_flag() == 1:
        self._pulso_reloj_pc(dir_bits, load=1)
        print(f"[EXEC] JZ    -> PC={dir_decimal} (Saltó)")
      else:
        print("[EXEC] JZ    -> No saltó")

    elif opcode == (1, 1, 1, 1):
      self.halted = True
      print("[EXEC] HALT  -> CPU detenida.")

  def ejecutar_programa(self, max_ciclos: int = 2000):
    ciclos = 0
    while not self.halted and ciclos < max_ciclos:
      self.ciclo_instruccion()
      ciclos += 1


def escribir_ram(ram_inst: RAM_512KB, direccion: int, byte: list[int]):
  dir_bits = [int(b) for b in f"{direccion:0{RAM}b}"]
  ram_inst.evaluar(dir_bits, byte, write_enable=1, reset=0, clk=0)
  ram_inst.evaluar(dir_bits, byte, write_enable=1, reset=0, clk=1)
