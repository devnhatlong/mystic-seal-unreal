# Co tung soi. dung_canh.py goi lam() sau gio.lam().
#   Co/Mau      12 mau khom (Tham: soi ngan che dat, Soi: soi vua, Cao: soi cao co bong, Bui: bui nho), moi mau 3 muc chi tiet; nhap tu seal_path_co.glb
#   Co/FT_*     Foliage Type cua tung mau: ban quet them hoac xoa co bang che do Foliage (Shift+3)
#   Co/M_SoiCo  vat lieu: mau vang goc toi ngon sang, gio, rung nhe va re nhe quanh nhan vat; o xa bot soi, soi con lai to hon mot chut
# Cho moc cua tung khom lay tu seal_path_co.json (Blender: blades.py). Co ban tu quet them hay xoa trong Unreal duoc giu khi chay lai.
import unreal, json, os, math, inspect, hashlib, zlib
from collections import Counter
from ms import *
import gio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
G="/Game/SealPath/Co/"; MAU=G+"Mau"; MODELS=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/../../mystic-seal/public/models/seal_path_co"
SO=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()),"SealPath","co_da_dat.ghi")      # {"ma": lan cap nhat, "dat": khom script da dat {khoa: [co, huong]}, "xoa": khom ban da xoa}: de biet khom nao la cua ban
# Tam: he so khoang cach bot soi; Het: xa hon chung nay (m) thi khong ve; day: mat do khi ban quet tay (khom tren 100 m2)
LOAI={"Tham":dict(Tam=.62,Het=24.,day=800),"Soi":dict(Tam=1.,Het=170.,day=500),"Cao":dict(Tam=1.,Het=170.,day=40),"Bui":dict(Tam=1.,Het=170.,day=60)}
DOI=(22.,54.)                    # met (nhan voi Tam): doi sang muc L1, L2; cong thuc "giu" ben duoi da bot soi xong truoc do
LECH=130.                        # cm: dinh co bi day xa nhat. Unreal cong so nay vao ban kinh khom khi tinh luc doi muc

