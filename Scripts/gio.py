# Gio va co re. dung_canh.py goi lam() sau khi map da nhap xong.
#   M_CoCay    vat lieu glTF cua Unreal + cong thuc gio trong o World Position Offset (cung cong thuc voi nhom nut SealWind, blender/seal_path/wind.py)
#   MI_Gio_*   ban co gio cua tung vat lieu co, la, vo cay, co rach; duoi _Goc: luoi co them do lech toi goc khom (co, duong xi)
#   MPC_Gio    so dung chung ma vat lieu doc: suc gio, do gat, vi tri nhan vat va vet phia sau
#   BP_Gio     vat MS_Gio trong level: moi khung hinh ghi vi tri nhan vat vao MPC_Gio; o Details, muc Gio, co cac so trong bang SO de chinh
import unreal, json, struct, re, os, hashlib, inspect
from ms import *
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary
G="/Game/SealPath/Gio/"; VL="/Game/SealPath/Map/seal_path/Materials/"
GLB=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/../../mystic-seal/public/models/seal_path.glb"
CO=("DryGrass","OliveLeaf","GoldenGrass","StrawGrass","Bark","GaleBark","BannerCloth","Ember")
goc_ten=lambda n: re.sub(r"_\d{3}$","",n)                # ban chep trong Blender (Bark.001) sang day thanh Bark_001, van phai co gio
co_gio=lambda n: n.startswith("Plant") or goc_ten(n) in CO
rung=lambda n: .016 if n.startswith("Plant") else .03 if goc_ten(n)=="BannerCloth" else 0.       # la rung nhe, met
LECH=400.            # cm: ngon cay lac xa nhat so voi luc dung yen; Unreal noi khung bao them chung nay de khong giau nham cay o mep man hinh

# Cac so chinh duoc o MS_Gio va gia tri mac dinh. SucGio: ca map. GioKhuTuong: khu tuong manh gap may lan. NhipGio: nhanh cham. GatCo: co re quanh nhan vat. LaBay: la va bui bay (la_bay.py)
# Muon gio noi len luc dang choi thi doi SucGio hoac GioKhuTuong; dung doi NhipGio vi no nhan ca thoi gian da troi, cay se giat
SO={"SucGio":1.,"GioKhuTuong":2.2,"NhipGio":1.25,"GatCo":1.,"LaBay":1.}

