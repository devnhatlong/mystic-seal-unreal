# Nhap (hoac nhap lai) seal_path.glb va seal_path_blockers.glb tu project Blender vao level SealPath.
# Moi vat do script dat mang the "MS_MAP:<ten doi tuong>". Lan sau chi vat co the khop dung ten moi bi thay,
# nen vat ban tu dat, ke ca ban nhan ban tu cay da cua map, deu duoc giu.
import unreal, sys, os, re, json, struct, time, zlib
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from ms import *
GLB=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../mystic-seal/public/models")).replace("\\","/")+"/"
MAP="/Game/SealPath/Maps/SealPath"; DST={"seal_path.glb":"/Game/SealPath/Map","seal_path_blockers.glb":"/Game/SealPath/Blockers"}
VL="/Game/SealPath/Map/seal_path/Materials"; ANH="/Game/SealPath/Map/seal_path/Textures"
eal=unreal.EditorAssetLibrary; A=eas(); t0=time.time()
# 1. kiem tra file truoc khi dong vao bat cu thu gi
for f in DST:
    p=GLB+f
    if not os.path.isfile(p): raise RuntimeError("Khong thay "+p)
    h=open(p,"rb").read(12)
    if h[:4]!=b"glTF" or struct.unpack("<I",h[8:12])[0]!=os.path.getsize(p): raise RuntimeError("File hong hoac chua tai du (Git LFS?): "+p)
# 2. go vat cu cua map, ghi nho vat lieu cua map ma ban da gan cho vat rieng
def so_co(): return sum(c.get_instance_count() for a in A.get_all_level_actors() if isinstance(a,unreal.InstancedFoliageActor) for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if not (c.static_mesh and c.static_mesh.get_path_name().startswith("/Game/SealPath/Co/")))      # khong dem co cua co_soi.py
gan=[]; luoi_rieng={}; co=0
if eal.does_asset_exist(MAP):
    if not les().load_level(MAP): raise RuntimeError("Khong mo duoc level")
    n=0; co=so_co()
    for a in A.get_all_level_actors():
        if cua_map(a) and a.get_actor_label()=="MS_Gio": continue                      # con giu cac so gio ban da chinh; dung_canh.py doc roi moi thay
        if cua_map(a): a.rename("MS_BO_%d"%n); A.destroy_actor(a); n+=1; continue    # doi ten truoc khi xoa: neu khong, co ban to len vat nay se bi Unreal xoa theo
        for c in a.get_components_by_class(unreal.MeshComponent):
            for i,m in enumerate(c.get_editor_property("override_materials")):
                if m and m.get_path_name().startswith(VL+"/"): gan.append((a,c.get_name(),i,m.get_path_name()))
            m0=c.static_mesh if isinstance(c,unreal.StaticMeshComponent) else None
            if m0 and m0.get_path_name().startswith("/Game/SealPath/Map/"): luoi_rieng.setdefault(m0.get_path_name(),(a.get_actor_label(),[q.get_path_name() for q in c.get_materials() if q]))
    L("bo %d vat cu"%n)
else:
    les().new_level(MAP,False); x=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()),"SealPath","co_da_dat.ghi")
    if os.path.isfile(x): os.remove(x)      # level moi: chua co khom co nao, so cu se lam script tuong ban da xoa het
# 3. xoa vat lieu va anh cu: Unreal bo qua chung khi nhap de, nen mau moi se khong sang. Chi xoa thu lan truoc script da nhap
SO=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()),"SealPath","da_nhap.ghi")      # khong dat duoi .json: Unreal tuong la du lieu moi va hoi nhap moi lan mo
CU=SO[:-4]+".json"      # ten cu
ke=lambda d: [x.split(".")[0] for x in eal.list_assets(d)] if eal.does_directory_exist(d) else []
doc=next((f for f in (SO,CU) if os.path.exists(f)),None); cu=set(json.load(open(doc))) if doc else set(ke(VL)+ke(ANH))
cua_ban=set(ke(VL)+ke(ANH))-cu
for d in (VL,ANH):
    x=[unreal.load_asset(q) for q in ke(d) if q in cu]
    if x and not eal.delete_loaded_assets(x): raise RuntimeError("Khong xoa duoc do cu trong "+d)
unreal.SystemLibrary.collect_garbage()
# 4. nhap
mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); moi=set()
with open(GLB+"seal_path.glb","rb") as b: k=struct.unpack("<I",b.read(20)[12:16])[0]; j=json.loads(b.read(k))
ten=lambda s: re.sub("[^0-9A-Za-z]","_",s)
can={ten(q["name"]):len({r.get("material") for r in j["meshes"][q["mesh"]]["primitives"]}) for q in j["nodes"] if "mesh" in q}       # so vat lieu moi vat that su dung
def thieu(a,f):
    c=a.static_mesh_component
    if not c.static_mesh: return True
    v=c.get_materials(); return f=="seal_path.glb" and sum(q is not None for q in v)<can.get(ten(a.get_actor_label()),len(v))