# Toa do Blender (met): x=X, y=-Y, z=Z. UV0=(so rieng cua soi, 1-vi tri doc soi), UV1=(s, 1-q) nhu gio.py, UV2=(nua be rong dx, 1-dy) trong he rieng cua khom
HLSL="""
float rnd=UV0.x, k=length(TransformLocalVectorToWorld(Parameters,float3(0,0,1)));
float s=UV1.x*k, q=max((1-UV1.y)*k,0), x=VT.x*.01, y=-VT.y*.01, z=VT.z*.01, gy=GioGiay, t=gy*NhipGio, T=t*.15707963, ph=rnd*2.6;
float3 ben=TransformLocalVectorToWorld(Parameters,float3(UV2.x,UV2.y-1,0))*100;
// xa dan: moi soi tut xuong dat theo so rieng cua no, soi con lai to ra de mat dat van kin
float xa=length(VT-Cam)*.01, con=xa/Tam, giu=lerp(lerp(1.07,.40,smoothstep(7,20,con)),.16,smoothstep(28,52,con));
float song=saturate((giu-rnd)/.06)*saturate((Het-xa)/(Het*.4)), to=min(1+max(xa-5,0)*.05,3.2);
// gio: cung luong gio voi cay (gio.py), them lech pha rieng cho tung soi
float u=x*.96+y*.28, v=y*.96-x*.28, suc=min(SucGio*lerp(1,GioKhuTuong,smoothstep(56,66,y)),4)*(x>-18?lerp(.35,1,smoothstep(-1,.3,y)):1), bao=saturate(suc-1);
float A=sin(u*.16-T*8+sin(v*.13+T*4)*1.3), B=sin(u*.43+v*.21-T*18), gust=.5+A*.35+B*.15, e=gust*.8+.3;
float C=sin(u*.9+v*.7-T*26+ph), D=sin(u*.6-v*1.1+T*22+ph*1.7), giat=sin(u*1.5+v*.5-t*8.5+ph);
float m=s*suc*(.75+.5*frac(rnd*7.3)), along=m*(gust*1.25-lerp(.45,.12,bao)+C*e*.34+giat*e*bao*.17), across=m*(D*e*.34+giat*C*e*bao*.10);
float lim=max(q,.004), a=1/sqrt((along*along+across*across)/(lim*lim*.72)+1); along*=a; across*=a;
float3 d=float3(along*.96-across*.28,along*.28+across*.96,-(lim-sqrt(max(lim*lim-along*along-across*across,0))));
// nhan vat di qua: soi quanh chan re nhe va rung, dung lai thi het rung
float3 P=float3(NhanVat.x,-NhanVat.y,NhanVat.z)*.01; float2 V=float2(Vet.x,-Vet.y)*.01-P.xy; float dai=length(V), chay=saturate(dai*1.3); V*=min(1,1.5/max(dai,.001));
float2 r=float2(x,y)-P.xy; float kk=saturate(dot(r,V)/max(dot(V,V),.01)); r-=V*kk;
float l=sqrt(dot(r,r)+.04), cao=GatCo*NhanVat.w*saturate(2.2-abs(z-P.z-.4)*1.4), f=saturate((.78-l)/.56), f2=saturate((1.1-l)/.75);
f=f*f*(3-f*2)*(1-kk*.75)*cao; f2=f2*f2*(1-kk*.5)*cao*chay;
float nghieng=min(f*.34,.9); d.xy=d.xy*(1-f*.35)+r/l*min(q,.8)*nghieng; d.z-=q*min(1-sqrt(1-nghieng*nghieng)+f*saturate((.42-l)/.2)*.22,.9);
d.xy+=float2(sin(gy*31+rnd*43),cos(gy*27+rnd*61))*min(q,.6)*.075*f2;
d.z-=(q+.06*k)*(1-song);
return float3(d.x,-d.y,d.z)*100+ben*(to*song-1);"""
MAU_SAC="""
float t=saturate(1-UV0.y), r=UV0.x, x=VT.x*.01, y=-VT.y*.01;
float3 goc=float3(.022,.017,.007), than=float3(.215,.152,.045), ngon=float3(.50,.365,.125);
float3 c=t<.55?lerp(goc,than,t/.55):lerp(than,ngon,(t-.55)/.45);
float3 h=float3(1,1,1);
if(r<.05) h=float3(.72,.86,.72); else if(r>=.30&&r<.42) h=float3(.84,.84,.84); else if(r>=.42&&r<.52) h=float3(.74,.88,.74); else if(r>=.70&&r<.86) h=float3(.8,.8,.8); else if(r>=.86&&r<.93) h=float3(1,.82,.62);
c*=h*lerp(.58,1.33,frac(r*17.3))*lerp(.5,1,saturate((1-UV1.y)/.26));      // moi soi mot do sang; cach dat duoi 26 cm toi dan, nhu nam duoi bong soi cao
float n=sin(x*.55+sin(y*.41)*1.7)*sin(y*.47+sin(x*.36)*1.3);              // tung mang dong co dam nhat khac nhau
return c*Sang*(1+.16*n)*lerp(float3(1,1,1),float3(.90,1,.92),saturate(n));"""
VAO=("SucGio","GioKhuTuong","NhipGio","GatCo")
THE="CuaCoSoi"                   # the ghi ten that cua Foliage Type do script tao: ban nhan ban no thi ten khac the, nen script biet la cua ban
dau=lambda *x: hashlib.md5("".join(str(q) for q in x).encode()).hexdigest()[:12]
def sua():
    unreal.load_module("StaticMeshEditor")         # chay khong cua so thi Unreal chua nap san bo cong cu nay
    return unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