# Toa do Blender (met): x=X, y=-Y, z=Z. UV1=(s, 1-q): s bien do dung dua; q>0 do cao bi gat; q<0 cay lon, lac cham. UV2=(lech x, 1-lech y) tinh tu goc khom
HLSL="""
float s=UV1.x, q=1-UV1.y, x=VT.x*.01, y=-VT.y*.01, z=VT.z*.01, t=GioGiay*NhipGio, T=t*.15707963;
float2 goc=CoGoc*float2(UV2.x,1-UV2.y);
float big=saturate(-q), u=x*.96+y*.28, v=y*.96-x*.28;
// khu tuong nam tren mom da trong, qua cong vuon (y 56..66) la gio manh dan len. bao: 0 = gio thuong, 1 = gio lon
float suc=min(SucGio*lerp(1,GioKhuTuong,smoothstep(56,66,y-goc.y)),4), bao=saturate(suc-1);
float A=sin(u*.16-T*8+sin(v*.13+T*4)*1.3), B=sin(u*.43+v*.21-T*18), gust=.5+A*.35+B*.15;
float C=lerp(sin(u*.9+v*.7-T*26),sin(u*.20+v*.16-T*14),big), D=lerp(sin(u*.6-v*1.1+T*22),sin(v*.22-u*.10+T*10),big);
// gio lon: ca cay giat manh hon mot nhip moi giay, canh con run nhanh, co gon song lien tuc
float giat=lerp(sin(u*1.5+v*.5-t*8.5),sin(u*.31+v*.24-t*5.2+sin(t*1.7+v*.2)*.9),big), run=sin(x*1.7+z*1.3+y*.8-t*15)+sin(y*2.1-z*.9-x*.6+t*19);
float e=gust*.8+.3, m=s*suc, along=m*(gust*1.25-lerp(.45,.12,bao)+C*e*.34+giat*e*bao*.17), across=m*(D*e*.34+giat*C*e*bao*.10);
along+=big*bao*run*e*min(s,.35)*.10; across-=big*bao*run*e*min(s,.35)*.08;
float tran=max(s*3.4,.01); along=lerp(along,tran*tanh(along/tran),big);                  // cay cong toi da chung nay, gio to may cung khong gay
float tw=Rung*suc*e*saturate(s*30);
float fx=sin(x*11+y*7+z*5+T*58)*tw, fz=sin(x*5+y*9+z*13-T*46)*tw, grass=saturate(q*200), lim=max(q,.004);
float a=lerp(1,1/sqrt((along*along+across*across)/(lim*lim*.72)+1),grass); along*=a; across*=a;
float3 d=float3(along*.96-across*.28+fx,along*.28+across*.96,fz*.7-(lim-sqrt(max(lim*lim-along*along-across*across,0)))*grass-along*big*bao*.38);     // cay nga ve phia nao thi ngon ha xuong phia do
// co re quanh doan thang tu nhan vat toi vet phia sau (dai nhat 1.5 m)
float chay; float3 P=float3(NhanVat.x,-NhanVat.y,NhanVat.z)*.01; float2 V=float2(Vet.x,-Vet.y)*.01-P.xy; chay=saturate(length(V)*1.3); V*=min(1,1.5/max(length(V),.001));
float2 r=float2(x,y)-goc-P.xy; float k=saturate(dot(r,V)/max(dot(V,V),.01)); r-=V*k;
float l=sqrt(dot(r,r)+.04), f=saturate((.78-l)/.56);                                               // xa hon 0.65-0.85 m thi khong dung toi
f=f*f*(3-f*2)*(1-k*.75)*GatCo*NhanVat.w*saturate(2.2-abs(z-P.z-.4)*1.4);
// nghieng = canh co nga ngang bao nhieu phan chieu cao (GatCo=1: mot phan ba), ngon ha xuong theo cung tron; rieng co ngay duoi chan bi dap thap them
float nghieng=min(f*.34,.9);
d*=max(0,1-f*saturate(q*3)*.35); d.xy+=r/l*clamp(q,0,.8)*nghieng; d.z-=max(q,0)*min(1-sqrt(1-nghieng*nghieng)+f*saturate((.42-l)/.2)*.22,.9);
d.xy+=float2(sin(t*25+x*9+y*4),cos(t*22+y*8-x*5))*clamp(q,0,.6)*.06*f*chay;                // la rung nhe khi nhan vat dang di qua, dung lai thi thoi
return float3(d.x,-d.y,d.z)*100;"""

def tai(p,tao):
    return unreal.load_asset(p) if eal.does_asset_exist(p) else tao()

def tham_so():
    """Tao MPC_Gio, hoac them so con thieu vao ban dang co (giu nguyen so cu vi vat lieu nho chung theo ma rieng)."""
    c=tai(G+"MPC_Gio",lambda: at.create_asset("MPC_Gio",G[:-1],unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())); doi=False
    for o,lop,ds in (("scalar_parameters",unreal.CollectionScalarParameter,SO),
                     ("vector_parameters",unreal.CollectionVectorParameter,{n:unreal.LinearColor(0,0,-99999,0) for n in ("NhanVat","Vet","NhanVatCu","VetCu")})):    # w=0: chua co nhan vat, co khong re
        co=list(c.get_editor_property(o)); ten=[re.search('ParameterName="?([^",)]+)',x.export_text()).group(1) for x in co]; them=[]
        for n,v in ds.items():
            if n not in ten: p=lop(); p.set_editor_property("parameter_name",n); p.set_editor_property("default_value",v); them.append(p)
        if them: c.set_editor_property(o,co+them); doi=True
    if doi: eal.save_loaded_asset(c,False)
    return c

