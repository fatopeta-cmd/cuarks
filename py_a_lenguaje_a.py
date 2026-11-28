import ast
from cpu import CPU
from lenguaje_a import EnsambladorA
from memoria import RAM_512KB


class CompiladorPythonAA:
  """Traduce un subconjunto de Python (.py) a Lenguaje A (.a) usando el módulo AST."""

  def __init__(self):
    self.variables: dict[str, int] = {}
    self.constantes: dict[int, str] = {}
    self.codigo_a: list[str] = []
    self.contador_etiquetas = 0

  def _nueva_etiqueta(self, prefijo: str) -> str:
    self.contador_etiquetas += 1
    return f"{prefijo}_{self.contador_etiquetas}"

  def _obtener_constante(self, valor: int) -> str:
    if not (0 <= valor <= 255):
      raise ValueError(
          f"El número {valor} excede el tamaño de 1 Byte (0..255) de la CPU."
      )
    if valor not in self.constantes:
      nombre_const = f"_const_{valor}"
      self.constantes[valor] = nombre_const
      self.variables[nombre_const] = valor
    return self.constantes[valor]

  def _evaluar_expr_en_acc(self, nodo: ast.AST):
    """Genera instrucciones en Lenguaje A dejando el resultado en el Acumulador (ACC)."""
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, int):
      nombre_c = self._obtener_constante(nodo.value)
      self.codigo_a.append(f"cargar {nombre_c}")

    elif isinstance(nodo, ast.Name):
      if nodo.id not in self.variables:
        raise NameError(f"Variable '{nodo.id}' usada antes de asignarse.")
      self.codigo_a.append(f"cargar {nodo.id}")

    elif isinstance(nodo, ast.BinOp):
      self._evaluar_expr_en_acc(nodo.left)
      temp = f"_tmp_{len(self.variables)}"
      self.variables[temp] = 0
      self.codigo_a.append(f"guardar {temp}")

      if isinstance(nodo.right, ast.Constant) and isinstance(
          nodo.right.value, int
      ):
        op_der = self._obtener_constante(nodo.right.value)
      elif isinstance(nodo.right, ast.Name):
        if nodo.right.id not in self.variables:
          raise NameError(f"Variable '{nodo.right.id}' no definida.")
        op_der = nodo.right.id
      else:
        self._evaluar_expr_en_acc(nodo.right)
        op_der = f"_tmp_{len(self.variables)}"
        self.variables[op_der] = 0
        self.codigo_a.append(f"guardar {op_der}")

      self.codigo_a.append(f"cargar {temp}")
      if isinstance(nodo.op, ast.Add):
        self.codigo_a.append(f"sumar {op_der}")
      elif isinstance(nodo.op, ast.Sub):
        self.codigo_a.append(f"restar {op_der}")
      else:
        raise NotImplementedError(
            "Solo se soportan sumas (+) y restas (-) en esta ALU."
        )
    else:
      raise NotImplementedError(
          f"Expresión Python no soportada aún: {ast.dump(nodo)}"
      )

  def _compilar_sentencia(self, stmt: ast.AST):
    # 1. Asignación: x = 10  o  x = x + y
    if isinstance(stmt, ast.Assign):
      if len(stmt.targets) != 1:
        raise SyntaxError("Solo se soporta asignación simple: variable = valor")
      (objetivo,) = stmt.targets
      if not isinstance(objetivo, ast.Name):
        raise SyntaxError("Solo se soporta asignación simple: variable = valor")
      nombre_var = objetivo.id

      if (
          isinstance(stmt.value, ast.Constant)
          and isinstance(stmt.value.value, int)
          and nombre_var not in self.variables
      ):
        val = stmt.value.value
        if not (0 <= val <= 255):
          raise ValueError(f"Valor {val} fuera de rango (0..255).")
        self.variables[nombre_var] = val
        return

      if nombre_var not in self.variables:
        self.variables[nombre_var] = 0

      self._evaluar_expr_en_acc(stmt.value)
      self.codigo_a.append(f"guardar {nombre_var}")

    # 2. Llamadas a funciones: print(x) o pixel(x, y, color)
    elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
      call = stmt.value
      if isinstance(call.func, ast.Name) and call.func.id == "print":
        if len(call.args) != 1:
          raise SyntaxError("print() acepta 1 argumento.")
        (arg_print,) = call.args
        self._evaluar_expr_en_acc(arg_print)
        self.codigo_a.append("mostrar")

      elif isinstance(call.func, ast.Name) and call.func.id == "pixel":
        if len(call.args) != 3:
          raise SyntaxError("pixel(x, y, color) requiere 3 enteros.")
        arg_x, arg_y, arg_c = call.args
        if not (
            isinstance(arg_x, ast.Constant)
            and isinstance(arg_y, ast.Constant)
        ):
          raise ValueError(
              "Coordenadas x, y de pixel() deben ser enteros fijos."
          )
        dir_vram = 100000 + (arg_y.value * 700) + arg_x.value
        self._evaluar_expr_en_acc(arg_c)
        self.codigo_a.append(f"guardar {dir_vram}")

      else:
        raise NotImplementedError("Función no reconocida.")

    # 3. Bucle while: while x > 0:  o  while x != 0:
    elif isinstance(stmt, ast.While):
      if not isinstance(stmt.test, ast.Compare) or len(stmt.test.ops) != 1:
        raise SyntaxError("Usa condiciones simples como: while x > 0:")
      (op,) = stmt.test.ops
      (comparador,) = stmt.test.comparators
      if not (
          isinstance(op, (ast.Gt, ast.NotEq))
          and isinstance(comparador, ast.Constant)
          and comparador.value == 0
      ):
        raise NotImplementedError(
            "Por ahora el bucle while soporta 'while var > 0:' o 'while var !="
            " 0:'."
        )

      etq_inicio = self._nueva_etiqueta("while_inicio")
      etq_fin = self._nueva_etiqueta("while_fin")

      self.codigo_a.append(f"{etq_inicio}:")
      self._evaluar_expr_en_acc(stmt.test.left)
      self.codigo_a.append(f"si_cero {etq_fin}")

      for sub_stmt in stmt.body:
        self._compilar_sentencia(sub_stmt)

      self.codigo_a.append(f"saltar {etq_inicio}")
      self.codigo_a.append(f"{etq_fin}:")

    else:
      raise NotImplementedError(
          f"Sentencia Python no soportada: {type(stmt).__name__}"
      )

  def compilar_python_a_archivo(self, codigo_py: str, salida_a: str):
    arbol = ast.parse(codigo_py)
    for sentencia in arbol.body:
      self._compilar_sentencia(sentencia)

    lineas_finales = ["// Generado automáticamente desde Python por .py_a_.a.py"]
    for nombre, val_inicial in self.variables.items():
      lineas_finales.append(f"var {nombre} = {val_inicial}")

    lineas_finales.append("")
    lineas_finales.extend(self.codigo_a)
    lineas_finales.append("fin")

    resultado = "\n".join(lineas_finales) + "\n"
    with open(salida_a, "w", encoding="utf-8") as f:
      f.write(resultado)

    return resultado


if __name__ == "__main__":
  script_python = """
contador = 7
paso = 1

while contador > 0:
    print(contador)
    contador = contador - paso

print(0)
"""
  print("=== 1. CODIGO FUENTE PYTHON ===")
  print(script_python.strip())

  compilador = CompiladorPythonAA()
  codigo_generado_a = compilador.compilar_python_a_archivo(
      script_python, "desde_python.a"
  )

  print("\n=== 2. COMPILADO A LENGUAJE A (desde_python.a) ===")
  print(codigo_generado_a.strip())

  print("\n=== 3. EJECUTANDO EN TU HARDWARE (512 KB + CPU 19-BIT) ===")
  ram = RAM_512KB()
  ensamblador = EnsambladorA()
  ensamblador.compilar_archivo("desde_python.a", ram)

  cpu = CPU(ram)
  cpu.ejecutar_programa()
