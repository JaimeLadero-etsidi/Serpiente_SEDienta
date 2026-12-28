# CAD

| Carpeta | Que es |

| [`SnakeSED/`](SnakeSED/) | Script de Fusion 360 del modelo completo (v2, 03-12-2026): cuerpo, tapa y todos los componentes. De aqui sale el cuerpo impreso |
| [`SnakeSED_piezas/`](SnakeSED_piezas/) | Script de las piezas impresas despues del cuerpo (v2, 08-12-2026): marco, tapa, torres, botones y pinzas, encajadas sobre el cuerpo impreso. Al final analiza interferencias |
| [`planos/`](planos/) | Scripts Python que generan los planos de `impresion/` |
| [`capturas/`](capturas/) | Capturas del modelo en Fusion |

## Usar los scripts de Fusion

Utilidades > Complementos > Scripts y complementos > "+" > elegir la carpeta (`SnakeSED` o `SnakeSED_piezas`) > Ejecutar. Cada script crea un diseno nuevo; no toca los que esten abiertos. Las cotas estan en el bloque de parametros del principio. Con `EXPORTAR = True` sacan los STL al escritorio (ver [`../impresion/README.md`](../impresion/README.md)).
