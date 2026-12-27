# La va bui bay theo gio o khu tuong. dung_canh.py goi lam() sau gio.lam().
#   LaBay, BuiBay   hai luoi gom nhieu manh nho; moi manh mang 4 so ngau nhien o UV1, UV2 va goc cua no o UV3
#   M_LaBay         vat lieu dat tung chiec la: bay theo gio, lon vong, quanh quan trong hop 60 x 44 m quanh may quay nen luc nao cung du day
#   M_BuiBay        vet bui manh lao nhanh va dai bui mong sa sat dat
# Nhieu it: o La Bay cua MS_Gio. Gio cang manh thi la cang nhieu; gio nhe (Suc Gio x Gio Khu Tuong duoi 0.9) thi khong co la bay.
import unreal, json, struct, random, os, inspect, hashlib
from ms import *
import gio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
G=gio.G; D_="/Game/SealPath/Gio/LaBay"
SO_LA,SO_BUI=3600,1200                   # so manh khi La Bay = 2; mac dinh 1 thi hien mot nua
VUNG=((-90,15),(30,135),(-3,17))        # hop bao (met, toa do Blender): la chi hien khi may quay o trong hoac gan khu tuong

# Phan chung: r1..r4 ngau nhien, u doc gio, v ngang gio (met). Toa do Blender: x=X, y=-Y, z=Z
CHUNG="""
float r1=UV1.x, r2=UV1.y, r3=UV2.x, r4=UV2.y, t=GioGiay*NhipGio;
float2 W=float2(.96,.28); float3 C=float3(Cam.x,-Cam.y,Cam.z)*.01;
float cu=dot(C.xy,W), cv=dot(C.xy,float2(-W.y,W.x));
float day=LaBay*.5*saturate((SucGio*GioKhuTuong-.9)/1.3), hien=saturate((day-frac(r4*13.7+r1*3.1))*25);
#ifdef HIT_PROXY_SHADER
hien=0;
#endif
"""
# (HIT_PROXY_SHADER: luot ve Unreal dung de biet ban bam trung vat nao; thu la ve 0 de khong bam nham vao la va bui)
NEN="lerp(.61,1,smoothstep(6,7,length(q-float2(-36,83))))"      # nen khu tuong thap hon goc toa do: 1 m, rieng san tron 0.61 m
VAO=("SucGio","GioKhuTuong","NhipGio","LaBay")
LA=CHUNG+"""
float a=frac(r4*7.3+r2), b=frac(r1*11.9+r3*5.3), thap=step(r3,.38);                       // thap: la la sat dat, nay tung nhip
float u=r1*60+t*(6.5+5*a)+sin(t*1.3+r4*40)*1.6, v=r2*44+sin(t*(.9+a)+b*30)*(.5+1.6*r3)+sin(t*2.7+r1*50)*.35;
float du=(frac((u-cu)/60+.5)-.5)*60, dv=(frac((v-cv)/44+.5)-.5)*44; u=cu+du; v=cv+dv;
float bay=.5+11*pow(saturate(r3),2.1)+sin(t*(1.6+b)+a*25)*(.3+.9*r3)+sin(t*3.1+r2*40)*.18;
float z=lerp(bay,.12+abs(sin(t*(2.1+a)+b*20))*(.25+.55*b),thap);
float2 q=float2(u*W.x-v*W.y,u*W.y+v*W.x); float3 p=float3(q,z-"""+NEN+""");
float co=(.085+.10*b)*hien*smoothstep(57,68,p.y)*saturate((30-abs(du))/5)*saturate((22-abs(dv))/4)*saturate((length(p-C)-1.1)/1.2);
float3 o=float3(UV3.x,UV3.y,abs(UV3.x)*(.2+.7*a))*co, k=normalize(float3(sin(r4*91),cos(r1*57),sin(r2*73)+.2));
float g=t*(3.5+7*b)+r3*50, s=sin(g), c=cos(g); o=o*c+cross(k,o)*s+k*dot(k,o)*(1-c);       // la lon vong quanh mot truc rieng
p+=o; return float3(p.x,-p.y,p.z)*100-VT;"""
BUI=CHUNG+"""
float dai=step(r3,.09), a=frac(r4*7.3+r2), b=frac(r1*11.9+r3*5.3);                        // dai: dai bui mong lon; con lai la vet bui manh
float u=r1*56+t*lerp(13+6*a,7.5+2*a,dai), v=r2*44+sin(t*(.8+a)+b*30)*.8;
float du=(frac((u-cu)/56+.5)-.5)*56, dv=(frac((v-cv)/44+.5)-.5)*44; u=cu+du; v=cv+dv;
float2 q=float2(u*W.x-v*W.y,u*W.y+v*W.x); float z=lerp(.15+4.5*pow(b,2.4)+sin(t*2.3+a*30)*.15,.35+.35*b,dai)-"""+NEN+""";
float3 p=float3(q,z), X=float3(W,sin(t*1.7+b*40)*.08), Y=normalize(cross(X,p-C)+1e-4);
float h=hien*smoothstep(57,68,p.y)*saturate((28-abs(du))/6)*saturate((22-abs(dv))/4)*saturate((length(p-C)-lerp(1.5,4,dai))/2);
p+=X*UV3.x*h*lerp(.35+.6*a,5+3*a,dai)+Y*UV3.y*h*lerp(.018+.018*b,1.0+.7*b,dai);
return float3(p.x,-p.y,p.z)*100-VT;"""
PHAP="float3 p=Parameters.WorldPosition_CamRelative, n=normalize(cross(ddy(p),ddx(p))+1e-7); return dot(n,p)>0?-n:n;"
MO="""float dai=step(UV2.x,.09), x=1-abs(UV3.x)*2, y=1-abs(UV3.y)*2; float2 q=float2(UV3.x*5+UV1.x*40-GioGiay*.5,UV3.y*2.2+UV1.y*30);
float may=.55+.25*sin(q.x*2.1+sin(q.y*2.7)*1.3)+.2*sin(q.x*4.7-q.y*3.9);
return lerp(x*x*(3-2*x)*y*.42,x*x*(3-2*x)*y*y*(3-2*y)*may*.12,dai);"""

