# Cai thang go va choi canh: nhap mo hinh tu Blender, dat vao map.
# Nguon: <project Blender>/blender/do_vat/thang_go/: fbx/ va tex/ (tao bang dung_thang.py trong do).
# Thu tu chay khi da dong Unreal (giong Scripts/nhan_vat.py):
#   1. TH_PHAN=mo_hinh  -run=pythonscript -script=Scripts/thang.py          nhap mo hinh, vat lieu vao Content/DoVat/Thang
#   2. Scripts/dieu_khien.py                                                  tao BP_Thang (cai thang leo duoc) va phan leo trong BP_NhanVatChung
#   3. TH_PHAN=dat      -run=pythonscript -script=Scripts/thang.py          dat choi canh + thang vao map SealPath (da co thi giu nguyen cho ban da keo)
# Muon them thang cho khac: keo Content/DoVat/Thang/BP_Thang vao map, mui ten X chi ve phia nguoi leo, chinh SoBac; san tren dinh cao (SoBac + 1) x 30 cm so voi chan thang, mep san nam sau thang 6 cm.
import unreal, os, glob
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary; D="/Game/DoVat/Thang/"
HERE=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(HERE,"..",".."); BL=os.environ.get("NV_NGUON") or next((os.path.join(GOC,d) for d in ("mystic-seal-blender","mystic-seal") if os.path.isdir(os.path.join(GOC,d))),""); NGUON=os.path.join(BL,"blender","do_vat","thang_go")
bao=lambda *a: unreal.log_warning("HH "+" ".join(str(x) for x in a))
SANG={"Go":1.,"GoToi":.55,"Day":1.,"Sat":1.}          # do sang ban dau; sau do chinh o SangMau trong MI_...
CHO=dict(x=-2508.,y=-560.,z=-139.,yaw=-90.)          # goc choi canh: giua mep truoc san, ngang mat dat; yaw -90 = mat truoc (phia thang) nhin ve -X. Lung choi sat mat tay cua CourtSpurWall
SO_BAC=12
DEN={"Den_ChoiCanh":((-108.5,-44,485),dict(sang=22.,xa=900.,mau=(1.,.58,.26,1.))),          # anh lua trong den long: cho dat tinh tu goc choi, candela, tam chieu cm, mau
     "Den_ChanThang":((140,-235,280),dict(sang=48.,xa=850.,mau=(1.,.66,.38,1.)))}          # anh hat xuong chan thang: cho nay nam trong bong tuong, khong co thi khong thay thang


def nhap(tep,cho,ten,opt=None):
    t=unreal.AssetImportTask(); t.filename=os.path.normpath(tep); t.destination_path=cho; t.destination_name=ten; t.automated=True; t.replace_existing=True; t.replace_existing_settings=True; t.save=False
    if opt: t.options=opt
    return t


def vat_lieu():
    F=sorted(glob.glob(os.path.join(NGUON,"tex","*.png"))); T={os.path.basename(p)[:-4]:nhap(p,D+"Anh","T_Thang_"+os.path.basename(p)[:-4]) for p in F}; at.import_asset_tasks(list(T.values())); A={}; C=unreal.TextureCompressionSettings
    for n,t in T.items():
        b,k=n.rsplit("_",1); x=unreal.load_asset(str(t.imported_object_paths[0])); x.set_editor_property("srgb",k=="BC"); x.set_editor_property("compression_settings",{"BC":C.TC_DEFAULT,"N":C.TC_NORMALMAP,"ORM":C.TC_MASKS}[k])
        if k=="N": x.set_editor_property("flip_green_channel",True)          # Blender: OpenGL, Unreal: DirectX
        eal.save_loaded_asset(x); A.setdefault(b,{})[k]=x
    p=D+"VatLieu/M_DoVat"
    if eal.does_asset_exist(p): m=unreal.load_asset(p)
    else:
        m=at.create_asset("M_DoVat",D+"VatLieu",unreal.Material,unreal.MaterialFactoryNew()); P=unreal.MaterialProperty; S=unreal.MaterialSamplerType
        def e(c,x,y,**k):
            n=mel.create_material_expression(m,c,x,y)
            for a,b in k.items(): n.set_editor_property(a,b)
            return n
        tx=lambda n,y,s,k: e(unreal.MaterialExpressionTextureSampleParameter2D,-900,y,parameter_name=n,sampler_type=s,texture=A["Go"][k]); so=lambda n,y: e(unreal.MaterialExpressionScalarParameter,-900,y,parameter_name=n,default_value=1.)
        def nhan(a,ao,b,y): n=e(unreal.MaterialExpressionMultiply,-450,y); mel.connect_material_expressions(a,ao,n,"A"); mel.connect_material_expressions(b,"",n,"B"); return n
        bc=tx("Mau",-400,S.SAMPLERTYPE_COLOR,"BC"); nm=tx("PhapTuyen",0,S.SAMPLERTYPE_NORMAL,"N"); orm=tx("ORM",400,S.SAMPLERTYPE_MASKS,"ORM")
        mel.connect_material_property(nhan(bc,"RGB",so("SangMau",-560),-400),"",P.MP_BASE_COLOR); mel.connect_material_property(nm,"RGB",P.MP_NORMAL); mel.connect_material_property(orm,"R",P.MP_AMBIENT_OCCLUSION); mel.connect_material_property(nhan(orm,"G",so("Nham",660),400),"",P.MP_ROUGHNESS); mel.connect_material_property(orm,"B",P.MP_METALLIC)
        m.set_editor_property("used_with_instanced_static_meshes",True); mel.recompile_material(m); eal.save_loaded_asset(m)
    I={}
    for b in SANG:
        t=A["Go" if b=="GoToi" else b]; p=D+"VatLieu/MI_"+b; co=eal.does_asset_exist(p); i=I[b]=unreal.load_asset(p) if co else at.create_asset("MI_"+b,D+"VatLieu",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,m)
        for n,k in (("Mau","BC"),("PhapTuyen","N"),("ORM","ORM")): mel.set_material_instance_texture_parameter_value(i,n,t[k])
        if not co: mel.set_material_instance_scalar_parameter_value(i,"SangMau",SANG[b])          # so ban da chinh trong Unreal thi giu nguyen
        mel.update_material_instance(i); eal.save_loaded_asset(i)
    return I


