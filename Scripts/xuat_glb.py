"""Chay trong Blender: xuat hinh cua map tu CHINH file .blend dang luu ra public/models/seal_path.glb cho Unreal.
Khong dung lai canh tu code va khong luu lai file .blend.
blender -b --factory-startup seal_path.blend --python xuat_glb.py"""
import bpy, json, os, struct, sys, time, zlib
sys.dont_write_bytecode = True
BL = os.path.dirname(os.path.abspath(bpy.data.filepath))
sys.path.insert(0, os.path.join(BL, "seal_path"))
import leaf_sides                               # khong nap kit.py / build.py: chung xoa sach canh dang mo
OUT = os.path.normpath(os.path.join(BL, "..", "public", "models", "seal_path.glb"))
TMP = OUT[:-4] + "_moi.glb"

from natural import dau                         # chi dung mot ham do; natural.py khong dung den canh khi nap
TAY = {o.name for o in bpy.context.scene.objects if o.type == "MESH" and o.get("va_cham") and (o.get("va_cham_dau") != dau(o.data) or o.modifiers)}      # ban da sua luoi bang tay; tinh truoc khi xuat vi luc xuat luoi co the bi doi
leaf_sides.two_sided(wind=False)               # la co co gio: vat lieu M_CoCay (gio.py) tu ve hai mat
n = 0
for o in bpy.context.view_layer.objects:
    lay = o.type in {"MESH", "EMPTY", "CURVE", "SURFACE", "FONT"} and not any(k in o.name for k in ("FogVolume", "Preview", "GrassField"))
    if lay: o.hide_set(False); o.hide_viewport = False; o.hide_select = False; n += 1
    elif o.type not in {"LIGHT", "CAMERA"} and not any(k in o.name for k in ("FogVolume", "Preview", "GrassField")): print("XUAT BO QUA (Unreal khong nhan loai nay):", o.name, o.type)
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
for lan in range(20):                          # file cu co the dang bi chuong trinh khac doc (quet virus, xem truoc...): doi roi thu lai
    try: os.replace(TMP, OUT); break
    except PermissionError:
        if lan == 19: raise
        time.sleep(1)
# Hinh va cham: da nhin thi mon canh, nhung chan nhan vat cham vao khoi da goc phang (mep vat nho lam nhan vat vuong). natural.py cat san vao tung vat.
VC = OUT[:-4] + "_va_cham.glb"
bpy.ops.object.select_all(action="DESELECT"); k = 0
for o in list(bpy.context.scene.objects):
    m = o.get("va_cham")
    if o.type != "MESH" or not m: continue
    if o.name in TAY: print("XUAT %s da duoc sua bang tay: va cham theo dung hinh moi" % o.name); continue
    c = bpy.data.objects.new("VC_" + o.name, m); m.name = "VC_" + o.name; bpy.context.scene.collection.objects.link(c); c.select_set(True); k += 1
if k:
    bpy.ops.export_scene.gltf(filepath=VC, export_format="GLB", use_selection=True, export_animations=False, export_normals=False, export_texcoords=False, export_materials="NONE")
    with open(OUT, "rb") as f: crc = zlib.crc32(f.read())
    b = open(VC, "rb").read(); n0 = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n0]); j["asset"]["extras"] = {"cua": crc}      # ghi ro di cung ban seal_path.glb nao
    s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    with open(VC, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 20 + len(s) + len(b) - 20 - n0) + struct.pack("<I4s", len(s), b"JSON") + s + b[20 + n0:])
    print("XUAT %d hinh va cham, %.1f MB" % (k, os.path.getsize(VC) / 1e6))
elif os.path.exists(VC): os.remove(VC)
import blades
with open(OUT, "rb") as f: cua = zlib.crc32(f.read())
blades.xuat(os.path.dirname(OUT), cua)              # co tung soi: mau khom + diem moc, co_soi.py ve bang Foliage
print("XUAT %d vat, %.1f MB%s" % (n, os.path.getsize(OUT) / 1e6, ", co ap dung modifier" if mod else ""))
