# Nhap nhan vat Hoang Hiep va bo dong tac dung chung tu Blender vao Unreal: mo hinh, kiem, khien, vat lieu, dong tac.
# Nguon: <project Blender>/blender/nhan_vat/hoang_hiep/: fbx/ (tao bang xuat_unreal.py trong do) va tex/*.png.
# Chay khi da dong Unreal:  UnrealEditor-Cmd.exe MysticSealUE.uproject -run=pythonscript -script=Scripts/nhan_vat.py
# Dat bien NV_PHAN truoc khi chay de chi lam mot phan: "mau" (mo hinh, vat lieu) hoac "dong" (dong tac; kem NV_TEN="DanhManh,Chay" neu chi vai cai).
# Dong tac nam trong Content/NhanVat/Chung, tren bo xuong SK_Mannequin nen nhan vat nao dung bo xuong do cung dien duoc. Dieu khien (Blueprint, phim bam) do Scripts/dieu_khien.py dung rieng, chay file nay khong dung toi.
import unreal, os, glob, json
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
CHUNG="/Game/NhanVat/Chung/"; G="/Game/NhanVat/HoangHiep/"; XUONG="/Game/Characters/Mannequins/Meshes/SK_Mannequin"
HERE=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(HERE,"..","..")
BL=os.environ.get("NV_NGUON") or next((os.path.join(GOC,d) for d in ("mystic-seal-blender","mystic-seal") if os.path.isdir(os.path.join(GOC,d))),"")
NGUON=os.path.join(BL,"blender","nhan_vat","hoang_hiep"); FBX=os.path.join(NGUON,"fbx"); TEX=os.path.join(NGUON,"tex")
TIEN="HH"                                                              # tien to ten anh, vat lieu; Scripts/do_mac.py dung lai cac ham o day voi tien to khac
ANH={"than","vat","tay","chan","dau","mat","vu_khi","choang","khan"}          # bo anh dung den (mu sat dung chung anh voi dau)
HAI_MAT={"than","vat","tay","chan"}; VAI={"choang","khan"}                     # giap la vo mong: ve ca mat trong; ao choang, khan: mep rach theo kenh alpha
SANG={}                                                                 # do sang ban dau cua tung vat lieu (1 la nhu trong Blender); sau do chinh o SangMau trong MI_...
LAP={"DungTho","ChienDau","DoKhien","DiToi","DiLui","DiTrai","DiPhai","TrenKhong","Di","Chay","ChayNhanh"}; LAP|={"TayKhong_"+t for t in ("DungTho","Di","Chay","ChayNhanh","DiLui","DiTrai","DiPhai","TrenKhong","NgoiNghi")}
BAC={d+t:h for d in ("","TayKhong_") for t,h in (("LenBac",.625),("XuongBac",-.625),("ChayLenBac",.625),("ChayXuongBac",-.625))}          # di tren cau thang: do doc (cao / sau) ghi vao duong cong DoDoc cua dong tac, CR_BanChan doc de chinh ban chan
DUNG_YEN={"DungTho","ChienDau","DoKhien","TayKhong_DungTho"}          # duong cong DungYen = 1: dung giua cau thang thi CR_BanChan thu hai chan lai gan nhau
BAC|={"TN_"+t:h for t,h in BAC.items() if h<0 or t[:3]=="Tay"}; LAP|={"TN_"+t for t in ("DungTho","Di","DoKhien","DiToi","DiLui","DiTrai","DiPhai","Ngoi","NgoiDi","TrenKhong")}|{"TN_TayKhong_"+t for t in ("DungTho","Di","Chay","ChayNhanh","Ngoi","NgoiDi")}; DUNG_YEN|={"TN_DungTho","TN_DoKhien","TN_Ngoi","TN_TayKhong_DungTho","TN_TayKhong_Ngoi"}          # TN_: bo dang tu nhien (bo_tn.py ben Blender)
LAP|=set(BAC)|{"Thang_Len","Thang_Xuong","Thang_Dung","Thang_DungP"}
DUNG_IM=LAP|{"VeDungTho","GioKhienDung","Thang_Bam","Thang_Roi","Thang_LenDinh","Thang_XuongDinh"}|{"NhayLen","TiepDat","TayKhong_NhayLen","TayKhong_TiepDat","GioKhien","HaKhien"}          # cac dong tac do may trang thai dien: goc dung tai cho, toc do do nhan vat lo. Con lai: goc tu di (root motion)
bao=lambda *a: unreal.log_warning("HH "+" ".join(str(x) for x in a))