def ma_ban(f): return hashlib.md5((inspect.getsource(f)+str(SO)+(HLSL+str(LECH) if f is vat_lieu else "")).encode()).hexdigest()[:12]     # doi cong thuc hoac cach dung thi dau nay doi theo
def cu_roi(p,d): return not eal.does_asset_exist(p) or eal.get_metadata_tag(unreal.load_asset(p),"PhienBan")!=d

def vat_lieu(mpc):
    p=G+"M_CoCay"
    if not cu_roi(p,ma_ban(vat_lieu)): return unreal.load_asset(p)
    if eal.does_asset_exist(p): eal.delete_asset(p)
    M=at.duplicate_asset("M_CoCay",G[:-1],unreal.load_asset("/InterchangeAssets/gltf/M_Default")); E=lambda c,y,**k: (lambda n: ([n.set_editor_property(a,b) for a,b in k.items()],n)[1])(mel.create_material_expression(M,c,-900,y))
    vao=[("VT",E(unreal.MaterialExpressionWorldPosition,2000,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)),
         ("UV1",E(unreal.MaterialExpressionTextureCoordinate,2100,coordinate_index=1)),("UV2",E(unreal.MaterialExpressionTextureCoordinate,2200,coordinate_index=2)),("GioGiay",E(unreal.MaterialExpressionTime,2300)),
         ("Rung",E(unreal.MaterialExpressionScalarParameter,2400,parameter_name="Rung",group="Gio",default_value=0.)),("CoGoc",E(unreal.MaterialExpressionScalarParameter,2500,parameter_name="CoGoc",group="Gio",default_value=0.))]
    vao+=[(n,E(unreal.MaterialExpressionCollectionParameter,2600+i*100,collection=mpc,parameter_name=n)) for i,n in enumerate(k for k in SO if k!="LaBay")]
    for i,n in enumerate(("NhanVat","Vet"),2):        # khung hinh truoc doc vi tri cu, nho vay khu rang cua biet co dang bi gat va khong lam nhoe
        k=E(unreal.MaterialExpressionPreviousFrameSwitch,2800+i*200); hai=[str(x) for x in mel.get_material_expression_input_names(k)]
        for j,x in enumerate((n,n+"Cu")):
            q=mel.create_material_expression(M,unreal.MaterialExpressionCollectionParameter,-1200,2800+i*200+j*100); q.set_editor_property("collection",mpc); q.set_editor_property("parameter_name",x)
            if not mel.connect_material_expressions(q,"",k,hai[j]): raise RuntimeError("Khong noi duoc "+x)
        vao.append((n,k))
    cu=mel.create_material_expression(M,unreal.MaterialExpressionCustom,-400,2300); cu.set_editor_property("description","Gio va co re"); cu.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT3); cu.set_editor_property("code",HLSL)
    ins=[]
    for n,_ in vao: z=unreal.CustomInput(); z.set_editor_property("input_name",n); ins.append(z)
    cu.set_editor_property("inputs",ins)
    for n,x in vao:
        if not mel.connect_material_expressions(x,"",cu,n): raise RuntimeError("Khong noi duoc "+n)
    if not mel.connect_material_property(cu,"",unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET): raise RuntimeError("Khong noi duoc World Position Offset")
    # la hai mat: Unreal lat phap tuyen o mat sau lam mat sau toi den; nhan them dau cua mat de hai mat sang nhu nhau (LaHaiMat = 1: la, 0: vo cay, vai)
    MN=unreal.MaterialProperty.MP_NORMAL; nm=mel.get_material_property_input_node(M,MN)
    if not nm: raise RuntimeError("Khong thay nut Normal")
    ra=mel.get_material_property_input_node_output_name(M,MN)
    dau=E(unreal.MaterialExpressionTwoSidedSign,3400); hm=E(unreal.MaterialExpressionScalarParameter,3500,parameter_name="LaHaiMat",group="Gio",default_value=0.)
    lp=mel.create_material_expression(M,unreal.MaterialExpressionLinearInterpolate,-600,3400); lp.set_editor_property("const_a",1.); nh=mel.create_material_expression(M,unreal.MaterialExpressionMultiply,-300,3400)
    if not (mel.connect_material_expressions(dau,"",lp,"B") and mel.connect_material_expressions(hm,"",lp,"Alpha") and mel.connect_material_expressions(nm,ra,nh,"A") and mel.connect_material_expressions(lp,"",nh,"B") and mel.connect_material_property(nh,"",MN)): raise RuntimeError("Khong noi duoc phap tuyen hai mat")
    M.set_editor_property("max_world_position_offset_displacement",LECH)
    mel.recompile_material(M); eal.set_metadata_tag(M,"PhienBan",ma_ban(vat_lieu)); eal.save_loaded_asset(M,False)
    L("gio: vua dung lai cong thuc gio (M_CoCay). Mo Unreal xem co: neu co, cay thanh mau xam va dung yen la HLSL trong gio.py viet sai"); return M

