# Snake arcade: montaje y tornilleria

## 1. Componentes y donde van

| Ref. | Componente | Donde va |
| MCU | STM32F411E-DISCO | Suelo, 4 torretas en las esquinas + 4 pinzas impresas (SNK-07) |
| MAT | Matriz WS2812B 16x16 flexible (160 x 160) | Pantalla inclinada, pegada al anillo del marco (SNK-03) |
| LCD | LCD 1602 + modulo I2C PCF8574 | Frontal, 4 torretas |
| JOY | Joystick HW-504 (PCB 31 x 33) | Torre impresa (SNK-04) pegada al suelo, bajo la consola |
| P1, P2 | Pulsador tactil 6x6 + boton impreso (SNK-06) | Torre impresa (SNK-05) pegada al suelo, una por pulsador |
| BUZ | Zumbador pasivo KY-006 | Lateral izquierdo, detras de la rejilla de 9 agujeros |
| PLACA | Placa perforada 7 x 9 cm | Suelo, 4 torretas de 13 mm |
| JACK | Jack de panel DC | Tapa trasera (SNK-02), agujero de 8 mm |
| SW | Interruptor basculante KCD1 | Tapa trasera, corte de 13 x 19,5 |
| FUENTE | Fuente 5 V 4 A | Fuera, al jack |

## 2. Orden de montaje

1. Cortar a ras de la consola lo que quede de las torretas colgadas del joystick y los pulsadores (fallaron al imprimir; ver [`../impresion/README.md`](../impresion/README.md)) y lijar.
2. LCD al frontal con 4 M3x8.
3. Zumbador al saliente del lateral izquierdo con 1 M3x10.
4. Placa perforada a sus 4 torretas con M3x16.
5. Discovery sobre sus 4 torretas, con una pinza en cada esquina y M3x16. El USB del ST-LINK queda hacia la ventana de la tapa.
6. Joystick: atornillarlo a su torre fuera de la caja (4 M3x10), quitar el capuchon, meter el conjunto por detras inclinado, pasar la palanca por el agujero de la consola y enderezarlo hasta que la base toque el suelo. Marcar la posicion, poner pegamento y volver a colocarlo.
7. Pulsadores: poner el pulsador sobre su torreta impresa desde abajo en su agujero (se tendra que abrir los agujeros con calor hasta dejar espacio suficiente, las tolerancias varian segun fabricante de pusador), deslizar la torre con el tactil hasta que quede debajo y pegar la base.
8. Matriz pegada al anillo del marco con cinta de doble cara, cables por la abertura central. Marco a las torretas de la pantalla con 4 M3x16.
9. Cableado segun [`../placa/README.md`](../placa/README.md) y pruebas de [`../test/pruebas.md`](../test/pruebas.md) antes de cerrar.
10. Jack y KCD1 en la tapa; tapa al cuerpo con 6 M3x16.

## 3. Tornilleria

Todos los tornillos son M3 autorroscantes en PLA: agujero guia de 2,5 en las torretas y paso libre de 3,4 en las piezas que se atornillan.

Total: 18 M3x16, 4 M3x8, 5 M3x10.
