<p align="right"><b>English</b> · <a href="README.es.md">Español</a></p>

# MINDSTORMS Encyclopedia for iPhone and iPad

A web app for personal use. It is not published on the web: a computer at home shares it on the Wi-Fi.

1. On the computer, open a terminal in the folder `app` and run `python3 -m http.server 8000`.
2. On the iPhone, on the same Wi-Fi, open `http://COMPUTER-NAME.local:8000` in Safari.
3. Tap **Share**, then **Add to Home Screen**.

It works while the computer is on and that command is running.

| | |
|---|---|
| **Instructions** | One page at a time. Swipe or use ◀ ▶, and **Zoom** for small parts |
| **Save or share** | Opens the Share menu, for example to save to Files. Big files ask for a second tap |
| **Programs** | You can read and copy them. To send them to a brick you need a computer |

## Files

`app/` is the whole web app. It reads its content from this repository, so new robots show up by themselves. PDFs are drawn with [pdf.js](https://github.com/mozilla/pdf.js) (Apache 2.0, see `app/pdfjs-LICENSE.txt`).
