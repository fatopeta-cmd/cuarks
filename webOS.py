import os
import threading
import time
from cpu import CPU, escribir_ram
from disco import DiscoPersistente
from ide import EditorCodeA
from lenguaje_a import EnsambladorA
from memoria import RAM_512KB
from pantalla import MonitorVentana

VRAM_INICIO = 100000
ANCHO_PANTALLA = 700
ALTO_PANTALLA = 600


class WebOS:
  """Sistema Operativo corriendo sobre hardware simulado con persistencia en disco."""

  VERSION = "webOS 1.0 (Quantum-Silicon Kernel)"

  def __init__(self):
    self.ram = RAM_512KB()
    self.cpu = CPU(self.ram)
    self.ensamblador = EnsambladorA()
    self.monitor: MonitorVentana | None = None
    self.ide: EditorCodeA | None = None
    self.encendido = True

  def _sincronizar_vram(self):
    if self.monitor is None:
      return
    vram_fin = VRAM_INICIO + (ANCHO_PANTALLA * ALTO_PANTALLA)
    for dir_fisica, reg in self.ram.celdas.items():
      if VRAM_INICIO <= dir_fisica < vram_fin:
        idx_pixel = dir_fisica - VRAM_INICIO
        _, _, _, _, _, r, g, b = reg.leer()
        fila = idx_pixel // ANCHO_PANTALLA
        col = idx_pixel % ANCHO_PANTALLA
        self.monitor.buffer[fila][col] = (r, g, b)
    self.monitor.renderizar()

  def limpiar_vram(self):
    vram_fin = VRAM_INICIO + (ANCHO_PANTALLA * ALTO_PANTALLA)
    claves_vram = [
        k for k in self.ram.celdas.keys() if VRAM_INICIO <= k < vram_fin
    ]
    for k in claves_vram:
      del self.ram.celdas[k]
    for y in range(ALTO_PANTALLA):
      for x in range(ANCHO_PANTALLA):
        self.monitor.buffer[y][x] = (0, 0, 0)
    self._sincronizar_vram()

  def ejecutar_programa_a(self, ruta: str):
    if not os.path.exists(ruta):
      print(f"[KERNEL ERROR] Archivo '{ruta}' no encontrado.")
      return

    self.cpu = CPU(self.ram)
    self.ensamblador = EnsambladorA()
    self.ensamblador.compilar_archivo(ruta, self.ram)

    print(f"[KERNEL] Ejecutando proceso '{ruta}' en CPU...")
    ciclos = 0
    while not self.cpu.halted and ciclos < 500:
      self.cpu.ciclo_instruccion()
      self._sincronizar_vram()
      ciclos += 1
      time.sleep(0.05)

    if self.monitor:
      self.monitor.actualizar_estado(
          f"webOS | Proceso '{ruta}' finalizado ({ciclos} ciclos)"
      )
    print(f"[KERNEL] Proceso finalizado en {ciclos} ciclos.\n")

  def _ejecutar_desde_ide(self, ruta: str, log_fn):
    def tarea():
      log_fn(f"[KERNEL] Compilando {ruta}...")
      self.ejecutar_programa_a(ruta)
      val_dec = int("".join(map(str, self.cpu.salida_bus)), 2)
      log_fn(f"[OUT] Salida Bus: {val_dec}")
      log_fn("[OK] Ejecución finalizada.")

    threading.Thread(target=tarea, daemon=True).start()

  def _al_cerrar_sistema(self):
    archivo_activo = (
        self.ide.archivo_actual if self.ide is not None else "programa.a"
    )
    if self.ide is not None:
      self.ide.guardar_archivo()

    if self.monitor is not None:
      for y in range(ALTO_PANTALLA):
        for x in range(ANCHO_PANTALLA):
          r, g, b = self.monitor.buffer[y][x]
          if (r, g, b) != (0, 0, 0):
            dir_fisica = VRAM_INICIO + (y * ANCHO_PANTALLA) + x
            escribir_ram(self.ram, dir_fisica, list((0, 0, 0, 0, 0, r, g, b)))

    DiscoPersistente.guardar_estado(self.ram, archivo_activo)
    print(
        f"[DISCO] Estado de webOS guardado en"
        f" '{DiscoPersistente.ARCHIVO_IMAGEN}'."
    )
    self.encendido = False
    if self.monitor is not None:
      self.monitor.root.destroy()

  def _hilo_shell(self):
    time.sleep(0.4)
    print("=" * 60)
    print(f"  BIENVENIDO A {self.VERSION}")
    print("  Hardware: Quarks -> CMOS -> ALU -> RAM 512KB -> CPU 19-bit")
    print("  Escribe 'help' para ver los comandos del sistema.")
    print("=" * 60)

    while self.encendido:
      try:
        entrada = input("webOS> ").strip()
      except EOFError:
        break

      if not entrada:
        continue

      partes = entrada.split()
      cmd_raw, *args = partes
      cmd = cmd_raw.lower()

      if cmd == "help":
        print("""
Comandos disponibles en webOS:
  ls               -> Lista programas en Lenguaje A (.a) disponibles
  cat <archivo>    -> Muestra el código fuente de un archivo .a
  run <archivo>    -> Compila y ejecuta el programa .a en la CPU y Pantalla
  mem <direccion>  -> Lee los 8 Flip-Flops en una dirección (0..524287)
  clear            -> Apaga todos los píxeles de la VRAM (0 fotones)
  exit             -> Guarda el estado y apaga el sistema operativo
""")

      elif cmd == "ls":
        archivos_a = [f for f in os.listdir(".") if f.endswith(".a")]
        print("Programas (.a) en disco:", ", ".join(archivos_a) or "(ninguno)")

      elif cmd == "cat":
        if not args:
          print("Uso: cat <archivo.a>")
          continue
        (archivo,) = args
        if os.path.exists(archivo):
          with open(archivo, "r", encoding="utf-8") as f:
            print(f"--- {archivo} ---\n{f.read()}----------------")
        else:
          print(f"No existe '{archivo}'.")

      elif cmd == "run":
        if not args:
          print("Uso: run <archivo.a>")
          continue
        (archivo,) = args
        self.ejecutar_programa_a(archivo)

      elif cmd == "mem":
        if not args or not args[0].isdigit():
          print("Uso: mem <direccion_0_a_524287>")
          continue
        dir_int = int(args[0])
        if not (0 <= dir_int < RAM_512KB.CAPACIDAD_BYTES):
          print("Dirección fuera de rango (0..524287).")
          continue
        dir_bits = [int(b) for b in f"{dir_int:019b}"]
        ceros_8 = list((0, 0, 0, 0, 0, 0, 0, 0))
        val_bits = self.ram.evaluar(
            dir_bits, ceros_8, write_enable=0, reset=0, clk=0
        )
        val_dec = int("".join(map(str, val_bits)), 2)
        print(f"RAM[{dir_int:06d}] = {val_bits} (Decimal: {val_dec})")

      elif cmd == "clear":
        self.limpiar_vram()
        print("[VRAM] Pantalla limpia (0 fotones).")

      elif cmd == "exit":
        if self.monitor is not None:
          self.monitor.root.after(0, self._al_cerrar_sistema)
        break

      else:
        print(f"Comando desconocido: '{cmd}'. Escribe 'help'.")

  def iniciar(self):
    ultimo_archivo = DiscoPersistente.restaurar_estado(self.ram)

    buffer_vacio = [
        [tuple((0, 0, 0)) for _ in range(ANCHO_PANTALLA)]
        for _ in range(ALTO_PANTALLA)
    ]
    self.monitor = MonitorVentana(
        ancho=ANCHO_PANTALLA,
        alto=ALTO_PANTALLA,
        buffer_inicial=buffer_vacio,
        escala=1,
    )
    self.monitor.root.title("webOS 1.0 - Monitor Cuántico RGB")

    self.ide = EditorCodeA(self.monitor.root, self._ejecutar_desde_ide)
    if os.path.exists(ultimo_archivo):
      self.ide.cargar_archivo(ultimo_archivo)

    self._sincronizar_vram()
    self.monitor.actualizar_estado(
        f"webOS listo | Sesión restaurada ({len(self.ram.celdas)} bytes"
        " activos)",
        "#00FF88",
    )

    self.monitor.root.protocol("WM_DELETE_WINDOW", self._al_cerrar_sistema)

    hilo_terminal = threading.Thread(target=self._hilo_shell, daemon=True)
    hilo_terminal.start()

    self.monitor.iniciar()


if __name__ == "__main__":
  sistema = WebOS()
  sistema.iniciar()
