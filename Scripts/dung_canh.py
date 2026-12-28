# Dung canh: va cham, bau troi, anh sang, suong, nhan vat, gio. Chay lai duoc nhieu lan (xoa vat "MS_" cu roi dat lai).
import unreal, sys, os, math, re, json
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib, ms; importlib.reload(ms)
from ms import *
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
EV=0.5          # do sang chung cua game: tang 1 = sang gap doi
MAP="/Game/SealPath/Maps/SealPath"; DIR="/Game/SealPath/"
import time; t0=time.time()
assert les().load_level(MAP); A=eas()
import gio; importlib.reload(gio); so_gio={}
for a in A.get_all_level_actors():
    if a.get_actor_label()=="MS_Gio" and cua_map(a): so_gio=gio.doc_so(a)      # giu suc gio ban da chinh trong Details
    # den ban tu nhan ban tu den cua map mang the khong khop ten nen duoc giu
    if a.get_actor_label().startswith("MS_") and (cua_map(a) or not any(str(t).startswith("MS_MAP:") for t in a.get_editor_property("tags"))): A.destroy_actor(a)
def passable(n): return ("Foliage" in n and "Turf" not in n) or n.startswith("Embers")
# 1. va cham + Nanite
fv=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()),"SealPath","va_cham.ghi"); fv=fv if os.path.isfile(fv) else fv[:-4]+".json"; hop=json.load(open(fv)) if os.path.isfile(fv) else {}      # ten vat -> hinh va cham, nhap_map.py ghi
ten=lambda s: re.sub("[^0-9A-Za-z]","_",s)
def lam_phang(m):
    """Tat Nanite, tinh va cham theo tung tam giac, chan ca hai mat."""
    ns=m.get_editor_property("nanite_settings"); d=ns.enabled
    if d: ns.enabled=False; m.set_editor_property("nanite_settings",ns)
    bs=m.get_editor_property("body_setup")
    if bs and bs.get_editor_property("collision_trace_flag")!=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE: bs.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); d=True
    # Unreal chi chan mat truoc cua tam giac: tuong vo hinh quay lung vao nguoi choi se di xuyen qua, nen bat ca hai mat
    if bs and not bs.get_editor_property("double_sided_geometry"): bs.set_editor_property("double_sided_geometry",True); d=True
    return d
phang=0
seen={}; n=[0,0]
for a in sorted(A.get_all_level_actors(),key=lambda a: not cua_map(a)):      # vat cua map truoc, ban ban tu nhan ban sau: chung dung chung mot mo hinh
    if not isinstance(a,unreal.StaticMeshActor): continue
    c=a.static_mesh_component; m=c.static_mesh; nm=a.get_actor_label()
    if not m: continue
    if not m.get_path_name().startswith(("/Game/SealPath/Map/","/Game/SealPath/Blockers/")): continue   # vat va mo hinh rieng cua ban: khong dung vao
    if m.get_path_name() not in seen:
        seen[m.get_path_name()]=1
        dirty=lam_phang(m); v=hop.get(ten(nm)) if cua_map(a) else None; vc=unreal.load_asset(v) if v and eal.does_asset_exist(v) else None
        if vc:
            phang+=1
            if lam_phang(vc): eal.save_loaded_asset(vc,False)
        if m.get_editor_property("complex_collision_mesh")!=vc: m.set_editor_property("complex_collision_mesh",vc); dirty=True      # nhin da mon canh, cham vao khoi goc phang
        if dirty: eal.save_loaded_asset(m,False)
    if not cua_map(a): continue                    # ban nhan ban tu cay da cua map: giu nguyen cai dat cua ban
    c.set_editor_property("lighting_channels",unreal.LightingChannels(True,True,False))      # kenh 1: den chi chieu map, khong chieu nhan vat
    if passable(nm): c.set_collision_profile_name("NoCollision"); n[0]+=1
    else: c.set_collision_profile_name("BlockAll"); n[1]+=1
    if nm.startswith("Blockers"):
        c.set_visibility(False); a.set_actor_hidden_in_game(True); c.set_cast_shadow(False)
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_IGNORE)
L("va cham xong %.0fs"%(time.time()-t0)); L("xuyen qua %d, chan %d, luoi %d, va cham theo khoi goc %d/%d"%(n[0],n[1],len(seen),phang,len(hop)))
if phang<len(set(hop.values())): L("CHU Y: %d hinh va cham khong gan duoc"%(len(set(hop.values()))-phang))
if eal.does_directory_exist("/Game/SealPath/VaCham"):
    for x in eal.list_assets("/Game/SealPath/VaCham",True):
        if "/StaticMeshes/" in x and x.split(".")[0] not in hop.values(): eal.delete_asset(x)      # cua vat khong con trong map
