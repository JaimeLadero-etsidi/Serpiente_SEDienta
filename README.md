**Serpiente SEDienta**

Mini maquina arcade del Snake hecha con una STM32F411E-DISCO: matriz LED WS2812B de 16x16 como pantalla, LCD 1602 para el marcador, joystick, dos botones y zumbador, todo dentro de una carcasa impresa en 3D. Trabajo de Sistemas Electronicos Digitales (SED), Grupo 23, UPM ETSIDI, curso 2026-2027.

Estado: maqueta fisica terminada; todo el hardware probado y funcionando (21-12-2026). El firmware del juego esta en desarrollo.

CAD y carcasa

Carcasa tipo arcade de sobremesa de 200 x 190 x 228 mm, con la pantalla inclinada 25 grados. Se modelo en Fusion 360 con scripts Python parametricos y se imprimio en una Bambu Lab A1 con PLA negro, en 7 piezas: cuerpo, tapa trasera, marco de la matriz, torre del joystick, dos torres de pulsador, dos botones y cuatro pinzas para sujetar la Discovery. Todo va unido con tornillos M3 autorroscantes, salvo las torres, que van pegadas al suelo. Los planos normalizados de cada pieza estan en maqueta/cad/planos_snake.pdf. Mas detalles en maqueta/cad/.

Placa perforada

Placa de 7 x 9 cm que reparte los 5 V de una fuente externa de 4 A y adapta las senales. Un 74HCT125 sube la senal de datos de la matriz de 3,3 V a 5 V; un transistor 2N2222 mueve el zumbador; un diodo Schottky alimenta la Discovery sin meter corriente al USB del PC, y dos condensadores de 470 uF absorben los picos de la matriz. Se monto dos veces: la primera iteracion no seguia un plano claro y la matriz no recibia datos; la segunda se hizo a partir de un dibujo a limpio de la placa y funciona. Esquema, plano definitivo, fotos e historial de errores en maqueta/placa_perforada/.

Pruebas

Antes del juego se escribio un programa de pruebas que comprueba cada componente: zumbador, LCD por I2C (direccion 0x27), matriz por PWM con DMA (colores, recorrido de los 256 LED y esquinas), joystick por ADC, botones e interruptor de alimentacion. Todas las pruebas pasan, con un consumo de unos 1,5 A con toda la matriz en blanco (el brillo esta limitado al 15 % por firmware) y sin calentamientos tras 5 minutos encendida. Codigo, configuracion de CubeMX, resultados y los 11 errores resueltos en maqueta/pruebas/.
