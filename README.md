# ⚛️ Cuarks — Una computadora simulada desde cero

> **READ MEEEE!**  
> Hola, soy **Fausto** y hice esto porque andaba aburrido... pero vamos a lo importante.

**Cuarks** es una simulación completa de una computadora construida capa por capa: arrancando desde partículas subatómicas (quarks *up* y *down*), pasando por átomos de silicio dopado, transistores, compuertas lógicas, una ALU y una CPU, hasta llegar a su propio sistema operativo y lenguaje de programación.

---

## 🚀 ¿Qué se puede hacer?
* Escribir y ejecutar programas personalizados en **`.a`** (un lenguaje de programación propio creado para esta arquitectura).
* Transpilar código de **Python a Lenguaje `.a`** (o programar directamente en Python usando los componentes del hardware virtual).
* Usar el entorno de desarrollo integrado (**IDE**) y el sistema operativo **webOS** corriendo sobre hardware simulado.

---

## 🧱 Arquitectura del Proyecto (¿Qué hace cada cosa?)

### 1. Física Cuántica y Química (La materia prima)
* `cuarks.py`: Tiene el funcionamiento de los quarks, partículas subatómicas que juntas (respetando la carga de color) forman a los protones y neutrones, además de los electrones.
* `base.py`: Tiene la clase base de los átomos, posteriormente usada para construir los elementos semiconductores.
* `boro.py`, `fosforo.py` y `silicio.py`: Tienen el funcionamiento personalizado de cada átomo (silicio como base y boro/fósforo como dopantes).
* `red_cristalina.py` y `semiconductor.py`: Forman el cristal y la unión P-N.

### 2. Electrónica y Hardware (Los circuitos)
* `transistor.py`: Tiene los transistores de tipo P y tipo N (MOSFET) para armar compuertas lógicas.
* `compuertas.py`: Tiene las compuertas `AND`, `OR`, `XOR`, `NAND` y `NOT` para construir una ALU simple.
* `alu.py`: Tiene los *Half Adder*, *Full Adder*, *Full Subtractor*, *SubtractorCell*, multiplicador binario, divisor binario y el multiplexor *(no sé por qué está acá, pero funciona)*.
* `cpu.py`: Une todos los componentes anteriores para hacer una CPU simple.
* `memoria.py`, `disco.py` y `pantalla.py`: Periféricos y almacenamiento virtual del sistema.
* `main.py`: Es la **placa madre** que conecta todo el hardware y arranca la máquina.

### 3. Software, Compiladores y Extras
* `webOS.py` y `ui.py`: El sistema operativo con interfaz gráfica corriendo sobre la computadora simulada.
* `lenguaje_a.py` y `py_a_lenguaje_a.py`: El intérprete del lenguaje `.a` y su transpilador desde Python.
* `ide.py`: Entorno de desarrollo para escribir y probar código.
* `incomputable.py`: Módulo matemático extremo con la jerarquía de números gigantes hasta **YaN** (*Yes a Number*).
* `install.ps1` y `cuarkz.bat`: Scripts de instalación y ejecución rápida.

---

## ▶️ Cómo ejecutarlo
1. Cloná el repositorio:
   ```bash
   git clone https://github.com
   cd cuarks
   ```
2. Arrancá la placa madre:
   ```bash
      python main.py
   ```

## POSTDATA
No soy malo ni pienso conquistar el mundo con patos-caballos como si hizo Sir Isaac Newton
foto de el:
![FOTO DE Sir Isaac Newton](donald_trump.jpg)