# anh la co: thu nho dan (mipmap) lam cac soi co manh o xa dinh thanh mang to, nen dung anh goc
for x in eal.list_assets("/Game/SealPath/Map/seal_path/Textures",False):
    if x.split(".")[-1].startswith(("atlas","litter")):
        t=unreal.load_asset(x)
        if t.get_editor_property("mip_gen_settings")!=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS: t.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); eal.save_loaded_asset(t,False); L("anh la co "+t.get_name())
def put(cls,name,loc,r=None):
    a=A.spawn_actor_from_class(cls,loc,r or unreal.Rotator(0,0,0)); a.set_actor_label("MS_"+name); a.set_folder_path("AnhSang"); danh_dau(a); return a
# 2. bau troi
def imp_file(f,dst,name):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=dst; t.destination_name=name; t.automated=True; t.replace_existing=True; t.save=True
    at.import_asset_tasks([t]); return unreal.load_asset(dst+"/"+name)
cube=imp_file(W+"T_SealSky.hdr","/Game/SealPath/Sky","T_SealSky"); L("troi %s"%cube.get_class().get_name())
mp="/Game/SealPath/Sky/M_SealSky"
if eal.does_asset_exist(mp): eal.delete_asset(mp)
M=at.create_asset("M_SealSky","/Game/SealPath/Sky",unreal.Material,unreal.MaterialFactoryNew())
M.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT); M.set_editor_property("two_sided",True); M.set_editor_property("is_sky",True)
cv=mel.create_material_expression(M,unreal.MaterialExpressionCameraVectorWS,-800,0)
ng=mel.create_material_expression(M,unreal.MaterialExpressionMultiply,-600,0); ng.set_editor_property("const_b",-1.0); mel.connect_material_expressions(cv,"",ng,"A")
tx=mel.create_material_expression(M,unreal.MaterialExpressionTextureSampleParameterCube,-400,0); tx.set_editor_property("texture",cube); tx.set_editor_property("parameter_name","Sky"); tx.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
mel.connect_material_expressions(ng,"",tx,"UVs" if "UVs" in [str(x) for x in mel.get_material_expression_input_names(tx)] else "Coordinates")
sc=mel.create_material_expression(M,unreal.MaterialExpressionScalarParameter,-400,250); sc.set_editor_property("parameter_name","DoSang"); sc.set_editor_property("default_value",1.0)
mu=mel.create_material_expression(M,unreal.MaterialExpressionMultiply,-150,0); mel.connect_material_expressions(tx,"RGB",mu,"A"); mel.connect_material_expressions(sc,"",mu,"B")
# vom troi nam ngoai tam suong cua Unreal: tu cong lop suong nhu khoi suong trong Blender (day .0016/m, cao toi 120 m, duoi vuc dac)
sg=mel.create_material_expression(M,unreal.MaterialExpressionCustom,100,0); sg.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT3)
sg.set_editor_property("code","""float e=normalize(Huong).z; float d=e>.001?min(min(330,118/e),220/max(sqrt(1-e*e),.2)):220;
float T=exp(-.0016*d)*(1-smoothstep(0,.12,-e)); return lerp(float3(.105,.19,.202),Troi,T);""")
ins=[]
for q in ("Troi","Huong"): z=unreal.CustomInput(); z.set_editor_property("input_name",q); ins.append(z)
sg.set_editor_property("inputs",ins); mel.connect_material_expressions(mu,"",sg,"Troi"); mel.connect_material_expressions(ng,"",sg,"Huong")
mel.connect_material_property(sg,"",unreal.MaterialProperty.MP_EMISSIVE_COLOR); mel.recompile_material(M); eal.save_loaded_asset(M)
S=scene(); dome=put(unreal.StaticMeshActor,"BauTroi",P((-20,30,0))); c=dome.static_mesh_component
c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Sphere")); c.set_material(0,M); c.set_cast_shadow(False); c.set_collision_profile_name("NoCollision"); dome.set_actor_scale3d(unreal.Vector(1200,1200,1200))
# 3. den: Blender W -> cd. diem/spot I=P/4pi; tam I=P/pi; mat troi: W/m2 = lux (cung mot thang, bu bang phoi sang)
U=unreal.LightUnits.CANDELAS
for l in S["lights"]:
    n,E,col=l["name"],l["energy"],lin(l["color"]); r=rot(l["dir"]); p=P(l["loc"])
    if l["type"]=="SUN":
        a=put(unreal.DirectionalLight,n,p,r); k=a.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_intensity(E); main=n=="Moon"; k.set_cast_shadows(main)
        k.set_editor_property("atmosphere_sun_light",False); k.set_editor_property("forward_shading_priority",1 if main else 0)
        if main:
            for q,v in (("dynamic_shadow_distance_movable_light",9000.),("dynamic_shadow_cascades",3),("cascade_distribution_exponent",2.2),("light_source_angle",1.0)): k.set_editor_property(q,v)
    else:
        sp=l["type"]=="SPOT"; ar=l["type"]=="AREA"
        a=put(unreal.SpotLight if sp else unreal.RectLight if ar else unreal.PointLight,n,p,r); k=a.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE)
        I=E/(math.pi if ar else 4*math.pi); k.set_editor_property("intensity_units",U); k.set_intensity(I)
        far=l["cut"][1] if l["cut"][0] else min(60.,math.sqrt(I/.02)); k.set_attenuation_radius(far*100); k.set_cast_shadows(bool(l["shadow"]))
        if sp: k.set_outer_cone_angle(min(80.,math.degrees(l["spot"])/2)); k.set_inner_cone_angle(min(80.,math.degrees(l["spot"])/2)*(1-(l["blend"] or 0)))
        if ar: k.set_source_width(l["area"][0]*100); k.set_source_height((l["area"][1] if l["area"][2]=="RECTANGLE" else l["area"][0])*100)
        else: k.set_source_radius(min(30.,(l["size"] or 0)*100))
    k.set_light_color(col,True)
    if n=="TerraceSkyGlow": k.set_specular_scale(.25)                  # Unreal phan chieu den tam manh hon Blender: san da bi loa trang
    if n in ("PortalGlow","PortalGlowLow"): k.set_editor_property("lighting_channels",unreal.LightingChannels(False,True,False))   # sat loi di: chi chieu cong va tuong, khong lam chay sang nhan vat
