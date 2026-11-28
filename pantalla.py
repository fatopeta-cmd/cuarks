from dataclasses import dataclass
import tkinter as tk
from base import Atomo, ensamblar_particulas
from cuarks import Electron

# Constante de Planck * velocidad de la luz en (eV * nm)
HC_EV_NM = 1239.84


@dataclass
class Foton:
  energia_ev: float
  longitud_onda_nm: float
  color: str

  def __repr__(self) -> str:
    return (
        f"[Foton | {self.color} | {self.longitud_onda_nm:.1f} nm |"
        f" {self.energia_ev} eV]"
    )


class SemiconductorLED:
  """Modela un diodo emisor de luz con Banda de Valencia, Brecha de Banda y Banda de Conducción."""

  def __init__(
      self, nombre_material: str, atomos: list[Atomo], brecha_banda_ev: float
  ):
    self.material = nombre_material
    self.atomos = atomos
    self.brecha_banda_ev = brecha_banda_ev

    self.banda_valencia: list[Electron] = []
    for atomo in atomos:
      self.banda_valencia.extend(atomo.electrones[: atomo.valencia])

    self.banda_conduccion: list[Electron] = []

  def _determinar_color(self, nm: float) -> str:
    if 620 <= nm <= 750:
      return "ROJO"
    elif 495 <= nm <= 570:
      return "VERDE"
    elif 450 <= nm <= 495:
      return "AZUL"
    return "NO_VISIBLE"

  def aplicar_voltaje(self, bit: int) -> Foton | None:
    if bit == 1 and self.banda_valencia:
      # Excitación: Banda de Valencia -> Banda de Conducción
      electron_excitado = self.banda_valencia.pop()
      self.banda_conduccion.append(electron_excitado)

      # Recombinación: Banda de Conducción -> Banda de Valencia
      electron_relajado = self.banda_conduccion.pop()
      self.banda_valencia.append(electron_relajado)

      # Emisión de Fotón
      longitud_onda = HC_EV_NM / self.brecha_banda_ev
      color = self._determinar_color(longitud_onda)
      return Foton(
          energia_ev=self.brecha_banda_ev,
          longitud_onda_nm=longitud_onda,
          color=color,
      )
    return None


class PixelRGB:
  """Combina 3 semiconductores fabricados con átomos reales para formar 1 píxel."""

  def __init__(self):
    ga = Atomo(*ensamblar_particulas(31, 39, 31))
    as_atom = Atomo(*ensamblar_particulas(33, 42, 33))
    self.led_rojo = SemiconductorLED("AlGaAs", [ga, as_atom], 1.90)

    p = Atomo(*ensamblar_particulas(15, 16, 15))
    self.led_verde = SemiconductorLED("GaP", [ga, p], 2.26)

    n = Atomo(*ensamblar_particulas(7, 7, 7))
    self.led_azul = SemiconductorLED("GaN", [ga, n], 2.75)

  def renderizar_bits(self, r: int, g: int, b: int) -> tuple[str, list[Foton]]:
    fotones = []
    for led, bit in (
        (self.led_rojo, r),
        (self.led_verde, g),
        (self.led_azul, b),
    ):
      f = led.aplicar_voltaje(bit)
      if f is not None:
        fotones.append(f)

    # Color hexadecimal para la ventana según los fotones emitidos
    hex_r = "FF" if r == 1 else "11"
    hex_g = "FF" if g == 1 else "11"
    hex_b = "FF" if b == 1 else "11"
    color_hex = f"#{hex_r}{hex_g}{hex_b}"

    return color_hex, fotones


class MonitorVentana:
  """Ventana gráfica HD (700x600) con PhotoImage y emisores cuánticos compartidos."""

  def __init__(
      self,
      ancho: int = 700,
      alto: int = 600,
      buffer_inicial: list[list[tuple[int, int, int]]] | None = None,
      escala: int = 1,
  ):
    self.ancho = ancho
    self.alto = alto
    self.escala = escala

    # Único emisor cuántico físico compartido (evita crear 420.000 veces los átomos)
    self.emisor_cuantico = PixelRGB()

    if buffer_inicial is not None:
      self.buffer = buffer_inicial
    else:
      self.buffer = [
          [tuple((0, 0, 0)) for _ in range(ancho)] for _ in range(alto)
      ]

    self.root = tk.Tk()
    self.root.title(
        f"Monitor Cuántico RGB {ancho}x{alto} (Quarks -> Átomos -> Fotones)"
    )
    self.root.configure(bg="#0a0a0a")

    self.imagen = tk.PhotoImage(width=ancho * escala, height=alto * escala)
    self.label_pantalla = tk.Label(
        self.root, image=self.imagen, bg="#000000", borderwidth=0
    )
    self.label_pantalla.pack(padx=10, pady=(10, 5))

    self.info_label = tk.Label(
        self.root,
        text=f"Resolución: {ancho}x{alto} ({ancho * alto} píxeles) | Clic para pintar",
        fg="#00FF88",
        bg="#0a0a0a",
        font=("Consolas", 10),
    )
    self.info_label.pack(pady=(5, 10))

    self.label_pantalla.bind("<Button-1>", self._clic_pixel)
    self.label_pantalla.bind("<B1-Motion>", self._clic_pixel)
    self.renderizar()

  def _clic_pixel(self, evento):
    x = evento.x // self.escala
    y = evento.y // self.escala
    if 0 <= x < self.ancho and 0 <= y < self.alto:
      # Pinta un pincel blanco (1, 1, 1) de 3x3 píxeles al hacer clic o arrastrar
      for dy in range(-1, 2):
        for dx in range(-1, 2):
          nx, ny = x + dx, y + dy
          if 0 <= nx < self.ancho and 0 <= ny < self.alto:
            self.buffer[ny][nx] = (1, 1, 1)
      self.renderizar()

  def renderizar(self):
    # Precalculamos las 8 combinaciones RGB posibles usando el emisor cuántico real
    tabla_hex: dict[tuple[int, int, int], tuple[str, int]] = {}
    for r in (0, 1):
      for g in (0, 1):
        for b in (0, 1):
          color_hex, fotones = self.emisor_cuantico.renderizar_bits(r, g, b)
          tabla_hex[(r, g, b)] = (color_hex, len(fotones))

    total_fotones = 0
    filas_tk = []

    for y in range(self.alto):
      fila_colores = []
      for x in range(self.ancho):
        rgb = self.buffer[y][x]
        hex_c, n_fot = tabla_hex[rgb]
        total_fotones += n_fot
        fila_colores.append(hex_c)
      filas_tk.append("{" + " ".join(fila_colores) + "}")

    # Volcado masivo de los 420.000 píxeles a la ventana en una sola operación
    self.imagen.put(" ".join(filas_tk))
    self.info_label.config(
        text=(
            f"Resolución: {self.ancho}x{self.alto} | Fotones activos:"
            f" {total_fotones:,}"
        )
    )

  def programar_reloj(self, ms: int, callback):
    self.root.after(ms, callback)

  def actualizar_estado(self, mensaje: str, color: str = "#FFAA00"):
    self.info_label.config(text=mensaje, fg=color)

  def iniciar(self):
    self.root.mainloop()


if __name__ == "__main__":
  monitor = MonitorVentana(ancho=700, alto=600, escala=1)
  # Dibujamos una cruz RGB de prueba en el centro (350, 300)
  for i in range(-100, 101):
    monitor.buffer[300][350 + i] = (1, 0, 0)  # Línea horizontal roja
    monitor.buffer[300 + i][350] = (0, 1, 1)  # Línea vertical cian
  monitor.renderizar()
  monitor.iniciar()
