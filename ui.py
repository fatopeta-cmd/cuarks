import time
import tkinter as tk


class EscritorioWebOS:
  """Interfaz gráfica estilo Windows para webOS (Cuarks)."""

  def __init__(self, root: tk.Tk, callbacks: dict):
    self.root = root
    self.callbacks = callbacks
    self.menu_inicio_abierto = False
    self.frame_menu_inicio = None

    self.root.title("webOS 2.0 - Quantum-Silicon Desktop")
    self.root.geometry("1024x680")
    self.root.configure(bg="#008080")  # Verde azulado clásico de Windows 95/98

    self._crear_escritorio()
    self._crear_barra_tareas()
    self._actualizar_reloj()

  def _crear_escritorio(self):
    """Área principal donde van los íconos y ventanas."""
    self.area_escritorio = tk.Frame(self.root, bg="#008080")
    self.area_escritorio.pack(fill=tk.BOTH, expand=True)

    # Cerrar menú inicio si hacés clic en el fondo
    self.area_escritorio.bind("<Button-1>", lambda e: self._cerrar_menu_inicio())

    # Lista de íconos en el escritorio (Texto, Emoji, clave del callback)
    iconos = [
        ("Mi Equipo\n(Hardware)", "💻", "sysinfo"),
        ("Editor\nCodeA", "📝", "ide"),
        ("Terminal\nwebOS", "⬛", "terminal"),
        ("Monitor\nVRAM", "🖥️", "monitor"),
        ("Archivos\n(.a)", "📁", "explorador"),
    ]

    for idx, (nombre, emoji, accion) in enumerate(iconos):
      contenedor = tk.Frame(self.area_escritorio, bg="#008080", cursor="hand2")
      contenedor.place(x=25, y=25 + (idx * 95), width=90, height=85)

      lbl_icono = tk.Label(
          contenedor,
          text=emoji,
          font=("Segoe UI Emoji", 24),
          bg="#008080",
          fg="white",
      )
      lbl_icono.pack()

      lbl_texto = tk.Label(
          contenedor,
          text=nombre,
          font=("Segoe UI", 9, "bold"),
          bg="#008080",
          fg="white",
          justify="center",
      )
      lbl_texto.pack()

      # Doble clic (o clic simple) para abrir la app
      for widget in (contenedor, lbl_icono, lbl_texto):
        widget.bind(
            "<Double-Button-1>", lambda e, act=accion: self._ejecutar(act)
        )

  def _crear_barra_tareas(self):
    """Barra inferior estilo Windows con Botón Inicio y Reloj."""
    self.barra_tareas = tk.Frame(
        self.root, bg="#C0C0C0", height=36, bd=2, relief=tk.RAISED
    )
    self.barra_tareas.pack(side=tk.BOTTOM, fill=tk.X)
    self.barra_tareas.pack_propagate(False)

    # Botón Inicio
    self.btn_inicio = tk.Button(
        self.barra_tareas,
        text="❖ Inicio",
        font=("Segoe UI", 10, "bold"),
        bg="#C0C0C0",
        fg="black",
        bd=2,
        relief=tk.RAISED,
        padx=12,
        cursor="hand2",
        command=self._toggle_menu_inicio,
    )
    self.btn_inicio.pack(side=tk.LEFT, padx=4, pady=2)

    # Separador visual
    tk.Frame(self.barra_tareas, width=2, bg="#808080").pack(
        side=tk.LEFT, fill=tk.Y, pady=4, padx=4
    )

    # Zona central para info rápida de estado
    self.lbl_estado_barra = tk.Label(
        self.barra_tareas,
        text="Kernel: Quarks -> CMOS -> CPU 19-bit | Listo",
        font=("Consolas", 9),
        bg="#C0C0C0",
        fg="#222222",
    )
    self.lbl_estado_barra.pack(side=tk.LEFT, padx=10)

    # Bandeja del sistema (Reloj a la derecha)
    bandeja = tk.Frame(self.barra_tareas, bg="#C0C0C0", bd=2, relief=tk.SUNKEN)
    bandeja.pack(side=tk.RIGHT, padx=4, pady=2, fill=tk.Y)

    self.lbl_reloj = tk.Label(
        bandeja,
        text="00:00:00",
        font=("Segoe UI", 9, "bold"),
        bg="#C0C0C0",
        fg="black",
        padx=10,
    )
    self.lbl_reloj.pack(expand=True)

  def _toggle_menu_inicio(self):
    if self.menu_inicio_abierto:
      self._cerrar_menu_inicio()
    else:
      self._abrir_menu_inicio()

  def _abrir_menu_inicio(self):
    if self.menu_inicio_abierto:
      return
    self.menu_inicio_abierto = True
    self.btn_inicio.configure(relief=tk.SUNKEN)

    self.frame_menu_inicio = tk.Frame(
        self.root, bg="#C0C0C0", bd=3, relief=tk.RAISED
    )
    self.frame_menu_inicio.place(x=4, rely=1.0, y=-38, anchor="sw", width=230)

    # Banner lateral azul estilo Windows 95/XP
    banner = tk.Frame(self.frame_menu_inicio, bg="#000080", width=28)
    banner.pack(side=tk.LEFT, fill=tk.Y)
    tk.Label(
        banner,
        text="webOS\n2.0",
        font=("Segoe UI", 9, "bold"),
        bg="#000080",
        fg="white",
    ).pack(side=tk.BOTTOM, pady=8)

    lista_opciones = tk.Frame(self.frame_menu_inicio, bg="#C0C0C0")
    lista_opciones.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    opciones = [
        ("📝 Editor CodeA", "ide"),
        ("⬛ Terminal webOS", "terminal"),
        ("🖥️ Monitor VRAM", "monitor"),
        ("📁 Explorador .a", "explorador"),
        ("💻 Estado Hardware", "sysinfo"),
        ("---", None),
        ("🔌 Guardar y Apagar", "apagar"),
    ]

    for texto, accion in opciones:
      if texto == "---":
        tk.Frame(lista_opciones, height=2, bg="#808080").pack(
            fill=tk.X, pady=4, padx=4
        )
        continue

      btn = tk.Button(
          lista_opciones,
          text=texto,
          font=("Segoe UI", 10),
          bg="#C0C0C0",
          fg="black",
          anchor="w",
          bd=0,
          padx=10,
          pady=6,
          activebackground="#000080",
          activeforeground="white",
          cursor="hand2",
          command=lambda act=accion: self._ejecutar(act),
      )
      btn.pack(fill=tk.X)

  def _cerrar_menu_inicio(self):
    if self.frame_menu_inicio is not None:
      self.frame_menu_inicio.destroy()
      self.frame_menu_inicio = None
    self.menu_inicio_abierto = False
    self.btn_inicio.configure(relief=tk.RAISED)

  def _ejecutar(self, accion: str):
    self._cerrar_menu_inicio()
    fn = self.callbacks.get(accion)
    if fn:
      fn()

  def _actualizar_reloj(self):
    self.lbl_reloj.configure(text=time.strftime("%H:%M:%S"))
    self.root.after(1000, self._actualizar_reloj)

  def set_estado(self, texto: str):
    self.lbl_estado_barra.configure(text=texto)


# Prueba rápida visual si ejecutás este archivo solo
if __name__ == "__main__":
  ventana = tk.Tk()
  app = EscritorioWebOS(
      ventana,
      callbacks={
          "terminal": lambda: print("Abriendo Terminal..."),
          "ide": lambda: print("Abriendo IDE..."),
          "monitor": lambda: print("Abriendo Monitor..."),
          "explorador": lambda: print("Abriendo Explorador..."),
          "sysinfo": lambda: print("Abriendo Info Hardware..."),
          "apagar": ventana.destroy,
      },
  )
  ventana.mainloop()