sk=put(unreal.SkyLight,"AnhSangTroi",P((0,0,20))); k=sk.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE)
k.set_editor_property("source_type",unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP); k.set_cubemap(cube); k.set_intensity(.27); k.set_editor_property("lower_hemisphere_is_black",False)
# 4. suong
f=put(unreal.ExponentialHeightFog,"Suong",P((0,0,-3.5))); k=f.component
k.set_fog_density(.016); k.set_fog_height_falloff(.02); k.set_editor_property("fog_cutoff_distance",50000.); k.set_fog_inscattering_color(lin((.105,.19,.202))) if hasattr(k,"set_fog_inscattering_color") else k.set_editor_property("fog_inscattering_luminance",lin((.105,.19,.202)))
DUOI=dict(fog_density=.34,fog_height_falloff=2.0,fog_height_offset=-1250.)   # 2.0 la muc doc nhat Unreal cho phep
try: s2=unreal.ExponentialHeightFogData(**DUOI)
except Exception as e:
    s2=k.get_editor_property("second_fog_data"); [s2.set_editor_property(q,v) for q,v in DUOI.items()]
k.set_editor_property("second_fog_data",s2); L("suong duoi vuc %s"%k.get_editor_property("second_fog_data").export_text())
# 5. mau anh: phoi sang co dinh
pp=put(unreal.PostProcessVolume,"MauAnh",P((0,0,0))); pp.set_editor_property("unbound",True); s=pp.get_editor_property("settings")
for q,v in (("auto_exposure_method",unreal.AutoExposureMethod.AEM_MANUAL),("auto_exposure_apply_physical_camera_exposure",False),("auto_exposure_bias",EV),("bloom_intensity",.5),("vignette_intensity",.35),("motion_blur_amount",0.),("ambient_occlusion_intensity",.7),("ambient_occlusion_radius",120.)):
    s.set_editor_property("override_"+q,True); s.set_editor_property(q,v)
