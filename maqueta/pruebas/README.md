# Pruebas del hardware

Programa de pruebas para la STM32F411E-DISCO que comprueba todas las funciones de la maquina antes de escribir el juego. Todas las pruebas pasan desde el 21-12-2026.

| Fichero | Que es |

| [`pruebas.md`](pruebas.md) | Procedimiento completo: polimetro sin tension, alimentacion, cableado, proyecto en CubeMX y CubeIDE, codigo, que tiene que pasar en cada prueba y diagnostico |
| [`firmware/main.c`](firmware/main.c) | Codigo final usado en las pruebas (todo el codigo propio entre `USER CODE BEGIN/END`) |
| [`capturas/`](capturas/) | Configuracion de CubeMX: pines, reloj bien y mal, aviso del ADC1 |

## Que prueba el programa

Al arrancar hace las pruebas 1 a 3 una vez y despues se queda en el bucle de la prueba 4.

| Prueba | Que hace | Resultado (21-12-2026) |

| Arranque | LED azul de la Discovery encendido; en el bucle parpadea | Bien |
| 1. Zumbador | Dos pitidos, 440 y 880 Hz | Bien |
| 2. LCD | Busca el modulo I2C de 0x20 a 0x3F y escribe SNAKE PRUEBAS y su direccion. Si no lo encuentra, LED rojo | Bien, 0x27 |
| 3. Matriz | Toda roja, verde y azul; un punto recorre los 256 LED; 4 esquinas de colores | Bien |
| 4. Joystick | X e Y en el LCD (0 a 4095); un punto de la matriz sigue a la palanca | Bien |
| 4. Seta del joystick | SW en el LCD; cambia el color del punto | Bien |
| 4. Botones | A: LED verde y nota do. B: LED naranja y nota mi | Bien |
| Interruptor | OFF corta la fuente; con USB la Discovery sigue encendida | Bien |
| Consumo | Toda la matriz en blanco | Unos 1,5 A |
| Tiempo | Unos 5 minutos encendido | Nada se calienta ni se quema |

Prueba de las esquinas, mirando la pantalla de frente: rojo arriba a la izquierda, verde arriba a la derecha, azul abajo a la izquierda, blanco abajo a la derecha.

## Configuracion usada

| Funcion | Pin | Periferico |

| DIN de la matriz | PE9 | TIM1_CH1 + DMA (PSC 0, ARR 119: 1,25 us por bit a 96 MHz) |
| Zumbador | PB0 | TIM3_CH3 PWM (PSC 95: cuenta a 1 MHz) |
| Joystick VRx / VRy | PA1 / PA2 | ADC1 IN1 / IN2, 12 bits, 84 ciclos |
| Seta del joystick | PC1 | Entrada con pull-up |
| Botones A / B | PD0 / PD1 | Entrada con pull-up |
| LCD SCL / SDA | PA8 / PC9 | I2C3, 100 kHz |
| LED | PD12 verde, PD13 naranja, PD14 rojo, PD15 azul | Salidas |

## Errores resueltos en la configuracion y el codigo

| # | Problema | Causa | Solucion |

| 1 | No se encuentra la configuracion de pines en CubeIDE | Desde CubeIDE 2.0, CubeMX va aparte | Configurar en STM32CubeMX e importar el proyecto en CubeIDE |
| 2 | Cuadros en rojo en el reloj ([captura](capturas/cubemx_reloj_mal_M16.png)) | PLL con /M 16 y xN 192 | /M 4, xN 96, /P 2, APB1 y APB2 /2 ([captura](capturas/cubemx_reloj_bien_96MHz.png)) |
| 3 | En los parametros de TIM1 no aparece el PWM del canal 1, y choque con el I2C | El canal se activa en el modo de TIM1 (Channel1 = PWM Generation CH1), no en los parametros; y TIM1_CH1 sale por defecto en PA8, que es el SCL del LCD | Clic en PE9 > TIM1_CH1 antes de activar I2C3, y despues Channel1 = PWM Generation CH1 |
| 4 | Aviso amarillo en ADC1 ([captura](capturas/cubemx_aviso_adc1.png)) | PB0 (zumbador) es tambien ADC1_IN8 | Inofensivo: el ADC solo usa IN1 e IN2 |
| 5 | Errores de compilacion al pegar el codigo | Marcas `USER CODE` repetidas y llaves de mas o de menos | Se entrega `main.c` completo; el codigo propio solo entre `USER CODE BEGIN/END` |
| 6 | Botones con lecturas al azar | PD0 y PD1 sin pull-up en CubeMX | Pull-up en PD0, PD1 y PC1 |
| 7 | LED rojo: no encuentra el LCD | Cableado del LCD | Resuelto en el cableado; el programa busca la direccion solo (salio 0x27) |
| 8 | La matriz no se veia y PE9 daba 0 V | Con el polimetro, la trama de la matriz es tan corta que la media es casi 0 | Opcion `PRUEBA_PE9 1`: PWM fijo al 50 % por PE9 para medir (1,6 V en PE9, 2,5 V en DIN). Con esa opcion el programa no hace nada mas, a proposito |
| 9 | Consumo de la matriz | 256 LED en blanco al maximo serian unos 15 A | `LIMITE 38`: ningun LED pasa del 15 %, aplicado dentro de `ws_enviar()` para que no se pueda saltar |
| 10 | Las esquinas salian en otro sitio | La matriz va en zigzag por columnas, no por filas | `xy()` por columnas: `(x & 1) ? x*16 + 15 - y : x*16 + y` |
| 11 | El eje vertical del joystick va al reves | Orientacion del HW-504 en su torre | `joy_x = 4095 - lectura` |


## Como funciona el codigo

| Parte | Como funciona | Por que |
| --- | --- | --- |
| `ws_enviar()` | Convierte cada LED en 24 valores de PWM (T0 = 38, T1 = 77 de 120) y los manda por DMA a TIM1; termina con 60 periodos a 0 | El WS2812B codifica cada bit por la duracion del pulso alto (0,4 us = 0, 0,8 us = 1) a 800 kHz; el DMA lo hace sin cargar la CPU; los 75 us en bajo hacen que la matriz aplique los colores |
| Orden GRB | Verde, rojo, azul | Es el orden que espera el WS2812B |
| `LIMITE` | Escala cada canal a como mucho 38 de 255 | Limite de corriente (punto 9) |
| `xy()` | Coordenadas x a la derecha, y hacia abajo, a indice de LED | Punto 10 |
| `zumb_tono()` | ARR = 1.000.000 / f; CCR al 50 % | La frecuencia del PWM es la nota; 50 % da el volumen maximo |
| `adc_leer()` | Cambia de canal y hace una conversion cada vez | Con dos canales y sin DMA es lo mas sencillo |
| LCD | PCF8574 en modo 4 bits (P0 RS, P2 EN, P3 luz, P4-P7 datos) | Funciona con modulos en 0x27 y en 0x3F sin cambiar nada |
| Variables `volatile` | `joy_x`, `joy_y`, `joy_sw`, `bot_a`, `bot_b` | Para verlas en Live Expressions del depurador |

## Uso seguro con el PC

Se puede programar por USB y despues alimentar desde la fuente, o tener las dos cosas a la vez: D2 impide que la fuente meta corriente al USB del PC. Encender la fuente con el interruptor despues de enchufar el USB.
