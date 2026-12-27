"""Chay trong Blender: lay den, camera, bau troi va cac tam sang/suong cua map Seal Path cho Unreal.
blender -b --factory-startup seal_path.blend --python lay_tu_blender.py -- <thu muc du_lieu>"""
import bpy, json, sys, math
from mathutils import Vector
OUT = sys.argv[-1].rstrip("/\\") + "/"
S = bpy.context.scene
R = lambda v: [round(float(x), 4) for x in v]

# 1. den va camera
out = {"lights": [], "cams": []}
for o in S.objects:
    M = o.matrix_world
    d = R(M.to_3x3() @ Vector((0, 0, -1)))
    if o.type == "LIGHT" and not o.hide_render:
        l = o.data
        mau = [a * b for a, b in zip(l.color, l.temperature_color)] if l.use_temperature else l.color
        out["lights"].append(dict(name=o.name, type=l.type, energy=l.energy * 2 ** l.exposure, color=R(mau), loc=R(M.translation), dir=d,
                                  size=getattr(l, "shadow_soft_size", None), spot=getattr(l, "spot_size", None), blend=getattr(l, "spot_blend", None),
                                  area=[getattr(l, "size", None), getattr(l, "size_y", None), getattr(l, "shape", None)],
                                  shadow=l.use_shadow, cut=[l.use_custom_distance, l.cutoff_distance]))
    if o.type == "CAMERA":
        out["cams"].append(dict(name=o.name, loc=R(M.translation), dir=d, up=R(M.to_3x3() @ Vector((0, 1, 0))), fov=o.data.angle_x))
s = S.objects.get("PlayerStart")
if s: out["start"] = dict(loc=R(s.matrix_world.translation), dir=R(s.matrix_world.to_3x3() @ Vector((0, 1, 0))))
FX = ["FogVolumeRays", "FogVolumeRaysPanes", "FogVolumeRaysVeinHalo", "FogVolumeRaysBank", "FogVolumeRaysHalo", "FogVolumeRaysMist.001", "FogVolumeRaysMistFront"]
out["fx"] = [n.replace(".", "_") for n in FX if n in bpy.data.objects]
json.dump(out, open(OUT + "scene.json", "w"), indent=0)
print("LAY den", len(out["lights"]), "camera", len(out["cams"]))

# 2. cac tam sang vang quanh Vet Nut va man suong chan troi (khong nam trong seal_path.glb)
for o in bpy.data.objects: o.select_set(False)
for n in FX:
    o = bpy.data.objects.get(n)
    if not o: print("LAY thieu tam", n); continue
    o.hide_set(False); o.hide_viewport = False; o.hide_select = False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + "seal_path_fx.glb", export_format="GLB", use_selection=True, export_materials="PLACEHOLDER", export_apply=True)

# 3. bau troi: giu lai moi world, ve thanh anh 360 do
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); S.collection.objects.link(o); S.camera = o
o.rotation_euler = (math.pi / 2, 0, 0)          # giua anh nhin theo +Y cua Blender
c.type = "PANO"
try: c.panorama_type = "EQUIRECTANGULAR"
except Exception: c.cycles.panorama_type = "EQUIRECTANGULAR"
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 8; S.cycles.use_denoising = False
S.render.threads_mode = "FIXED"; S.render.threads = 4
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 2048, 1024, 100
S.render.use_compositing = False; S.render.use_sequencer = False
S.render.image_settings.file_format = "HDR"; S.render.filepath = OUT + "T_SealSky.hdr"
bpy.ops.render.render(write_still=True)
print("LAY xong")