pp.set_editor_property("settings",s)
# 5b. quang sang vang quanh Vet Nut, tia sang va man suong chan troi (cung cong thuc voi zones/vista.ray_material trong Blender)
HL="""float2 p=float2(UV.x,1-UV.y); float h=saturate(1-length(p)); float a=abs(p.x-.5)*2; float y=p.y;
float H=h<.45?lerp(0,.16,smoothstep(0,.45,h)):lerp(.16,1,smoothstep(.45,1,h));
float X=a<.5?lerp(1,.28,smoothstep(0,.5,a)):lerp(.28,0,smoothstep(.5,1,a));
float Y=y<.12?lerp(0,.9,smoothstep(0,.12,y)):y<.45?lerp(.9,.5,smoothstep(.12,.45,y)):lerp(.5,0,smoothstep(.45,1,y));
float B=y<.5?lerp(1,.92,smoothstep(0,.5,y)):lerp(.92,0,smoothstep(.5,1,y));
return Kieu<.5?X*Y:Kieu<1.5?H:B;"""
def fxmat(name,add):
    pth="/Game/SealPath/Sky/"+name
    if eal.does_asset_exist(pth): return unreal.load_asset(pth)
    M=at.create_asset(name,"/Game/SealPath/Sky",unreal.Material,unreal.MaterialFactoryNew()); E_=lambda c,x,y: mel.create_material_expression(M,c,x,y)
    M.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT); M.set_editor_property("two_sided",True)
    M.set_editor_property("blend_mode",unreal.BlendMode.BLEND_ADDITIVE if add else unreal.BlendMode.BLEND_TRANSLUCENT)
    try: M.set_editor_property("use_translucency_vertex_fog",False)
    except Exception as e: L("vertex fog %s"%e)
    uv=E_(unreal.MaterialExpressionTextureCoordinate,-900,0); ki=E_(unreal.MaterialExpressionScalarParameter,-900,150); ki.set_editor_property("parameter_name","Kieu")
    cu=E_(unreal.MaterialExpressionCustom,-650,0); cu.set_editor_property("code",HL); cu.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins=[]
    for q in ("UV","Kieu"): z=unreal.CustomInput(); z.set_editor_property("input_name",q); ins.append(z)
    cu.set_editor_property("inputs",ins); mel.connect_material_expressions(uv,"",cu,"UV"); mel.connect_material_expressions(ki,"",cu,"Kieu")
    co=E_(unreal.MaterialExpressionVectorParameter,-650,250); co.set_editor_property("parameter_name","Mau"); k=E_(unreal.MaterialExpressionScalarParameter,-650,450); k.set_editor_property("parameter_name","Manh"); k.set_editor_property("default_value",1.)
    m1=E_(unreal.MaterialExpressionMultiply,-400,250); mel.connect_material_expressions(co,"",m1,"A"); mel.connect_material_expressions(k,"",m1,"B"); last=m1
    if add: last=E_(unreal.MaterialExpressionMultiply,-200,100); mel.connect_material_expressions(m1,"",last,"A"); mel.connect_material_expressions(cu,"",last,"B")
    else: mel.connect_material_property(cu,"",unreal.MaterialProperty.MP_OPACITY)
    mel.connect_material_property(last,"",unreal.MaterialProperty.MP_EMISSIVE_COLOR); mel.recompile_material(M); eal.save_loaded_asset(M); return M
