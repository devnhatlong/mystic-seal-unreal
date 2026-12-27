"""Chay trong Blender: xuat hinh cua map tu CHINH file .blend dang luu ra public/models/seal_path.glb cho Unreal.
Khong dung lai canh tu code va khong luu lai file .blend.
blender -b --factory-startup seal_path.blend --python xuat_glb.py"""
import bpy, json, os, struct, sys
sys.dont_write_bytecode = True
BL = os.path.dirname(os.path.abspath(bpy.data.filepath))
sys.path.insert(0, os.path.join(BL, "seal_path"))
import leaf_sides                               # khong nap kit.py / build.py: chung xoa sach canh dang mo
OUT = os.path.normpath(os.path.join(BL, "..", "public", "models", "seal_path.glb"))
TMP = OUT[:-4] + "_moi.glb"

leaf_sides.two_sided()
n = 0
for o in bpy.context.view_layer.objects:
    lay = o.type in {"MESH", "EMPTY", "CURVE", "SURFACE", "FONT"} and not any(k in o.name for k in ("FogVolume", "Preview"))
    if lay: o.hide_set(False); o.hide_viewport = False; o.hide_select = False; n += 1
    elif o.type not in {"LIGHT", "CAMERA"} and not any(k in o.name for k in ("FogVolume", "Preview")): print("XUAT BO QUA (Unreal khong nhan loai nay):", o.name, o.type)
    o.select_set(lay)
mod = any(o.modifiers for o in bpy.context.selected_objects)
bpy.ops.export_scene.gltf(filepath=TMP, export_format="GLB", use_selection=True, export_image_format="JPEG", export_animations=False, export_apply=mod)


def gop_anh(p):
    """Blender ghi moi vat lieu mot muc anh rieng, lam Unreal tao nhieu ban sao cua cung mot anh: gop lai."""
    b = open(p, "rb").read()
    k = struct.unpack("<I", b[12:16])[0]
    j, rest = json.loads(b[20:20 + k]), b[20 + k:]
    tx, new, idx = j.get("textures", []), [], {}

    def di(v):
        if isinstance(v, list): [di(x) for x in v]
        if not isinstance(v, dict): return
        for q, x in v.items():
            if isinstance(x, dict) and "index" in x and q.lower().endswith("texture"):
                t = tx[x["index"]]; key = json.dumps([t, "normal" in q.lower()], sort_keys=True)
                if key not in idx: idx[key] = len(new); new.append(t)
                x["index"] = idx[key]
            di(x)
    di(j.get("materials", []))
    if new: j["textures"] = new
    s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    with open(p, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 20 + len(s) + len(rest)) + struct.pack("<I4s", len(s), b"JSON") + s + rest)
    print("XUAT gop anh %d -> %d" % (len(tx), len(new)))


gop_anh(TMP)
os.replace(TMP, OUT)
print("XUAT %d vat, %.1f MB%s" % (n, os.path.getsize(OUT) / 1e6, ", co ap dung modifier" if mod else ""))
