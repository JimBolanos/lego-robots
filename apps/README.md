<p align="right"><b>English</b> · <a href="README.es.md">Español</a></p>

# MINDSTORMS Encyclopedia app

It used to be called *Robot Encyclopedia*. It is a fan-made, unofficial app: LEGO and MINDSTORMS are trademarks of the LEGO Group, which does not sponsor or endorse it.

This whole archive as an app, with its own video player.

| System | Download | Guide |
|---|---|---|
| **Mac** | [**⬇ MindstormsEncyclopedia-Mac.zip**](https://github.com/JimBolanos/lego-robots/raw/main/apps/Mac/MindstormsEncyclopedia-Mac.zip) | [How to install](Mac/README.md) |
| **Windows** | [**⬇ MindstormsEncyclopedia-Windows.zip**](https://github.com/JimBolanos/lego-robots/raw/main/apps/Windows/MindstormsEncyclopedia-Windows.zip) | [How to install](Windows/README.md) |
| **Linux** | [**⬇ MindstormsEncyclopedia-Linux.zip**](https://github.com/JimBolanos/lego-robots/raw/main/apps/Linux/MindstormsEncyclopedia-Linux.zip) | [How to install](Linux/README.md) |
| **iPhone and iPad** | [**Open the web app**](https://jimbolanos.github.io/lego-robots/) | [How to add it to the Home Screen](iPhone/README.md) |

> **On a Mac**, macOS asks for permission the first time: allow the app in **System Settings → Privacy & Security → Open Anyway**. [Steps](Mac/README.md#allow-it-in-privacy--security)

> The home screen and the list of robots are read from this repository when the app starts, so new robots appear without a new version. The home screen comes from [`assets/home.json`](../assets/home.json).

## How to browse

The app needs an internet connection: it reads its content from this repository, so new uploads show up by themselves.

1. **Pick your brick** on the first screen: MicroScout, RCX, NXT, EV3, Robot Inventor or SPIKE Prime.
2. **Pick a set**, then a folder or a robot. Robots come first, loose folders (videos, programs, extras) after them.
3. Inside a robot you find **Videos, Instructions, Programs and Pictures**. Click a card to open it.

| Button | What it does |
|---|---|
| **Home** / **←** | Back to the first screen / one step back. The blue path above the cards also works |
| **Search** | Finds robots, videos and programs by name |
| **EN / ES** | Changes the language |
| **Use local folder** | Reads your own copy of this repository instead of the internet |
| **BrickCode Studio** | Opens the download page of the editor |
| **About me** | About the author and links |
| **Download this set** | Saves a whole set. Only in Chrome or Edge, so not in the Mac app |

**Updates:** the version is at the bottom right, with a note if it is up to date. If there is a newer one, a notice at the top left opens the download page. **About me** has a button to check again. Nothing is installed by itself.

**Video player:** previous and next video, jump 5 seconds, play and pause, speed 0.5×, 1× or 1.5×, and full screen. Keys: space, ← →, Esc to close.

**Programs:** `.nqc` and `.nxc` files can be copied or downloaded and then opened in BrickCode Studio. Pybricks `.py` files go to [code.pybricks.com](https://code.pybricks.com). Programs marked *In testing* have not been run on a robot.
