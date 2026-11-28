import os
import tkinter as tk
from tkinter import simpledialog


class EditorCodeA:
  """Mini IDE estilo VS Code para escribir y ejecutar Lenguaje A (.a) en webOS."""

  PALABRAS_CLAVE = (
      "cargar",
      "sumar",
      "restar",
      "guardar",
      "mostrar",
      "saltar",
      "si_cero",
      "fin",
  )

  def __init__(self, contenedor_padre: tk.Widget, callback_ejecutar):
    self.callback_ejecutar = callback_ejecutar
    self.archivo_actual = "programa.a"

    self.frame = tk.Frame(contenedor_padre, bg="#1e1e1e", width=360)
    self.frame.pack(
        side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(10, 5), pady=10
    )

    barra = tk.Frame(self.frame, bg="#252526", height=36)
    barra.pack(fill=tk.X)

    self.lbl_archivo = tk.Label(
        barra,
        text=f"📄 {self.archivo_actual}",
        fg="#cccccc",
        bg="#252526",
        font=("Consolas", 10, "bold"),
    )
    self.lbl_archivo.pack(side=tk.LEFT, padx=8, pady=6)

    btn_run = tk.Button(
        barra,
        text="▶ RUN",
        bg="#2ea043",
        fg="#ffffff",
        activebackground="#3fb950",
        relief=tk.FLAT,
        font=("Consolas", 9, "bold"),
        command=self._guardar_y_ejecutar,
    )
    btn_run.pack(side=tk.RIGHT, padx=4, pady=4)

    btn_save = tk.Button(
        barra,
        text="💾",
        bg="#3c3c3c",
        fg="#ffffff",
        relief=tk.FLAT,
        font=("Consolas", 9),
        command=self.guardar_archivo,
    )
    btn_save.pack(side=tk.RIGHT, padx=2, pady=4)

    btn_nuevo = tk.Button(
        barra,
        text="+",
        bg="#3c3c3c",
        fg="#ffffff",
        relief=tk.FLAT,
        font=("Consolas", 9, "bold"),
        command=self._nuevo_archivo,
    )
    btn_nuevo.pack(side=tk.RIGHT, padx=2, pady=4)

    self.var_lista = tk.StringVar(value=self.archivo_actual)
    self.menu_archivos = tk.OptionMenu(
        self.frame,
        self.var_lista,
        self.archivo_actual,
        command=self.cargar_archivo,
    )
    self.menu_archivos.config(
        bg="#333333",
        fg="#ffffff",
        highlightthickness=0,
        relief=tk.FLAT,
        font=("Consolas", 9),
    )
    self.menu_archivos.pack(fill=tk.X, pady=(2, 2))

    self.editor = tk.Text(
        self.frame,
        width=40,
        height=30,
        bg="#1e1e1e",
        fg="#d4d4d4",
        insertbackground="#ffffff",
        selectbackground="#264f78",
        font=("Consolas", 11),
        undo=True,
        borderwidth=0,
        padx=8,
        pady=8,
    )
    self.editor.pack(fill=tk.BOTH, expand=True)

    self.editor.tag_configure(
        "keyword", foreground="#569cd6", font=("Consolas", 11, "bold")
    )
    self.editor.tag_configure(
        "var_decl", foreground="#c586c0", font=("Consolas", 11, "bold")
    )
    self.editor.tag_configure(
        "comment", foreground="#6a9955", font=("Consolas", 11, "italic")
    )
    self.editor.tag_configure(
        "label", foreground="#dcdcaa", font=("Consolas", 11, "bold")
    )
    self.editor.tag_configure("number", foreground="#b5cea8")

    self.editor.bind("<KeyRelease>", lambda e: self.resaltar_sintaxis())

    self.consola = tk.Text(
        self.frame,
        width=40,
        height=8,
        bg="#141414",
        fg="#00ff88",
        font=("Consolas", 9),
        state=tk.DISABLED,
        borderwidth=0,
        padx=6,
        pady=6,
    )
    self.consola.pack(fill=tk.X, pady=(4, 0))

    self.actualizar_lista_archivos()
    if os.path.exists(self.archivo_actual):
      self.cargar_archivo(self.archivo_actual)

  def escribir_consola(self, texto: str):
    self.consola.config(state=tk.NORMAL)
    self.consola.insert(tk.END, texto + "\n")
    self.consola.see(tk.END)
    self.consola.config(state=tk.DISABLED)

  def limpiar_consola(self):
    self.consola.config(state=tk.NORMAL)
    self.consola.delete("1.0", tk.END)
    self.consola.config(state=tk.DISABLED)

  def actualizar_lista_archivos(self):
    archivos = [f for f in os.listdir(".") if f.endswith(".a")]
    if not archivos:
      archivos = ["programa.a"]
    menu = self.menu_archivos["menu"]
    menu.delete(0, "end")
    for arch in archivos:
      menu.add_command(
          label=arch, command=lambda a=arch: self.cargar_archivo(a)
      )

  def cargar_archivo(self, ruta: str):
    self.archivo_actual = ruta
    self.var_lista.set(ruta)
    self.lbl_archivo.config(text=f"📄 {ruta}")
    if os.path.exists(ruta):
      with open(ruta, "r", encoding="utf-8") as f:
        contenido = f.read()
      self.editor.delete("1.0", tk.END)
      self.editor.insert("1.0", contenido)
      self.resaltar_sintaxis()

  def guardar_archivo(self):
    contenido = self.editor.get("1.0", tk.END).rstrip() + "\n"
    with open(self.archivo_actual, "w", encoding="utf-8") as f:
      f.write(contenido)
    self.actualizar_lista_archivos()
    self.escribir_consola(f"[IDE] Guardado '{self.archivo_actual}'")

  def _nuevo_archivo(self):
    nombre = simpledialog.askstring(
        "Nuevo archivo .a", "Nombre del archivo (ej: demo.a):"
    )
    if nombre:
      if not nombre.endswith(".a"):
        nombre += ".a"
      with open(nombre, "w", encoding="utf-8") as f:
        f.write(
            "// Nuevo programa en Lenguaje A\nvar x = 10\ncargar"
            " x\nmostrar\nfin\n"
        )
      self.actualizar_lista_archivos()
      self.cargar_archivo(nombre)

  def _guardar_y_ejecutar(self):
    self.guardar_archivo()
    self.limpiar_consola()
    self.callback_ejecutar(self.archivo_actual, self.escribir_consola)

  def resaltar_sintaxis(self):
    for tag in ("keyword", "var_decl", "comment", "label", "number"):
      self.editor.tag_remove(tag, "1.0", tk.END)

    lineas = self.editor.get("1.0", tk.END).splitlines()
    for idx, linea in enumerate(lineas, start=1):
      pos_com = linea.find("//")
      if pos_com != -1:
        self.editor.tag_add("comment", f"{idx}.{pos_com}", f"{idx}.end")
        linea_codigo = linea[:pos_com]
      else:
        linea_codigo = linea

      stripped = linea_codigo.strip()
      if stripped.endswith(":"):
        self.editor.tag_add("label", f"{idx}.0", f"{idx}.{len(linea_codigo)}")
        continue

      col = 0
      for palabra in linea_codigo.split(" "):
        if palabra:
          inicio = f"{idx}.{col}"
          fin = f"{idx}.{col + len(palabra)}"
          low = palabra.lower()
          if low == "var":
            self.editor.tag_add("var_decl", inicio, fin)
          elif low in self.PALABRAS_CLAVE:
            self.editor.tag_add("keyword", inicio, fin)
          elif palabra.isdigit():
            self.editor.tag_add("number", inicio, fin)
        col += len(palabra) + 1
