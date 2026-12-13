# SGOVI
Sistema de Gestión de Operaciones de Vuelo de Instrucción

## Incremento: gestión de misiones

Esta primera funcionalidad ofrece una interfaz de escritorio para crear y
editar misiones de entrenamiento, consultar su estado y actualizarlo. El panel
incluye una ilustración vectorial original y tarjetas de resumen por estado.
Cada misión registra objetivo, fecha, hora y parámetros de entrenamiento. Los
datos se guardan en `data/misiones.json` para conservarlos entre ejecuciones,
incluida la fecha y hora de su última modificación.

La implementación sigue MVC:

- `modelo/`: entidad `Mision`, sus validaciones y el repositorio JSON.
- `vista/`: interfaz gráfica de escritorio con Tkinter.
- `controlador/`: coordinación de las acciones disponibles.
- `main.py`: inicialización y conexión de los componentes.

La creación y consulta corresponden a RF-03 y RF-05. Las misiones comienzan
en estado «Planificada» y pueden cambiar a «En curso», «Completada» o
«Cancelada». La asignación de pilotos, instructores y aeronaves se deja para
el incremento RF-04; este módulo no depende de que esas entidades estén
implementadas todavía.

## Ejecución y pruebas

Requiere Python 3.8 o superior con Tkinter disponible; no necesita instalar
dependencias externas.

```powershell
python main.py
python -m unittest discover -s tests
```

En la tabla, selecciona una misión y pulsa «Eliminar seleccionada» para borrarla.
La aplicación pide confirmación y guarda el cambio en el archivo de datos.

En el formulario de creación, si los datos no son válidos, el aviso de error no
cierra la ventana ni borra lo escrito. Se pueden corregir los campos y volver a
guardar, o cancelar la creación.

Para editar una misión, selecciónala en la tabla y pulsa «Editar seleccionada»
o haz doble clic en su fila. El formulario se abre con sus datos actuales; al
guardar se conservan el identificador y el estado operativo de la misión, y se
actualiza la marca de última modificación. Las misiones existentes sin esa
marca reciben una al cargarse por primera vez con la nueva versión.