def dau(*x): return hashlib.md5("".join(str(q) for q in x).encode()).hexdigest()[:12]

def tep(p):
    """Viet file .glb chua hai luoi. Moi manh la co nep gap o giua nen bat sang khac nhau khi lon vong."""
    rd=random.Random(7); buf=bytearray(); bv=[]; ac=[]; ms_=[]
    O=[(c,1024+256*h) for h in (0,1) for c in range(0,1024,256)]+[(256,1536),(768,1536)]        # 10 chiec la don trong anh litter (2048 x 2048)
    def them(ds,kieu,ct,dich=None):
        while len(buf)%4: buf.append(0)
        n=len(ds)//{"SCALAR":1,"VEC2":2,"VEC3":3}[kieu]; b=struct.pack("<%d%s"%(len(ds),"f" if ct==5126 else "I"),*ds)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),target=dich or 34962)); buf.extend(b); q=dict(bufferView=len(bv)-1,componentType=ct,count=n,type=kieu)
        if kieu=="VEC3": q.update(min=[min(ds[i::3]) for i in range(3)],max=[max(ds[i::3]) for i in range(3)])
        ac.append(q); return len(ac)-1
    for ten,so,la in (("LaBay",SO_LA,True),("BuiBay",SO_BUI,False)):
        P_,N_,U=[],[],[[],[],[],[]]; I=[]
        goc=[(x,y) for y in (-.5,.5) for x in ((-.5,0,.5) if la else (-.5,.5))]; k=3 if la else 2
        for i in range(so):
            c=[rd.uniform(*v) for v in VUNG]; r=[rd.random() for _ in range(4)]; ox,oy=rd.choice(O); d=len(P_)//3
            if i<8: c=[VUNG[j][(i>>j)&1] for j in range(3)]                    # 8 manh dau o 8 goc de hop bao luon du rong
            for x,y in goc:
                P_+=[c[0]+x*.1,c[2],-(c[1]+y*.1)]; N_+=[0,1,0]
                U[0]+=[(ox+128+x*250)/2048,(oy+128+y*250)/2048] if la else [x+.5,y+.5]; U[1]+=r[:2]; U[2]+=r[2:]; U[3]+=[x,y]
            for q in range(k-1): I+=[d+q,d+q+1,d+q+k,d+q+1,d+q+k+1,d+q+k]
        at_=dict(POSITION=them(P_,"VEC3",5126),NORMAL=them(N_,"VEC3",5126)); at_.update({"TEXCOORD_%d"%i:them(u,"VEC2",5126) for i,u in enumerate(U)})
        ms_.append(dict(name=ten,primitives=[dict(attributes=at_,indices=them(I,"SCALAR",5125,34963))]))
    j=dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(name=m["name"],mesh=i) for i,m in enumerate(ms_)],meshes=ms_,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(buf))])
    t=json.dumps(j,separators=(",",":")).encode(); t+=b" "*(-len(t)%4); buf+=b"\0"*(-len(buf)%4)
    with open(p,"wb") as f: f.write(b"glTF"+struct.pack("<II",2,28+len(t)+len(buf))+struct.pack("<I",len(t))+b"JSON"+t+struct.pack("<I",len(buf))+b"BIN\0"+buf)