def nhap(tep,cho,opt=None,ten=None):
    t=unreal.AssetImportTask(); t.filename=os.path.normpath(tep); t.destination_path=cho; t.automated=True; t.replace_existing=True; t.replace_existing_settings=True; t.save=False
    if ten: t.destination_name=ten
    if opt: t.options=opt
    return t

def chay_nhap(T):
    at.import_asset_tasks(T); hong=[os.path.basename(t.filename) for t in T if not list(t.imported_object_paths)]
    if hong: raise RuntimeError("HH khong nhap duoc: "+", ".join(hong))

def anh():
    T=[]; r={}; C=unreal.TextureCompressionSettings
    for p in sorted(glob.glob(os.path.join(TEX,"*.png"))):
        b,k=os.path.basename(p)[:-4].rsplit("_",1)
        if b in ANH and k in ("BC","N","ORM"): T.append((b,k,nhap(p,G+"Anh",ten="T_%s_%s_%s"%(TIEN,b,k))))
    chay_nhap([t for _,_,t in T])
    for b,k,t in T:
        x=unreal.load_asset(str(t.imported_object_paths[0])); x.set_editor_property("srgb",k=="BC"); x.set_editor_property("compression_settings",{"BC":C.TC_DEFAULT,"N":C.TC_NORMALMAP,"ORM":C.TC_MASKS}[k])
        if k=="N": x.set_editor_property("flip_green_channel",True)          # Blender: OpenGL, Unreal: DirectX
        eal.save_loaded_asset(x); r.setdefault(b,{})[k]=x
    return r

def vat_lieu(ten,t,hai_mat=False,vai=False):
    """Vat lieu goc dung chung cho moi nhan vat. Da co thi giu nguyen."""
    p=CHUNG+"VatLieu/"+ten
    if eal.does_asset_exist(p): return unreal.load_asset(p)
    m=at.create_asset(ten,CHUNG+"VatLieu",unreal.Material,unreal.MaterialFactoryNew()); P=unreal.MaterialProperty; S=unreal.MaterialSamplerType
    def e(c,x,y,**k):
        n=mel.create_material_expression(m,c,x,y)
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def tx(n,y,s,k): return e(unreal.MaterialExpressionTextureSampleParameter2D,-900,y,parameter_name=n,sampler_type=s,texture=t[k])
    so=lambda n,v,x,y: e(unreal.MaterialExpressionScalarParameter,x,y,parameter_name=n,default_value=v)
    def nhan(a,ao,b,x,y): n=e(unreal.MaterialExpressionMultiply,x,y); mel.connect_material_expressions(a,ao,n,"A"); mel.connect_material_expressions(b,"",n,"B"); return n
    bc=tx("Mau",-400,S.SAMPLERTYPE_COLOR,"BC"); nm=tx("PhapTuyen",0,S.SAMPLERTYPE_NORMAL,"N"); orm=tx("ORM",400,S.SAMPLERTYPE_MASKS,"ORM")
    mel.connect_material_property(nhan(bc,"RGB",so("SangMau",1.,-900,-560),-450,-400),"",P.MP_BASE_COLOR); mel.connect_material_property(nm,"RGB",P.MP_NORMAL)
    mel.connect_material_property(orm,"R",P.MP_AMBIENT_OCCLUSION); mel.connect_material_property(nhan(orm,"G",so("Nham",1.,-900,660),-450,400),"",P.MP_ROUGHNESS); mel.connect_material_property(orm,"B",P.MP_METALLIC)
    m.set_editor_property("used_with_skeletal_mesh",True); m.set_editor_property("two_sided",hai_mat or vai)
    if vai: m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("opacity_mask_clip_value",.4); mel.connect_material_property(bc,"A",P.MP_OPACITY_MASK)
    mel.recompile_material(m); eal.save_loaded_asset(m); return m

