import os
import tkinter as tk
from tkinter import messagebox, simpledialog


class VentanaBase(tk.Toplevel):
  """Ventana estilo Windows clásico con barra de título azul."""

  def __init__(self, master, titulo: str, ancho: int = 520, alto: int = 380):
    super().__init__(master)
    self.title(titulo)
    self.geometry(f"{ancho}x{alto}")
    self.configure(bg="#C0C0C0", bd=3, relief=tk.RAISED)

    # Barra de título estilo Windows 95/98
    barra_titulo = tk.Frame(self, bg="#000080", height=26)
    barra_titulo.pack(fill=tk.X, padx=2, pady=2)
    barra_titulo.pack_propagate(False)

    tk.Label(
        barra_titulo,
        text=f" {titulo}",
        font=("Segoe UI", 9, "bold"),
        bg="#000080",
        fg="white",
    ).pack(side=tk.LEFT)

    tk.Button(
        barra_titulo,
        text="X",
        font=("Segoe UI", 8, "bold"),
        bg="#C0C0C0",
        fg="black",
        width=3,
        bd=1,
        relief=tk.RAISED,
        command=self.destroy,
    ).pack(side=tk.RIGHT, padx=2, pady=2)

    self.contenido = tk.Frame(self, bg="#C0C0C0")
    self.contenido.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)


class VentanaTerminal(VentanaBase):
  """Consola de comandos integrada en el escritorio."""

  def __init__(self, master, ejecutar_cmd_fn):
    super().__init__(master, "Terminal webOS 2.0", ancho=600, alto=400)
    self.ejecutar_cmd_fn = ejecutar_cmd_fn

    self.salida = tk.Text(
        self.contenido,
        bg="#0C0C0C",
        fg="#00FF66",
        font=("Consolas", 10),
        insertbackground="white",
        state=tk.DISABLED,
        wrap=tk.WORD,
    )
    self.salida.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

    frame_input = tk.Frame(self.contenido, bg="#0C0C0C")
    frame_input.pack(fill=tk.X)

    tk.Label(
        frame_input,
        text="webOS> ",
        font=("Consolas", 10, "bold"),
        bg="#0C0C0C",
        fg="#00FF66",
    ).pack(side=tk.LEFT)

    self.entrada = tk.Entry(
        frame_input,
        bg="#0C0C0C",
        fg="white",
        font=("Consolas", 10),
        insertbackground="white",
        bd=0,
    )
    self.entrada.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
    self.entrada.bind("<Return>", self._enviar)
    self.entrada.focus_set()

    self.escribir("BIENVENIDO A webOS 2.0 (Quantum-Silicon Shell)\n")
    self.escribir(
        "Escribí 'help' para ver comandos (ls, run, mem, poke, clear, etc.)\n\n"
    )

  def escribir(self, texto: str):
    self.salida.configure(state=tk.NORMAL)
    self.salida.insert(tk.END, texto)
    self.salida.see(tk.END)
    self.salida.configure(state=tk.DISABLED)

  def _enviar(self, event=None):
    cmd = self.entrada.get().strip()
    self.entrada.delete(0, tk.END)
    if not cmd:
      return
    self.escribir(f"webOS> {cmd}\n")
    respuesta = self.ejecutar_cmd_fn(cmd)
    if respuesta:
      self.escribir(respuesta + "\n")


