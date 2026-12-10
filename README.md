# ComicIt

Turn any codebase into a comic that lives in its README.

![A desk at night: code on a monitor flies off the screen and becomes comic panels](examples/first-panel.svg)

ComicIt is an open-source AI skill in early development. Comics are SVG files
drawn by Python's standard library: no image AI and no API key.

## What works today

One comic panel with a caption. Codebases, PDFs, topics, speech bubbles and
characters are not supported yet.

## Draw the panel

You need Python 3.9 or newer. There is nothing to install.

```
python skills/comicit/scripts/panel.py "2 a.m. The code has a story to tell." -o my-panel.svg
```

Open `my-panel.svg` in a browser to see it.

## License

[MIT](LICENSE)
