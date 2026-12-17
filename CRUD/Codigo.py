"""
Actividad 6 - Interfaz gráfica y archivos de texto (CRUD)
Material guía: "File Handling in Java with CRUD operations" (GeeksforGeeks)

Agenda de contactos guardada en el archivo de texto contactos.txt.
Cada línea del archivo tiene el formato:   nombre!numero
El formulario tiene cuatro botones:
  * Create: agrega un contacto nuevo (no permite nombres repetidos).
  * Read:   lee el archivo y muestra todos los contactos en la tabla.
  * Update: cambia el número de un contacto existente.
  * Delete: elimina un contacto (pide confirmación).
"""
import os
import tkinter as tk
from tkinter import ttk, messagebox

SEPARADOR = "!"


class ContactoError(Exception):
    """Errores de validación o de negocio de la agenda."""


class Contacto:
    def __init__(self, nombre, numero):
        self.nombre = nombre
        self.numero = numero

    def a_linea(self):
        return f"{self.nombre}{SEPARADOR}{self.numero}\n"

    @staticmethod
    def desde_linea(linea):
        nombre, numero = linea.rstrip("\n").split(SEPARADOR, 1)
        return Contacto(nombre, int(numero))

    @staticmethod
    def validar(nombre, numero_texto):
        nombre = nombre.strip()
        numero_texto = numero_texto.strip()
        if not nombre:
            raise ContactoError("El nombre no puede estar vacío.")
        if SEPARADOR in nombre:
            raise ContactoError(f"El nombre no puede contener el carácter '{SEPARADOR}'.")
        if not numero_texto.isdigit():
            raise ContactoError("El número debe contener solo dígitos.")
        return nombre, int(numero_texto)


