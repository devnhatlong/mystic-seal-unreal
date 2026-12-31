# Dua Boss 1 "Quai Giap" tu Blender vao Unreal: nhap FBX + anh, dung vat lieu, Blueprint BP_Boss1_QuaiGiap, dat truoc tuong trong map Seal Path.
# Nguon: <project Blender>/blender/boss/boss_1_quai_giap/: boss_1_quai_giap.fbx va tex/*.png (tao bang lap_rap.py trong do).
# Chay khi da dong Unreal:  UnrealEditor-Cmd.exe MysticSealUE.uproject -run=pythonscript -script=Scripts/boss_1_quai_giap.py
# Dat bien BOSS_SANG_MOI=1 truoc khi chay neu muon dua SangMau cua moi vat lieu ve bang SANG ben duoi; binh thuong so da chinh trong Unreal duoc giu nguyen.
# Tat ca nam trong Content/Boss/Boss1_QuaiGiap, ngoai Content/SealPath, nen lenh cap nhat map khong dung toi. Chay lai thi nhap lai mo hinh, cho dung boss ban da keo di van giu nguyen.
import unreal, os, re, glob
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
G="/Game/Boss/Boss1_QuaiGiap/"; MAP="/Game/SealPath/Maps/SealPath"; TEN="Boss1_QuaiGiap"
HERE=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(HERE,"..","..")
BL=os.environ.get("BOSS_NGUON") or next((os.path.join(GOC,d) for d in ("mystic-seal-blender","mystic-seal") if os.path.isdir(os.path.join(GOC,d))),"")
NGUON=os.path.join(BL,"blender","boss","boss_1_quai_giap")
FBX=os.environ.get("BOSS_FBX") or os.path.join(NGUON,"boss_1_quai_giap.fbx"); TEX=os.path.join(NGUON,"tex")
TO=float(re.search(r"^CO_BOSS *= *([\d.]+)",open(os.path.join(NGUON,"khung.py"),encoding="utf-8").read(),re.M).group(1))      # boss to gap may lan so do goc: chi sua o khung.py ben Blender, xuat lai FBX roi chay lai file nay. Moi so do duoi day la so do goc, luc dung moi nhan TO
CHO=unreal.Vector(-3600,-8450,-60.2); HUONG=90.      # giua san an, truoc tuong, mat nhin ra loi nguoi choi di toi (+Y)
HO=2.15                                            # Unreal luon giu khoi va cham cach san chung nay, ha mo hinh xuong bu lai cho chan cham san
CAO,RONG=215.*TO,215.*TO                            # nua chieu cao va ban kinh khoi va cham quanh than. Khien va sau chan co khoi chan rieng (CHAN)
CAO_BAN_1=172.                                      # chieu cao khoi va cham cua ban boss dau tien, luc chua ghi the CAO= len boss trong map
# khoi chan rieng: ten: (vi tri tinh tu giua khoi va cham, xoay quanh truc dung, nua kich thuoc). Hop cho khien, cot tron (ban kinh, nua cao) cho chan
CAO_MO_HINH=293.                                    # chieu cao mo hinh theo so do goc, de bao khi FBX va CO_BOSS khong cung co
CHAN={"ChanKhien":((130,-195,-76),-35.5,(14,62,130)),**{"ChanChan%d"%i:((x,y,-125),0,(30,90)) for i,(x,y) in enumerate(((71,202),(136,-136),(-50,228),(-52,-220),(-174,150),(-174,-150)))}}
# den rieng cua boss (kenh 2: chi chieu boss, khong doi anh sang map). ten: (vi tri, diem nhin) tinh tu giua khoi va cham, X la huong mat, Y la ben phai boss; cd, mau, do bong
DEN={"DenMat":((680,40,190),(60,0,-45),165.,(.95,.93,.92),True),"DenVienLanh":((-460,470,370),(0,0,-20),240.,(.5,.82,1.),True),"DenCong":((-160,-700,130),(0,0,-30),60.,(1.,.78,.42),False)}
SANG={"mai":1.4,"mai_trong":1.0,"chan_giap":2.0,"dau_mu":1.2,"than_vai":1.2,"vu_khi_khien":1.3,"dau_mat":.75,"tay":.75,"chan_thit":.85,"vu_khi_dao":1.25}        # do sang ban dau cua tung vat lieu trong canh toi; sau do chinh o SangMau trong MI_...
LUA=6.                                             # do sang cua than hong; sau do chinh o SangLua trong MI_...
bao=lambda *a: unreal.log_warning("BOSS "+" ".join(str(x) for x in a))

