## Make a planisphere to demonstrate the precession of the equinoxes

This repository contains Python scripts that can be used to produce a cut-and-glue kit which allows you to make a cardboard model which demonstrates the precession of the astronomical equinoxes.

Full details of this cardboard model, including assembly instructions can be found here: <https://in-the-sky.org/precession/>.

### Further information

The precession of the equinoxes is a gradual changing in the direction of the
Earth's rotation axis, which causes the position of the celestial poles to
drift through the constellations at a continuous rate of roughly 20 arcseconds
per year. Although this effect is small on short timescales, the accumulated
drift adds up to about one Moon diameter per century.

Currently the Earth's north celestial pole points close to the star Polaris,
but this will not always be the case.  By 2500, Polaris will be several degrees
away from the true celestial pole.

A conventional planisphere is a simple hand-held device which shows a map of
which stars are visible in the night sky at any particular time. By adapting
the design of the planisphere, it is possible to build a similar instrument
which, instead of demonstrating the rotation of the night sky around the
celestial poles, instead demonstrates the movement of the celestial poles due
to the precession of the equinoxes.

I have created kits for building two models of planisphere for demonstrating
the precession of the equinoxes. One shows the effect of the precession of the
equinoxes on the northern sky.  Specifically, it shows the precession of the
north celestial pole through the northern sky. The other shows the effect of
the precession of the equinoxes on the southern sky.

You can download these here: <https://in-the-sky.org/precession/>

## Getting started

To make the default planisphere models, run the shell script `main_planisphere.sh`.

To render the holder or the star wheel individually, run `holder.py` or
`starwheel.py`. These render the northern hemisphere by default; add the option
`--southern` to render the southern hemisphere instead. Use `--format` to select
the image format (`pdf`, `png` or `svg`), and `--output` to set the output
filename, without a file type suffix. For example:

```
python3 starwheel.py --southern --format pdf --output starwheel_south
```

### Running in Docker

The scripts need Python 3 with the `cairocffi` and `numpy` packages, and LaTeX
to assemble the final PDF documents. Rather than installing these yourself, you
can run the scripts inside a Docker container, using the `Dockerfile` and
`docker-compose.yml` in this repository. The container uses Python 3.14 on
Debian.

To build the Docker image, and then make the planisphere models inside a
container, run:

```
docker compose build
docker compose run --rm python
```

This runs `main_planisphere.sh --theme default` inside the container, and
removes the container when it finishes. The repository directory is shared with
the container, so the output appears in the `output` directory, replacing any
previous output.

The container runs as root, so the files it creates will be owned by root. To
create them as your own user instead, run:

```
docker compose run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp python
```

## Author

This code was developed by Dominic Ford <https://dcford.org.uk>.

## License

The Python code is distributed under the Gnu General Public License V3; see the file [LICENSE](LICENSE).

The planisphere kits themselves - their design, the instructions in the `doc` directory, and the finished PDF files and images - are distributed under a [Creative Commons Attribution-NonCommercial 4.0 International license](https://creativecommons.org/licenses/by-nc/4.0/) (CC BY-NC 4.0). You are welcome to share and adapt them, but not to use them for commercial purposes without the author's permission.

