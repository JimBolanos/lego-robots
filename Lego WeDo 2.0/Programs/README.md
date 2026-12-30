<p align="right"><b>English</b> · <a href="README.es.md">Español</a></p>

# WeDo 2.0 block programs

51 programs from LEGO Education, rebuilt as `.wedo` projects for the WeDo block editor of [BrickCode Studio](https://github.com/JimBolanos/brickcode-studio-apple-linux). **In testing:** they have not run on a real hub yet.

Download a file, open it in the editor with **Open**, connect the hub and press **Run**.

**How they were translated**

- Power 1 to 10 → 10 to 100 %. No power block → 100 %.
- Clockwise arrow → positive speed. If your model goes the wrong way, change the sign.
- Motors use both ports (1+2).
- LEGO's sounds are replaced by notes; pictures and the display by lines in the panel.
- The motion sensor is compared with what it saw when the wait began.

## Basics

| Program | LEGO guide | Note |
|---|---|---|
| [Is my motor working?](Basics/01-motor.wedo) | Teacher's Guide, p. 185 |  |
| [Is my sensor responding?](Basics/02-sensor.wedo) | Teacher's Guide, p. 186 |  |
| [Is the light flashing?](Basics/03-light.wedo) | Teacher's Guide, p. 186 |  |
| [Is my device making sounds?](Basics/04-sound.wedo) | Teacher's Guide, p. 187 |  |
| [Is my device displaying images?](Basics/05-display.wedo) | Teacher's Guide, p. 187 |  |
| [A random colour every second](Basics/06-random-colour.wedo) | Teacher's Guide, p. 188 |  |
| [Two motors at the same time](Basics/07-two-motors.wedo) | Teacher's Guide, p. 189 |  |
| [Motor power from an input](Basics/08-button-power.wedo) | Teacher's Guide, p. 189 | LEGO uses the device's microphone; here the hub's button sets the power. |
| [Countdown](Basics/09-countdown.wedo) | Teacher's Guide, p. 190 |  |
| [Two things at the same time](Basics/10-two-things.wedo) | Teacher's Guide, p. 190 | LEGO sends a message to two strings; here the two actions follow each other. |

## Milo

| Program | LEGO guide | Note |
|---|---|---|
| [Milo drives](Milo/milo-drive.wedo) | Teacher's Guide, p. 44 |  |
| [Milo finds the plant sample](Milo/milo-motion-sensor.wedo) | Teacher's Guide, p. 47 |  |
| [Milo sends a message](Milo/milo-tilt-sensor.wedo) | Teacher's Guide, p. 49 |  |
| [Two rovers: move](Milo/milo-together-go.wedo) | Teacher's Guide, p. 51 |  |
| [Two rovers: stop](Milo/milo-together-stop.wedo) | Teacher's Guide, p. 51 |  |
| [Milo's head: motor on](Milo/milo-head-1.wedo) | Computing Extension Projects, p. 34 |  |
| [Milo's head: five seconds](Milo/milo-head-2.wedo) | Computing Extension Projects, p. 34 |  |
| [Milo's head: half power](Milo/milo-head-3.wedo) | Computing Extension Projects, p. 35 |  |
| [Milo's head: both ways](Milo/milo-head-4.wedo) | Computing Extension Projects, p. 35 |  |

## Pulling

| Program | LEGO guide | Note |
|---|---|---|
| [Pull after a countdown](Pulling/pull.wedo) | Teacher's Guide, p. 61 | One second between the numbers was added so they can be read. |

## Race Car

| Program | LEGO guide | Note |
|---|---|---|
| [Time the race car](Race%20Car/speed.wedo) | Teacher's Guide, p. 74 | The counter goes up once a second. |
| [Tilt control, one speed](Race%20Car/control-1.wedo) | Computing Extension Projects, p. 42 |  |
| [Tilt control, two speeds](Race%20Car/control-2.wedo) | Computing Extension Projects, p. 43 |  |
| [Tilt control, three speeds](Race%20Car/control-3.wedo) | Computing Extension Projects, p. 44 |  |
| [Choose the speed](Race%20Car/control-4.wedo) | Computing Extension Projects, p. 45 | LEGO changes the number with two extra Start blocks; here tilt right adds 1 and tilt left takes 1 away. |

## Earthquake

| Program | LEGO guide | Note |
|---|---|---|
| [Stronger and stronger quakes](Earthquake/earthquake.wedo) | Teacher's Guide, p. 87 |  |

## Frog

| Program | LEGO guide | Note |
|---|---|---|
| [The young frog walks](Frog/young-frog.wedo) | Teacher's Guide, p. 100 |  |
| [The adult frog reacts](Frog/adult-frog.wedo) | Teacher's Guide, p. 101 |  |
| [Normal walking](Frog/frog-walk.wedo) | Computing Extension Projects, p. 52 |  |
| [Escape from a predator](Frog/frog-escape.wedo) | Computing Extension Projects, p. 52 |  |
| [Danger light](Frog/frog-warning.wedo) | Computing Extension Projects, p. 53 |  |
| [Danger light and picture](Frog/frog-warning-display.wedo) | Computing Extension Projects, p. 53 |  |
| [Motion and sound senses](Frog/frog-senses.wedo) | Computing Extension Projects, p. 54 | LEGO uses the device's microphone; here the hub's button stands for the sound. |

## Pollination

| Program | LEGO guide | Note |
|---|---|---|
| [The flower and the pollinator](Pollination/flower.wedo) | Teacher's Guide, p. 113 |  |
| [The bee dances](Pollination/bee-dance-1.wedo) | Computing Extension Projects, p. 62 | Half a second between the two directions was added, so the movement can be seen. |
| [The bee dances twice](Pollination/bee-dance-2.wedo) | Computing Extension Projects, p. 62 | LEGO uses a message to start the dance; here it follows directly. |
| [A random number of dances](Pollination/bee-dance-random.wedo) | Computing Extension Projects, p. 63 | LEGO uses a message; here the steps follow directly. |
| [Flower and hive](Pollination/bee-hive.wedo) | Computing Extension Projects, p. 63 | LEGO uses a message to start the loop. Pink (no. 1) is shown as violet. |

## Flooding

| Program | LEGO guide | Note |
|---|---|---|
| [Open and close the gate](Flooding/floodgate.wedo) | Teacher's Guide, p. 126 |  |
| [Debugged: weather](Flooding/floodgate-fixed.wedo) | Computing Extension Projects, p. 71 |  |
| [Debugged: a boat arrives](Flooding/floodgate-boat.wedo) | Computing Extension Projects, p. 72 | LEGO uses a message to close the gate; here it follows directly. |
| [Debugged: countdown to close](Flooding/floodgate-countdown.wedo) | Computing Extension Projects, p. 73 | LEGO uses a message to start the countdown; here it follows directly. |

## Helicopter

| Program | LEGO guide | Note |
|---|---|---|
| [Winch up](Helicopter/winch-up.wedo) | Teacher's Guide, p. 139 |  |
| [Winch down](Helicopter/winch-down.wedo) | Teacher's Guide, p. 139 |  |
| [Lift, count and lower](Helicopter/rescue-count-1.wedo) | Computing Extension Projects, p. 81 | LEGO starts each step by hand; here they run one after another. |
| [Count the animals](Helicopter/rescue-count-2.wedo) | Computing Extension Projects, p. 82 | LEGO starts, stops and lowers with separate Start blocks; here they run one after another, lowering for 5 s. |
| [Count when the ground drops away](Helicopter/rescue-count-3.wedo) | Computing Extension Projects, p. 83 |  |

## Recycling Truck

| Program | LEGO guide | Note |
|---|---|---|
| [Sort the load](Recycling%20Truck/sort.wedo) | Teacher's Guide, p. 152 |  |
| [Reversing alarm](Recycling%20Truck/reverse-1.wedo) | Computing Extension Projects, p. 91 |  |
| [Alarm with lights](Recycling%20Truck/reverse-2.wedo) | Computing Extension Projects, p. 92 |  |
| [Lights and two sounds](Recycling%20Truck/reverse-3.wedo) | Computing Extension Projects, p. 92 | LEGO plays sound 8 through a message while the light is on; here it plays just before. |

Sources: [Science Teacher's Guide](https://assets.education.lego.com/v3/assets/blt293eea581807678a/blt5c36d84236402ab8/5f8804b48d6e4b1bfcb176ed/scienceteachersguide-en-us-v1.pdf) · [Computing Extension Projects](https://le-www-live-s.legocdn.com/downloads/WeDo2/WeDo2_Computing-Extension-Projects_1.0_EN-GB.pdf). Original programs © the LEGO Group.
