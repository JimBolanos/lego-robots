<p align="center"><a href="../README.md"><b>⌂ All robots</b></a> &nbsp;•&nbsp; <b>Robotics Discovery Set</b></p>

<p align="center"><img src="Portada.png" width="480" alt="Robotics Discovery Set 9735"></p>

# 🤖 LEGO MINDSTORMS Robotics Discovery Set (9735)

The set of the **Scout**, the blue brick: two motors, two touch sensors and a built-in light sensor. It works without a computer: you choose the commands with its buttons and screen.

The set has three Constructopedia books, one for each robot, and an [info card with all the Scout commands (PDF)](Info%20card.pdf).

<a name="bot-bug"></a>

## Bug

A robotic insect that explores the house, avoids what its feelers touch and looks for light.

<img src="Bug/Bug.jpg" width="400" alt="Bug">

**[📕 Book 1: The Bug Book (PDF)](Bug/Bug%20-%20Instrucciones%20completas.pdf)**. Start here: it also explains the Scout.

| Program | What it does | NQC |
|---|---|:-:|
| **Avoid** | Drives forward; backs up and turns when a feeler is touched | [📄](Bug/Bug%20-%20Avoid.nqc) |
| **WaitFor** | Touch a feeler to start, touch it again to stop | [📄](Bug/Bug%20-%20WaitFor.nqc) |

<a name="bot-intruder-alarm"></a>

## Intruder Alarm

An alarm that watches a beam of light and launches a dart when somebody crosses it.

<img src="Intruder%20Alarm/Intruder%20Alarm.jpg" width="400" alt="Intruder Alarm">

**[📕 Book 2: The Alarm Book (PDF)](Intruder%20Alarm/Intruder%20Alarm%20-%20Instrucciones%20completas.pdf)**. Do not aim the launcher at people or animals.

| Program | What it does | NQC |
|---|---|:-:|
| **WaitFor** | Waits until the light is blocked, then runs the motor and sounds the alarm | [📄](Intruder%20Alarm/Intruder%20Alarm%20-%20WaitFor.nqc) |

<a name="bot-hoop-o-bot"></a>

## Hoop-o-bot

A basketball hoop that dodges your shots and throws the ball back.

<img src="Hoop-o-bot/Hoop-o-bot.jpg" width="300" alt="Hoop-o-bot">

**[📕 Book 3: The Hoop-o-bot Book (PDF)](Hoop-o-bot/Hoop-o-bot%20-%20Instrucciones%20completas.pdf)**

| Program | What it does | NQC |
|---|---|:-:|
| **Loop A** | Drives from side to side | [📄](Hoop-o-bot/Hoop-o-bot%20-%20Loop%20A.nqc) |
| **Loop B** | Throws the ball back | [📄](Hoop-o-bot/Hoop-o-bot%20-%20Loop%20B.nqc) |
| **Loop AB** | Both at once | [📄](Hoop-o-bot/Hoop-o-bot%20-%20Loop%20AB.nqc) |

## About the programs

The `.nqc` files are new programs written for this repository, based on the Scout commands of the books. **They are in testing**: they compile for the Scout, but times may need adjusting on the real robot. In [BrickCode Studio](https://github.com/JimBolanos/brickcode-studio-win11), choose the Scout card.

## Credits

LEGO® and MINDSTORMS® are trademarks of the LEGO Group, which owns the books and pictures. This project is not affiliated with or endorsed by the LEGO Group.
