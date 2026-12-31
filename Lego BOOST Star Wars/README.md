<p align="center"><a href="../README.md"><b>⌂ All robots</b></a> &nbsp;•&nbsp; <b>BOOST Star Wars</b></p>

<p align="center"><img src="Portada.jpg" width="480" alt="LEGO BOOST Star Wars Droid Commander 75253"></p>

# 🤖 LEGO BOOST Star Wars Droid Commander (75253)

The three droids of the 2019 set, with one Move Hub, an external motor and the colour and distance sensor. There is only one hub, so one droid moves at a time.

| Picture | Droid | What it does | Instructions | Program |
|---|---|---|---|---|
| <img src="R2-D2/R2-D2.jpg" width="260" alt="R2-D2"> | **R2-D2** | Drives, stands up on two legs, leans on three and turns his head. | [📕 PDF](R2-D2/R2-D2%20-%20Instrucciones%20completas.pdf) (127 pages, with the Move Hub) | [🐍 Pybricks](R2-D2/R2-D2%20-%20Pybricks.py) |
| <img src="Gonk%20Droid/Gonk%20Droid.jpg" width="260" alt="Gonk Droid"> | **Gonk Droid** | A walking droid with a saw and a shooting arm. | [📕 PDF](Gonk%20Droid/Gonk%20Droid%20-%20Instrucciones%20completas.pdf) (127 pages, **without** the Move Hub) | [🐍 Walk](Gonk%20Droid/Gonk%20Droid%20-%20Pybricks.py)<br>[🐍 Stop at obstacles](Gonk%20Droid/Gonk%20Droid%20-%20Stop%20at%20obstacles%20-%20Pybricks.py)<br>[🐍 Remote control](Gonk%20Droid/Gonk%20Droid%20-%20Remote%20-%20Pybricks.py)<br>*in testing* |
| <img src="Mouse%20Droid/Mouse%20Droid.jpg" width="260" alt="Mouse Droid"> | **Mouse Droid** | Drives on four wheels and opens its side panels. | [📕 PDF](Mouse%20Droid/Mouse%20Droid%20-%20Instrucciones%20completas.pdf) (85 pages, **without** the Move Hub) | [🐍 Patrol](Mouse%20Droid/Mouse%20Droid%20-%20Pybricks.py)<br>[🐍 Avoid obstacles](Mouse%20Droid/Mouse%20Droid%20-%20Avoid%20obstacles%20-%20Pybricks.py)<br>[🐍 Remote control](Mouse%20Droid/Mouse%20Droid%20-%20Remote%20-%20Pybricks.py)<br>*in testing* |

> **Gonk and Mouse are display versions.** LEGO's PDFs build these two without the hub, the motor or the sensor. The steps to motorise them, and the accessories of the missions, were only in the LEGO BOOST Star Wars app. If you saved those steps, please open an issue.

## 🐍 Run R2-D2 with Pybricks

1. Install Pybricks on the Move Hub from [code.pybricks.com](https://code.pybricks.com), in Chrome or Edge. It replaces the LEGO firmware; the same page can put it back.
2. Open [`R2-D2 - Pybricks.py`](R2-D2/R2-D2%20-%20Pybricks.py) there, connect the hub and press Run.
3. Leave about one metre free: R2-D2 drives 30 cm, stands up, turns around and comes back.

| Port | Part |
|---|---|
| A, B | Wheels, with the motors inside the hub |
| C | Colour and distance sensor |
| D | External motor: head and front leg |

If your cables are on the other ports, change `Port.C` and `Port.D` at the top of the program. It comes from the [Pybricks project page](https://pybricks.com/projects/sets/boost/droid-commander/r2-d2/), which has a [video](https://www.youtube.com/watch?v=aDA_RQq4t3k). It has not been run on a robot for this archive.

**Which port is which?** Look at the end of the hub where the motors A and B come out, with the green button up: **D is on the left and C on the right.**

## 🐍 Gonk Droid programs (in testing)

Written for this archive and checked in a simulation, not on a real droid. The external motor, on port **D**, moves both legs, and the motors A and B of the hub move the arms. The legs share one motor, so Gonk walks forward and back but cannot turn. The colour and distance sensor is at the front, on port **C**. Try it on a hard floor.

- **[Walk](Gonk%20Droid/Gonk%20Droid%20-%20Pybricks.py):** walks forward, rests and walks back, three times.
- **[Stop at obstacles](Gonk%20Droid/Gonk%20Droid%20-%20Stop%20at%20obstacles%20-%20Pybricks.py):** walks until the sensor sees something near, and waits for it to move away. If it stays for 5 seconds, Gonk walks back a little and tries again.
- **[Remote control](Gonk%20Droid/Gonk%20Droid%20-%20Remote%20-%20Pybricks.py):** with the LEGO Powered Up remote (88010). Press its green button when the program starts.

| Remote | Droid |
|---|---|
| Left **+** / **−** | Walk forward / back |
| Right **+** / **−** | Arm on motor A, one way / the other, while you hold it |
| Left red / right red | Arm on motor B, one way / the other, while you hold it |
| Green | End the program |

## 🐍 Mouse Droid programs (in testing)

Written for this archive. They need the droid with the Move Hub inside: one motor of the hub on each side drives the wheels, the external motor moves the side panels, and the sensor looks forward. They were checked in a simulation, not on a real droid.

| Port | Part |
|---|---|
| A, B | Wheels, with the motors inside the hub |
| C | Colour and distance sensor, at the front |
| D | External motor: side panels (swap C and D in the program if your cables are the other way) |

- **[Patrol](Mouse%20Droid/Mouse%20Droid%20-%20Pybricks.py):** drives in a square. At each corner it opens and closes the panels.
- **[Avoid obstacles](Mouse%20Droid/Mouse%20Droid%20-%20Avoid%20obstacles%20-%20Pybricks.py):** drives until the sensor sees something near, opens and closes the panels, backs up and turns. If the way is still blocked, it keeps turning.
- **[Remote control](Mouse%20Droid/Mouse%20Droid%20-%20Remote%20-%20Pybricks.py):** with the LEGO Powered Up remote (88010). Press its green button when the program starts.

| Remote | Droid |
|---|---|
| Left **+** / **−** | Forward / back |
| Right **+** / **−** | Turn right / turn left |
| Left red / right red | Open / close the side panels, while you hold it |
| Green | End the program |

If it drives backwards, or the panels move the wrong way, change the sign of the numbers at the top of the program.

## Credits

- **R2-D2 program:** The Pybricks Authors, MIT licence, from [pybricks-projects](https://github.com/pybricks/pybricks-projects/tree/master/sets/boost/droid-commander/r2-d2).
- **Instructions and pictures:** the LEGO Group. The PDFs are the originals from [LEGO's page for set 75253](https://www.lego.com/en-us/service/building-instructions/75253).

LEGO® and BOOST are trademarks of the LEGO Group. Star Wars™ is a trademark of Lucasfilm Ltd. This project is not affiliated with or endorsed by either of them.
