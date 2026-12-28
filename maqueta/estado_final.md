# Snake arcade: apartado de maqueta física

Resume todo el trabajo del apartado físico. En el repositorio: planos de piezas en `impresion/`, placa y esquema en `placa/`, pruebas y codigo en `test/`, scripts de Fusion en `cad/`. 
Estado: todo el hardware funciona.

## 1. Contexto y datos clave

### Que es

Mini arcade de Snake de SED Grupo 23 (UPM ETSIDI, defensa en enero de 2027). STM32F411E-DISCO con matriz LED 16x16, LCD 16x2, joystick, 2 botones y zumbador, dentro de una carcasa impresa en PLA. Repo del Snake: `JaimeLadero-etsidi/Serpiente_SEDienta` (desde el 17-12-2026).

### Material

| Ref. | Componente | Nota |
| MCU | STM32F411E-DISCO (STM32F411VET6) | En CubeMX: STM32F411VETx |
| Matriz | WS2812B 16x16 flexible | 8 cables: par central rojo/blanco, conector DIN (rojo, blanco, verde) |
| LCD | 1602 con modulo I2C PCF8574 | Direccion I2C **0x27** (0x4E en HAL) |
| Joystick | HW-504, PCB 33 x 31, agujeros 27 x 20 | Alimentado a 3V |
| Botones | 2 tactiles 6x6 con boton impreso (rojo y amarillo) | Patas en diagonal |
| Zumbador | KY-006 pasivo | Pin del medio sin conectar |
| U1 | 74HCT125 | Paso de nivel 3,3 V a 5 V para DIN |
| Q1 / R2 / D1 | 2N2222 / 10k / 1N4148 | Driver del zumbador. R2 de 1k si se quiere mas volumen |
| R1 | 220 ohm | Serie en DIN |
| C1, C1b | 470 uF 50 V | Deposito de la matriz |
| C2 | 100 nF (104) | Desacoplo de U1 |
| D2 | 1N5819 | 5V a la Discovery; permite USB y fuente a la vez |
| Alimentacion | Fuente 5 V 4 A, interruptor KCD1 | max. pruebas 1.6 A|
| Placa | Perforada 7 x 9 cm (28 columnas x filas A-X) | |

### Pines de la Discovery (confirmados en el .ioc)

| Funcion | Pin | Periferico |
| DIN matriz | PE9 | TIM1_CH1 + DMA |
| Zumbador | PB0 | TIM3_CH3 PWM |
| Joystick VRx / VRy | PA1 / PA2 | ADC1_IN1 / ADC1_IN2 |
| Joystick SW | PC1 | GPIO entrada, pull-up |
| Boton A / B | PD0 / PD1 | GPIO entrada, pull-up |
| LCD SCL / SDA | PA8 / PC9 | I2C3, 100 kHz (pines tolerantes a 5 V) |
| LED de prueba | PD12 verde, PD13 naranja, PD14 rojo, PD15 azul | GPIO salida |

### Reloj y timers

| Ajuste | Valor |
| HSE | 8 MHz, PLL /M 4, xN 96, /P 2 |
| SYSCLK / HCLK | 96 MHz |
| APB1 / APB1 timers | 48 / 96 MHz |
| APB2 / APB2 timers | 48 / 96 MHz (APB2 /2) |
| TIM1 (matriz) | Prescaler 0, Period 119 (1,25 us por bit), preload Enable |
| TIM1 DMA | TIM1_CH1, Memory To Peripheral, Normal, Half Word / Half Word |
| TIM3 (zumbador) | Prescaler 95 (cuenta a 1 MHz), Period segun la nota |
| ADC1 | 12 bits, una conversion, 84 ciclos |

### Herramientas

STM32CubeIDE 2.2.0 con STM32CubeMX aparte (desde CubeIDE 2.0 la configuracion de pines ya no esta dentro del IDE), FW_F4 V1.28.3 (no migrar). CAD en Fusion 360 con scripts Python. Impresion en Bambu A1, eSUN PLA Basic negro.

## 2. Planos finales

| Fichero | Que es | Estado |
| --- | --- | --- |
| `planos_snake.pdf` | Planos normalizados de las piezas impresas: SNK-00 conjunto y lista de piezas, SNK-01 cuerpo, SNK-02 tapa, SNK-03 marco, SNK-04 torre del joystick, SNK-05 torre de pulsador, SNK-06 boton, SNK-07 pinza | Final (revisados el 26-12-2026) |
| `esquema_snake_v2.pdf` | Esquema electrico completo, blanco y negro | Final |
| `placa_snake_dibujo.pdf` | Placa perforada tal como esta soldada: vista por detras (cables) y por arriba (componentes), a partir del dibujo de Ian | Final, con la nota de las letras del apartado 3 |
| `SnakeSED.py` | Modelo completo de la carcasa v2 en Fusion | Impreso |
| `SnakeSED_piezas.py` | Marco de la matriz, tapa, pinzas, botones y torres de joystick y botones (v2) | Impreso |
| `montaje.md` | Tornilleria y orden de montaje | Final (v3, 26-12-2026) |


## 3. Pruebas

### Procedimiento