def vat_lieu(mpc):
    p=G+"M_SoiCo"; ma=dau(HLSL,MAU_SAC,LECH,inspect.getsource(vat_lieu))
    if not gio.cu_roi(p,ma): return unreal.load_asset(p)
    if eal.does_asset_exist(p): eal.delete_asset(p)
    M=at.create_asset("M_SoiCo",G[:-1],unreal.Material,unreal.MaterialFactoryNew()); cho=[0]; MP=unreal.MaterialProperty
    def E(c,**k):
        n=mel.create_material_expression(M,c,-900,cho[0]); cho[0]+=140
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def noi(a,b,vao):
        if not mel.connect_material_expressions(a,"",b,vao): raise RuntimeError("Khong noi duoc M_SoiCo -> "+vao)
    def ra(a,o):
        if not mel.connect_material_property(a,"",o): raise RuntimeError("Khong noi duoc M_SoiCo: %s"%o)
    def hlsl(code,ten,vao):
        c=mel.create_material_expression(M,unreal.MaterialExpressionCustom,-400,cho[0]); c.set_editor_property("code",code); c.set_editor_property("description",ten); c.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT3); ds=[]
        for n in vao: z=unreal.CustomInput(); z.set_editor_property("input_name",n); ds.append(z)
        c.set_editor_property("inputs",ds); [noi(x,c,n) for n,x in vao.items()]; return c
    so=lambda n,v,g="Co": E(unreal.MaterialExpressionScalarParameter,parameter_name=n,group=g,default_value=v)
    UV=[E(unreal.MaterialExpressionTextureCoordinate,coordinate_index=i) for i in range(3)]
    VT=E(unreal.MaterialExpressionWorldPosition,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    vao=dict(UV0=UV[0],UV1=UV[1],UV2=UV[2],VT=VT,GioGiay=E(unreal.MaterialExpressionTime),Cam=E(unreal.MaterialExpressionCameraPositionWS),Tam=so("Tam",1.),Het=so("Het",170.))
    vao.update({n:E(unreal.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=n) for n in VAO})
    for n in ("NhanVat","Vet"):                    # khung hinh truoc doc vi tri cu: khu rang cua biet soi co dang dong, khong lam nhoe
        c=E(unreal.MaterialExpressionPreviousFrameSwitch); hai=[str(x) for x in mel.get_material_expression_input_names(c)]
        for j,x in enumerate((n,n+"Cu")): noi(E(unreal.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=x),c,hai[j])
        vao[n]=c
    ra(hlsl(HLSL,"Gio, rung, re",vao),MP.MP_WORLD_POSITION_OFFSET)
    ra(hlsl(MAU_SAC,"Mau co",dict(UV0=UV[0],UV1=UV[1],VT=VT,Sang=so("Sang",1.))),MP.MP_BASE_COLOR)
    M.set_editor_property("two_sided",True); M.set_editor_property("tangent_space_normal",False); M.set_editor_property("used_with_instanced_static_meshes",True); M.set_editor_property("max_world_position_offset_displacement",LECH)
    ra(E(unreal.MaterialExpressionVertexNormalWS),MP.MP_NORMAL)      # ca hai mat soi co cung huong len troi: an sang deu nhu mat dat
    ra(E(unreal.MaterialExpressionConstant,r=.8),MP.MP_ROUGHNESS); ra(E(unreal.MaterialExpressionConstant,r=.12),MP.MP_SPECULAR)
    mel.recompile_material(M); eal.set_metadata_tag(M,"PhienBan",ma); eal.save_loaded_asset(M,False); L("co: dung M_SoiCo"); return M

def mau_khom(ten,nhap,M):
    """Nhap 12 mau, ghep 3 muc chi tiet, tao Foliage Type. Tra ve {so thu tu: Foliage Type}."""
    with open(MODELS+".glb","rb") as f: ma=dau(zlib.crc32(f.read()),DOI,LECH,inspect.getsource(mau_khom))
    tim=lambda: {m.get_name():m for m in (unreal.load_asset(x) for x in (eal.list_assets(MAU+"/seal_path_co",True) if eal.does_directory_exist(MAU+"/seal_path_co") else [])) if isinstance(m,unreal.StaticMesh)}
    goc=lambda i,k: "GrassKind_%s_%s_L%d"%(*ten[i].split("_"),k); luoi=tim()
    if any(goc(i,0) not in luoi or eal.get_metadata_tag(luoi[goc(i,0)],"PhienBan")!=ma for i in range(len(ten))):
        nhap(MODELS+".glb",MAU,"co"); luoi=tim()
        for i in range(len(ten)):
            m=luoi[goc(i,0)]; ns=m.get_editor_property("nanite_settings"); ns.enabled=False; m.set_editor_property("nanite_settings",ns)
            for k in (1,2):
                luoi[goc(i,k)].set_material(0,m.get_material(0))      # Unreal ghep theo vat lieu: khac vat lieu thi no them mot o vat lieu mac dinh, co o xa thanh mau xam
                if sua().set_lod_from_static_mesh(m,k,luoi[goc(i,k)],0,True)!=k: raise RuntimeError("Khong ghep duoc muc chi tiet %d cua %s"%(k,ten[i]))
            R=m.get_bounds().sphere_radius/100; T_=LOAI[ten[i][3:]]["Tam"]
            if not sua().set_lod_screen_sizes(m,[1.]+[1.78*(R+LECH/100)/(d*T_) for d in DOI]): raise RuntimeError("Khong dat duoc khoang cach doi muc")
            if len(m.get_editor_property("static_materials"))!=1: raise RuntimeError("%s co hon mot o vat lieu"%m.get_name())
        for i in range(len(ten)):
            m=luoi[goc(i,0)]; eal.set_metadata_tag(m,"PhienBan",ma); eal.save_loaded_asset(m,False)
        for i in range(len(ten)):
            for k in (1,2): eal.delete_asset(luoi[goc(i,k)].get_path_name().split(".")[0])
        L("co: nhap %d mau khom"%len(ten)); luoi=tim()
    ft={}
    for loai,v in LOAI.items():
        mi=gio.tai(G+"MI_SoiCo_"+loai,lambda: at.create_asset("MI_SoiCo_"+loai,G[:-1],unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()))
        mel.set_material_instance_parent(mi,M); so="%g,%g"%(v["Tam"],v["Het"])
        if eal.get_metadata_tag(mi,"SoGoc")!=so: [mel.set_material_instance_scalar_parameter_value(mi,n,v[n]) for n in ("Tam","Het")]; eal.set_metadata_tag(mi,"SoGoc",so)      # chi dat khi tao moi hoac bang LOAI doi: giu so ban da chinh
        mel.update_material_instance(mi); eal.save_loaded_asset(mi,False)
        for i,t in enumerate(ten):
            if t[3:]!=loai: continue
            m=luoi[goc(i,0)]
            if m.get_material(0)!=mi: m.set_material(0,mi); eal.save_loaded_asset(m,False)
            p="FT_%s_%d"%(loai,sum(q[3:]==loai for q in ten[:i])+1); moi=not eal.does_asset_exist(G+p)
            f=gio.tai(G+p,lambda: at.create_asset(p,G[:-1],unreal.FoliageType_InstancedStaticMesh,None))
            if f.get_editor_property("mesh")!=m: f.set_editor_property("mesh",m); moi=True
            if moi:                                # lan dau; sau do giu cai dat ban da chinh
                for a,b in dict(cast_shadow=False,align_to_normal=True,random_yaw=True,density=v["day"]/3.,radius=0.,cull_distance=unreal.Int32Interval(int(v["Het"]*80),int(v["Het"]*100)),
                                scale_x=unreal.FloatInterval(.8,1.2),lighting_channels=unreal.LightingChannels(True,True,False),receives_decals=False).items(): f.set_editor_property(a,b)
            eal.set_metadata_tag(f,THE,p); eal.save_loaded_asset(f,False); ft[i]=f
    return ft

def nhac_co(w):
    """Nhac het co thuoc cac Foliage Type cua script ra khoi level, tra ve {ten: [Transform]}. Loai co ban tu tao, ke ca dung cung hinh khom, van nam yen."""
    doc=lambda: {c.get_path_name():c for a in eas().get_all_level_actors() if isinstance(a,unreal.InstancedFoliageActor) for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.static_mesh and c.get_instance_count()}
    r={}
    for x in eal.list_assets(G[:-1],False) if eal.does_directory_exist(G[:-1]) else []:
        f=unreal.load_asset(x)
        if not isinstance(f,unreal.FoliageType_InstancedStaticMesh) or eal.get_metadata_tag(f,THE)!=f.get_name(): continue
        tr={k:[c.get_instance_transform(i,True) for i in range(c.get_instance_count())] for k,c in doc().items() if c.static_mesh==f.get_editor_property("mesh")}
        unreal.InstancedFoliageActor.remove_all_instances(w,f); con=doc()
        r[f.get_name()]=[q for k,v in tr.items() if k not in con for q in v]
    return r

def lam(nhap):
    """Tra ve ham ghi so; dung_canh.py goi no sau khi da luu level, de so va level luon khop nhau."""
    if not (os.path.isfile(MODELS+".glb") and os.path.isfile(MODELS+".json")): L("CHU Y: chua co seal_path_co.glb, bo qua co tung soi. Chay lai lenh cap nhat, khong kem -ChiDungCanh"); return lambda: None
    J=json.load(open(MODELS+".json")); ten=J["mau"]; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    so=json.load(open(SO)) if os.path.isfile(SO) else None; chu=lambda: [a for a in eas().get_all_level_actors() if isinstance(a,unreal.InstancedFoliageActor)]
    bm=os.path.join(os.path.dirname(SO),"ban_map.ghi"); bm=json.load(open(bm)) if os.path.isfile(bm) else None
    if so and bm is not None and J.get("cua") is not None and bm!=J["cua"]: L("CHU Y: cho moc cua co thuoc ban map khac ban dang nam trong Unreal, nen giu nguyen co cu. Chay lai lenh cap nhat, khong kem -ChiDungCanh hay -BoQuaXuat"); return lambda: None
    the=[str(t)[6:] for a in chu() for t in a.get_editor_property("tags") if str(t).startswith("MS_CO:")]
    if so and so.get("ma") and the and so["ma"] not in the: raise RuntimeError("Level SealPath va so co_da_dat.ghi khong cung mot lan cap nhat, nen khong biet khom co nao la cua ban. Hay tra lai CA thu muc Content/SealPath tu Saved/Backup hoac Git; hoac xoa Content/SealPath/co_da_dat.ghi de rai lai co tu dau (mat co ban tu quet bang FT_...)")
    co=nhac_co(w)                                          # nhac ra truoc khi doi mau khom
    ft=mau_khom(ten,nhap,vat_lieu(gio.tham_so())); FT={f.get_name():f for f in ft.values()}; o=lambda x,y: (int(x//50),int(y//50))
    khoa=lambda n,x,y,z: "%s,%d,%d,%d"%(n,round(x),round(y),round(z)); tach=lambda k: (k.split(",")[0],*map(int,k.split(",")[1:]))
    if so and isinstance(so["dat"],list): so["dat"]=dict.fromkeys(so["dat"])      # so kieu cu: khong ghi co va huong
    cu,xoa,con,them=so["dat"] if so else {},set(so["xoa"]) if so else set(),set(),[]
    def khac(g,q):                                         # ban da doi co hoac xoay khom nay
        r=q.rotation; return g is not None and (max(abs(v-g[0]) for v in (q.scale3d.x,q.scale3d.y,q.scale3d.z))>.012 or abs(r.x*g[1]+r.y*g[2]+r.z*g[3]+r.w*g[4])<.9998)
    if so:                                                 # khong co so (lan dau, hoac ban xoa so de lam lai): thay het bang co trong Blender
        for n,ds in co.items():
            for q in ds:
                v=q.translation; k=next((k for k in (khoa(n.split("_")[1],v.x+a,v.y+b,v.z+c) for a in (0,.3,-.3) for b in (0,.3,-.3) for c in (0,.3,-.3)) if k in cu and not khac(cu[k],q)),None)
                if k: con.add(k)
                else: them.append((n if n in FT else "FT_%s_1"%n.split("_")[1],q))      # khom ban quet them, hoac khom cua map ma ban da phong to, xoay, doi cho
    xoa|=set(cu)-con; quanh={}                                # khom ban da xoa
    for k in con|xoa: n,x,y,z=tach(k); quanh.setdefault((n,*o(x,y)),[]).append((x,y,z,k in xoa))
    def gan(n,x,y,z,kho): return [p for a in (-1,0,1) for b in (-1,0,1) for p in kho.get((n,o(x,y)[0]+a,o(x,y)[1]+b),()) if (x-p[0])**2+(y-p[1])**2<2025 and abs(z-p[2])<60]
    dat={n:[] for n in FT}; ghi,bo,moi={},set(),{}
    for i,x,y,z,qx,qy,qz,qw,s in J["diem"]:
        n=ten[i][3:]; k=khoa(n,x,y,z); moi.setdefault((n,*o(x,y)),[]).append((x,y,z))
        if k in ghi: continue                              # hai khom cung loai trung mot cho: giu mot
        if k in xoa: bo.add(k); continue
        if k not in con and xoa:                           # cho moc moi (Blender rai lai co): neu quanh day phan lon da bi ban xoa thi van de trong
            v=[p[3] for p in gan(n,x,y,z,quanh)]
            if sum(v)*2>len(v): bo.add(k); continue
        dat[ft[i].get_name()].append(unreal.Transform(unreal.Vector(x,y,z),unreal.Quat(qx,qy,qz,qw).rotator(),unreal.Vector(s,s,s))); ghi[k]=[s,qx,qy,qz,qw]
    nho=bo|{k for k in xoa-bo if not gan(*tach(k),moi)}     # cho da xoa ma lan nay khong co diem moc nao gan do: van nho cho lan sau
    for n,q in them:
        if n in dat: dat[n].append(q)
        else: L("CHU Y: khong con loai co %s, bo mot khom ban quet"%n)
    la=lambda: Counter(c.static_mesh.get_name() for a in eas().get_all_level_actors() if isinstance(a,unreal.InstancedFoliageActor) for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.static_mesh for _ in range(c.get_instance_count()))
    truoc=la()
    for n,ds in dat.items():
        if ds: unreal.InstancedFoliageActor.add_instances(w,FT[n],ds)
    sau=la(); thieu={n:(sau[m]-truoc[m],len(dat[n])) for n,m in ((n,f.get_editor_property("mesh").get_name()) for n,f in FT.items()) if sau[m]-truoc[m]!=len(dat[n])}
    if thieu: raise RuntimeError("Rai co khong du so khom (co, can): %s"%thieu)
    L("co tung soi: %d khom (%s), giu %d khom ban quet them, de trong %d khom o cho ban da xoa"%(sum(map(len,dat.values())),", ".join("%s %d"%(t,sum(len(v) for n,v in dat.items() if n.split("_")[1]==t)) for t in LOAI),len(them),len(bo)))
    ma=dau(sorted(ghi),os.urandom(8))
    for a in chu(): a.set_editor_property("tags",[t for t in a.get_editor_property("tags") if not str(t).startswith("MS_CO:")]+[unreal.Name("MS_CO:"+ma)])
    def luu():
        with open(SO+".tam","w") as f: json.dump({"ma":ma,"dat":ghi,"xoa":sorted(nho)},f,separators=(",",":"))
        os.replace(SO+".tam",SO)
    return luu