def mi(b,t,cha):
    ten="MI_%s_%s"%(TIEN,b); p=G+"VatLieu/"+ten; co=eal.does_asset_exist(p); i=unreal.load_asset(p) if co else at.create_asset(ten,G+"VatLieu",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(i,cha)
    for n,k in (("Mau","BC"),("PhapTuyen","N"),("ORM","ORM")): mel.set_material_instance_texture_parameter_value(i,n,t[k])
    if not co: mel.set_material_instance_scalar_parameter_value(i,"SangMau",SANG.get(b,1.))          # so ban da chinh trong Unreal thi giu nguyen
    mel.update_material_instance(i); eal.save_loaded_asset(i); return i

def gan_vat_lieu(x,thuoc,I):
    ds=[]; thieu=[]
    for s in x.get_editor_property(thuoc):
        n=str(s.get_editor_property("material_slot_name" if thuoc=="materials" else "imported_material_slot_name")); n=n[3:] if n.startswith("MB_") else n; n=n.split(".")[0]; n="dau" if n=="mu" and n not in I else n
        s.set_editor_property("material_interface",I[n]) if n in I else thieu.append(n); ds.append(s)
    x.set_editor_property(thuoc,ds)
    if thieu: raise RuntimeError("HH thieu vat lieu cho: %s"%thieu)

def ban_nhe(sk):
    """Hai ban nhe cho luc nhin xa."""
    ten="LOD_"+G.split("/")[-2]; p=G+ten
    if eal.does_asset_exist(p): d=unreal.load_asset(p)
    else: f=unreal.DataAssetFactory(); f.set_editor_property("data_asset_class",unreal.SkeletalMeshLODSettings); d=at.create_asset(ten,G[:-1],unreal.SkeletalMeshLODSettings,f)
    L=[]
    for man,tam in ((1.,1.),(.22,.4),(.09,.15)):
        q=unreal.SkeletalMeshLODGroupSettings(); q.set_editor_property("screen_size",unreal.PerPlatformFloat(default=man)); r=q.get_editor_property("reduction_settings"); r.set_editor_property("num_of_triangles_percentage",tam); q.set_editor_property("reduction_settings",r); L.append(q)
    d.set_editor_property("lod_groups",L); eal.save_loaded_asset(d); sk.set_editor_property("lod_settings",d); E=unreal.EditorSkeletalMeshLibrary
    bao("ban nhe cho luc nhin xa",E.regenerate_lod(sk,3,True,False),[E.get_num_verts(sk,i) for i in range(E.get_lod_count(sk))])

def mo_hinh():
    T=anh(); M=vat_lieu("M_NhanVat",T["dau"]); H=vat_lieu("M_NhanVat_HaiMat",T["than"],hai_mat=True); V=vat_lieu("M_NhanVat_Vai",T["choang"],vai=True); I={b:mi(b,t,V if b in VAI else H if b in HAI_MAT else M) for b,t in T.items()}
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=False; o.import_textures=False; o.create_physics_asset=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.skeleton=unreal.load_asset(XUONG)
    d=o.skeletal_mesh_import_data; d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property("import_morph_targets",False); d.set_editor_property("use_t0_as_ref_pose",False); d.set_editor_property("update_skeleton_reference_pose",False)
    chay_nhap([nhap(os.path.join(FBX,"hoang_hiep.fbx"),G[:-1],o,"SKM_HoangHiep")]); sk=unreal.load_asset(G+"SKM_HoangHiep"); gan_vat_lieu(sk,"materials",I); ban_nhe(sk)
    for ten,t in (("kiem","SM_Kiem"),("khien","SM_Khien")):
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
        d=o.static_mesh_import_data; d.set_editor_property("combine_meshes",True); d.set_editor_property("auto_generate_collision",False); d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        chay_nhap([nhap(os.path.join(FBX,ten+".fbx"),G[:-1],o,t)]); x=unreal.load_asset(G+t); gan_vat_lieu(x,"static_materials",I); eal.save_loaded_asset(x); b=x.get_bounding_box(); bao(t,"khung",b.min,b.max)
    eal.save_loaded_asset(sk); eal.save_asset(XUONG,False); b=sk.get_bounds(); bao("mo hinh",sk.get_name(),"tam",b.origin,"nua kich thuoc",b.box_extent,"bo xuong",sk.skeleton.get_path_name())

def dong_tac():
    chon=[t for t in os.environ.get("NV_TEN","").split(",") if t]; F=[p for p in sorted(glob.glob(os.path.join(FBX,"dong_tac","*.fbx"))) if not chon or os.path.basename(p)[:-4] in chon]; D=CHUNG+"DongTac"; T=[]
    if not F: raise RuntimeError("HH khong thay dong tac nao trong "+os.path.join(FBX,"dong_tac"))
    sk=unreal.load_asset(XUONG); mau=unreal.load_asset(G+"SKM_HoangHiep")
    for p in F:
        o=unreal.FbxImportUI(); o.import_mesh=False; o.import_as_skeletal=False; o.import_animations=True; o.import_materials=False; o.import_textures=False; o.skeleton=sk; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION; o.automated_import_should_detect_type=False
        d=o.anim_sequence_import_data; d.set_editor_property("import_bone_tracks",True); d.set_editor_property("remove_redundant_keys",False); T.append(nhap(p,D,o))
    chay_nhap(T)
    for p in F:
        t=os.path.basename(p)[:-4]; a=unreal.load_asset(D+"/"+t); di=t not in DUNG_IM and (t[:3]!="TN_" or t[-5:]=="LanNe" or t=="TN_ChemLan")
        a.set_editor_property("enable_root_motion",di); a.set_editor_property("force_root_lock",not di); a.set_editor_property("loop",t in LAP)
        for ten,so in [("DoDoc",BAC.get(t))]*(t in BAC)+[("DungYen",1.)]*(t in DUNG_YEN):
            A=unreal.AnimationLibrary; F_=unreal.RawCurveTrackTypes.RCT_FLOAT
            if not A.does_curve_exist(a,ten,F_): A.add_curve(a,ten,F_,False)
            A.add_float_curve_key(a,ten,0.,so)
        if t in BAC:          # LuoiBac: giua mat bac (theo dong tac) cach goc nhan vat bao nhieu cm o tung luc; BP_NhanVatChung.DoBac doc de canh cho chan roi dung giua bac
            l=json.load(open(os.path.join(NGUON,"fbx","luoi_bac.json")))[t]; ten="LuoiBac"
            if A.does_curve_exist(a,ten,F_): A.remove_curve(a,ten)
            A.add_curve(a,ten,F_,False); A.add_float_curve_key(a,ten,0.,l["giua"]); A.add_float_curve_key(a,ten,a.get_play_length(),l["giua"]-l["vong"])
        if mau: a.set_preview_skeletal_mesh(mau) if hasattr(a,"set_preview_skeletal_mesh") else None
        eal.save_loaded_asset(a)
    bao("dong tac",len(F))

if __name__=="__main__":
    unreal.SystemLibrary.execute_console_command(None,"Interchange.FeatureFlags.Import.FBX 0"); P=os.environ.get("NV_PHAN","")
    if P in ("","mau"): mo_hinh()
    if P in ("","dong"): dong_tac()
    bao("XONG")
