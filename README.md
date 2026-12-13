# SGOVI

Sistema de Gestión de Operaciones de Vuelo de Instrucción. Esta aplicación de consola permite planificar misiones, asignar pilotos y aeronaves y comprobar si hay incidencias que impidan iniciar un vuelo de entrenamiento.

## Ejecución

Se recomienda Python 3.12, versión con la que se han verificado las pruebas. El proyecto utiliza la biblioteca estándar de Python y no requiere instalar paquetes adicionales.

Desde la carpeta del repositorio que contiene `main.py`, ejecuta en PowerShell

```powershell
python main.py
```

Elige una opción por su número y pulsa Intro. Con `0` vuelves al menú principal desde cualquier módulo. En el menú principal, `0` cierra la aplicación.

## Menú principal

| Opción | Módulo | Operaciones |
| --- | --- | --- |
| 1 | Aeronaves | Registrar una aeronave, listar la flota, buscar por matrícula y consultar incidencias asociadas. |
| 2 | Pilotos e instructores | Registrar personal por rol, listar registros y buscar por identificador. |
| 3 | Misiones | Crear, listar, editar y eliminar misiones, cambiar su estado y asignar o cambiar piloto y aeronave. |
| 4 | Incidencias | Registrar, buscar, listar, filtrar por estado y carácter bloqueante, asociar a una aeronave y resolver. |

## Planificación y asignación

Al crear una misión, indica el objetivo, la fecha (`AAAA-MM-DD`), la hora (`HH:MM`, en formato de 24 horas) y los parámetros de entrenamiento. La misión empieza en estado **Planificada**. También puede figurar como **En curso**, **Completada** o **Cancelada**.

En la creación y edición puedes escribir `:cancelar` para volver al menú. Al editar, pulsa Intro para conservar el valor de un campo. Si un dato no es válido, puedes corregirlo y volver a intentarlo. También puedes cancelar la selección de una misión o un estado. El borrado requiere confirmación.

En **Misiones → 6**, introduce el ID de la misión, el identificador de un piloto registrado y la matrícula de una aeronave registrada. Un instructor no puede ocupar el puesto de piloto. Para pasar a **En curso**, la misión debe tener ambos recursos asignados.

Una incidencia bloqueante pendiente impide asignar la aeronave. Si se registra y se asocia después de la asignación, el sistema vuelve a comprobarla al intentar iniciar la misión. Una incidencia pendiente no bloqueante genera un aviso y permite continuar.

## Comprobación manual con datos separados

Para probar el programa sin cambiar los datos habituales, ejecuta desde la raíz del proyecto

```powershell
New-Item -ItemType Directory -Force ..\SGOVI_pruebas
python -c "from main import main; main('../SGOVI_pruebas')"
```

La carpeta conserva los registros entre sesiones. Si algún identificador ya existe, reutiliza el registro o elige uno nuevo.

1. En **Aeronaves**, registra la matrícula `EC-01`, modelo Cessna 172, con 150 litros. En **Personal**, registra al piloto `P1` con nombre Pedro y acreditación `A1`.
2. En **Misiones**, crea un vuelo de entrenamiento y anota su ID. Usa la opción 6 para asignarle `P1` y `EC-01`.
3. En **Incidencias**, registra `B1` como bloqueante con la descripción «Fallo en el motor». Usa la opción 7 para asociarla a `EC-01`.
4. En **Misiones → 4**, intenta cambiar la misión a **En curso**. Debe aparecer un aviso y la misión debe seguir **Planificada**.
5. En **Incidencias → 6**, resuelve `B1`. Repite el cambio de estado. Si no quedan otros bloqueos, la misión pasará a **En curso**.
6. Cierra el programa y repite el comando de Python de esta sección. En **Misiones → 1**, comprueba que se conservan el estado, el piloto y la matrícula.

## Almacenamiento y estructura

El programa utiliza archivos JSON. Por defecto, las rutas parten de la carpeta de `main.py`. En el ejemplo anterior parten de `SGOVI_pruebas`.

| Datos | Archivo |
| --- | --- |
| Aeronaves y referencias a incidencias | `aeronaves.json` |
| Pilotos e instructores | `personal.json` |
| Incidencias | `incidencias.json` |
| Misiones y asignaciones | `data/misiones.json` |

Vuelve al menú principal para guardar los cambios de aeronaves, personal e incidencias. Las operaciones de misiones guardan directamente sus cambios. Al cargar misiones antiguas sin fecha de modificación, el programa añade ese dato.

El proyecto sigue el patrón Modelo-Vista-Controlador. La carpeta `modelo/` contiene las entidades y la persistencia, `vista/` gestiona la interacción por consola y `controlador/` coordina las operaciones y las validaciones. El archivo `main.py` conecta los cuatro módulos.

## Pruebas automáticas

Desde la raíz del repositorio, ejecuta los dos comandos para cubrir la batería completa

```powershell
python -m unittest discover
python -m unittest discover -s tests
```

En esta versión, el primer comando ejecuta 55 pruebas, incluidas las 13 de integración de `test_integracion.py`. El segundo ejecuta las 14 pruebas de misiones de `tests/`. Ambos deben terminar con `OK`, para un total de **69 pruebas**.
