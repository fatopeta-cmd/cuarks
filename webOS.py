import os
import threading
import time
import tkinter as tk
from apps_windows import VentanaExplorador, VentanaHardware, VentanaTerminal
from cpu import CPU, escribir_ram
from disco import DiscoPersistente
from ui import EscritorioWebOS
from ide import EditorCodeA
from lenguaje_a import EnsambladorA
from memoria import RAM_512KB, ram
from pantalla import MonitorVentana


RAM = ram()
VRAM_INICIO = 100000
ANCHO_PANTALLA = 700
ALTO_PANTALLA = 600


class WebOS:
  """Sistema Operativo con entorno estilo Windows corriendo sobre hardware Cuarks."""

  VERSION = "webOS 2.0 (Quantum-Silicon Desktop)"

  def __init__(self):
    self.ram = RAM_512KB()
    self.cpu = CPU(self.ram)
    self.ensamblador = EnsambladorA()
    self.root: tk.Tk | None = None
    self.escritorio: EscritorioWebOS | None = None
    self.monitor: MonitorVentana | None = None
    self.ide: EditorCodeA | None = None
    self.terminal_activa: VentanaTerminal | None = None
    self.encendido = True
    self._lock_cpu = threading.Lock()

  def _sincronizar_vram(self):
    if self.monitor is None:
      return
    vram_fin = VRAM_INICIO + (ANCHO_PANTALLA * ALTO_PANTALLA)
    hubo_cambios = False

    for dir_fisica, reg in list(self.ram.celdas.items()):
      if VRAM_INICIO <= dir_fisica < vram_fin:
        idx_pixel = dir_fisica - VRAM_INICIO
        _, _, _, _, _, r, g, b = reg.leer()
        fila = idx_pixel // ANCHO_PANTALLA
        col = idx_pixel % ANCHO_PANTALLA
        if self.monitor.buffer[fila][col] != (r, g, b):
          self.monitor.buffer[fila][col] = (r, g, b)
          hubo_cambios = True

    if hubo_cambios and self.root is not None:
      self.root.after(0, self.monitor.renderizar)

  def limpiar_vram(self):
    vram_fin = VRAM_INICIO + (ANCHO_PANTALLA * ALTO_PANTALLA)
    claves_vram = [
        k for k in self.ram.celdas.keys() if VRAM_INICIO <= k < vram_fin
    ]
    for k in claves_vram:
      del self.ram.celdas[k]

    if self.monitor is not None:
      for y in range(ALTO_PANTALLA):
        for x in range(ANCHO_PANTALLA):
          self.monitor.buffer[y][x] = (0, 0, 0)
      if self.root is not None:
        self.root.after(0, self.monitor.renderizar)

  def _log_sistema(self, mensaje: str):
    print(mensaje)
    if self.terminal_activa is not None and self.terminal_activa.winfo_exists():
      if self.root is not None:
        self.root.after(
            0, lambda: self.terminal_activa.escribir(mensaje + "\n")
        )

  def ejecutar_programa_a(self, ruta: str, max_ciclos: int = 1000):
    if not os.path.exists(ruta):
      self._log_sistema(f"[KERNEL ERROR] Archivo '{ruta}' no encontrado.")
      return

    with self._lock_cpu:
      self.cpu = CPU(self.ram)
      self.ensamblador = EnsambladorA()
      self.ensamblador.compilar_archivo(ruta, self.ram)

      self._log_sistema(f"[KERNEL] Ejecutando proceso '{ruta}' en CPU...")
      ciclos = 0
      while not self.cpu.halted and ciclos < max_ciclos:
        self.cpu.ciclo_instruccion()
        ciclos += 1
        if ciclos % 5 == 0:
          self._sincronizar_vram()
          time.sleep(0.02)

      self._sincronizar_vram()
      val_dec = int("".join(map(str, self.cpu.salida_bus)), 2)
      msg = f"webOS | '{ruta}' finalizado ({ciclos} ciclos) | Bus: {val_dec}"

      if self.root is not None:
        if self.monitor is not None:
          self.root.after(0, lambda: self.monitor.actualizar_estado(msg))
        if self.escritorio is not None:
          self.root.after(0, lambda: self.escritorio.set_estado(msg))

      self._log_sistema(
          f"[KERNEL] Proceso finalizado en {ciclos} ciclos. Salida Bus:"
          f" {val_dec}\n"
      )

  def _ejecutar_desde_ide(self, ruta: str, log_fn):
    def tarea():
      log_fn(f"[KERNEL] Compilando {ruta}...")
      self.ejecutar_programa_a(ruta)
      val_dec = int("".join(map(str, self.cpu.salida_bus)), 2)
      log_fn(f"[OUT] Salida Bus: {val_dec}")
      log_fn("[OK] Ejecución finalizada.")

    threading.Thread(target=tarea, daemon=True).start()
  def _obtener_info_hardware(self) -> str:
    bytes_usados = len(self.ram.celdas)
    pct = (bytes_usados / RAM_512KB.CAPACIDAD_BYTES) * 100
    bus_out = int("".join(map(str, self.cpu.salida_bus)), 2)
    return (
        f"=== MONITOR DE HARDWARE CUARKS ===\n\n"
        f"Sistema:        {self.VERSION}\n"
        f"Arquitectura:   Quarks -> CMOS -> ALU -> CPU 19-bit\n"
        f"RAM Activa:     {bytes_usados} / {RAM_512KB.CAPACIDAD_BYTES} bytes"
        f" ({pct:.3f}%)\n"
        f"Dirección VRAM: 0x{VRAM_INICIO:05X} ({ANCHO_PANTALLA}x{ALTO_PANTALLA}"
        f" px)\n"
        f"Estado CPU:     {'DETENIDA (HALT)' if self.cpu.halted else 'ACTIVA'}\n"
        f"Salida Bus:     {bus_out} ({self.cpu.salida_bus})\n"
    )

  def _procesar_comando_shell(self, entrada: str) -> str:
    partes = entrada.split()
    cmd = partes.lower()
    args = partes[1:]

    if cmd == "help":
      return (
          "Comandos disponibles:\n"
          "  ls                  -> Lista programas (.a)\n"
          "  touch <archivo>     -> Crea un .a y lo abre en el IDE\n"
          "  edit <archivo>      -> Abre un .a en el IDE\n"
          "  cat <archivo>       -> Muestra el código de un .a\n"
          "  run <archivo> [max] -> Ejecuta en CPU (en segundo plano)\n"
          "  mem <dir>           -> Lee 8 Flip-Flops (0..524287)\n"
          "  poke <dir> <val>    -> Escribe valor (0..255) en RAM\n"
          "  sysinfo             -> Estado de RAM y CPU\n"
          "  clear               -> Limpia la pantalla VRAM\n"
          "  exit                -> Guarda estado y apaga"
      )

    elif cmd == "ls":
      archivos_a = [f for f in os.listdir(".") if f.endswith(".a")]
      return "Programas (.a): " + (", ".join(archivos_a) or "(ninguno)")

    elif cmd == "touch":
      if not args:
        return "Uso: touch <nombre.a>"
      archivo = args if args.endswith(".a") else f"{args}.a"
      if not os.path.exists(archivo):
        with open(archivo, "w", encoding="utf-8") as f:
          f.write("; Nuevo programa en Lenguaje A\n")
      self._abrir_ide(archivo)
      return f"[DISCO] Archivo '{archivo}' listo en el IDE."

    elif cmd == "edit":
      if not args:
        return "Uso: edit <archivo.a>"
      if os.path.exists(args):
        self._abrir_ide(args)
        return f"[IDE] Cargado '{args}'."
      return f"No existe '{args}'."

    elif cmd == "cat":
      if not args:
        return "Uso: cat <archivo.a>"
      if os.path.exists(args):
        with open(args, "r", encoding="utf-8") as f:
          return f"--- {args} ---\n{f.read()}\n----------------"
      return f"No existe '{args}'."

    elif cmd == "run":
      if not args:
        return "Uso: run <archivo.a> [max_ciclos]"
      limite = int(args) if len(args) > 1 and args.isdigit() else 1000
      threading.Thread(
          target=self.ejecutar_programa_a,
          args=(args, limite),
          daemon=True,
      ).start()
      return f"[KERNEL] Lanzando '{args}'..."

    elif cmd == "mem":
      if not args or not args.isdigit():
        return "Uso: mem <direccion_0_a_524287>"
      dir_int = int(args)
      if not (0 <= dir_int < RAM_512KB.CAPACIDAD_BYTES):
        return "Dirección fuera de rango (0..524287)."
      dir_bits = [int(b) for b in f"{dir_int:0{RAM}b}"]
      val_bits = self.ram.evaluar(
          dir_bits, * 8, write_enable=0, reset=0, clk=0
      )
      val_dec = int("".join(map(str, val_bits)), 2)
      return f"RAM[{dir_int:06d}] = {val_bits} (Decimal: {val_dec})"

    elif cmd == "poke":
      if len(args) < 2 or not (args.isdigit() and args.isdigit()):
        return "Uso: poke <direccion> <valor_0_a_255>"
      dir_int, val_int = int(args), int(args)
      if not (0 <= dir_int < RAM_512KB.CAPACIDAD_BYTES and 0 <= val_int <= 255):
        return "Valores fuera de rango."
      bits = [int(b) for b in f"{val_int:08b}"]
      escribir_ram(self.ram, dir_int, bits)
      self._sincronizar_vram()
      return f"[MEM] Escrito {val_int} en RAM[{dir_int:06d}]."

    elif cmd == "sysinfo":
      return self._obtener_info_hardware()

    elif cmd == "clear":
      self.limpiar_vram()
      return "[VRAM] Pantalla limpia (0 fotones)."

    elif cmd == "exit":
      if self.root is not None:
        self.root.after(0, self._al_cerrar_sistema)
      return "Apagando sistema..."

    return f"Comando desconocido: '{cmd}'. Escribí 'help'."

  def _abrir_terminal(self):
    if self.terminal_activa is not None and self.terminal_activa.winfo_exists():
      self.terminal_activa.lift()
      return
    self.terminal_activa = VentanaTerminal(
        self.root, self._procesar_comando_shell
    )

  def _abrir_ide(self, archivo: str | None = None):
    if self.ide is not None:
      try:
        if hasattr(self.ide, "ventana"):
          self.ide.ventana.deiconify()
          self.ide.ventana.lift()
        if archivo and os.path.exists(archivo):
          self.ide.cargar_archivo(archivo)
      except Exception:
        pass

  def _abrir_monitor(self):
    if self.monitor is not None:
      try:
        self.monitor.root.deiconify()
        self.monitor.root.lift()
      except Exception:
        pass

  def _abrir_explorador(self):
    VentanaExplorador(
        self.root,
        abrir_ide_fn=self._abrir_ide,
        ejecutar_a_fn=lambda arch: threading.Thread(
            target=self.ejecutar_programa_a, args=(arch,), daemon=True
        ).start(),
    )

  def _abrir_sysinfo(self):
    VentanaHardware(self.root, self._obtener_info_hardware, self.limpiar_vram)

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
            escribir_ram(self.ram, dir_fisica, [0, 0, 0, 0, 0, r, g, b])

    DiscoPersistente.guardar_estado(self.ram, archivo_activo)
    print(
        f"[DISCO] Estado de webOS guardado en"
        f" '{DiscoPersistente.ARCHIVO_IMAGEN}'."
    )
    self.encendido = False
    if self.root is not None:
      self.monitor.root.destroy()

  def iniciar(self):
    ultimo_archivo = DiscoPersistente.restaurar_estado(self.ram)

    # 1. MonitorVentana crea la raíz principal de Tkinter (evita el error pyimage1)
    buffer_vacio = [
        [(0, 0, 0) for _ in range(ANCHO_PANTALLA)]
        for _ in range(ALTO_PANTALLA)
    ]
    self.monitor = MonitorVentana(
        ancho=ANCHO_PANTALLA,
        alto=ALTO_PANTALLA,
        buffer_inicial=buffer_vacio,
        escala=1,
    )
    self.monitor.root.title("Monitor Cuántico RGB (VRAM)")

    # 2. El Escritorio Windows se abre como ventana principal sobre esa raíz
    self.root = tk.Toplevel(self.monitor.root)
    callbacks = {
        "terminal": self._abrir_terminal,
        "ide": self._abrir_ide,
        "monitor": self._abrir_monitor,
        "explorador": self._abrir_explorador,
        "sysinfo": self._abrir_sysinfo,
        "apagar": self._al_cerrar_sistema,
    }
    self.escritorio = EscritorioWebOS(self.root, callbacks)

    # 3. Conectamos el Editor CodeA
    self.ide = EditorCodeA(self.root, self._ejecutar_desde_ide)
    if os.path.exists(ultimo_archivo):
      self.ide.cargar_archivo(ultimo_archivo)

    self._sincronizar_vram()
    msg_inicio = (
        f"webOS 2.0 listo | {len(self.ram.celdas)} bytes restaurados en RAM"
    )
    self.monitor.actualizar_estado(msg_inicio, "#00FF88")
    self.escritorio.set_estado(msg_inicio)

    # Cierre seguro desde cualquiera de las dos ventanas
    self.root.protocol("WM_DELETE_WINDOW", self._al_cerrar_sistema)
    self.monitor.root.protocol("WM_DELETE_WINDOW", self._al_cerrar_sistema)

    self._abrir_terminal()
    self.monitor.iniciar()


if __name__ == "__main__":
  sistema = WebOS()
  sistema.iniciar()