class ArchivoContactos:
    """Se encarga de leer y escribir los contactos en el archivo de texto."""

    def __init__(self, ruta):
        self.ruta = ruta
        if not os.path.exists(ruta):
            open(ruta, "w", encoding="utf-8").close()  # crea el archivo vacío

    def leer_todos(self):
        contactos = []
        with open(self.ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.strip():
                    contactos.append(Contacto.desde_linea(linea))
        return contactos

    def _escribir_todos(self, contactos):
        # Se escribe en un archivo temporal y luego se reemplaza el original,
        # igual que en el material guía (archivo temporal + renombrar).
        temporal = self.ruta + ".tmp"
        with open(temporal, "w", encoding="utf-8") as archivo:
            for contacto in contactos:
                archivo.write(contacto.a_linea())
        os.replace(temporal, self.ruta)

    def buscar(self, nombre):
        for contacto in self.leer_todos():
            if contacto.nombre.lower() == nombre.lower():
                return contacto
        return None

    def crear(self, contacto):
        if self.buscar(contacto.nombre):
            raise ContactoError(f"El contacto '{contacto.nombre}' ya existe.")
        with open(self.ruta, "a", encoding="utf-8") as archivo:
            archivo.write(contacto.a_linea())

    def actualizar(self, nombre, numero_nuevo):
        contactos = self.leer_todos()
        for contacto in contactos:
            if contacto.nombre.lower() == nombre.lower():
                contacto.numero = numero_nuevo
                self._escribir_todos(contactos)
                return
        raise ContactoError(f"El contacto '{nombre}' no existe.")

    def eliminar(self, nombre):
        contactos = self.leer_todos()
        restantes = [c for c in contactos if c.nombre.lower() != nombre.lower()]
        if len(restantes) == len(contactos):
            raise ContactoError(f"El contacto '{nombre}' no existe.")
        self._escribir_todos(restantes)


class VentanaCRUD(tk.Tk):
    def __init__(self, ruta_archivo=None):
        super().__init__()
        if ruta_archivo is None:
            ruta_archivo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contactos.txt")
        self.archivo = ArchivoContactos(ruta_archivo)
        self.title("Agenda de contactos - CRUD con archivo de texto")
        self.resizable(False, False)
        self._crear_componentes()

    def _crear_componentes(self):
        marco = tk.Frame(self, padx=15, pady=15)
        marco.grid()

        form = tk.LabelFrame(marco, text="Datos del contacto", padx=10, pady=10)
        form.grid(row=0, column=0, sticky="ns")
        tk.Label(form, text="Nombre:").grid(row=0, column=0, sticky="w", pady=4)
        self.c_nombre = tk.Entry(form, width=24)
        self.c_nombre.grid(row=0, column=1, padx=(8, 0), pady=4)
        tk.Label(form, text="Número:").grid(row=1, column=0, sticky="w", pady=4)
        self.c_numero = tk.Entry(form, width=24)
        self.c_numero.grid(row=1, column=1, padx=(8, 0), pady=4)

        botones = tk.Frame(form)
        botones.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        for i, (texto, accion) in enumerate((("Create", self.crear), ("Read", self.leer),
                                             ("Update", self.actualizar), ("Delete", self.eliminar))):
            tk.Button(botones, text=texto, width=9, command=accion).grid(row=i // 2, column=i % 2, padx=4, pady=4)
        tk.Button(form, text="Limpiar campos", command=self.limpiar).grid(row=3, column=0, columnspan=2, pady=(4, 0))

        tabla_marco = tk.LabelFrame(marco, text="Contactos en contactos.txt", padx=10, pady=10)
        tabla_marco.grid(row=0, column=1, padx=(12, 0))
        self.tabla = ttk.Treeview(tabla_marco, columns=("nombre", "numero"), show="headings", height=9)
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("numero", text="Número")
        self.tabla.column("nombre", width=170)
        self.tabla.column("numero", width=130, anchor="e")
        self.tabla.grid(row=0, column=0)
        barra = ttk.Scrollbar(tabla_marco, orient="vertical", command=self.tabla.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

        self.estado = tk.Label(marco, text="Listo.", fg="blue")
        self.estado.grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))

    # ----- utilidades de la interfaz -----
    def _al_seleccionar(self, _evento=None):
        seleccion = self.tabla.selection()
        if seleccion:
            nombre, numero = self.tabla.item(seleccion[0], "values")
            self._llenar(nombre, numero)

    def _llenar(self, nombre, numero):
        self.c_nombre.delete(0, tk.END)
        self.c_nombre.insert(0, nombre)
        self.c_numero.delete(0, tk.END)
        self.c_numero.insert(0, numero)

    def limpiar(self):
        self.c_nombre.delete(0, tk.END)
        self.c_numero.delete(0, tk.END)
        self.tabla.selection_remove(self.tabla.selection())

    def _mostrar(self, contactos):
        self.tabla.delete(*self.tabla.get_children())
        for c in contactos:
            self.tabla.insert("", tk.END, values=(c.nombre, c.numero))

    # ----- operaciones CRUD -----
    def crear(self):
        try:
            nombre, numero = Contacto.validar(self.c_nombre.get(), self.c_numero.get())
            self.archivo.crear(Contacto(nombre, numero))
        except ContactoError as error:
            messagebox.showerror("Create", str(error), parent=self)
            return
        self.leer(silencioso=True)
        self.estado.config(text=f"Contacto '{nombre}' agregado.")
        messagebox.showinfo("Create", f"Contacto '{nombre}' agregado correctamente.", parent=self)
        self.limpiar()

    def leer(self, silencioso=False):
        try:
            contactos = self.archivo.leer_todos()
        except (OSError, ValueError):
            messagebox.showerror("Read", "No se pudo leer el archivo de contactos.", parent=self)
            return
        self._mostrar(contactos)
        if not silencioso:
            self.estado.config(text=f"Se leyeron {len(contactos)} contactos del archivo.")

    def actualizar(self):
        try:
            nombre, numero = Contacto.validar(self.c_nombre.get(), self.c_numero.get())
            self.archivo.actualizar(nombre, numero)
        except ContactoError as error:
            messagebox.showerror("Update", str(error), parent=self)
            return
        self.leer(silencioso=True)
        self.estado.config(text=f"Contacto '{nombre}' actualizado.")
        messagebox.showinfo("Update", f"Número de '{nombre}' actualizado a {numero}.", parent=self)

    def eliminar(self):
        nombre = self.c_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Delete", "Escriba o seleccione el contacto a eliminar.", parent=self)
            return
        if not messagebox.askyesno("Delete", f"¿Desea eliminar el contacto '{nombre}'?", parent=self):
            return
        try:
            self.archivo.eliminar(nombre)
        except ContactoError as error:
            messagebox.showerror("Delete", str(error), parent=self)
            return
        self.leer(silencioso=True)
        self.limpiar()
        self.estado.config(text=f"Contacto '{nombre}' eliminado.")


def main():
    VentanaCRUD().mainloop()


if __name__ == "__main__":
    main()
