# SGOVI
Sistema de Gestión de Operaciones de Vuelo de Instrucción

## Incremento: gestión de misiones

Esta primera funcionalidad ofrece un menú interactivo de terminal para crear,
editar, consultar, actualizar el estado y eliminar misiones de entrenamiento.
Cada misión registra objetivo, fecha, hora y parámetros de entrenamiento. Los
datos se guardan en `data/misiones.json` para conservarlos entre ejecuciones,
incluida la fecha y hora de su última modificación.

La implementación sigue MVC:

- `modelo/`: entidad `Mision`, sus validaciones y el repositorio JSON.
- `vista/`: menú de terminal para gestionar las misiones.
- `controlador/`: coordinación de las acciones disponibles.
- `main.py`: inicialización y conexión de los componentes.

La creación y consulta corresponden a RF-03 y RF-05. Las misiones comienzan
en estado «Planificada» y pueden cambiar a «En curso», «Completada» o
«Cancelada». La asignación de pilotos, instructores y aeronaves se deja para
el incremento RF-04; este módulo no depende de que esas entidades estén
implementadas todavía.

## Ejecución y pruebas

Requiere Python 3.8 o superior y no necesita instalar dependencias externas.

```powershell
python main.py
python -m unittest discover -s tests
```

El menú permite listar, crear, editar, cambiar el estado y eliminar misiones.
Durante la creación o edición, escribe `:cancelar` en un campo para volver al
menú; al editar, pulsa Enter para conservar el valor actual. También puedes
escribir `:cancelar` al seleccionar una misión o un estado. Si los datos no son
válidos, puedes corregirlos y volver a intentarlo. El borrado pide confirmación
antes de guardar el cambio. Las misiones existentes sin fecha de modificación
reciben una al cargarse por primera vez con la nueva versión.
