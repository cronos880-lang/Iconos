# INFORME TÉCNICO Y DE CONTINUIDAD — ICONOS

**Fecha del informe:** 22/12/2026  
**Aplicación:** Iconos (conversor de imágenes a ICO para Windows)  
**Repositorio:** https://github.com/cronos880-lang/Iconos  
**Rama de referencia:** `main`  
**Última versión aprobada por el propietario:** **V0.1.5**  
**Última Release pública verificada:** `v0.1.5` (publicada el 11/11/2026)  
**Estado:** aplicación independiente de Windows, instalada y probada inicialmente por el propietario; incorporada y comprobada por el propietario como séptima aplicación en Suite de Programas B V0.3.4.  
**Objetivo de este documento:** transmitir contexto técnico fiable a otra IA o desarrollador, sin alterar la versión oficial.

> **Publicación de V0.1.6 (01/01/2027).** El propietario aprobó publicar V0.1.6, que pasa a ser la **última versión oficial** e incluye las correcciones de los apartados 2 y 9. El instalador se compiló con `.github/workflows/instalador-windows.yml` en Windows Server 2022 y se adjuntó con `publicar-release.yml`; SHA-256 `78ae3ad107314e7fd7627e769eab7d9ef70980c3769ede0f776dde05a2268e50`. Las referencias de este informe a V0.1.5 como última versión oficial son anteriores. V0.1.5 se conserva como versión recuperable.

> **Actualización del 01/01/2027, previa a V0.1.6.** El código fuente incluye correcciones posteriores a V0.1.5 (commits `ccf2431` y `0728176`), descritas en los apartados 2 y 9. El instalador V0.1.5 es anterior y **no las contiene**.

> **Jerarquía de evidencia.** La estructura, las funciones y las configuraciones descritas a continuación proceden de una lectura del código actual de `main` en GitHub. La instalación y las pruebas de integración en Windows son confirmaciones del propietario recogidas durante el desarrollo, **no** pruebas repetidas al elaborar este informe. Las cuestiones no verificadas se identifican explícitamente.

## 1. Identidad, alcance y decisiones aprobadas

Iconos es una **aplicación independiente** de escritorio para convertir archivos PNG, JPG/JPEG y WebP en archivos ICO multirresolución. Tiene interfaz gráfica nativa con Tkinter y lógica de conversión separada de la GUI. También incluye un módulo CLI.

Decisiones funcionales aprobadas:

- Trabajar principalmente en Windows y abrir la ventana maximizada (sin ocultar los controles del sistema).
- Conversión individual y en lotes, con vista previa y selección del directorio de destino.
- Para un solo origen, permitir escoger el nombre del archivo `.ico`.
- Crear entradas ICO de **16, 24, 32, 48, 64, 128 y 256 px**; posibilidad de desmarcar tamaños desde la GUI.
- Tres modos de encuadre: **Centrar**, **Recortar** y **Estirar**.
- Dos filtros reales de remuestreo: **Lanczos** y **Bicubic**; la selección **Automático** aplica una heurística que elige uno de los dos, no un tercer algoritmo de escalado.
- Soportar imágenes con transparencia y evitar sobrescrituras involuntarias.
- Distribuir un instalador Windows independiente, con identificación estable que permita actualizarlo.
- **No incluir imágenes ni iconos de muestra.** `assets/Iconos_App.ico` es exclusivamente la identidad de la aplicación.
- Iconos permanece independiente de Suite de Programas B. La Suite actúa como lanzador y no debe incorporar el motor en su propio proceso.

La aprobación oficial de V0.1.5 y de Suite B V0.3.4 fue una decisión del propietario. No se debe declarar aprobada ninguna versión posterior por el mero hecho de compilarla, probarla o publicarla.

## 2. Estado comprobado de GitHub

Comprobación de 22/12/2026:

- Repositorio público: `cronos880-lang/Iconos`.
- Rama por defecto: `main`.
- La etiqueta `v0.1.5` apunta a `82dacc8ec4394a098bbb9c4e15de21d90a8d7e98`, que era el HEAD de `main` al redactar el informe.
- **Desde el 01/01/2027 el código fuente ya no es idéntico a la etiqueta**: se añadieron este informe, la corrección de textos (`ccf2431`) y las correcciones de conversión (`0728176`). Para reproducir la versión oficial, usar la etiqueta.
- Release pública: https://github.com/cronos880-lang/Iconos/releases/tag/v0.1.5
- Instalador adjunto: `Iconos_Setup_V0.1.5.exe`, **13.876.584 bytes**.
- Descarga oficial: https://github.com/cronos880-lang/Iconos/releases/download/v0.1.5/Iconos_Setup_V0.1.5.exe
- Icono de aplicación presente: `assets/Iconos_App.ico` (**13.405 bytes**).
- No se ha encontrado `AGENTS.md` en la raíz y el árbol completo consultado tampoco contiene otro `AGENTS.md`. Leer cualquier `AGENTS.md` nuevo antes de futuras modificaciones.

La suma SHA-256 `8c3b70a97c64947e41112bdeb86a3e43d44e62bcea806b06504ad4066d607ead` consta en `RELEASE_NOTES_v0.1.5.md`; **no se recalculó el binario** durante la elaboración de este informe. El 01/01/2027 se comprobó que coincide con la suma que GitHub publica para el archivo adjunto de la Release. Confirmarla nuevamente al descargar el instalador antes de un análisis de integridad.

## 3. Estructura del repositorio

```text
Iconos/
├── README.md
├── RELEASE_NOTES_v0.1.5.md
├── requirements.txt
├── .gitignore
├── INICIAR_ICONOS.bat
├── COMPILAR_EXE_WINDOWS.bat
├── COMPILAR_INSTALADOR_WINDOWS.bat
├── Iconos_Instalador.iss
├── lanzar_gui.py
├── assets/
│   ├── Iconos_App.ico
│   └── README.md
├── src/
│   └── iconos/
│       ├── __init__.py
│       ├── __main__.py
│       ├── core.py
│       ├── gui.py
│       ├── auto_filter.py
│       └── cli.py
└── tests/
    ├── test_core.py
    ├── test_auto_filter.py
    └── test_gui_states.py
```

El paquete es pequeño y no utiliza base de datos. Las imágenes de entrada y los ICO generados son archivos externos elegidos por el usuario; no son recursos que deban almacenarse en GitHub.

## 4. Arquitectura y flujo de ejecución

```text
INICIAR_ICONOS.bat / lanzar_gui.py
          │
          ▼
    iconos.gui (Tkinter)
          │
          ├── vista previa con Pillow
          ├── parámetros, rutas y nombres de salida
          ├── iconos.auto_filter (si se selecciona Automático)
          └── hilo de trabajo + cola de eventos
                         │
                         ▼
                   iconos.core
                ├── valida entrada
                ├── orienta según EXIF y convierte RGBA
                ├── encuadra, remuestrea y conserva alfa
                ├── construye ICO (directorio + imágenes)
                ├── valida estructura del ICO
                └── guarda salida sin sobrescribir por defecto

  iconos.cli ────────────────────────────► iconos.core
```

### 4.1 `src/iconos/core.py` — motor estable

API pública que conviene preservar:

- `SIZES = (16, 24, 32, 48, 64, 128, 256)`.
- `EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp'}`.
- `ConversionOptions(mode='center', sizes=SIZES, resample='lanczos')`, con `validate()`.
- `build_ico(image, options)` → bytes ICO.
- `validate_ico(raw, expected_sizes=None)` → tupla de tamaños detectados.
- `convert_file(source, destination, options, overwrite=False)` → ruta creada.
- Excepción de dominio: `ConversionError`; su subclase `DestinationExistsError` indica que el destino ya existe.

Procesamiento real: comprueba extensión y contenido decodificado con Pillow, impone un máximo de **80 millones de píxeles**, aplica orientación EXIF, trabaja en RGBA y realiza remuestreo en representación alfa premultiplicada (`RGBa`) para minimizar halos. En el ICO, tamaños **16–128** se guardan como DIB/BGRA de 32 bits con máscara AND; el tamaño **256** se guarda como PNG. El constructor escribe la cabecera y el directorio ICO con offsets, y llama al validador.

`center`: ajusta dentro de un cuadrado transparente, conservando proporciones.  
`crop`: recorta un cuadrado centrado y remuestrea.  
`stretch`: escala a cuadrado sin conservar proporciones.  