class VentanaExplorador(VentanaBase):
  """Explorador de archivos (.a) estilo Windows."""

  def __init__(self, master, abrir_ide_fn, ejecutar_a_fn):
    super().__init__(master, "Explorador de Archivos (.a)", ancho=540, alto=380)
    self.abrir_ide_fn = abrir_ide_fn
    self.ejecutar_a_fn = ejecutar_a_fn

    # Barra de herramientas superior
    toolbar = tk.Frame(self.contenido, bg="#C0C0C0")
    toolbar.pack(fill=tk.X, pady=(0, 6))

    botones = [
        ("📄 Nuevo .a", self._nuevo_archivo),
        ("📝 Editar en IDE", self._editar_seleccionado),
        ("▶️ Ejecutar en CPU", self._ejecutar_seleccionado),
        ("🗑️ Borrar", self._borrar_seleccionado),
        ("🔄 Actualizar", self._refrescar),
    ]
    for texto, cmd in botones:
      tk.Button(
          toolbar,
          text=texto,
          font=("Segoe UI", 9),
          bg="#C0C0C0",
          bd=2,
          relief=tk.RAISED,
          padx=6,
          command=cmd,
      ).pack(side=tk.LEFT, padx=2)

    # Lista de archivos
    self.lista = tk.Listbox(
        self.contenido,
        bg="white",
        fg="black",
        font=("Consolas", 11),
        selectbackground="#000080",
        selectforeground="white",
    )
    self.lista.pack(fill=tk.BOTH, expand=True)
    self.lista.bind("<Double-Button-1>", lambda e: self._editar_seleccionado())

    self._refrescar()

  def _refrescar(self):
    self.lista.delete(0, tk.END)
    archivos = sorted([f for f in os.listdir(".") if f.endswith(".a")])
    for f in archivos:
      tam = os.path.getsize(f)
      self.lista.insert(tk.END, f"{f}   ({tam} bytes)")

  def _obtener_seleccion(self) -> str | None:
    sel = self.lista.curselection()
    if not sel:
      return None
    item = self.lista.get(sel)
    return item.split("   (")

  def _nuevo_archivo(self):
    nombre = simpledialog.askstring(
        "Nuevo Programa", "Nombre del archivo (.a):", parent=self
    )
    if not nombre:
      return
    if not nombre.endswith(".a"):
      nombre += ".a"
    if not os.path.exists(nombre):
      with open(nombre, "w", encoding="utf-8") as f:
        f.write("; Programa en Lenguaje A\n")
    self._refrescar()
    self.abrir_ide_fn(nombre)

  def _editar_seleccionado(self):
    archivo = self._obtener_seleccion()
    if archivo:
      self.abrir_ide_fn(archivo)

  def _ejecutar_seleccionado(self):
    archivo = self._obtener_seleccion()
    if archivo:
      self.ejecutar_a_fn(archivo)

  def _borrar_seleccionado(self):
    archivo = self._obtener_seleccion()
    if archivo and messagebox.askyesno(
        "Confirmar", f"¿Eliminar '{archivo}'?", parent=self
    ):
      os.remove(archivo)
      self._refrescar()


class VentanaHardware(VentanaBase):
  """Monitor de estado de Quarks, RAM 512KB y CPU 19-bit."""

  def __init__(self, master, obtener_info_fn, limpiar_vram_fn):
    super().__init__(
        master, "Mi Equipo - Hardware Cuarks", ancho=460, alto=320
    )
    self.obtener_info_fn = obtener_info_fn
    self.limpiar_vram_fn = limpiar_vram_fn

    self.lbl_info = tk.Label(
        self.contenido,
        text="",
        font=("Consolas", 10),
        bg="white",
        fg="black",
        justify="left",
        anchor="nw",
        bd=2,
        relief=tk.SUNKEN,
        padx=10,
        pady=10,
    )
    self.lbl_info.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

    btn_frame = tk.Frame(self.contenido, bg="#C0C0C0")
    btn_frame.pack(fill=tk.X)

    tk.Button(
        btn_frame,
        text="🔄 Actualizar Lectura",
        font=("Segoe UI", 9, "bold"),
        bg="#C0C0C0",
        bd=2,
        relief=tk.RAISED,
        command=self._actualizar,
    ).pack(side=tk.LEFT, padx=4)

    tk.Button(
        btn_frame,
        text="🧹 Limpiar VRAM (0 Fotones)",
        font=("Segoe UI", 9),
        bg="#C0C0C0",
        bd=2,
        relief=tk.RAISED,
        command=self._limpiar,
    ).pack(side=tk.RIGHT, padx=4)

    self._actualizar()

  def _actualizar(self):
    self.lbl_info.configure(text=self.obtener_info_fn())

  def _limpiar(self):
    self.limpiar_vram_fn()
    self._actualizar()
