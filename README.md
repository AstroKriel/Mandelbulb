# Mandelbulb Ray Marcher

This project renders the Mandelbulb fractal by marching rays through its distance field, with shadows and reflections. You can drag it around in a window.

The camera, the window, and saving pictures come from [`hlidskjalf`](https://github.com/AstroKriel/SceneRenderer). What lives here is the fractal: how far away it is, and how light falls on it.

<p align="center">
  <img src="./gallery/materials.png" width="100%">
</p>

The same view in the three ready-made materials: plain, gold, and coral. Below, gold from close by, with a glossiness of 0.3, 0.8, and 1.

<p align="center">
  <img src="./gallery/glossiness.png" width="100%">
</p>

The pictures below were made with the first version of this project.

<p align="center">
  <img src="./gallery/mandelbulb_animated.gif" width="80%">
  <br>
  <img src="./gallery/mandelbulb_frame_fr.png" width="49%">
  <img src="./gallery/mandelbulb_frame_br.png" width="49%">
</p>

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
| `mandelbulb view-scene [--material NAME]` | opens the window; drag to rotate, scroll to zoom, and press escape to stop |
| `mandelbulb render-orbit [--material NAME] [--num-frames N]` | saves frames from all the way around (8 unless you say otherwise), in a folder inside the current one |

The material is `plain`, `gold`, or `coral`, and is gold if you leave it out:

```bash
uv run mandelbulb view-scene --material coral
```

<p align="center">
  <img src="./gallery/mandelbulb_window.png" width="60%">
</p>

To run `mandelbulb` from any folder, without `uv run`, install it as a tool:

```bash
uv tool install .
```

Everything else is set in the code, such as the resolution, which is a constant at the top of each file in `commands/`. To make your own material, add it to `MATERIALS` in `material_types.py`, and it shows up in the help:

```python
SATIN_GOLD: Material = dataclasses.replace(GOLD, glossiness=0.4)
```

Run the unit tests:

```bash
uv run pytest
```

## How it works

- `estimate_distances.py` says how far any point is from the fractal.
- A ray steps forward by that distance, over and over, until it is almost touching.
- The surface faces the way that the distance grows fastest.
- A point is coloured by where the fractal's own map takes it: how close its path comes to the centre, the equator, and the meridians (an orbit trap).
- Light has an ambient, a diffuse, and a specular part, with soft shadows, fog, and mirrored rays.
- Glossiness sets the size of the highlights and the blur of the reflections. The blur comes from tilting each mirrored ray at random, so a picture starts noisy, and clears up as more are averaged.
- Metals tint what they mirror; other surfaces do not.

## Project layout

```text
<project>/
├── gallery/  # pictures
├── src/
│   └── mandelbulb/
│       ├── user_interface.py  # the commands and their arguments
│       ├── commands/  # what each command does
│       ├── estimate_distances.py  # distance to the fractal
│       ├── light_types.py  # where the light comes from, and how it behaves
│       ├── material_types.py  # what the surface is made of
│       ├── trace_orbits.py  # where the map takes a point, which picks its colour
│       ├── sample_reflections.py  # mirrored rays, tilted at random on rough surfaces
│       ├── vector_operators.py  # dot products, mirrored directions, and blends
│       ├── _shade_surface.py  # the compiled loops that find and light the surface
│       └── mandelbulb_scene.py  # the scene that hlidskjalf shows
└── utests/  # unit tests
```

## License

This project is licensed under the MIT License - see the [LICENSE](./LICENSE) file for details.
