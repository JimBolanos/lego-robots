<p align="right"><a href="README.md">English</a> · <b>Español</b></p>

# Programas WeDo 2.0 en bloques

51 programas de LEGO Education, rehechos como proyectos `.wedo` para el editor de bloques WeDo de [BrickCode Studio](https://github.com/JimBolanos/brickcode-studio-apple-linux). **En pruebas:** todavía no se han ejecutado en un hub real.

Descarga un archivo, ábrelo en el editor con **Open**, conecta el hub y pulsa **Run**.

**Cómo se tradujeron**

- Potencia 1 a 10 → 10 a 100 %. Sin bloque de potencia → 100 %.
- Flecha en sentido horario → velocidad positiva. Si tu modelo va al revés, cambia el signo.
- El motor usa los dos puertos (1+2).
- Los sonidos de LEGO se sustituyen por notas; las imágenes y la pantalla, por líneas en el panel.
- El sensor de movimiento compara con lo que veía al empezar a esperar.

## Lo básico

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [¿Funciona mi motor?](Basics/01-motor.wedo) | Teacher's Guide, p. 185 |  |
| [¿Responde mi sensor?](Basics/02-sensor.wedo) | Teacher's Guide, p. 186 |  |
| [¿Parpadea la luz?](Basics/03-light.wedo) | Teacher's Guide, p. 186 |  |
| [¿Suena mi equipo?](Basics/04-sound.wedo) | Teacher's Guide, p. 187 |  |
| [¿Muestra imágenes mi equipo?](Basics/05-display.wedo) | Teacher's Guide, p. 187 |  |
| [Un color al azar cada segundo](Basics/06-random-colour.wedo) | Teacher's Guide, p. 188 |  |
| [Dos motores a la vez](Basics/07-two-motors.wedo) | Teacher's Guide, p. 189 |  |
| [Potencia del motor según una entrada](Basics/08-button-power.wedo) | Teacher's Guide, p. 189 | LEGO usa el micrófono del dispositivo; aquí el botón del hub cambia la potencia. |
| [Cuenta atrás](Basics/09-countdown.wedo) | Teacher's Guide, p. 190 |  |
| [Dos cosas a la vez](Basics/10-two-things.wedo) | Teacher's Guide, p. 190 | LEGO envía un mensaje a dos cadenas; aquí las dos acciones van seguidas. |

## Milo

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Milo avanza](Milo/milo-drive.wedo) | Teacher's Guide, p. 44 |  |
| [Milo encuentra la muestra](Milo/milo-motion-sensor.wedo) | Teacher's Guide, p. 47 |  |
| [Milo envía un mensaje](Milo/milo-tilt-sensor.wedo) | Teacher's Guide, p. 49 |  |
| [Dos rovers: avanzar](Milo/milo-together-go.wedo) | Teacher's Guide, p. 51 |  |
| [Dos rovers: parar](Milo/milo-together-stop.wedo) | Teacher's Guide, p. 51 |  |
| [Cabeza de Milo: motor encendido](Milo/milo-head-1.wedo) | Computing Extension Projects, p. 34 |  |
| [Cabeza de Milo: cinco segundos](Milo/milo-head-2.wedo) | Computing Extension Projects, p. 34 |  |
| [Cabeza de Milo: media potencia](Milo/milo-head-3.wedo) | Computing Extension Projects, p. 35 |  |
| [Cabeza de Milo: ida y vuelta](Milo/milo-head-4.wedo) | Computing Extension Projects, p. 35 |  |

## Tirar

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Tirar tras la cuenta atrás](Pulling/pull.wedo) | Teacher's Guide, p. 61 | Se añadió un segundo entre los números para poder leerlos. |

## Auto de carreras

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Cronometrar el auto](Race%20Car/speed.wedo) | Teacher's Guide, p. 74 | El contador sube una vez por segundo. |
| [Control por inclinación, una velocidad](Race%20Car/control-1.wedo) | Computing Extension Projects, p. 42 |  |
| [Control por inclinación, dos velocidades](Race%20Car/control-2.wedo) | Computing Extension Projects, p. 43 |  |
| [Control por inclinación, tres velocidades](Race%20Car/control-3.wedo) | Computing Extension Projects, p. 44 |  |
| [Elegir la velocidad](Race%20Car/control-4.wedo) | Computing Extension Projects, p. 45 | LEGO cambia el número con dos bloques de inicio extra; aquí inclinar a la derecha suma 1 y a la izquierda resta 1. |

