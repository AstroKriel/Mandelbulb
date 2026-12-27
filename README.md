# Mandelbulb

The Mandelbulb is a 3D fractal: however far you zoom in, there is more to see. This project renders it by marching rays towards it, with shadows, reflections, and a choice of materials, and lets you drag it around in a window.

<p align="center">
  <img src="./gallery/orbit.gif" width="60%" alt="The Mandelbulb in gold, seen from all the way around">
</p>

The light source and the backdrop are fixed in space, so going around takes you from the lit side to the shadowed side and back.

---

## Gallery

Every ready-made material, from the same side:

| gold | copper | silver | porcelain | obsidian |
|---|---|---|---|---|
| ![gold](./gallery/material_gold.png) | ![copper](./gallery/material_copper.png) | ![silver](./gallery/material_silver.png) | ![porcelain](./gallery/material_porcelain.png) | ![obsidian](./gallery/material_obsidian.png) |

| lava | soap film | beetle shell | coral | plain |
|---|---|---|---|---|
| ![lava](./gallery/material_lava.png) | ![soap film](./gallery/material_soap_film.png) | ![beetle shell](./gallery/material_beetle_shell.png) | ![coral](./gallery/material_coral.png) | ![plain](./gallery/material_plain.png) |

Glossiness sets how sharp the reflections are. This is gold from close by:

| 0.3 | 0.8 | 1 |
|---|---|---|
| ![glossiness 0.3](./gallery/glossiness_0.3.png) | ![glossiness 0.8](./gallery/glossiness_0.8.png) | ![glossiness 1](./gallery/glossiness_1.0.png) |

The demos make the pictures on this page. Each one saves a small, quick version next to itself, which git ignores:

```bash
uv run demos/demo_materials.py
uv run demos/demo_glossiness.py
uv run demos/demo_orbit.py
```

To renew the pictures in `gallery/` after the look has changed, set `SAVE_TO_GALLERY` at the top of a demo, and run it again. This makes larger pictures with less noise, and takes minutes instead of seconds.

---

## Getting set up

```bash
uv sync
```

Then run the tool from this folder. `--help` lists the commands, and `<command> --help` lists what a command takes:

```bash
uv run mandelbulb --help
```

| Command | What it does |
|---|---|
| `mandelbulb view-scene [--material NAME]` | opens the window; drag to rotate, drag with the right button to pan, scroll to zoom, and press escape to stop |
| `mandelbulb render-orbit [--material NAME] [--num-frames N]` | saves frames from all the way around (8 unless you say otherwise), in a folder inside the current one |

The material is gold if you leave it out. The others are `plain`, `coral`, `copper`, `silver`, `porcelain`, `obsidian`, `lava`, `soap_film`, and `beetle_shell`:

```bash
uv run mandelbulb view-scene --material lava
```

To run `mandelbulb` from any folder, without `uv run`, install it as a tool:

```bash
uv tool install .
```

Everything else is set in the code, such as the resolution, which is a constant at the top of each file in `commands/`. To make your own material, add it to `MATERIALS` in `material_types.py`, and it shows up in the help:

```python
SATIN_GOLD: Material = dataclasses.replace(GOLD, glossiness=0.4)
```

The backdrop is `DEFAULT_BACKDROP` in `mandelbulb_scene.py`. `hlidskjalf` describes what it can be.

Run the unit tests:

```bash
uv run pytest
```

---

## How it works

The camera, the window, and saving pictures come from [`hlidskjalf`](https://github.com/AstroKriel/SceneRenderer). What lives here is the fractal: how far away it is, and how light falls on it.

- `estimate_distances.py` says how far any point is from the fractal.
- A ray steps forward by that distance, over and over, until it is almost touching.
- The surface faces the way that the distance grows fastest.
- A point is coloured by where the fractal's own map takes it: how close its path comes to the centre, the equator, and the meridians (an orbit trap).
- Light has an ambient, a diffuse, and a specular part, with soft shadows, fog, and mirrored rays.
- A ray that hits nothing, or nothing more, takes its colour from the backdrop. So the backdrop is seen behind the fractal and in its reflections, but it does not light the surface; that is up to the light source and the ambient light.
- Glossiness sets the size of the highlights and the blur of the reflections. The blur comes from tilting each mirrored ray at random, so a picture starts noisy, and clears up as more are averaged.
- Metals tint what they mirror; other surfaces do not.
- A thin film sends light back from both of its faces. The two parts add up for some colours and cancel for others, depending on the viewing angle.
- Lava gives off its own light, most strongly where a point's path comes close to the centre, which is in the crevices.

---

## Project layout

```text
<project>/
├── demos/
│   ├── demo_materials.py  # one picture per material
│   ├── demo_glossiness.py  # close-ups, from dull to mirror
│   └── demo_orbit.py  # an animation that goes around once
├── gallery/  # the pictures on this page
├── src/
│   └── mandelbulb/
│       ├── user_interface.py  # the commands and their arguments
│       ├── commands/  # what each command does
│       ├── estimate_distances.py  # distance to the fractal
│       ├── light_types.py  # where the light comes from, and how it behaves
│       ├── material_types.py  # what the surface is made of
│       ├── trace_orbits.py  # where the map takes a point, which picks its colour
│       ├── compute_film_colors.py  # colours of a thin film, which shift with the viewing angle
│       ├── sample_reflections.py  # mirrored rays, tilted at random on rough surfaces
│       ├── vector_operators.py  # dot products, mirrored directions, and blends
│       ├── _follow_rays.py  # the compiled loop that follows each ray through its reflections
│       ├── _shade_surface.py  # finding and lighting the surface
│       └── mandelbulb_scene.py  # the scene that hlidskjalf shows
└── utests/  # unit tests
```

---

## License

This project is licensed under the MIT License; see the [LICENSE](./LICENSE) file for details.