def ban_gio(M,n,goc):
    """Chep vat lieu n vua nhap sang ban co gio: cung anh, mau, so, cung kieu trong suot va hai mat."""
    m=unreal.load_asset(VL+n); ten="MI_Gio_"+n+("_Goc" if goc else "")
    mi=tai(G+ten,lambda: at.create_asset(ten,G[:-1],unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()))
    chuoi=[]; p=m
    while isinstance(p,unreal.MaterialInstanceConstant): chuoi.append(p); p=p.get_editor_property("parent")
    mel.set_material_instance_parent(mi,M); mel.clear_all_material_instance_parameters(mi)
    o=mi.get_editor_property("base_property_overrides")
    for k,v in (("blend_mode",unreal.BlendMode.BLEND_OPAQUE),("two_sided",False),("opacity_mask_clip_value",.3333)):
        co=[c.get_editor_property("base_property_overrides") for c in chuoi if c.get_editor_property("base_property_overrides").get_editor_property("override_"+k)]
        o.set_editor_property("override_"+k,bool(co)); o.set_editor_property(k,co[0].get_editor_property(k) if co else v)
    mi.set_editor_property("base_property_overrides",o)
    for k in mel.get_scalar_parameter_names(m): mel.set_material_instance_scalar_parameter_value(mi,k,mel.get_material_instance_scalar_parameter_value(m,k))
    for k in mel.get_vector_parameter_names(m): mel.set_material_instance_vector_parameter_value(mi,k,mel.get_material_instance_vector_parameter_value(m,k))
    for k in mel.get_texture_parameter_names(m):
        t=mel.get_material_instance_texture_parameter_value(m,k)
        if t: mel.set_material_instance_texture_parameter_value(mi,k,t)
    for k in mel.get_static_switch_parameter_names(m): mel.set_material_instance_static_switch_parameter_value(mi,k,mel.get_material_instance_static_switch_parameter_value(m,k))
    mel.set_material_instance_scalar_parameter_value(mi,"Rung",rung(n)); mel.set_material_instance_scalar_parameter_value(mi,"CoGoc",float(goc)); mel.set_material_instance_scalar_parameter_value(mi,"LaHaiMat",float(n.startswith("Plant")))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi,False); return mi

