# Mandelbulb

The Mandelbulb is a three-dimensional fractal with detail at every scale, so there is no simple formula for where a ray of light meets its surface. This project estimates how far away the surface is, and [`hlidskjalf`](https://github.com/AstroKriel/SceneRenderer) marches each ray forward by that distance until it arrives, then adds shadows, reflections and a choice of materials. You can explore the fractal in a window, or save frames from all the way around it.

<p align="center">
  <img src="./gallery/mandelbulb_orbit.gif" width="60%" alt="The Mandelbulb in copper, lit by an orange and a blue light, seen from all the way around">
</p>

<p align="center">
  <a href="./gallery/mandelbulb-material=silver.png"><img src="./gallery/mandelbulb-material=silver.png" width="32%" alt="The Mandelbulb in silver"></a>
  <a href="./gallery/mandelbulb-material=coral.png"><img src="./gallery/mandelbulb-material=coral.png" width="32%" alt="The Mandelbulb in coral"></a>
  <a href="./gallery/mandelbulb-material=obsidian.png"><img src="./gallery/mandelbulb-material=obsidian.png" width="32%" alt="The Mandelbulb in obsidian"></a>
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

Drag to rotate, drag with the right button or use the arrow keys to pan, scroll to zoom, press R to go back to the first view, press P to show or hide performance stats, and press escape to stop. The window can be resized without drawing more pixels. The materials are `gold` (the default), `plain`, `coral`, `copper`, `silver`, `obsidian` and `lava`.

### Saving frames

```bash
uv run mandelbulb render-orbit --material copper --num-frames 36
```

This saves frames from all the way around the fractal, in `figures/mandelbulb_orbit/`, wherever you run it from, with a folder for each choice:

```text
figures/mandelbulb_orbit/material=copper/num_frames=36/mandelbulb_0000.png
```

### Making your own material

A material has four colours that blend over the fractal, and settings for how it reflects light. Obsidian, for example, is nearly black, and gets its look from sharp highlights and strong reflections:

```python
OBSIDIAN: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.06, 0.06, 0.07),
        meridian_color=(0.05, 0.05, 0.06),
        equator_color=(0.10, 0.08, 0.11),
        center_color=(0.02, 0.02, 0.03),
    ),
    glossiness=0.85,
    highlight_strength=1.5,
    reflected_fraction=0.5,
)
```

Define yours next to it in `src/mandelbulb/material_types.py`, and add it to `MATERIALS` there; both commands will then accept its name. To change only part of a material, start from an existing one, as in `dataclasses.replace(GOLD, glossiness=0.4)`.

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
