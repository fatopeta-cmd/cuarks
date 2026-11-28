import json
import os
from cpu import escribir_ram
from memoria import RAM_512KB


class DiscoPersistente:
  """Almacenamiento no volátil (SSD virtual) para persistir RAM, VRAM y estado de webOS."""

  ARCHIVO_IMAGEN = "disco_webos.img"

  @classmethod
  def guardar_estado(
      cls, ram: RAM_512KB, archivo_ide: str = "programa.a"
  ) -> None:
    # Guardamos únicamente las direcciones de memoria que tienen datos activos
    volcado_ram = {}
    for direccion, registro in ram.celdas.items():
      volcado_ram[str(direccion)] = registro.leer()

    estado = {
        "ultimo_archivo": archivo_ide,
        "ram_celdas": volcado_ram,
    }

    with open(cls.ARCHIVO_IMAGEN, "w", encoding="utf-8") as f:
      json.dump(estado, f)

  @classmethod
  def restaurar_estado(cls, ram: RAM_512KB) -> str:
    """Restaura los Flip-Flops en RAM_512KB y devuelve el último archivo abierto."""
    if not os.path.exists(cls.ARCHIVO_IMAGEN):
      return "programa.a"

    try:
      with open(cls.ARCHIVO_IMAGEN, "r", encoding="utf-8") as f:
        estado = json.load(f)

      volcado_ram = estado.get("ram_celdas", {})
      for dir_str, bits in volcado_ram.items():
        escribir_ram(ram, int(dir_str), bits)

      return estado.get("ultimo_archivo", "programa.a")
    except (json.JSONDecodeError, OSError):
      return "programa.a"