def nhap(tep,cho,opt=None,ten=None):
    t=unreal.AssetImportTask(); t.filename=os.path.normpath(tep); t.destination_path=cho; t.automated=True; t.replace_existing=True; t.replace_existing_settings=True; t.save=False
    if ten: t.destination_name=ten
    if opt: t.options=opt
    at.import_asset_tasks([t]); return [str(p) for p in t.imported_object_paths]

def anh():
    r={}
    for p in sorted(glob.glob(os.path.join(TEX,"*.png"))):
        n=os.path.basename(p)[:-4]; b,k=n.rsplit("_",1)
        if b.startswith("_") or k not in ("BC","N","ORM","E"): continue
        q=nhap(p,G+"Anh",ten="T_"+n); t=unreal.load_asset(q[0]); C=unreal.TextureCompressionSettings
        t.set_editor_property("srgb",k in ("BC","E")); t.set_editor_property("compression_settings",{"BC":C.TC_DEFAULT,"E":C.TC_DEFAULT,"N":C.TC_NORMALMAP,"ORM":C.TC_MASKS}[k])
        if k=="N": t.set_editor_property("flip_green_channel",True)          # Blender: OpenGL, Unreal: DirectX
        eal.save_loaded_asset(t); r.setdefault(b,{})[k]=t
    return r

def vat_lieu(ten,vai,t,lua=False):
    """Vat lieu goc, t: bo anh mac dinh (phai dung loai voi o lay mau, neu khong Unreal bao loi va hien vat lieu xam). Da co thi giu nguyen."""
    p=G+"VatLieu/"+ten
    if eal.does_asset_exist(p): return unreal.load_asset(p)
    m=at.create_asset(ten,G+"VatLieu",unreal.Material,unreal.MaterialFactoryNew())
    P=unreal.MaterialProperty; S=unreal.MaterialSamplerType
    def e(c,x,y,**k):
        n=mel.create_material_expression(m,c,x,y)
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def tx(n,y,s,k): return e(unreal.MaterialExpressionTextureSampleParameter2D,-900,y,parameter_name=n,sampler_type=s,texture=t[k])
    so=lambda n,v,x,y: e(unreal.MaterialExpressionScalarParameter,x,y,parameter_name=n,default_value=v)
    def nhan(a,ao,b,bo,x,y): n=e(unreal.MaterialExpressionMultiply,x,y); mel.connect_material_expressions(a,ao,n,"A"); mel.connect_material_expressions(b,bo,n,"B"); return n
    bc=tx("Mau",-400,S.SAMPLERTYPE_COLOR,"BC"); nm=tx("PhapTuyen",0,S.SAMPLERTYPE_NORMAL,"N"); orm=tx("ORM",400,S.SAMPLERTYPE_MASKS,"ORM")
    mel.connect_material_property(nhan(bc,"RGB",so("SangMau",1.,-900,-560),"",-450,-400),"",P.MP_BASE_COLOR); mel.connect_material_property(nm,"RGB",P.MP_NORMAL)
    mel.connect_material_property(orm,"R",P.MP_AMBIENT_OCCLUSION); mel.connect_material_property(nhan(orm,"G",so("Nham",1.,-900,660),"",-450,400),"",P.MP_ROUGHNESS); mel.connect_material_property(orm,"B",P.MP_METALLIC)
    if lua: E=tx("Lua",900,S.SAMPLERTYPE_COLOR,"E"); mel.connect_material_property(nhan(E,"RGB",so("SangLua",LUA,-900,1160),"",-450,900),"",P.MP_EMISSIVE_COLOR)      # than hong trong ke nut
    m.set_editor_property("used_with_skeletal_mesh",True)
    if vai: m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided",True); m.set_editor_property("opacity_mask_clip_value",.4); mel.connect_material_property(bc,"A",P.MP_OPACITY_MASK)
    mel.recompile_material(m); eal.save_loaded_asset(m); return m

