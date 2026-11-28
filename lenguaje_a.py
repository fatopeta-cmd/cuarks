from cpu import CPU, escribir_ram
from memoria import RAM_512KB, ram

RAM = ram()


class EnsambladorA:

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

  def compilar_archivo(self, ruta_a: str, ram_inst: RAM_512KB):
    with open(ruta_a, "r", encoding="utf-8") as f:
      lineas = f.readlines()

    instrucciones_limpias = []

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
        self.etiquetas[nombre_etiqueta] = len(instrucciones_limpias) * 4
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

    dir_actual_datos = max(len(instrucciones_limpias) * 4, 65536)
    mapa_direcciones: dict[str, int] = {}

    for nombre_var, valor in self.variables.items():
      if dir_actual_datos >= RAM_512KB.CAPACIDAD_BYTES:
        raise MemoryError("Memoria RAM llena.")
      mapa_direcciones[nombre_var] = dir_actual_datos
      self.valores_iniciales[dir_actual_datos] = valor
      dir_actual_datos += 1

    print(f"=== COMPILANDO '{ruta_a}' (ARQUITECTURA {RAM} BITS) ===")
    for idx_inst, (num_linea, comando, resto) in enumerate(
        instrucciones_limpias
    ):
      dir_base = idx_inst * 4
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
            f"Línea {num_linea}: Dirección {operando_int} fuera de rango."
        )

      dir_str = f"{operando_int:0{RAM}b}"
      bits_altos = dir_str[:4]
      str_24 = dir_str[4:]

      byte0 = [int(b) for b in (bits_altos + opcode_bits)]
      byte1 = [int(b) for b in str_24[:8]]
      byte2 = [int(b) for b in str_24[8:16]]
      byte3 = [int(b) for b in str_24[16:24]]

      escribir_ram(ram_inst, dir_base, byte0)
      escribir_ram(ram_inst, dir_base + 1, byte1)
      escribir_ram(ram_inst, dir_base + 2, byte2)
      escribir_ram(ram_inst, dir_base + 3, byte3)

      print(
          f"  [RAM {dir_base:08d}] {comando.upper():<8} {arg_str:<12} ->"
          f" dir={operando_int}"
      )

    for dir_var, valor in self.valores_iniciales.items():
      byte_lista = [int(b) for b in f"{valor:08b}"]
      escribir_ram(ram_inst, dir_var, byte_lista)
      print(
          f"  [RAM {dir_var:08d}] VAR ({valor:<3})              -> {byte_lista}"
      )