## Terremoto

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Sismos cada vez más fuertes](Earthquake/earthquake.wedo) | Teacher's Guide, p. 87 |  |

## Rana

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [El renacuajo camina](Frog/young-frog.wedo) | Teacher's Guide, p. 100 |  |
| [La rana adulta reacciona](Frog/adult-frog.wedo) | Teacher's Guide, p. 101 |  |
| [Caminar normal](Frog/frog-walk.wedo) | Computing Extension Projects, p. 52 |  |
| [Escapar del depredador](Frog/frog-escape.wedo) | Computing Extension Projects, p. 52 |  |
| [Luz de peligro](Frog/frog-warning.wedo) | Computing Extension Projects, p. 53 |  |
| [Luz de peligro e imagen](Frog/frog-warning-display.wedo) | Computing Extension Projects, p. 53 |  |
| [Sentidos de movimiento y sonido](Frog/frog-senses.wedo) | Computing Extension Projects, p. 54 | LEGO usa el micrófono del dispositivo; aquí el botón del hub hace de sonido. |

## Polinización

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [La flor y el polinizador](Pollination/flower.wedo) | Teacher's Guide, p. 113 |  |
| [La abeja baila](Pollination/bee-dance-1.wedo) | Computing Extension Projects, p. 62 | Se añadió medio segundo entre las dos direcciones para que se vea el movimiento. |
| [La abeja baila dos veces](Pollination/bee-dance-2.wedo) | Computing Extension Projects, p. 62 | LEGO usa un mensaje para empezar el baile; aquí sigue directamente. |
| [Un número de bailes al azar](Pollination/bee-dance-random.wedo) | Computing Extension Projects, p. 63 | LEGO usa un mensaje; aquí los pasos van seguidos. |
| [Flor y colmena](Pollination/bee-hive.wedo) | Computing Extension Projects, p. 63 | LEGO usa un mensaje para empezar el bucle. El rosa (n.º 1) se ve violeta. |

## Inundaciones

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Abrir y cerrar la compuerta](Flooding/floodgate.wedo) | Teacher's Guide, p. 126 |  |
| [Corregido: el clima](Flooding/floodgate-fixed.wedo) | Computing Extension Projects, p. 71 |  |
| [Corregido: llega un barco](Flooding/floodgate-boat.wedo) | Computing Extension Projects, p. 72 | LEGO usa un mensaje para cerrar la compuerta; aquí sigue directamente. |
| [Corregido: cuenta atrás para cerrar](Flooding/floodgate-countdown.wedo) | Computing Extension Projects, p. 73 | LEGO usa un mensaje para empezar la cuenta atrás; aquí sigue directamente. |

## Helicóptero

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Subir el cabrestante](Helicopter/winch-up.wedo) | Teacher's Guide, p. 139 |  |
| [Bajar el cabrestante](Helicopter/winch-down.wedo) | Teacher's Guide, p. 139 |  |
| [Subir, contar y bajar](Helicopter/rescue-count-1.wedo) | Computing Extension Projects, p. 81 | En LEGO cada paso se inicia a mano; aquí corren uno tras otro. |
| [Contar los animales](Helicopter/rescue-count-2.wedo) | Computing Extension Projects, p. 82 | LEGO sube, para y baja con bloques de inicio separados; aquí van seguidos y baja durante 5 s. |
| [Contar al alejarse el suelo](Helicopter/rescue-count-3.wedo) | Computing Extension Projects, p. 83 |  |

## Camión de reciclaje

| Programa | Guía de LEGO | Nota |
|---|---|---|
| [Clasificar la carga](Recycling%20Truck/sort.wedo) | Teacher's Guide, p. 152 |  |
| [Alarma de reversa](Recycling%20Truck/reverse-1.wedo) | Computing Extension Projects, p. 91 |  |
| [Alarma con luces](Recycling%20Truck/reverse-2.wedo) | Computing Extension Projects, p. 92 |  |
| [Luces y dos sonidos](Recycling%20Truck/reverse-3.wedo) | Computing Extension Projects, p. 92 | LEGO toca el sonido 8 por un mensaje mientras la luz está encendida; aquí suena justo antes. |

Fuentes: [Science Teacher's Guide](https://assets.education.lego.com/v3/assets/blt293eea581807678a/blt5c36d84236402ab8/5f8804b48d6e4b1bfcb176ed/scienceteachersguide-en-us-v1.pdf) · [Computing Extension Projects](https://le-www-live-s.legocdn.com/downloads/WeDo2/WeDo2_Computing-Extension-Projects_1.0_EN-GB.pdf). Programas originales © LEGO Group.