def blueprint(mpc):
    p=G+"BP_Gio"; B=unreal.BlueprintEditorLibrary
    if not cu_roi(p,ma_ban(blueprint)): return unreal.load_asset(p)
    if eal.does_asset_exist(p): eal.delete_asset(p)
    bp=B.create_blueprint_asset_with_parent(p,unreal.Actor.static_class())
    so,ve=B.get_basic_type_by_name("real"),B.get_struct_type(unreal.Vector.static_struct())
    for n,t in [(n,so) for n in SO]+[("Vet",ve)]:
        if not B.add_member_variable(bp,n,t): raise RuntimeError("Khong them duoc bien "+n)
    for n in SO: B.set_blueprint_variable_instance_editable(bp,n,True); B.set_blueprint_variable_category(bp,n,"Gio")
    B.compile_blueprint(bp)
    M_="/Script/Engine.KismetMaterialLibrary:"; K="/Script/Engine.KismetMathLibrary:"
    def ve_do_thi(g,vao,ca):
        ed=unreal.BlueprintGraphEditor.get_graph_editor(g); vt=[0]
        def dat(n,x,y):
            if not n: raise RuntimeError("Khong tao duoc nut Blueprint")
            n.set_node_pos(unreal.IntPoint(x,y+700)); return n             # duoi cac nut mau Unreal dat san
        ham=lambda f,x,y: dat(ed.add_call_function_node(f),x,y)
        def chan(n,ten,ra): return next(q for q in n.list_all_pins() if str(q.get_pin_name()).lower()==ten.lower() and (q.get_pin_direction()==unreal.EdGraphPinDirection.EGPD_OUTPUT)==ra)
        def noi(a,ta,b,tb):
            if not chan(a,ta,True).try_create_connection(chan(b,tb,False)): raise RuntimeError("Khong noi duoc %s -> %s"%(ta,tb))
        def gan(n,ten,v):
            if not chan(n,ten,False).set_pin_value(v): raise RuntimeError("Khong dat duoc "+ten)
        def ghi(loai,ten,x,y): n=ham(M_+"Set%sParameterValue"%loai,x,y); gan(n,"Collection",mpc.get_path_name()); gan(n,"ParameterName",ten); return n
        x0=940-320*len(SO); dat(vao,x0-320,0); truoc,ra=vao,"then"
        for i,n in enumerate(SO):
            s=ghi("Scalar",n,x0+i*320,0); noi(dat(ed.add_get_member_variable_node(n),x0-180+i*320,160),n,s,"ParameterValue"); noi(truoc,ra,s,"execute"); truoc,ra=s,"then"
        if not ca: return
        nv=ham("/Script/Engine.GameplayStatics:GetPlayerPawn",700,300); co=ham("/Script/Engine.KismetSystemLibrary:IsValid",900,220); re=dat(ed.add_branch_node(),1000,0)
        noi(nv,"ReturnValue",co,"Object"); noi(co,"ReturnValue",re,"Condition"); noi(truoc,ra,re,"execute")
        ch=ham("/Script/Engine.Pawn:GetNavAgentLocation",900,380); noi(nv,"ReturnValue",ch,"self")
        lui=ham(K+"VInterpTo",1200,300); noi(dat(ed.add_get_member_variable_node("Vet"),1020,480),"Vet",lui,"Current"); noi(ch,"ReturnValue",lui,"Target"); noi(vao,"DeltaSeconds",lui,"DeltaTime"); gan(lui,"InterpSpeed","3.3")
        gh=dat(ed.add_set_member_variable_node("Vet"),1450,0); noi(re,"then",gh,"execute"); noi(lui,"ReturnValue",gh,"Vet")
        m1,m2=ham(K+"Conv_VectorToLinearColor",1450,300),ham(K+"Conv_VectorToLinearColor",1750,300); noi(ch,"ReturnValue",m1,"InVec"); noi(lui,"ReturnValue",m2,"InVec")
        for i,n in enumerate(("NhanVat","Vet")):      # cat vi tri khung hinh truoc lai truoc khi ghi vi tri moi
            c=ghi("Vector",n+"Cu",1700+i*320,0); d=ham(M_+"GetVectorParameterValue",1700+i*320,-200); gan(d,"Collection",mpc.get_path_name()); gan(d,"ParameterName",n)
            noi(d,"ReturnValue",c,"ParameterValue"); noi(gh,"then",d,"execute"); noi(d,"then",c,"execute"); gh=c
        g1,g2=ghi("Vector","NhanVat",2340,0),ghi("Vector","Vet",2660,0)
        noi(m1,"ReturnValue",g1,"ParameterValue"); noi(m2,"ReturnValue",g2,"ParameterValue"); noi(gh,"then",g1,"execute"); noi(g1,"then",g2,"execute")
    ve_do_thi(B.find_event_graph(bp),B.add_event_override(bp,"ReceiveTick",unreal.IntPoint(0,0)),True)
    cs=B.find_graph(bp,"UserConstructionScript"); dau=[n for n in unreal.BlueprintGraphEditor.get_graph_editor(cs).list_all_nodes() if n.get_class().get_name()=="K2Node_FunctionEntry"][0]
    ve_do_thi(cs,dau,False)                         # keo so trong Details la thay ngay, khong can bam Play
    if not B.compile_blueprint(bp): raise RuntimeError("BP_Gio khong bien dich duoc")
    cdo=unreal.get_default_object(B.generated_class(bp)); [cdo.set_editor_property(n,v) for n,v in SO.items()]
    k=cdo.get_editor_property("primary_actor_tick"); k.set_editor_property("tick_even_when_paused",True); cdo.set_editor_property("primary_actor_tick",k)      # luc tam dung vi tri cu van bat kip, co khong nhoe
    eal.set_metadata_tag(bp,"PhienBan",ma_ban(blueprint)); eal.save_loaded_asset(bp,False); L("gio: dung BP_Gio"); return bp

