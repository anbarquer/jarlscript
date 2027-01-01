# JarlScript

¡Jarl! ¿Te das cuen? Esto es JarlScript, el lenguaje de programación más fistro de la pradera. Es interpretado, con tipado dinámico y fuerte, y sus palabras clave son las frases de Chiquito de la Calzada, que en gloria esté. Por la gloria de mi madre, que aquí no se programa con `if` ni con `while`: aquí se programa con `cuidadin` y con `a can de mor`, ¡cobarde!

Los programas son ficheros `.jarl`, y el intérprete está escrito en Python con [Lark](https://github.com/lark-parser/lark).

## Al ataquerl: cómo se usa

Te hace falta [uv](https://docs.astral.sh/uv/) y Python 3.13 o más nuevo, pecador.

```
uv run jarl.py fichero.jarl
```

Para pasar los tests, que hay que pasarlos todos o no te digo trigo por no llamarte Rodrigo:

```
uv run pytest
```

## Un programita de ejemplo, condemorrr

```
al ataquer
fistro nombre = ¿comor?: '¿Cómo te llamas, fistro? '
te habla un hombre malo de la pradera: 'Hola, ' + nombre + ', pecador de la pradera'

fistro caballos = [7, 3, 5]
caballos[1] = 10
te habla un hombre malo de la pradera: 'Caballos que vienen de Bonanza: ' + maximo(caballos)

fistro ajare = 0
ajare++
ajare == 1

te das cuen
al ataquer
    1 / 0
hasta luego lucas
no puedor DivisionPorCerorl:
al ataquer
    te habla un hombre malo de la pradera: '¡No puedorrr dividir entre cero!'
hasta luego lucas
hasta luego lucas
```

Y esto es lo que sale, ¡jarl!:

```
¿Cómo te llamas, fistro? Lucas
Hola, Lucas, pecador de la pradera
Caballos que vienen de Bonanza: 10
jarl
¡No puedorrr dividir entre cero!
```

## Lo que ya funciona, por la gloria de mi madre

| Qué | Cómo se escribe |
|---|---|
| Principio y fin del programa y de cada bloque | `al ataquer` / `hasta luego lucas` |
| Verdadero y falso | `jarl` / `cobarde` |
| Y, o, no | `&&`, `\|\|`, `!` |
| Cuentas | `+ - * / %` y el menos de delante (`-x`) |
| Comparaciones | `== != < > <= >=` |
| Declarar una variable | `fistro x = 1` |
| Cambiar una variable | `x = 2` |
| Sumar y restar uno | `x++`, `x--` |
| Textos | `'Shurmano'`, que se juntan con `+` y se quitan con `-` |
| Conjuntos | `{1, 2, 3}`: `+` une, `*` cruza, `-` quita, `^` diferencia simétrica |
| Listas | `[1, 2, 3]`, `l[0]`, `l[0] = 5`, y se juntan con `+` |
| Escribir por pantalla | `te habla un hombre malo de la pradera: expr` |
| Leer del teclado | `¿comor?: 'pregunta'` (la pregunta es opcional) |
| Capturar errores | `te das cuen` ... `no puedor NombreDelError:` |
| Funciones de serie | `entero()`, `decimal()`, `texto()`, `booleano()`, `reemplazar()`, `longitud()`, `minimo()`, `maximo()`, `borrar()` |

Una sentencia por línea, sin punto y coma ni nada, que esto no es la autoescuela. Las palabras clave van en minúsculas y con un solo espacio entre palabra y palabra: `al  ataquer` con dos espacios es un error de sintaxis, ¡pecadorrr!

El tipado es fuerte, fuerte como los siete caballos que vienen de Bonanza: `1 + jarl` no cuela, y `1 == 'uno'` tampoco.

## Los errores, que te dejan con la pupita

Cuando algo falla, el intérprete te dice el qué y en qué línea, y te suelta un chiste de Chiquito para que no llores, diodenarl. Estos son los errores que hay:

| Error | Cuándo salta |
|---|---|
| `DivisionPorCerorl` | Divides entre cero, ¡insensato! |
| `TipoPecador` | Mezclas tipos que no se pueden mezclar, como `1 + [1]` |
| `VariableCobarde` | Usas una variable que no has declarado con `fistro` |
| `VariableRepetidorl` | Declaras dos veces la misma variable |
| `IndiceFistro` | Pides a una lista un índice que no tiene |
| `PecadorDesconocido` | Llamas a una función que no existe |

Todos se pueden capturar con `te das cuen` / `no puedor`. Un `no puedor:` sin nombre los captura todos, y tiene que ir el último.

## Lo que está por venir, hasta luego Lucas

Todavía faltan los bucles (`a güan`, `a peich`, `agromenauer` y `a can de mor`), los `cuidadin` / `no puede se`, los comentarios con `//`, las funciones con `pecador` y `quietor`, y meter código de otros ficheros. El plan entero, con toda la sintaxis, está en [`docs/draft.txt`](docs/draft.txt).

## Dónde está cada cosa

- `jarl.lark`: la gramática.
- `jarl.py`: el intérprete.
- `docs/draft.txt`: el diseño del lenguaje y la hoja de ruta.
- `docs/jokes.txt`: los chistes que salen con cada error. No lo muevas, que el intérprete lo lee al arrancar.
- `tests/`: los tests. Cada `tests/programs/x.jarl` se compara con su `x.out`, y si tiene un `x.in`, se lo da como entrada.

¡Y ahora, al ataquerl!
