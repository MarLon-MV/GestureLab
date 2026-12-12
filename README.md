# GestureLab

Programa en Python que reconoce gestos de la mano con la webcam y los usa para
controlar una **mano simulada** en pantalla, con un servo virtual por dedo
(5 servos, de 0° a 180°). Todo funciona en el ordenador, sin servos reales.

## Qué hace

1. OpenCV lee la imagen de la webcam.
2. MediaPipe localiza los 21 puntos (*landmarks*) de la mano.
3. Se mide con `math` cuánto está doblado cada dedo y se mueve su servo.
4. La mano simulada en 3D (PyBullet, mostrada con pygame) copia la postura.
5. Si un gesto se mantiene estable, los servos van a una postura fija.
6. Cada gesto estable se guarda con su hora en un archivo CSV.

El reconocimiento de gestos es código propio, a partir de distancias entre los
puntos de la mano. MediaPipe solo se usa para localizar esos puntos.

## Gestos

| Gesto | Cómo se hace |
| --- | --- |
| Mano abierta | los cinco dedos extendidos |
| Puño | los dedos cerrados |
| Pinza | pulgar e índice juntos, con los otros tres dedos extendidos |

Un gesto se considera estable cuando se repite durante 5 fotogramas seguidos.

## Instalación

Probado en macOS (Apple Silicon) con Python 3.12.

```bash
git clone https://github.com/MarLon-MV/GestureLab.git
cd GestureLab
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

El modelo de MediaPipe (`modelos/hand_landmarker.task`) ya viene en el
repositorio. En macOS hay que dar permiso de cámara a la terminal o a VS Code.

En macOS, `pybullet` se compila durante la instalación. Si falla, usa:

```bash
CFLAGS="-Dfdopen=fdopen" pip install -r requirements.txt
```

## Uso

```bash
python src/main.py
```

Se abren dos ventanas: la cámara y la mano simulada. Para salir, pulsa `q` en la
ventana de la cámara o cierra la ventana de la mano. Si alguna ventana no
aparece, búscala con Cmd+Tab.

Para ver la gráfica de cuántas veces se ha usado cada gesto:

```bash
python src/grafica.py
```

## Configuración

El archivo `config.json` se puede editar sin tocar el código:

- `servos`: límites de cada servo (`angulo_min`, `angulo_max`) y calibración de
  cada dedo (`recto` y `doblado`: el ángulo medido con el dedo estirado y
  cerrado). Si un dedo simulado no llega a cerrarse del todo, baja su valor
  `doblado`.
- `gestos`: el ángulo de cada servo para cada gesto.

## Registro

Los gestos se guardan en `datos/registro.csv` con estas columnas:
`hora, gesto, pulgar, indice, corazon, anular, menique`.

## Estructura

| Archivo | Contenido |
| --- | --- |
| `src/main.py` | bucle principal: cámara, detección, servos y ventanas |
| `src/gestos.py` | clase base `Gesto` y un gesto por cada clase derivada |
| `src/estabilizador.py` | acepta un gesto solo si se repite (`deque`) |
| `src/angulos.py` | ángulo de cada dedo y calibración |
| `src/actuadores.py` | clase base `Actuador`, `ActuadorServo` y creación de los servos |
| `src/mano_3d.py` | dibujo de la mano 3D (`Mano3D`) y barras de los servos |
| `src/configuracion.py` | lectura de `config.json` |
| `src/registro.py` | escritura del CSV |
| `src/grafica.py` | gráfica con pandas y matplotlib |

## Errores habituales

El programa avisa y termina si no puede cargar `config.json`, el modelo de
MediaPipe o el modelo 3D, si a `config.json` le faltan datos de algún dedo o si
no se puede abrir la cámara. Si un gesto no tiene postura válida en
`config.json`, avisa y sigue funcionando.

## Créditos

El modelo 3D de la mano (`modelos/handbot/`) es de Devashish Harsh, del proyecto
[OpenCV-HandBot](https://github.com/DevashishHarsh/OpenCV-HandBot), con licencia
MIT (incluida en `modelos/handbot/LICENSE`).

De ese proyecto solo se usa el modelo 3D. El código que lo conecta con los
servos (`src/mano_3d.py`) es de GestureLab.