def doc_so(a):
    """Chi lay cac so ban da chinh khac mac dinh o MS_Gio, de khi doi mac dinh trong bang SO thi level cung doi theo."""
    r={}; goc=unreal.get_default_object(a.get_class())
    for k in SO:
        try: v,cu=a.get_editor_property(k),goc.get_editor_property(k)
        except Exception: continue
        if abs(v-cu)>1e-6: r[k]=v
    return r

def lam(put,so):
    mpc=tham_so(); M=vat_lieu(mpc)
    with open(GLB,"rb") as b: k=struct.unpack("<I",b.read(20)[12:16])[0]; j=json.loads(b.read(k))
    ten=lambda s: re.sub("[^0-9A-Za-z]","_",s); kenh={}
    for q in j["nodes"]:
        if "mesh" in q: at_=[r["attributes"] for r in j["meshes"][q["mesh"]]["primitives"]]; kenh[ten(q["name"])]=(all("TEXCOORD_1" in a for a in at_),all("TEXCOORD_2" in a for a in at_))
    dung,xong,n={},set(),0
    for a in eas().get_all_level_actors():
        if not isinstance(a,unreal.StaticMeshActor) or not cua_map(a): continue
        m=a.static_mesh_component.static_mesh; c,g=kenh.get(ten(a.get_actor_label()),(False,False))
        if not m or not c or m.get_path_name() in xong or not m.get_path_name().startswith("/Game/SealPath/Map/"): continue
        xong.add(m.get_path_name()); doi=False; so_o=0
        for i,s in enumerate(m.get_editor_property("static_materials")):
            v=s.material_interface
            if not v: continue
            t=v.get_name(); t=re.sub("_Goc$","",t[7:]) if v.get_path_name().startswith(G) else t
            if not co_gio(t) or not eal.does_asset_exist(VL+t): continue
            if (t,g) not in dung: dung[t,g]=ban_gio(M,t,g)
            so_o+=1
            if v!=dung[t,g]: m.set_material(i,dung[t,g]); doi=True
        if not so_o: L("CHU Y: vat %s dung yen vi vat lieu cua no khong co trong danh sach CO o gio.py: %s"%(a.get_actor_label(),[str(s.material_interface and s.material_interface.get_name()) for s in m.get_editor_property("static_materials")]))
        if doi: eal.save_loaded_asset(m,False); n+=1
    bp=blueprint(mpc); a=put(unreal.BlueprintEditorLibrary.generated_class(bp),"Gio",P((0,-20,3)))
    for k,v in so.items(): a.set_editor_property(k,v)
    L("gio: %d vat lieu, %d luoi co gio (doi %d), suc gio %s"%(len(dung),len(xong),n,doc_so(a)))
