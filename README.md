# Mandelbulb

The Mandelbulb is a three-dimensional fractal with detail at every scale, so there is no simple formula for where a ray of light meets its surface. This project estimates how far away the surface is, and [`hlidskjalf`](https://github.com/AstroKriel/SceneRenderer) marches each ray forward by that distance until it arrives, then adds shadows, reflections and a choice of materials. You can explore the fractal in a window, or save frames from all the way around it.

<p align="center">
  <img src="./gallery/mandelbulb_orbit.gif" width="60%" alt="The Mandelbulb in silver, lit by an orange and a blue light, seen from all the way around">
</p>

<p align="center">
  <a href="./gallery/mandelbulb-material=silver.png"><img src="./gallery/mandelbulb-material=silver.png" width="32%" alt="The Mandelbulb in silver"></a>
  <a href="./gallery/mandelbulb-material=coral.png"><img src="./gallery/mandelbulb-material=coral.png" width="32%" alt="The Mandelbulb in coral"></a>
  <a href="./gallery/mandelbulb-material=copper.png"><img src="./gallery/mandelbulb-material=copper.png" width="32%" alt="The Mandelbulb in copper"></a>
</p>

---

## Getting set up

Clone the repository and install it with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/AstroKriel/Mandelbulb.git
cd Mandelbulb
uv sync
```

---

## Quick start

### Exploring the fractal

```bash
uv run mandelbulb view-scene --material lava
```

Drag to rotate, drag with the right button to pan, scroll to zoom, and press escape to stop. The materials are `gold` (the default), `plain`, `coral`, `copper`, `silver`, `porcelain`, `obsidian`, `lava`, `soap_film` and `beetle_shell`.

### Saving frames

```bash
uv run mandelbulb render-orbit --material copper --num-frames 36
```

This saves frames from all the way around the fractal, in a folder inside the current one.

### Making your own material

Add it to `MATERIALS` in `src/mandelbulb/material_types.py`, and both commands will accept it:

```python
import dataclasses

SATIN_GOLD: MulticoloredMaterial = dataclasses.replace(GOLD, glossiness=0.4)
```

---

## Running the test suite

```bash
uv run pytest
```

---

## Project layout

```text
Mandelbulb/
├── src/mandelbulb/  # the fractal, its materials, and the commands
├── demos/  # scripts that make the figures above
├── gallery/  # the figures above
└── utests/  # unit tests
```

---

## License

This project is licensed under the MIT License; see the [LICENSE](./LICENSE) file for details.