El guardado utiliza archivo temporal y escritura exclusiva cuando `overwrite=False`. El caso `overwrite=True` utiliza `os.replace`, por lo que **solo debe ofrecerse explícitamente con autorización**.

### 4.2 `src/iconos/auto_filter.py` — recomendación heurística

`recommend_filter(path)` crea una vista reducida de hasta 160 px, calcula la diferencia media con una imagen desenfocada y usa un umbral de textura **7.0**: devuelve `lanczos` o `bicubic`, con razón y puntuación. Es una heurística orientativa: **no se ha acreditado superioridad visual universal ni adaptación óptima para todo tipo de imagen**.

### 4.3 `src/iconos/gui.py` — interfaz gráfica

Clase `IconosApp(tk.Tk)`; tema oscuro y componentes Tkinter/ttk. Implementa selección múltiple, lista, vista previa, directorio y nombre destino, tamaños, encuadre, filtro y progreso. Usa un hilo `threading.Thread(..., daemon=True)` para convertir y una `queue.Queue` para comunicar progreso/resultados a Tkinter. En Windows solicita `state('zoomed')` mediante `after_idle`.

Para un solo archivo, `_destination()` utiliza un diálogo de guardado para elegir ruta y nombre; en lotes, elige directorio. La GUI, ante un destino existente, genera nombres con sufijos `_1`, `_2`, etc.; el motor impide sobrescritura por defecto.

### 4.4 `src/iconos/cli.py` — CLI

Acepta uno o varios orígenes, `--destino` obligatorio, `--modo` (`center|crop|stretch`), `--filtro` (`lanczos|bicubic`) y `--resoluciones` (lista de tamaños). **La CLI no ofrece `auto`**, opción disponible únicamente en la GUI. Se puede ejecutar en un entorno con Pillow usando `PYTHONPATH=src` y `python -m iconos.cli ...`.

## 5. Tecnologías y dependencias

- **Lenguaje:** Python 3; los scripts indican Python **3.10+** y el código usa características compatibles con esa referencia. **No se ha fijado un microversión de Python.**
- **GUI:** Tkinter/ttk de la distribución estándar de Python.
- **Procesamiento:** Pillow en `requirements.txt`: `Pillow>=11.0,<13`.
- **Empaquetado:** PyInstaller `>=6,<7` en el script de compilación (sin versión exacta fijada).
- **Instalador:** Inno Setup **6** mediante `Iconos_Instalador.iss`.
- Librerías estándar relevantes: `pathlib`, `io`, `struct`, `tempfile`, `threading`, `queue`, `tkinter`, `argparse`.

No hay dependencia de OpenCV, Godot, Rust, REA, VectorCraft ni ArtCraft en el código verificado. La conveniencia de usarlas debe evaluarse para encargos nuevos, sin integrarlas por iniciativa propia. No hay necesidad técnica identificada de incorporarlas para elaborar este informe.

**Licencia:** no hay un archivo `LICENSE` en el repositorio. Antes de reutilizar o redistribuir partes del código fuera de este proyecto, verificar derechos y autorización del propietario; las licencias de Pillow, PyInstaller e Inno Setup deben revisarse cuando corresponda.

## 6. Compilación, instalación y actualizaciones

### Ejecución desde fuentes en Windows

`INICIAR_ICONOS.bat` crea `.venv` mediante `py -3 -m venv .venv` cuando es necesario, instala Pillow y ejecuta `python -m iconos` con `PYTHONPATH` apuntando a `src`. La primera ejecución requiere Python y puede necesitar conexión a Internet para instalar la dependencia.

### Generación de instalador

`COMPILAR_INSTALADOR_WINDOWS.bat`:

1. Busca el lanzador `py` de Python.
2. Crea un entorno `.buildvenv` e instala dependencias y PyInstaller.
3. Genera `dist/Iconos/Iconos.exe` en modalidad **onedir**.
4. Invoca `ISCC.exe` de Inno Setup 6.
5. Produce `instalador/Iconos_Setup_V0.1.5.exe`, si la compilación concluye correctamente.

**No se ha reconstruido ni ejecutado el instalador al redactar este informe.** Para el instalador oficial aprobado debe utilizarse el binario adjunto a la Release pública, no una recompilación no contrastada.

### Configuración Inno Setup