def mi(b,t,cha):
    p=G+"VatLieu/MI_"+b; co=eal.does_asset_exist(p); i=unreal.load_asset(p) if co else at.create_asset("MI_"+b,G+"VatLieu",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(i,cha)
    for n,k in (("Mau","BC"),("PhapTuyen","N"),("ORM","ORM"),("Lua","E")):
        if k in t: mel.set_material_instance_texture_parameter_value(i,n,t[k])
    if not co or os.environ.get("BOSS_SANG_MOI")=="1": mel.set_material_instance_scalar_parameter_value(i,"SangMau",SANG.get(b,1.))
    mel.update_material_instance(i); eal.save_loaded_asset(i); return i

SK=G+"SK_Boss1_QuaiGiap"

def kiem_truoc():
    """Dung lai truoc khi doi bat cu thu gi, neu thieu file nguon hoac boss dang duoc dung o noi khac."""
    if not os.path.isfile(FBX): raise RuntimeError("BOSS khong thay file "+FBX)
    if eal.does_asset_exist(SK+"_Skeleton"):
        ngoai=sorted({str(p) for a in ("_Skeleton","_Anim","") if eal.does_asset_exist(SK+a) for p in eal.find_package_referencers_for_asset(SK+a,False)}-{SK,SK+"_Anim",SK+"_Skeleton",G+"BP_Boss1_QuaiGiap",MAP})
        if ngoai: raise RuntimeError("BOSS dung lai, chua doi gi: boss dang duoc dung trong "+", ".join(ngoai)+". Nhap de se lam hong cac file nay.")

def mo_hinh():
    unreal.SystemLibrary.execute_console_command(None,"Interchange.FeatureFlags.Import.FBX 0")
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=True; o.import_materials=False; o.import_textures=False; o.create_physics_asset=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH
    d=o.skeletal_mesh_import_data; d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property("import_morph_targets",False); d.set_editor_property("use_t0_as_ref_pose",False)
    sk=G+"SK_Boss1_QuaiGiap"
    # Nhap de len bo xuong cu thi Unreal khong doi dong tac va khong bo xuong thua, nen bo ca ba roi nhap moi (Blueprint duoc noi lai o buoc sau).
    if eal.does_asset_exist(sk+"_Skeleton"):
        for p in ("_Anim","","_Skeleton"): eal.does_asset_exist(sk+p) and bao("bo ban cu",p or "mo hinh",eal.delete_asset(sk+p))
    nhap(FBX,G[:-1],o,"SK_Boss1_QuaiGiap"); return unreal.load_asset(sk),unreal.load_asset(sk+"_Anim")

def ban_nhe(sk):
    """Hai ban nhe cho luc nhin xa. phan man hinh boss chiem duoi muc nay thi doi sang ban nhe; o khoang cach danh nhau luon dung ban day du."""
    p=G+"LOD_Boss1_QuaiGiap"
    if eal.does_asset_exist(p): d=unreal.load_asset(p)
    else: f=unreal.DataAssetFactory(); f.set_editor_property("data_asset_class",unreal.SkeletalMeshLODSettings); d=at.create_asset("LOD_Boss1_QuaiGiap",G[:-1],unreal.SkeletalMeshLODSettings,f)
    L=[]
    for man,tam in ((1.,1.),(.2,.4),(.08,.15)):
        q=unreal.SkeletalMeshLODGroupSettings(); q.set_editor_property("screen_size",unreal.PerPlatformFloat(default=man)); r=q.get_editor_property("reduction_settings"); r.set_editor_property("num_of_triangles_percentage",tam); q.set_editor_property("reduction_settings",r); L.append(q)
    d.set_editor_property("lod_groups",L); eal.save_loaded_asset(d); sk.set_editor_property("lod_settings",d); E=unreal.EditorSkeletalMeshLibrary
    bao("ban nhe cho luc nhin xa",E.regenerate_lod(sk,3,True,False),[E.get_num_verts(sk,i) for i in range(E.get_lod_count(sk))])

def blueprint(sk,anim):
    p=G+"BP_Boss1_QuaiGiap"
    if eal.does_asset_exist(p): b=unreal.load_asset(p)
    else: f=unreal.BlueprintFactory(); f.set_editor_property("parent_class",unreal.Character); b=at.create_asset("BP_Boss1_QuaiGiap",G[:-1],unreal.Blueprint,f)
    c=unreal.get_default_object(b.generated_class()); k=c.get_editor_property("capsule_component"); k.set_editor_property("capsule_half_height",CAO); k.set_editor_property("capsule_radius",RONG)
    k.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)       # camera nguoi choi khong giat khi boss dung giua
    m=c.get_editor_property("mesh"); m.set_editor_property("skeletal_mesh_asset",sk); m.set_editor_property("relative_location",unreal.Vector(0,0,-CAO-HO)); m.set_editor_property("relative_rotation",unreal.Rotator(0,0,-90))
    m.set_editor_property("animation_mode",unreal.AnimationMode.ANIMATION_SINGLE_NODE); a=unreal.SingleAnimationPlayData(); a.set_editor_property("anim_to_play",anim); a.set_editor_property("saved_looping",True); a.set_editor_property("saved_playing",True); m.set_editor_property("animation_data",a)
    m.set_editor_property("lighting_channels",unreal.LightingChannels(True,False,True)); m.set_editor_property("visibility_based_anim_tick_option",unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
    den(b); chan(b); unreal.BlueprintEditorLibrary.compile_blueprint(b); eal.save_loaded_asset(b); return b

def bo_phan(b):
    """Tra ve ham lay(ten, lop): bo phan co ten do trong Blueprint, chua co thi them vao duoi khoi va cham."""
    ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); F=unreal.SubobjectDataBlueprintFunctionLibrary; co={}
    hs=ss.k2_gather_subobject_data_for_blueprint(b); goc=None
    for h in hs:
        d=F.get_data(h); o=F.get_object(d); co[str(F.get_variable_name(d))]=o
        if isinstance(o,unreal.CapsuleComponent) and goc is None and not str(F.get_variable_name(d)).startswith("Chan"): goc=h
    def lay(n,lop):
        if co.get(n): return co[n]
        h,loi=ss.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=goc,new_class=lop,blueprint_context=b)); ss.rename_subobject(h,unreal.Text(n)); return F.get_object(F.get_data(h))
    return lay