def mo_hinh():
    unreal.SystemLibrary.execute_console_command(None,"Interchange.FeatureFlags.Import.FBX 0"); I=vat_lieu(); F=sorted(glob.glob(os.path.join(NGUON,"fbx","SM_*.fbx")))
    if not F: raise RuntimeError("HH khong thay mo hinh trong "+NGUON)
    for p in F:
        t=os.path.basename(p)[:-4]; o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
        d=o.static_mesh_import_data; d.set_editor_property("combine_meshes",True); d.set_editor_property("auto_generate_collision",False); d.set_editor_property("one_convex_hull_per_ucx",True); d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        q=nhap(p,D[:-1],t,o); at.import_asset_tasks([q]); x=unreal.load_asset(D+t); ds=[]
        for s in x.get_editor_property("static_materials"): n=str(s.get_editor_property("imported_material_slot_name")).split(".")[0]; s.set_editor_property("material_interface",I[n]); ds.append(s)
        x.set_editor_property("static_materials",ds); eal.save_loaded_asset(x); b=x.get_bounding_box(); bao(t,"khung",[round(v,1) for v in (*b.min.to_tuple(),*b.max.to_tuple())],"khoi va cham",unreal.EditorStaticMeshLibrary.get_simple_collision_count(x))


def dat(ban_do="/Game/SealPath/Maps/SealPath",cho=CHO,so_bac=SO_BAC):
    """Dat choi canh va thang. Da co roi thi giu nguyen cho, de khong mat cong ban keo."""
    les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les.load_level(ban_do); cu={a.get_actor_label():a for a in eas.get_all_level_actors()}; V=unreal.Vector; R=lambda y: unreal.Rotator(0,0,y)
    c=cu.get("ChoiCanh")
    if not c:
        c=eas.spawn_actor_from_class(unreal.StaticMeshActor,V(cho["x"],cho["y"],cho["z"]),R(cho["yaw"])); c.set_actor_label("ChoiCanh"); c.static_mesh_component.set_static_mesh(unreal.load_asset(D+"SM_ChoiCanh")); c.set_folder_path("DoVat")
    if not cu.get("Thang_ChoiCanh"):
        q=c.get_actor_transform(); a=eas.spawn_actor_from_class(unreal.load_asset(D+"BP_Thang").generated_class(),unreal.MathLibrary.transform_location(q,V(0,-6,0)),R(c.get_actor_rotation().yaw-90)); a.set_actor_label("Thang_ChoiCanh"); a.set_editor_property("SoBac",so_bac); a.set_folder_path("DoVat")
    for ten,(cho,d) in DEN.items():
        if cu.get(ten): continue
        l=eas.spawn_actor_from_class(unreal.PointLight,unreal.MathLibrary.transform_location(c.get_actor_transform(),V(*cho))); l.set_actor_label(ten); l.set_folder_path("DoVat"); k=l.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_editor_property("intensity_units",unreal.LightUnits.CANDELAS); k.set_intensity(d["sang"]); k.set_attenuation_radius(d["xa"]); k.set_light_color(unreal.LinearColor(*d["mau"])); k.set_cast_shadows(False); k.set_editor_property("source_radius",5.)
    c.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)          # camera khong vuong san choi luc treo qua mep
    les.save_current_level(); bao("dat choi canh",c.get_actor_location())


if __name__=="__main__":
    P=os.environ.get("TH_PHAN","mo_hinh")
    if P=="mo_hinh": mo_hinh()
    if P=="dat": dat()
    bao("XONG")