`Iconos_Instalador.iss` define:

- `AppId={{6E37D27B-5AE6-4CBF-9BB8-23D8B40109D8}` (**mantener invariable** para continuidad de instalación).
- Instalación por usuario, sin privilegios elevados: `PrivilegesRequired=lowest`.
- Directorio por defecto: `{localappdata}\Programs\Iconos`.
- `UsePreviousAppDir=yes`, acceso en menú Inicio, escritorio opcional.
- Clave `HKCU\Software\Microsoft\Windows\CurrentVersion\App Paths\Iconos.exe` para localizar el ejecutable.
- Archivo de aplicación `Iconos.exe` sin empaquetar ejemplos.

El sistema de actualización se **ha preparado para instalar versiones posteriores sobre la ubicación existente**; no consta una prueba real de actualización V0.1.5 → V0.1.6 u otra versión posterior. No prometer actualización automática por Internet.

## 7. Relación con Suite de Programas B

El propietario confirmó en Windows que **Suite de Programas B V0.3.4** integra y abre Iconos V0.1.5, y que también siguen funcionando las otras seis aplicaciones. **Suite B V0.3.4** quedó aprobada como versión oficial en el historial del proyecto. La Suite sirve como lanzador gráfico; Iconos debe conservar instalación y actualizaciones independientes.

El repositorio de Iconos **no contiene el código de Suite B**, así que este informe no certifica el estado actual del repositorio ni del instalador de la Suite. Consultar el proyecto y las instrucciones específicas de la Suite antes de modificarla. No confundir con la antigua Suite CAD.

## 8. Historial y decisiones de versiones

| Versión | Contenido relevante | Estado histórico |
|---|---|---|
| V0.1.0 | Motor ICO, modos de ajuste, GUI/CLI y lotes | Primera base funcional |
| V0.1.1 | Nombre y carpeta de salida, mejoras de presentación, Salir | Evolución |
| V0.1.2 | Selección automática de filtro | Evolución |
| V0.1.3 | Ajustes de interfaz/selección y vista previa | Evolución |
| V0.1.4 | Correcciones de controles y desplazamiento; funcionamiento comunicado en Windows | Base anterior recuperable |
| **V0.1.5** | Inicio maximizado y consolidación de instalador/Release | **Última oficial aprobada** |

No se ha verificado en GitHub que todas las versiones intermedias estén etiquetadas o recuperables mediante Releases. No inventar etiquetas ni publicaciones anteriores.

## 9. Pruebas y límites de verificación

El repositorio incluye pruebas con `unittest`:

- `tests/test_core.py`: tamaños y codificación interna, decodificación con Pillow, modos de ajuste, no sobrescritura, tamaños inválidos, archivo truncado, JPEG y WebP.
- `tests/test_auto_filter.py`: recomendación con imagen suave y patrón de alto contraste.
- `tests/test_gui_states.py`: regresión de vista previa y selección al cambiar los desplegables; requiere pantalla gráfica, en caso contrario se omite.

En el desarrollo anterior se informó de **8 pruebas superadas y una gráfica omitida**, pero **no se volvieron a ejecutar al redactar este informe**. El 01/01/2027 se ejecutaron en Linux, con Python 3.12, Pillow 12.3 y pantalla virtual: **12 pruebas superadas**, incluidas las gráficas y tres nuevas. También se superaron en Windows Server 2022 al compilar V0.1.6. Las pruebas reales en Windows declaradas por el propietario fueron instalación, funcionamiento inicial, apertura desde Suite B V0.3.4 y funcionamiento de las otras seis aplicaciones. No declarar pruebas de actualización posterior, integración en otros sistemas operativos o rendimiento exhaustivo.

### Cuestiones detectadas y su estado a 01/01/2027

