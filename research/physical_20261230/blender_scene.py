"""Blender (bpy 5.x) scene of the parametric screen with real sunlight through the letters.

Run with Blender's Python, either the bpy module or the Blender app:
  python research/physical_20261230/blender_scene.py --texture TEX.png --output OUT.png
  blender -b -P research/physical_20261230/blender_scene.py -- --texture TEX.png --output OUT.png
Make the texture first:
  python -m research.physical_20261230.render --output-dir DIR --texture-only

The geometry is a parameter set, not a measurement. Renders are illustrations.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from math import radians
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import numpy as np  # noqa: E402

from research.physical_20261230.geometry import Screen, to_site  # noqa: E402
from research.physical_20261230.solar import sun_position, sun_vector  # noqa: E402

FT = 0.3048  # metres per foot


def build(screen, texture, when, camera, samples, res):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    # ---- screen mesh with UVs (u = arc length, v = height)
    n = 600
    verts, faces, uv = [], [], []
    for i in range(n + 1):
        s = screen.length * i / n
        p = to_site(screen, screen.point(s, 0)[0])
        for z in (screen.base, screen.base + screen.height):
            verts.append((p[0] * FT, p[1] * FT, z * FT))
            uv.append((s / screen.length, (z - screen.base) / screen.height))
    for i in range(n):
        a = 2 * i
        faces.append((a, a + 2, a + 3, a + 1))
    mesh = bpy.data.meshes.new("CopperScreen")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].uv = uv[mesh.loops[li].vertex_index]
    obj = bpy.data.objects.new("CopperScreen", mesh)
    scene.collection.objects.link(obj)
    mod = obj.modifiers.new("thickness", "SOLIDIFY")
    mod.thickness = 0.375 * 0.0254          # 3/8 inch copper plate
    # ---- copper material with transparent letters
    mat = bpy.data.materials.new("Copper")
    if hasattr(mat, 'use_nodes'):
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(texture))
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Metallic"].default_value = 0.75
    bsdf.inputs["Roughness"].default_value = 0.45
    obj.data.materials.append(mat)
    # ---- ground
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("Stone")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.6, 0.56, 1)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    ground.data.materials.append(gmat)
    # ---- sun at the computed position
    d = Vector(sun_vector(when))
    light = bpy.data.lights.new("Sun", type="SUN")
    light.energy = 4.0
    light.angle = radians(0.53)              # apparent solar diameter: realistic penumbra
    sun = bpy.data.objects.new("Sun", light)
    sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.68, 0.85, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.world = world
    # ---- camera
    mid = to_site(screen, screen.point(screen.length / 2, 0)[0]) * FT
    front = np.array([np.sin(radians(screen.front_azimuth)), np.cos(radians(screen.front_azimuth))])
    target = Vector((mid[0], mid[1], 1.2))
    if camera == "front":
        loc = Vector((mid[0] + 9.5 * front[0], mid[1] + 9.5 * front[1], 1.7))
    else:  # oblique view, from the front, of the ground where the light lands
        flat = Vector((d.x, d.y, 0.0)).normalized()
        target = Vector((mid[0] - 2.5 * flat.x, mid[1] - 2.5 * flat.y, 0.0))
        loc = Vector((target.x + 4.0 * front[0], target.y + 4.0 * front[1], 4.5))
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 28
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    # ---- render settings
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    return scene


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--texture", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--when", default="1990-11-03T17:00:00+00:00", help="ISO time with offset")
    ap.add_argument("--front-azimuth", type=float, default=150.0)
    ap.add_argument("--bend", type=float, default=60.0)
    ap.add_argument("--camera", choices=("front", "ground"), default="front")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    a = ap.parse_args(argv)
    when = datetime.fromisoformat(a.when).astimezone(timezone.utc)
    screen = Screen(bend_deg=a.bend, front_azimuth=a.front_azimuth)
    scene = build(screen, Path(a.texture).resolve(), when, a.camera, a.samples, (a.width, a.height))
    scene.render.filepath = str(Path(a.output).resolve())
    bpy.ops.render.render(write_still=True)
    az, el = sun_position(when)
    print(f"rendered {a.output}: sun az {az:.1f} el {el:.1f}, front {a.front_azimuth}, bend {a.bend}")


if __name__ == "__main__":
    main()
