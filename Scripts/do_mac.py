# Nhap nguoi mac dinh va do mac roi (giap samurai...) tu Blender vao Unreal: mo hinh, anh, vat lieu. Chay sau Scripts/nhan_vat.py, truoc Scripts/dieu_khien.py.
# Nguon: <project Blender>/blender/nhan_vat/<bo>/fbx/*.fbx + fbx/vat_lieu.json (tao bang samurai/lap_do.py --xuat) va <bo>/tex/*.png.
# Chay khi da dong Unreal:  UnrealEditor-Cmd.exe MysticSealUE.uproject -run=pythonscript -script=Scripts/do_mac.py      (dat NV_BO="Samurai" de chi nhap mot bo; them NV_MON="kiem,khien" de chi nhap kiem va khien cua bo do)
# Nhan vat moi: dung do ben Blender nhu samurai/, them mot dong vao BO o day, mot dong vao NHAN_VAT trong dieu_khien.py.
import unreal, os, sys, json, glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import nhan_vat as N
from nhan_vat import eal, at, bao
NV="/Game/NhanVat/"; E_=unreal.EditorSkeletalMeshLibrary
# ten bo: thu muc nguon, tien to ten anh va vat lieu, mo hinh theo xuong (tep fbx -> ten), mo hinh cung (kiem, khien)
BO={"NguoiMacDinh":dict(nguon="nguoi_mac_dinh",tien="ND",xuong={"nguoi":"SKM_Nguoi","toc":"SKM_Toc"},cung={}),
    "Samurai":dict(nguon="samurai",tien="SAM",xuong={"mu":"SKM_Mu","giap":"SKM_Giap","tay":"SKM_Tay","chan":"SKM_Chan"},cung={"kiem":"SM_Kiem","khien":"SM_Khien"})}


def nhap_bo(ten):
    B=BO[ten]; G=NV+ten+"/"; D=os.path.join(N.BL,"blender","nhan_vat",B["nguon"]); J=json.load(open(os.path.join(D,"fbx","vat_lieu.json"))); chon=[t for t in os.environ.get("NV_MON","").split(",") if t]
    if chon: B=dict(B,xuong={f:t for f,t in B["xuong"].items() if f in chon},cung={f:t for f,t in B["cung"].items() if f in chon}); J=J if B["xuong"] else {b:q for b,q in J.items() if b=="vu_khi"}
    if chon and not (B["xuong"] or B["cung"]): return bao(ten,"khong co mon nao trong NV_MON, bo qua")
    N.G,N.TEX,N.FBX,N.TIEN=G,os.path.join(D,"tex"),os.path.join(D,"fbx"),B["tien"]
    N.ANH={q["anh"] for q in J.values()}; T=N.anh(); mot=next(iter(T.values())); M=N.vat_lieu("M_NhanVat",mot); H=N.vat_lieu("M_NhanVat_HaiMat",mot,hai_mat=True); V=N.vat_lieu("M_NhanVat_Vai",mot,vai=True); K=dict(kin=M,hai_mat=H,vai=V)
    I={b:N.mi(b,T[q["anh"]],K[q["loai"]]) for b,q in J.items()}          # moi vat lieu MB_x ben Blender -> MI_<tien to>_x
    for f,t in B["xuong"].items():
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=False; o.import_textures=False; o.create_physics_asset=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.skeleton=unreal.load_asset(N.XUONG)
        d=o.skeletal_mesh_import_data; d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property("import_morph_targets",False); d.set_editor_property("use_t0_as_ref_pose",False); d.set_editor_property("update_skeleton_reference_pose",False)
        N.chay_nhap([N.nhap(os.path.join(N.FBX,f+".fbx"),G[:-1],o,t)]); sk=unreal.load_asset(G+t); N.gan_vat_lieu(sk,"materials",I); N.ban_nhe(sk); eal.save_loaded_asset(sk); b=sk.get_bounds(); bao(ten,t,"tam",b.origin,"nua kich thuoc",b.box_extent,"vat lieu",[str(m.get_editor_property("material_slot_name")) for m in sk.get_editor_property("materials")])
    for f,t in B["cung"].items():
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; d=o.static_mesh_import_data; d.set_editor_property("combine_meshes",True); d.set_editor_property("auto_generate_collision",False); d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        N.chay_nhap([N.nhap(os.path.join(N.FBX,f+".fbx"),G[:-1],o,t)]); x=unreal.load_asset(G+t); N.gan_vat_lieu(x,"static_materials",I); eal.save_loaded_asset(x); b=x.get_bounding_box(); bao(ten,t,"khung",b.min,b.max)
    eal.save_asset(N.XUONG,False)


if __name__=="__main__":
    unreal.SystemLibrary.execute_console_command(None,"Interchange.FeatureFlags.Import.FBX 0")
    for t in [t for t in os.environ.get("NV_BO","").split(",") if t] or BO: nhap_bo(t)
    bao("XONG")