def chan(b):
    """Khoi chan rieng cho khien va tung chan, de nguoi choi khong dung long vao trong."""
    lay=bo_phan(b); C=unreal.CollisionChannel; R=unreal.CollisionResponseType
    for n,(p,xoay,kt) in CHAN.items():
        k=lay(n,unreal.BoxComponent if len(kt)==3 else unreal.CapsuleComponent); p,kt=[x*TO for x in p],[x*TO for x in kt]; k.set_editor_property("relative_location",unreal.Vector(*p)); k.set_editor_property("relative_rotation",unreal.Rotator(0,0,xoay))
        if len(kt)==3: k.set_editor_property("box_extent",unreal.Vector(*kt))
        else: k.set_editor_property("capsule_radius",kt[0]); k.set_editor_property("capsule_half_height",kt[1])
        k.set_collision_profile_name("BlockAllDynamic"); k.set_collision_response_to_channel(C.ECC_CAMERA,R.ECR_IGNORE); k.set_editor_property("can_character_step_up_on",unreal.CanBeCharacterBase.ECB_NO)
    bao("khoi chan rieng",list(CHAN))

def den(b):
    """Them (hoac chinh lai) cac den rieng trong Blueprint."""
    lay=bo_phan(b)
    for n,(p,q,cd,mau,bong) in DEN.items():
        k=lay(n,unreal.SpotLightComponent)
        p,q=unreal.Vector(*p)*TO,unreal.Vector(*q)*TO; k.set_editor_property("relative_location",p); k.set_editor_property("relative_rotation",unreal.MathLibrary.find_look_at_rotation(p,q)); k.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
        for a,v in (("intensity_units",unreal.LightUnits.CANDELAS),("intensity",cd*TO*TO),("light_color",unreal.Color(r=int(mau[0]*255),g=int(mau[1]*255),b=int(mau[2]*255),a=255)),("attenuation_radius",1100.*TO),("outer_cone_angle",34.),("inner_cone_angle",20.),("source_radius",25.*TO),("cast_shadows",bong),("lighting_channels",unreal.LightingChannels(False,False,True))): k.set_editor_property(a,v)
    bao("den rieng",list(DEN))

