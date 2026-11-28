import importlib.util
import os
import subprocess
import sys
from cpu import CPU
from lenguaje_a import EnsambladorA
from memoria import RAM_512KB
import webOS
print("Abriendo: ",webOS.__file__)

def _cargar_compilador_python():
  """Carga dinámicamente el compilador Python -> Lenguaje A."""
  for nombre_archivo in ("py_a_lenguaje_a.py", ".py_a_.a.py", "pya_a.py"):
    if os.path.exists(nombre_archivo):
      spec = importlib.util.spec_from_file_location("comp_py", nombre_archivo)
      if spec and spec.loader:
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo.CompiladorPythonAA
  return None


def mostrar_banner():
  print("=" * 64)
  print("  Hola bienvenido a Cuarks la computadora simulada,")
  print("  a continuacion escriba lo que desea hacer,")
  print('  escriba "help" para ver la lista de comandos.')
  print("=" * 64)


def mostrar_ayuda():
  print("""
Comandos disponibles en Cuarks:
  webos                -> Arranca webOS 2.0 (Escritorio Windows + IDE + VRAM)
  run <archivo.a>      -> Ejecuta un programa en Lenguaje A (.a) en la CPU
  py <archivo.py>      -> Compila un script Python (.py) a .a y lo ejecuta
  ls                   -> Lista los archivos .a y .py en el disco
  info                 -> Muestra las especificaciones de hardware de Cuarks
  help                 -> Muestra esta lista de comandos
  exit                 -> Apaga la computadora simulada
""")


def mostrar_info():
  print("""
=== ESPECIFICACIONES DE HARDWARE: CUARKS PC ===
  * Capa Física     : Quarks (Up/Down), Protones, Neutrones, Electrones
  * Semiconductores : Silicio dopado N/P, Transistores NMOS y PMOS (CMOS)
  * Lógica y Cálculo: Compuertas NAND universales, MUX, ALU 8/19 bits
  * Memoria RAM     : 512 KB (524.288 Bytes / 4.194.304 Flip-Flops D)
  * Procesador      : CPU de 19 bits de direccionamiento (Fetch-Decode-Execute)
  * Monitor         : Matriz Cuántica RGB 700x600 (Emisión de Fotones)
  * Software        : Lenguaje A (.a), Compilador Python AST y webOS 2.0
""")


def main():
  mostrar_banner()

  while True:
    try:
      entrada = input("\nCuarks> ").strip()
    except (EOFError, KeyboardInterrupt):
      print("\nApagando Cuarks...")
      break

    if not entrada:
      continue

    partes = entrada.split()
    cmd = partes[0].lower()
    args = partes[1:]

    if cmd == "help":
      mostrar_ayuda()

    elif cmd == "info":
      mostrar_info()

    elif cmd == "ls":
      archivos = [f for f in os.listdir(".") if f.endswith((".a", ".py"))]
      print("Archivos disponibles:", ", ".join(sorted(archivos)))

    elif cmd in ("webos", "boot", "iniciar"):
      print("[BOOT] Cargando kernel de webOS 2.0 y entorno gráfico...")
      ruta_webos = os.path.join(os.path.dirname(__file__) or ".", "webOS.py")
      subprocess.run([sys.executable, ruta_webos])
      print("[BOOT] Sesión de webOS finalizada. De vuelta en Cuarks.")

    elif cmd == "run":
      if not args:
        print("Uso: run <archivo.a>")
        continue
      archivo_a = args[0]
      if not os.path.exists(archivo_a):
        print(f"[ERROR] No se encontró '{archivo_a}'.")
        continue
      ram = RAM_512KB()
      ensamblador = EnsambladorA()
      ensamblador.compilar_archivo(archivo_a, ram)
      cpu = CPU(ram)
      cpu.ejecutar_programa()

    elif cmd == "py":
      if not args:
        print("Uso: py <archivo.py>")
        continue
      archivo_py = args[0]
      if not os.path.exists(archivo_py):
        print(f"[ERROR] No se encontró '{archivo_py}'.")
        continue
      ClaseCompilador = _cargar_compilador_python()
      if ClaseCompilador is None:
        print("[ERROR] No se encontró el módulo compilador de Python a .a.")
        continue
      with open(archivo_py, "r", encoding="utf-8") as f:
        codigo_py = f.read()
      salida_a = archivo_py.rsplit(".", 1)[0] + "_compilado.a"
      comp = ClaseCompilador()
      comp.compilar_python_a_archivo(codigo_py, salida_a)
      print(f"[COMPILADOR] Traducido a '{salida_a}'. Ejecutando en CPU...")
      ram = RAM_512KB()
      ensamblador = EnsambladorA()
      ensamblador.compilar_archivo(salida_a, ram)
      cpu = CPU(ram)
      cpu.ejecutar_programa()

    elif cmd in ("exit", "salir"):
      print("Cortando energía a los semiconductores. ¡Hasta luego!")
      break

    else:
      print(f'Comando "{cmd}" no reconocido. Escribe "help" para ver opciones.')


if __name__ == "__main__":
  main()