1. **Textos de estado desactualizados — corregido** (`ccf2431`): cabecera de la ventana, ayuda de la CLI, `README.md` y `RELEASE_NOTES_v0.1.5.md`. El instalador V0.1.5 sigue mostrando `V0.1.5 PRUEBAS`; V0.1.6 no.
2. **Nombres ocupados durante la conversión — corregido** (`0728176`): si otra aplicación crea el archivo de destino entretanto, la GUI usa el siguiente sufijo libre sin sobrescribir. Cubierto por una prueba que simula el caso.
3. **Botón «Convertir» bloqueado — detectado y corregido** (`0728176`): un error no previsto (falta de memoria o ciertos PNG/WebP dañados, que Pillow comunica con `SyntaxError`) detenía el hilo y dejaba el botón desactivado. Ahora se informa como error de esa imagen y el lote continúa.
4. **Imágenes problemáticas — revisado, no auditado:** unas 6.000 imágenes dañadas al azar y cabeceras con dimensiones extremas terminan en conversión o error controlado, sin archivos temporales abandonados. La vista previa aplica ahora el mismo límite de 80 millones de píxeles. No sustituye una auditoría de seguridad.
5. **Resoluciones y escalas — comprobado solo en Linux:** de 1366×728 a 2560×1400 y escalas del 100 al 200 %, sin controles inaccesibles ni cambios de diseño. **Pendiente en Windows** con escalado DPI real.
6. **Prueba de actualización real — superada automáticamente** en Windows Server 2022, de V0.1.5 a V0.1.6: una sola instalación registrada, misma carpeta, archivo del usuario intacto y aplicación abierta. Pendiente de confirmar en el equipo del propietario, incluida la apertura desde Suite B.
7. **Distribución y licencias — pendiente de decisión del propietario:** no hay `LICENSE` explícito; aclarar antes de conceder reutilización a terceros.

Estas observaciones **no constituyen autorización para modificar automáticamente la V0.1.5**.

## 10. Normas obligatorias para continuar con otra IA

1. **Confirmar primero** repositorio, rama, HEAD, `AGENTS.md` existentes, código real y Release más reciente. Codex podría contener avances no reflejados en conversaciones antiguas.
2. Mantener **V0.1.5 como base oficial protegida** y no sustituir el instalador publicado sin autorización.
3. Preservar todas las funcionalidades aprobadas, la interfaz y el icono identificativo; **no incorporar imágenes de muestra**.
4. No sobrescribir imágenes ni ICO del usuario. Mantener versiones recuperables, copias de seguridad y cambios localizados.
5. Para un encargo de desarrollo, investigar, programar, probar y documentar autónomamente. Una consulta no autoriza cambios.
6. **Distinguir** última versión desarrollada, publicada, probada en Windows y aprobada oficialmente. La aprobación corresponde solo al propietario.
7. **No crear una nueva etiqueta, release o ZIP por cada cambio**. Entregas solo cuando se soliciten.
8. No cambiar arquitectura ni añadir dependencias permanentes sin autorización; valorar ArtCraft, REA, Godot, Rust, Tkinter, Pillow, OpenCV, VectorCraft según utilidad y acceso real.
9. Si hay fallos, investigar, corregir y volver a probar; no afirmar resultados no ejecutados.
10. Mantener Iconos como aplicación independiente y no modificar Suite B sin un encargo específico.
11. La conexión con GitHub y cualquier entrega deben verificarse con enlaces reales; no inventar descargas.
12. Comunicar claramente archivos modificados, pruebas automáticas realizadas, pruebas reales pendientes, compatibilidad y mecanismo de recuperación.

## 11. Guía de traspaso a otra IA

**Contexto para entregar junto con este informe:**

> Trabaja en el repositorio `https://github.com/cronos880-lang/Iconos`. La última versión oficial aprobada es V0.1.5 y la Release `v0.1.5` contiene el instalador Windows probado inicialmente por el propietario. Iconos es un conversor Python/Pillow/Tkinter de PNG/JPG/WebP a ICO multirresolución con motor `src/iconos/core.py`, interfaz `gui.py`, selección automática orientativa en `auto_filter.py`, pruebas `unittest`, PyInstaller e Inno Setup. Debes respetar el motor, la GUI, los datos del usuario y las funciones aprobadas; no añadir imágenes de muestra ni modificar Suite B por defecto. Lee este informe y el código real antes de actuar. Comprueba el estado de GitHub y las instrucciones del proyecto, informa de discrepancias y distingue verificado de pendiente. No consideres aprobada una nueva versión sin confirmación expresa del propietario.

---

**Alcance de esta entrega:** documentación técnica únicamente. No cambia el motor, la interfaz, las dependencias, el instalador, la versión oficial, la etiqueta ni la Release.