`pruebas.md` (version 3, igual al `main.c` final) tiene el paso a paso completo:
Fase 0: continuidad por patas de componente, sin tension.
Fase 1: alimentacion e interruptor.
Fase 2: tabla de todos los cables.
Fase 3: proyecto en CubeMX y CubeIDE.
Fase 4: codigo de pruebas.
Fase 5: que tiene que pasar en cada prueba.
Fase 6: diagnostico con el programa en marcha.

### Resultados (a 21-12-2026)

| Funcion | Estado |
| --- | --- |
| Alimentacion e interruptor | Funciona |
| LCD | Funciona, direccion I2C 0x27 |
| Botones A y B | Funcionan (tras activar la pull-up) |
| Joystick | Funciona. El eje X (VRx, PA1) va al reves: se invierte por software (`4095 - lectura`) |
| Zumbador | Funciona (suena flojo con R2 de 10k, normal) |
| Matriz | Funciona, limitada al 15 % |
| Prueba de tiempo | Unos 5 minutos encendido: nada se calienta en exceso ni se quema |
| Consumo | Unos **1,5 A** con toda la matriz en blanco (al 15 %), dentro de la fuente de 4 A |

### Orientacion de la matriz (prueba de esquinas, 21-12-2026)

Con la funcion `xy()` original (zigzag por filas) salio: rojo (0, 0) arriba a la izquierda, verde (15, 0) abajo a la izquierda y azul (0, 15) arriba a la derecha. Es decir, la matriz va en **zigzag por columnas**: el LED 0 esta arriba a la izquierda, las columnas pares bajan y las impares suben. La funcion corregida, con x hacia la derecha e y hacia abajo, con ella, la prueba de esquinas debe dar rojo arriba a la izquierda, verde arriba a la derecha, azul abajo a la izquierda y blanco abajo a la derecha.

### Joystick en el montaje final

| Eje en pantalla | Lectura |
| --- | --- |
| Horizontal (x, hacia la derecha) | VRy, PA2, tal cual |
| Vertical (y, hacia abajo) | VRx, PA1, invertido: `4095 - lectura` |

## 4. Resumen del desarrollo y problemas encontrados

### Diseno y compras

1. Eleccion de materiales e inventario. Se decide fuente externa de 5 V 4 A, masa comun y paso de nivel para DIN con 74HCT125.
2. Llegada de la matriz con 5 cables: se identifican el par central de alimentacion y el conector de entrada (DIN).
3. Alimentar la Discovery desde la fuente con el USB puesto podia meter corriente al PC: se anade D2 (1N5819) en serie con su pin 5V.

### Carcasa (Fusion 360 e impresion)

1. Modelo completo por script, con comprobacion de interferencias en Fusion.
2. El zumbador chocaba con la Discovery: se sube por encima del primer tornillo del cuerpo.
3. Piezas por imprimir: marco de la matriz, tapa trasera, pinzas de la Discovery y botones.
4. Los agujeros del joystick (27 x 20) no coincidian con las torretas impresas (26,5 x 20,5).
5. Las torretas colgadas de la consola (joystick y botones) fallaron al imprimir: se sustituyen por torres que bajan hasta el suelo y se pegan, con las columnas en los agujeros reales del joystick (eso resuelve tambien el punto anterior).

### Placa perforada

1. El primer diseno era para una placa de 34 x 26 agujeros; **la placa real es de 7 x 9 (28 x 24)**: se rehace el diseno respetando lo que ya estaba colocado.
2. Los condensadores del kit (470 uF 50 V) son mas grandes: se separan para que quepan.
3. La placa se monto distinta al diseno; se dibuja la placa real, que queda como referencia final.

### Firmware y pruebas

1. CubeIDE 2.x ya no trae CubeMX dentro: el proyecto se configura en CubeMX y se importa.
2. Reloj mal configurado (/M 16, cuadros en rojo): se corrige a /M 4, xN 96, /P 2.
3. TIM1_CH1 sale por defecto en PA8, que choca con el I2C del LCD: hay que ponerlo a mano en PE9.
4. El aviso de ADC1 por PB0 (IN8) es inofensivo.
5. Botones con lecturas al azar: faltaba la pull-up de PD0 y PD1 en CubeMX.
6. LCD sin respuesta: se resolvio en el cableado.
7. Zumbador mudo: el emisor de Q1 estaba en +5V y la base no recibia la senal de R2. La continuidad enganaba por los condensadores; se detecto midiendo la tension de cada pata de Q1.
8. Matriz sin datos, primera causa: la pata 14 del 74HCT125 no estaba conectada a +5V (1400 ohm en vez de 0).
9. La pata 3 del chip daba 0,2 V: se reviso orientacion y soldaduras; despues la senal ya llega bien.
10. La matriz solo encendia el primer LED en verde: con una prueba de PWM fijo al 50 % se comprobo que la senal llegaba bien hasta la matriz (PE9 1,6 V, DIN 2,5 V). La solucion fue afinar el diseno de la placa perforada (dibujo a limpio, cables solo en horizontal y vertical, vistas por detras y por arriba) para que la fabricacion quedara clara, y rehacer todo el montaje siguiendolo. Con eso la matriz funciona.
11. Se anade el limite de brillo del 15 % en el firmware.
12. La matriz va en zigzag por columnas y no por filas: se corrige `xy()`.
13. El eje X del joystick va al reves: se invierte por software.
14. Prueba de tiempo de unos 5 minutos sin problemas; consumo medido de 1,5 A con la matriz en blanco.