for f,dst in DST.items():
    n0=set(A.get_all_level_actors()); p=unreal.ImportAssetParameters(); p.is_automated=True; p.replace_existing=True
    ok=mgr.import_scene(dst,unreal.InterchangeManager.create_source_data(GLB+f),p)
    new=[a for a in A.get_all_level_actors() if a not in n0]; sm=[a for a in new if isinstance(a,unreal.StaticMeshActor)]
    if not ok or not sm: raise RuntimeError("Nhap %s that bai (ok=%s, %d vat)"%(f,ok,len(sm)))
    trong=[a.get_actor_label() for a in sm if thieu(a,f)]
    if trong: raise RuntimeError("Vat thieu luoi hoac vat lieu: %s"%trong[:8])
    moi|={a.static_mesh_component.static_mesh.get_path_name().split(".")[0] for a in sm}
    for a in new:
        if a.get_class().get_name()=="Actor" and a.get_actor_label()=="PlayerStart": A.destroy_actor(a)
        else: danh_dau(a)
    L("%s ok=%s, %s, %.0fs"%(f,ok,dict(Counter(a.get_class().get_name() for a in new)),time.time()-t0))
for a,t,i,p in gan:
    c=next((x for x in a.get_components_by_class(unreal.MeshComponent) if x.get_name()==t),None); m=unreal.load_asset(p) if eal.does_asset_exist(p) else None
    if c and m: c.set_material(i,m)
    else: L("CHU Y: vat %s dung vat lieu %s nhung vat lieu nay khong con trong map"%(a.get_actor_label(),p))
for x,(t,v) in luoi_rieng.items():
    mat=[q for q in v if not eal.does_asset_exist(q)]
    if mat: L("CHU Y: vat %s dung vat lieu %s nhung vat lieu nay khong con trong map"%(t,mat))
if so_co()<co: raise RuntimeError("Co ban to trong Unreal bi mat: %d -> %d"%(co,so_co()))
# hinh va cham cua da (khoi goc phang, khong ve ra): dung_canh.py gan vao tung mo hinh
VC=GLB+"seal_path_va_cham.glb"; di_cung=False; vc={}
if os.path.isfile(VC):
    with open(VC,"rb") as b: k=struct.unpack("<I",b.read(20)[12:16])[0]; cua=json.loads(b.read(k))["asset"].get("extras",{}).get("cua")
    with open(GLB+"seal_path.glb","rb") as b: di_cung=cua==zlib.crc32(b.read())
    if not di_cung: L("CHU Y: seal_path_va_cham.glb khong di cung seal_path.glb nay, nen da se va cham theo dung hinh nhin thay. Chay lai lenh cap nhat, khong kem -BoQuaXuat")
if di_cung:
    n0=set(A.get_all_level_actors()); p=unreal.ImportAssetParameters(); p.is_automated=True; p.replace_existing=True
    ok=mgr.import_scene("/Game/SealPath/VaCham",unreal.InterchangeManager.create_source_data(VC),p); new=[a for a in A.get_all_level_actors() if a not in n0]
    sm=[a for a in new if isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh]
    if not ok or not sm: raise RuntimeError("Nhap hinh va cham that bai")
    vc={ten(a.get_actor_label())[3:]:a.static_mesh_component.static_mesh.get_path_name().split(".")[0] for a in sm}      # ten vat -> hinh va cham
    moi|={x.split(".")[0] for x in eal.list_assets("/Game/SealPath/VaCham",True)}
    for a in new: A.destroy_actor(a)
    L("hinh va cham: %d, %.0fs"%(len(sm),time.time()-t0))
# 5. chi luu level va thu vua nhap. Do rieng cua ban dang bi trong anh/vat lieu trong bo nho, neu luu se hong; ban tren dia van dung
nhap=[x for x in ke(VL)+ke(ANH) if x not in cua_ban]
moi|=set(nhap)|{x.split(".")[0] for d in DST.values() for x in eal.list_assets(d,True) if str(eal.find_asset_data(x).asset_class_path.asset_name)=="InterchangeSceneImportAsset"}
hong=[x for x in sorted(moi) if not eal.save_asset(x,False)]
if hong or not les().save_current_level(): raise RuntimeError("Khong luu duoc %s"%hong[:5])
json.dump(sorted(nhap),open(SO,"w"),indent=0); json.dump(vc,open(os.path.join(os.path.dirname(SO),"va_cham.ghi"),"w"),indent=0)      # dung_canh.py doc file nay
with open(GLB+"seal_path.glb","rb") as b: ma=zlib.crc32(b.read())
json.dump(ma,open(os.path.join(os.path.dirname(SO),"ban_map.ghi"),"w"))      # map dang nam trong Unreal la ban nao: co_soi.py chi rai lai co khi cho moc di cung ban nay
for f in (CU,os.path.join(os.path.dirname(SO),"va_cham.json")):
    if os.path.isfile(f): os.remove(f)
L("luu xong %d mo hinh, vat lieu, anh; gan lai %d vat lieu cho vat rieng; giu %d vat lieu/anh rieng; co ban to %d cay"%(len(moi),len(gan),len(cua_ban),co))