def luu(les):
    if not les.save_current_level(): raise RuntimeError("BOSS khong luu duoc map, kiem tra xem Unreal co dang mo map nay khong")

def dat(b):
    les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les.load_level(MAP)
    a=next((x for x in eas.get_all_level_actors() if x.get_actor_label()==TEN),None)
    if a:       # giu cho dung; khoi va cham cao them bao nhieu thi nang tam len bay nhieu de chan van cham san
        the=[str(t) for t in a.tags]; cu=next((float(t[4:]) for t in the if t.startswith("CAO=")),CAO_BAN_1)
        if abs(CAO-cu)>.1 or not any(t.startswith("CAO=") for t in the): a.set_actor_location(a.get_actor_location()+unreal.Vector(0,0,CAO-cu),False,True); a.tags=[t for t in the if not t.startswith("CAO=")]+["CAO=%g"%CAO]; luu(les)
        bao("boss da co san trong map, giu nguyen cho dung",a.get_actor_location()); return
    a=eas.spawn_actor_from_class(b.generated_class(),CHO+unreal.Vector(0,0,CAO+HO),unreal.Rotator(0,0,HUONG)); a.set_actor_label(TEN); a.set_folder_path("Boss"); a.tags=["CAO=%g"%CAO]; luu(les); bao("dat boss tai",a.get_actor_location(),a.get_actor_rotation())

def lam():
    kiem_truoc()
    T=anh(); CO_ALPHA=("dau_toc","than_vai"); M=vat_lieu("M_Boss",False,T["mai"]); V=vat_lieu("M_Boss_Vai",True,T["than_vai"]); I={b:mi(b,t,V if b in CO_ALPHA else vat_lieu("M_Boss_Lua",False,t,True) if "E" in t else M) for b,t in T.items()}
    sk,an=mo_hinh(); an.set_editor_property("loop",True) if "loop" in dir(an) else None; ds=[]; thieu=[]
    for s in sk.get_editor_property("materials"):            # moi phan tu la ban sao nen phai gom lai roi gan ca mang
        n=str(s.get_editor_property("material_slot_name")); n=n[3:] if n.startswith("MB_") else n; s.set_editor_property("material_interface",I[n]) if n in I else thieu.append(n); ds.append(s)
    sk.set_editor_property("materials",ds); ban_nhe(sk); eal.save_loaded_asset(sk); eal.save_loaded_asset(an); eal.save_directory(G,True,True)
    bd=sk.get_bounds(); bao("mo hinh",sk.get_name(),"tam",bd.origin,"nua kich thuoc",bd.box_extent,"vat lieu",len(ds),"thieu",thieu,"| dong tac",an.get_name(),"%.2f s"%an.get_play_length())
    t=bd.box_extent.z*2/CAO_MO_HINH; bao("mo hinh to gap %.2f lan so do goc, CO_BOSS = %g"%(t,TO),"" if abs(t/TO-1)<.08 else "KHONG KHOP: chay lai lap_rap.py --xuat ben Blender roi nhap lai")
    b=blueprint(sk,an); dat(b) if os.environ.get("BOSS_DAT","1")=="1" else None; bao("XONG")
if __name__=="__main__": lam()
