
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


class Personal:
    def __init__(self, identificador, nombre, acreditacion, rol):
        self.identificador = identificador.strip().upper()
        self.nombre = nombre.strip()
        self.acreditacion = acreditacion.strip()
        self.rol = rol.strip().lower()

        if not self.identificador:
            raise ValueError("El identificador es obligatorio.")

        if not self.nombre:
            raise ValueError("El nombre es obligatorio.")

        if not self.acreditacion:
            raise ValueError("La acreditación es obligatoria.")

        if self.rol != "piloto" and self.rol != "instructor":
            raise ValueError("El rol no es válido.")
        
    def aDiccionario(self):
        return {
            "identificador": self.identificador,
            "nombre": self.nombre,
            "acreditacion": self.acreditacion,
            "rol": self.rol
        }
            
    @classmethod
    def desdeDiccionario(cls, datos):
        return cls(
            datos["identificador"],
            datos["nombre"],
            datos["acreditacion"],
            datos["rol"]
        )
        
        
def guardarPersonal(ruta, personal):
    datos = []

    for persona in personal:
        datos.append(persona.aDiccionario())

    ruta = Path(ruta)
    temporal = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=ruta.parent,
                                delete=False) as archivo:
            temporal = Path(archivo.name)
            json.dump(datos, archivo, ensure_ascii=False, indent=4)
        temporal.replace(ruta)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
        
        
def leerPersonal(ruta):
    personal = []

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        for dato in datos:
            personal.append(Personal.desdeDiccionario(dato))

    except FileNotFoundError:
        return []

    return personal