def vat_lieu(ten,mpc,code,la):
    p=G+ten; ma=dau(code,PHAP,MO,inspect.getsource(vat_lieu))
    if not gio.cu_roi(p,ma): return unreal.load_asset(p)
    if eal.does_asset_exist(p): eal.delete_asset(p)
    M=at.create_asset(ten,G[:-1],unreal.Material,unreal.MaterialFactoryNew()); y=[0]
    def E(c,**k):
        n=mel.create_material_expression(M,c,-900,y[0]); y[0]+=140
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def noi(a,ra,b,vao):
        if not mel.connect_material_expressions(a,ra,b,vao): raise RuntimeError("Khong noi duoc %s -> %s"%(ten,vao))
    def ra_(a,ra,o):
        if not mel.connect_material_property(a,ra,o): raise RuntimeError("Khong noi duoc %s: %s"%(ten,o))
    def hlsl(ma_,kieu,vao):
        c=mel.create_material_expression(M,unreal.MaterialExpressionCustom,-400,y[0]); c.set_editor_property("code",ma_); c.set_editor_property("output_type",getattr(unreal.CustomMaterialOutputType,kieu)); ds=[]
        for n in vao: z=unreal.CustomInput(); z.set_editor_property("input_name",n); ds.append(z)
        c.set_editor_property("inputs",ds); [noi(x,"",c,n) for n,x in vao.items()]; return c
    UV={"UV%d"%i:E(unreal.MaterialExpressionTextureCoordinate,coordinate_index=i) for i in (1,2,3)}; gi=E(unreal.MaterialExpressionTime)
    vao=dict(UV,GioGiay=gi,VT=E(unreal.MaterialExpressionWorldPosition,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),Cam=E(unreal.MaterialExpressionCameraPositionWS))
    vao.update({n:E(unreal.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=n) for n in VAO})
    MP=unreal.MaterialProperty; ra_(hlsl(code,"CMOT_FLOAT3",vao),"",MP.MP_WORLD_POSITION_OFFSET); M.set_editor_property("two_sided",True)
    if la:
        M.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); M.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); M.set_editor_property("tangent_space_normal",False)
        a=E(unreal.MaterialExpressionTextureSampleParameter2D,parameter_name="Anh"); sang=E(unreal.MaterialExpressionScalarParameter,parameter_name="Sang",default_value=1.4)
        m=hlsl("return Anh*Sang*(.7+.6*frac(UV2.y*17.3));","CMOT_FLOAT3",dict(Anh=a,Sang=sang,UV2=UV["UV2"]))
        ra_(m,"",MP.MP_BASE_COLOR); ra_(m,"",MP.MP_SUBSURFACE_COLOR); ra_(a,"A",MP.MP_OPACITY_MASK); ra_(hlsl(PHAP,"CMOT_FLOAT3",{}),"",MP.MP_NORMAL)
        ra_(E(unreal.MaterialExpressionConstant,r=.75),"",MP.MP_ROUGHNESS); ra_(E(unreal.MaterialExpressionConstant,r=.2),"",MP.MP_SPECULAR)
    else:
        M.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT); M.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
        ra_(E(unreal.MaterialExpressionVectorParameter,parameter_name="Mau",default_value=lin((.31,.36,.32))),"",MP.MP_EMISSIVE_COLOR)
        f=E(unreal.MaterialExpressionDepthFade,fade_distance_default=45.); noi(hlsl(MO,"CMOT_FLOAT1",dict(UV,GioGiay=gi)),"",f,"Opacity"); ra_(f,"",MP.MP_OPACITY)
    mel.recompile_material(M); eal.set_metadata_tag(M,"PhienBan",ma); eal.save_loaded_asset(M,False); L("la bay: dung "+ten); return M

def lam(put,nhap):
    mpc=gio.tham_so(); f=W+"la_bay.glb"; ma=dau(inspect.getsource(tep),SO_LA,SO_BUI,VUNG)
    tim=lambda: {m.get_name():m for m in (unreal.load_asset(x) for x in (eal.list_assets(D_,True) if eal.does_directory_exist(D_) else [])) if isinstance(m,unreal.StaticMesh)}
    luoi=tim()
    if not {"LaBay","BuiBay"}<=set(luoi) or any(eal.get_metadata_tag(m,"PhienBan")!=ma for m in luoi.values()):
        tep(f); nhap(f,D_,"la_bay"); os.remove(f); luoi=tim()
        for m in luoi.values():
            ns=m.get_editor_property("nanite_settings"); ns.enabled=False; m.set_editor_property("nanite_settings",ns); eal.set_metadata_tag(m,"PhienBan",ma); eal.save_loaded_asset(m,False)
    anh=unreal.load_asset("/Game/SealPath/Map/seal_path/Textures/litter")
    if not anh: L("CHU Y: khong thay anh litter, bo qua la bay"); return
    for ten,code,la in (("LaBay",LA,True),("BuiBay",BUI,False)):
        M=vat_lieu("M_"+ten,mpc,code,la); mi=gio.tai(G+"MI_"+ten,lambda: at.create_asset("MI_"+ten,G[:-1],unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()))
        mel.set_material_instance_parent(mi,M)
        if la: mel.set_material_instance_texture_parameter_value(mi,"Anh",anh)
        mel.update_material_instance(mi); eal.save_loaded_asset(mi,False)
        c=put(unreal.StaticMeshActor,ten,unreal.Vector(0,0,0)).static_mesh_component; c.set_static_mesh(luoi[ten]); c.set_material(0,mi); c.set_cast_shadow(False); c.set_collision_profile_name("NoCollision")
        L("la bay: %s %d manh"%(ten,SO_LA if la else SO_BUI))
