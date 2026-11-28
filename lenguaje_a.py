from cpu import CPU, escribir_ram
from memoria import RAM_512KB


class EnsambladorA:
  """Compilador del Lenguaje A (.a) para arquitectura de 128 KB (17 bits)."""

  OPCODES = {
      "cargar": "0001",
      "sumar": "0010",
      "restar": "0011",
      "guardar": "0100",
      "mostrar": "0101",
      "saltar": "0110",
      "si_cero": "0111",
      "fin": "1111",
  }

  def __init__(self):
    self.variables: dict[str, int] = {}
    self.valores_iniciales: dict[int, int] = {}
    self.etiquetas: dict[str, int] = {}

  def compilar_archivo(self, ruta_a: str, ram: RAM_128KB):
    with open(ruta_a, "r", encoding="utf-8") as f:
      lineas = f.readlines()

    instrucciones_limpias = []

    # PASADA 1: Cada instrucción ocupa 3 bytes en RAM (PC avanza de a 3)
    for num_linea, linea in enumerate(lineas, start=1):
      sin_comentario, *_ = linea.split("//")
      codigo = sin_comentario.strip()
      if not codigo:
        continue

      if codigo.endswith(":"):
        nombre_etiqueta = codigo[:-1].strip()
        if not nombre_etiqueta or " " in nombre_etiqueta:
          raise SyntaxError(
              f"Línea {num_linea}: Etiqueta inválida '{codigo}'."
          )
        if nombre_etiqueta in self.etiquetas:
          raise SyntaxError(
              f"Línea {num_linea}: Etiqueta duplicada '{nombre_etiqueta}'."
          )
        self.etiquetas[nombre_etiqueta] = len(instrucciones_limpias) * 3
        continue

      partes = codigo.split()
      comando_raw, *resto = partes
      comando = comando_raw.lower()

      if comando == "var":
        if len(resto) != 3:
          raise SyntaxError(
              f"Línea {num_linea}: Sintaxis inválida en 'var'. Usa: var nombre"
              " = valor"
          )
        nombre_var, igual, valor_str = resto
        if igual != "=":
          raise SyntaxError(
              f"Línea {num_linea}: Se esperaba '=' en declaración 'var'."
          )
        valor = int(valor_str)
        if not (0 <= valor <= 255):
          raise ValueError(
              f"Línea {num_linea}: El valor {valor} excede 1 Byte (0..255)."
          )
        self.variables[nombre_var] = valor
      else:
        instrucciones_limpias.append((num_linea, comando, resto))

    # Asignamos variables en la zona de datos (ej: a partir del byte 65536 = 64 KB)
    dir_actual_datos = max(len(instrucciones_limpias) * 3, 65536)
    mapa_direcciones: dict[str, int] = {}

    for nombre_var, valor in self.variables.items():
      if dir_actual_datos >= RAM_512KB.CAPACIDAD_BYTES:
        raise MemoryError("Memoria RAM de 128 KB (131.072 bytes) llena.")
      mapa_direcciones[nombre_var] = dir_actual_datos
      self.valores_iniciales[dir_actual_datos] = valor
      dir_actual_datos += 1

    # PASADA 2: Generar 3 bytes por instrucción (Opcode + Dir 17 bits)
    print(f"=== COMPILANDO '{ruta_a}' (ARQUITECTURA 128 KB / 131.072 BYTES) ===")
    for idx_inst, (num_linea, comando, resto) in enumerate(
        instrucciones_limpias
    ):
      dir_base = idx_inst * 3
      if comando not in self.OPCODES:
        raise SyntaxError(
            f"Línea {num_linea}: Instrucción desconocida '{comando}'."
        )

      opcode_bits = self.OPCODES[comando]

      if comando in ("mostrar", "fin"):
        operando_int = 0
        arg_str = ""
      else:
        if len(resto) != 1:
          raise SyntaxError(
              f"Línea {num_linea}: '{comando}' requiere exactamente un"
              " operando."
          )
        (arg,) = resto
        arg_str = arg
        if comando in ("saltar", "si_cero"):
          if arg in self.etiquetas:
            operando_int = self.etiquetas[arg]
          elif arg.isdigit():
            operando_int = int(arg)
          else:
            raise NameError(
                f"Línea {num_linea}: Etiqueta '{arg}' no definida."
            )
        else:
          if arg in mapa_direcciones:
            operando_int = mapa_direcciones[arg]
          elif arg.isdigit():
            operando_int = int(arg)
          else:
            raise NameError(
                f"Línea {num_linea}: Variable '{arg}' no declarada."
            )

      if not (0 <= operando_int < RAM_512KB.CAPACIDAD_BYTES):
        raise ValueError(
            f"Línea {num_linea}: Dirección {operando_int} fuera de rango"
            " (0..524287)."
        )

      # Codificamos los 19 bits de dirección en 3 bytes (3 bits altos + 8 + 8)
      dir_19_str = f"{operando_int:019b}"
      bits_altos = dir_19_str[:3]
      str_16 = dir_19_str[3:]

      byte0 = [int(b) for b in ("0" + bits_altos + opcode_bits)]
      byte1 = [int(b) for b in str_16[:8]]
      byte2 = [int(b) for b in str_16[8:]]

      print(
          f"  [RAM {dir_base:06d}] {comando.upper():<8} {arg_str:<12} ->"
          f" dir={operando_int}"
      )

    for dir_var, valor in self.valores_iniciales.items():
      byte_lista = [int(b) for b in f"{valor:08b}"]
      escribir_ram(ram, dir_var, byte_lista)
      print(f"  [RAM {dir_var:06d}] VAR ({valor:<3})              -> {byte_lista}")


if __name__ == "__main__":
  codigo_128kb = """// Programa corriendo en 128 KB (131.072 bytes)
var contador = 32
var paso = 1

cargar contador

bucle:
  mostrar
  si_cero salir
  restar paso
  saltar bucle

salir:
  fin
"""
  with open("programa.a", "w", encoding="utf-8") as f:
    f.write(codigo_128kb)

  ram = RAM_128KB()
  ensamblador = EnsambladorA()
  ensamblador.compilar_archivo("programa.a", ram)

  print("\n=== EJECUTANDO EN CPU DE 128 KB ===")
  cpu = CPU(ram)
  cpu.ejecutar_programa()