FX={"FogVolumeRays":(0,(.8,.82,.46),.06),"FogVolumeRaysPanes":(0,(1,.88,.36),.09),"FogVolumeRaysVeinHalo":(1,(.85,.8,.34),.1),"FogVolumeRaysBank":(2,(.106,.24,.254),1),"FogVolumeRaysHalo":(1,(1,.78,.28),.12),"FogVolumeRaysMist_001":(1,(.44,.82,.86),.5),"FogVolumeRaysMistFront":(1,(.4,.84,.88),.1)}
FD="/Game/SealPath/Sky/Fx"
imp_file(W+"seal_path_fx.glb",FD,"fx")
ms_={unreal.load_asset(x).get_name():unreal.load_asset(x) for x in eal.list_assets(FD,True) if isinstance(unreal.load_asset(x),unreal.StaticMesh)}; L("tam sang %s"%sorted(ms_))
for n,(ki,col,k) in FX.items():
    if n not in S.get("fx",FX): continue                       # tam nay da bi xoa trong Blender
    m=ms_.get(n)
    if not m: L("THIEU TAM "+n); continue
    ns=m.get_editor_property("nanite_settings")
    if ns.enabled: ns.enabled=False; m.set_editor_property("nanite_settings",ns); eal.save_loaded_asset(m,False)
    ip="/Game/SealPath/Sky/MI_"+n; mi=unreal.load_asset(ip) if eal.does_asset_exist(ip) else at.create_asset("MI_"+n,"/Game/SealPath/Sky",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi,fxmat("M_ManSuong" if ki==2 else "M_TiaSang",ki!=2)); mel.set_material_instance_scalar_parameter_value(mi,"Kieu",ki); mel.set_material_instance_scalar_parameter_value(mi,"Manh",k); mel.set_material_instance_vector_parameter_value(mi,"Mau",lin(col)); mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    a=put(unreal.StaticMeshActor,n,unreal.Vector(0,0,0)); c=a.static_mesh_component; c.set_static_mesh(m); c.set_material(0,mi); c.set_cast_shadow(False); c.set_collision_profile_name("NoCollision")
    if n=="FogVolumeRaysBank":                                         # ban lat nguoc noi tiep xuong day vuc, che mep duoi (z=-45 m) cua man suong
        a=put(unreal.StaticMeshActor,n+"Duoi",unreal.Vector(0,0,-18000)); a.set_actor_scale3d(unreal.Vector(1,1,-3)); c=a.static_mesh_component; c.set_static_mesh(m); c.set_material(0,mi); c.set_cast_shadow(False); c.set_collision_profile_name("NoCollision")
# 6. nhan vat: xuat phat trong sanh, nhin ra cua lon
st=S.get("start") or dict(loc=(0,-20,0),dir=(0,1,0)); x,y,z=st["loc"]; put(unreal.PlayerStart,"XuatPhat",P((x,y,z+1.0)),rot(st["dir"]))
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ws=w.get_world_settings()
if ws.get_editor_property("kill_z")<-1e6: ws.set_editor_property("kill_z",-6000.)      # chi dat khi con mac dinh, khong de len so ban da chinh
# 7. gio va co re
gio.lam(put,so_gio)
# 8. co tung soi (Foliage)
import co_soi; importlib.reload(co_soi); ghi_so_co=co_soi.lam(imp_file)
# 9. la va bui bay o khu tuong
import la_bay; importlib.reload(la_bay); la_bay.lam(put,imp_file)
if not les().save_current_level(): raise RuntimeError("Khong luu duoc level")
ghi_so_co()                      # sau khi level da luu, de so va level khop nhau
L("luu xong")
