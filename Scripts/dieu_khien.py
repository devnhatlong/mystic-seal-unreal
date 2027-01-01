# Dung phan dieu khien cho nhan vat: khong gian tron (di, chay), Blueprint hoat canh, phim bam, Blueprint nhan vat. Chay sau Scripts/nhan_vat.py.
#   ABP_NhanVat     may trang thai: dung, di, chay, do khien, nhay (ban sao ABP_Unarmed cua Unreal, doi dong tac)
#   BP_NhanVatChung moi nhan vat deu la con cua no: don danh, lan, do, cat rut vu khi. Ke thua BP_ThirdPersonCharacter nen giu nguyen camera va phan lam muot khi buoc len bac
#   BP_HoangHiep    chi chon mo hinh, kiem, khien. Nhan vat moi lam tuong tu
# Chay khi da dong Unreal (phai la -ExecutePythonScript, khong phai -run=pythonscript, vi can mo cua so soan thao khong gian tron):
#   UnrealEditor-Cmd.exe <duong dan day du>/MysticSealUE.uproject -EnablePlugins=EditorToolset -ExecutePythonScript=<duong dan day du>/Scripts/dieu_khien.py -unattended -nullrhi
# Cac Blueprint da co thi KHONG dung toi, de giu nhung gi ban da sua trong Unreal. Muon dung lai cai nao tu dau thi xoa file .uasset cua no trong Content/NhanVat roi chay lai (mat phan sua tay trong do).
import unreal, os, json, toolset_registry
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from editor_toolset.toolsets import blueprint_dsl as DSL
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); BL=unreal.BlueprintEditorLibrary
CHUNG="/Game/NhanVat/Chung/"; G="/Game/NhanVat/HoangHiep/"; DT=CHUNG+"DongTac/"; XUONG="/Game/Characters/Mannequins/Meshes/SK_Mannequin"
bao=lambda *a: unreal.log_warning("HH "+" ".join(str(x) for x in a))
dt=lambda t: unreal.load_asset(DT+t) or _thieu(t)
def _thieu(t): raise RuntimeError("HH thieu dong tac "+t)
CHAY=dict(toc=450.,nhanh=680.,do=130.)          # cm/giay. Toc do that cua dong tac: di 141, chay 420, chay nhanh 650; do khien: toi 93, lui 86, ngang 81


def do_thi(bp): return {g.get_path_name().split(":",1)[1]:g for g in unreal.ObjectIterator(unreal.EdGraph) if g.get_path_name().startswith(bp.get_path_name()+":")}
def chan(n,ten,ra=False):
    P={str(p.get_pin_name()):p for p in BT._list_pins(n,unreal.EdGraphPinDirection.EGPD_OUTPUT if ra else unreal.EdGraphPinDirection.EGPD_INPUT)}
    if ten not in P: raise RuntimeError("HH khong co chan %s o %s: %s"%(ten,n.get_name(),list(P)))
    return P[ten]
def noi(a,ra,b,vao):
    if not chan(a,ra,True).try_create_connection(chan(b,vao)): raise RuntimeError("HH khong noi duoc %s.%s -> %s.%s"%(a.get_name(),ra,b.get_name(),vao))
def nut(g,loai,x=0,y=0):
    e=unreal.BlueprintGraphEditor.get_graph_editor(g); n=e.add_get_member_variable_node(loai[4:]) if loai[:4]=="|Get" else e.create_node_from_name(loai,unreal.Vector2D(x,y),[],None)
    if not n: raise RuntimeError("HH khong tao duoc nut "+loai)
    n.set_node_pos(unreal.IntPoint(x,y)); return n
def so(n,**k):
    """Dat so trong nut hoat canh."""
    q=n.get_editor_property("node")
    for a,b in k.items(): q.set_editor_property(a,b)
    n.set_editor_property("node",q)


def khong_gian_tron():
    def mot(ten,truc,mau,min_,max_,o):
        p=CHUNG+ten
        if eal.does_asset_exist(p): b=unreal.load_asset(p)
        else: f=unreal.BlendSpaceFactory1D(); f.set_editor_property("target_skeleton",unreal.load_asset(XUONG)); b=at.create_asset(ten,CHUNG[:-1],unreal.BlendSpace1D,f)
        P=list(b.get_editor_property("blend_parameters")); q=P[0]; q.import_text('(DisplayName="%s",Min=%f,Max=%f,GridNum=%d,bSnapToGrid=False,bWrapInput=False)'%(truc,min_,max_,o)); P[0]=q; b.set_editor_property("blend_parameters",P); S=[]
        for t,x,toc in mau: s=unreal.BlendSample(); s.import_text('(Animation="%s",SampleValue=(X=%f,Y=0,Z=0),RateScale=%f)'%(dt(t).get_path_name(),x,toc)); S.append(s)
        b.set_editor_property("sample_data",S); b.set_editor_property("target_weight_interpolation_speed_per_sec",5. if truc=="Direction" else 0.)
        a=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem); a.open_editor_for_assets([b]); a.close_all_editors_for_asset(b)          # Unreal chi chia doan tron khi cua so soan thao mo len; thieu buoc nay nhan vat dung do dang goc khi di
        eal.save_loaded_asset(b,False); return b
    V=CHAY; cham=lambda t,x,that: (t,x,x/that)
    mot("BS_TayKhong","Speed",[("TayKhong_DungTho",0,1),cham("TayKhong_Di",140.,141),cham("TayKhong_Chay",V["toc"],420),cham("TayKhong_ChayNhanh",V["nhanh"],650)],0,700,7)
    co=eal.does_asset_exist(DT+"Chay"); mot("BS_CoKiem","Speed",[("ChienDau",0,1)]+([cham("Di",140.,141),cham("Chay",V["toc"],420),cham("ChayNhanh",V["nhanh"],650)] if co else [cham("TayKhong_Di",140.,141),cham("TayKhong_Chay",V["toc"],420),cham("TayKhong_ChayNhanh",V["nhanh"],650)]),0,700,7)
    d=V["do"]; mot("BS_DoKhien","Direction",[("DiLui",-180,d/86),("DiTrai",-90,d/81),("DiToi",0,d/93),("DiPhai",90,d/81),("DiLui",180,d/86)],-180,180,4)


def hoat_canh():
    """ABP_NhanVat: chep ABP_Unarmed roi thay dong tac trong tung trang thai."""
    p=CHUNG+"ABP_NhanVat"
    if eal.does_asset_exist(p): bao("giu ABP_NhanVat dang co"); return unreal.load_asset(p)
    bp=eal.duplicate_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",p)
    for v in ("CoVuKhi","DangDo","TatIK"): BT.add_variable(bp,v,"bool")
    BL.compile_blueprint(bp); D=do_thi(bp); tim=lambda duoi: next(g for k,g in D.items() if k.endswith("."+duoi) and "__AnimFunc" not in k)
    def ket(g): return next(n for n in BT.find_nodes(g) if n.get_class().get_name()=="AnimGraphNode_StateResult")
    def don(g):
        for n in BT.find_nodes(g):
            if n.get_class().get_name()!="AnimGraphNode_StateResult": BT.delete_node(n)
    def dien(g,t,x,y,lap=True,tu=0.):
        n=nut(g,"Animation|Sequences|Play'%s'"%t,x,y); so(n,loop_animation=lap,start_position=tu); return n
    def tron(g,bien,a,b,x,y,giay=.15):
        """bien dung thi dien a, sai thi dien b"""
        n=nut(g,"Animation|Blends|BlendPosesbybool",x,y); v=nut(g,"|Get"+bien,x-220,y-60); noi(v,bien,n,"bActiveValue"); noi(a,"Pose",n,"BlendPose_0"); noi(b,"Pose",n,"BlendPose_1")
        for i in (0,1): chan(n,"BlendTime_%d"%i).set_pin_value(str(giay))
        return n
    def chay(g,t,x,y,bien): n=nut(g,"Animation|BlendSpaces|BlendspacePlayer'%s'"%t,x,y); v=nut(g,"|Get"+bien,x-220,y); noi(v,bien,n,"X"); return n
    g=tim("Idle"); don(g); noi(tron(g,"CoVuKhi",tron(g,"DangDo",dien(g,"DoKhien",-900,-200),dien(g,"ChienDau",-900,0),-600,-100),dien(g,"TayKhong_DungTho",-600,150),-300,0),"Pose",ket(g),"Result")
    g=tim("Walk / Run"); don(g)
    L=nut(g,"Animation|Blends|Layeredblendperbone",-900,-300); q=L.get_editor_property("node"); q.import_text('(LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0)))),bMeshSpaceRotationBlend=True)'); L.set_editor_property("node",q)      # chan di theo dong tac, than tren giu the gio khien
    noi(chay(g,"BS_DoKhien",-1250,-350,"Direction"),"Pose",L,"BasePose"); noi(dien(g,"DoKhien",-1250,-150),"Pose",L,"BlendPoses_0")
    noi(tron(g,"CoVuKhi",tron(g,"DangDo",L,chay(g,"BS_CoKiem",-900,0,"GroundSpeed"),-600,-100),chay(g,"BS_TayKhong",-600,150,"GroundSpeed"),-300,0),"Pose",ket(g),"Result")
    for duoi,t,lap,tu in (("Jump","NhayLen",False,8/30.),("Fall Loop","TrenKhong",True,0.),("Land","TiepDat",False,0.)):
        g=tim(duoi); don(g); noi(tron(g,"CoVuKhi",dien(g,t,-600,-80,lap,tu),dien(g,"TayKhong_"+t,-600,100,lap,tu),-300,0),"Pose",ket(g),"Result")
    # chan bam dat: tat them khi lan, nhay lui
    g=D["AnimGraph"]; ck=next(n for n in BT.find_nodes(g) if n.get_class().get_name()=="AnimGraphNode_ControlRig"); cu=chan(ck,"ShouldDoIKTrace").list_connected_pins()[0]; c=chan(ck,"ShouldDoIKTrace"); cu.break_single_pin_link(c)
    va=nut(g,"Math|Boolean|ANDBoolean",-300,400); kh=nut(g,"Math|Boolean|NOTBoolean",-500,460); v=nut(g,"|GetTatIK",-700,460); noi(v,"TatIK",kh,"A"); noi(kh,"ReturnValue",va,"B"); cu.try_create_connection(chan(va,"A")); noi(va,"ReturnValue",ck,"ShouldDoIKTrace")
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("ABP_NhanVat xong"); return bp


def tao_nut(g,loai,pos,lop=None):
    """Bien va ham cua Blueprint vua tao chua co trong danh sach nut cua Unreal, nen tao thang: |GetX, |SetX, |Ham, ABP|SetX, ABP|Cast."""
    e=unreal.BlueprintGraphEditor.get_graph_editor(g); dau,_,t=loai.rpartition("|"); ABP=CHUNG+"ABP_NhanVat.ABP_NhanVat_C"
    if loai==DSL._ADD_RETURN_NODE: n=e.add_return_node()
    elif loai=="ABP|Cast": n=BT.create_node(g,"Utilities|Casting|CastToAnimInstance",pos); BT.retarget_node_class(n,unreal.AnimInstance.static_class(),unreal.load_object(None,ABP))
    elif dau=="TEN": n=e.add_call_function_node("/Script/Engine.KismetMathLibrary:%s_NameName"%t)
    elif dau=="ABP": n=e.add_set_member_variable_node(t[3:],ABP)
    elif dau: return BT.create_node(g,loai,pos,lop)
    elif t[:3]=="Get": n=e.add_get_member_variable_node(t[3:])
    elif t[:3]=="Set": n=e.add_set_member_variable_node(t[3:])
    else: n=e.add_call_function_node(CHUNG+"BP_NhanVatChung.SKEL_BP_NhanVatChung_C:"+t) or e.add_call_function_node(CHUNG+"BP_NhanVatChung.BP_NhanVatChung_C:"+t)
    if not n: raise RuntimeError("khong tao duoc nut "+loai)
    n.set_node_pos(pos); return n
TS={}          # ten ham -> ten cac tham so (nhan_vat_chung ghi vao)
def sua(f):
    """Goi ham cua chinh Blueprint thi ghi ro ten tham so (khong thi tham so dau roi vao chan self); so sanh ten (Name) voi chu thi dung nut Equal (Name)."""
    if not isinstance(f,list): return f
    f=[sua(x) for x in f]; S=DSL.Symbol; h=f[0] if f and isinstance(f[0],S) else ""; chu=lambda x: isinstance(x,str) and not isinstance(x,S)
    if h[:1]=="|" and h[1:] in TS and not any(isinstance(x,S) and x[:1]==":" for x in f[1:]): f=f[:1]+[y for n,x in zip(TS[h[1:]],f[1:]) for y in (S(":"+n),x)]
    if h in ("==","!=") and len(f)==3 and chu(f[2]): f=[S("TEN|EqualEqual" if h=="==" else "TEN|NotEqual"),f[1],f[2]]
    return f
def viet(g,code):
    """Viet do thi bang ngon ngu chu cua EditorToolset (xem BlueprintTools.get_graph_dsl_docs)."""
    chu=lambda f: "("+" ".join(chu(x) for x in f)+")" if isinstance(f,list) else ("true" if f else "false") if isinstance(f,bool) else str(f) if isinstance(f,(DSL.Symbol,int,float)) else '"%s"'%f
    DSL.Transpiler(g,tao_nut,BT.connect_pins,BT._get_node_info,BT.set_pin_value,lambda x: BT.find_nodes(x),delete_node_fn=BT.delete_node,find_node_types_fn=lambda f: BT.find_node_types(g,f)).transpile("\n".join(chu(sua(f)) for f in DSL.parse(code)))


# --- phim bam ---------------------------------------------------------------------------------------------------
PHIM=[("IA_Danh",["LeftMouseButton"]),("IA_Manh",["LeftShift"]),("IA_Do",["RightMouseButton"]),("IA_Ne",["F"]),("IA_CatRut",["X"]),("IA_GatDon",["Q"]),("IA_HucKhien",["E"])]
def phim():
    c=CHUNG+"Phim/"; p=c+"IMC_ChienDau"; A={}
    for t,_ in PHIM: A[t]=unreal.load_asset(c+t) if eal.does_asset_exist(c+t) else at.create_asset(t,c[:-1],unreal.InputAction,unreal.InputAction_Factory()); eal.save_loaded_asset(A[t],False)
    if eal.does_asset_exist(p): return A          # da co thi giu phim ban da doi
    m=at.create_asset("IMC_ChienDau",c[:-1],unreal.InputMappingContext,unreal.InputMappingContext_Factory())
    for t,K in PHIM:
        for k in K: q=unreal.Key(); q.set_editor_property("key_name",k); m.map_key(A[t],q)
    eal.save_loaded_asset(m); return A


# --- Blueprint nhan vat chung -------------------------------------------------------------------------------------
# bien: ten, kieu, gia tri dau, co hien ra o Details khong, giai thich
BIEN=[("CoVuKhi","bool",True,1,"Dang cam kiem khien (bo chon: tay khong, kiem trong vo, khien sau lung)"),
      ("TocDoChay","float",CHAY["toc"],1,"cm/giay"),("TocDoNhanh","float",CHAY["nhanh"],1,"cm/giay, khi giu phim chay nhanh"),("TocDoDo","float",CHAY["do"],1,"cm/giay, khi giu khien"),
      ("ChoDeoKiem","Transform",None,1,"Cho kiem nam trong vo, tinh theo xuong scabbard"),("ChoDeoKhien","Transform",None,1,"Cho khien deo sau lung, tinh theo xuong spine_05"),
      ("DongTac","name","None",0,"Dong tac dang dien"),("DangDien","bool",False,0,"Dang dien mot don danh hay cu lan"),("Cho","name","None",0,"Phim bam som, cho toi luc duoc ra don"),("ChoHet","float",0.,0,"Qua luc nay thi bo phim bam som"),
      ("BatDau","float",0.,0,""),("MocDon","float",0.,0,"Tu luc nay duoc noi don danh"),("MocLan","float",0.,0,"Tu luc nay duoc lan, nhay, di"),("MocXong","float",0.,0,"Dien xong"),("HetQuay","float",0.,0,"Truoc luc nay con xoay nguoi theo phim di"),
      ("HuongQuay","Rotator",None,0,""),("Huong","Vector",None,0,"Huong phim di gan nhat"),("CoHuong","bool",False,0,"Dang bam phim di"),("Buoc","int",0,0,"Don thu may trong chuoi, dem tu 0"),("HanCombo","float",0.,0,"Truoc luc nay thi don sau noi tiep chuoi"),("TuLuc","int",0,0,"1: cho xem co giu phim khong, 2: dang tu luc"),
      ("GiuDanh","bool",False,0,""),("GiuManh","bool",False,0,""),("GiuDo","bool",False,0,""),("GiuNe","bool",False,0,""),("LucNe","float",0.,0,""),("ChayNhanh","bool",False,0,""),("DangDo","bool",False,0,"Dang gio khien"),("TatIK","bool",False,0,"Tat phan chinh ban chan theo mat dat")]
GOI={"now":"(Utilities|Time|GetGameTimeinSeconds)","mv":"(Variables|Character|GetCharacterMovement)","mesh":"(Variables|Character|GetMesh)"}
def A_(t): return '"%s"'%dt(t).get_path_name()
def dien(ten,anim,tu,don,lan,tron): return '(|Dien "%s" %s %s %s %s %s)'%(ten,A_(anim),float(tu),float(don),float(lan),float(tron))
AI="(Components|SkeletalMesh|GetAnimInstance (Variables|Character|GetMesh))"; NOW="(Utilities|Time|GetGameTimeinSeconds)"; ROI="(AI|Components|NavMovement|IsFalling (Variables|Character|GetCharacterMovement))"; BAY="(== (|GetDongTac) \"%s\")"
def ham():
    """ten ham: (tham so vao, tham so ra, noi dung). Thu tu quan trong: ham goi ham khac phai dung sau."""
    chuoi=lambda D: "(switch int (|GetBuoc) "+" ".join("(:%d %s (|SetHanCombo (+ (|GetMocLan) 0.45)))"%(i,dien(*d)) for i,d in enumerate(D))+")"
    return [
    ("Dien",[("Ten","name"),("DongTacMoi",unreal.AnimSequence),("TuKhung","float"),("NoiDon","float"),("NoiLan","float"),("Tron","float")],[],"""
      (|SetHuongQuay (select (|GetCoHuong) (Math|Rotator|MakeRotfromX (|GetHuong)) (Transformation|GetActorRotation)))
      (|SetMontage (Animation|Montage|PlaySlotAnimationasDynamicMontage :self """+AI+""" :Asset DongTacMoi :SlotNodeName "DefaultSlot" :BlendInTime Tron :BlendOutTime 0.25 :InPlayRate 1.0 :LoopCount 1 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt (/ TuKhung 30.0)))
      (|SetDongTac Ten) (|SetDangDien true) (|SetTatIK false) (|SetTuLuc 0) (|SetHanCombo 0.0)
      (bind now """+NOW+""")
      (|SetBatDau now) (|SetHetQuay (+ now 0.15))
      (|SetMocDon (+ now (/ (- NoiDon TuKhung) 30.0))) (|SetMocLan (+ now (/ (- NoiLan TuKhung) 30.0)))
      (|SetMocXong (+ now (- (- (Animation|GetPlayLength DongTacMoi) (/ TuKhung 30.0)) 0.25)))"""),
    ("ThoiDien",[("Tron","float")],[],"""
      (if (|GetDangDien) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime Tron :Montage (|GetMontage)))
      (|SetDangDien false) (|SetDongTac "None") (|SetTatIK false) (|SetTuLuc 0)"""),
    ("CapNhatVuKhi",[],[],"""
      (Rendering|SetVisibility (|GetKiemTay) (|GetCoVuKhi) false) (Rendering|SetVisibility (|GetKhienTay) (|GetCoVuKhi) false)
      (Rendering|SetVisibility (|GetKiemVo) (not (|GetCoVuKhi)) false) (Rendering|SetVisibility (|GetKhienLung) (not (|GetCoVuKhi)) false)"""),
    ("LapVuKhi",[],[],"".join("""
      (Components|StaticMesh|SetStaticMesh (|Get%s) (|Get%s)) (Transformation|AttachComponentToComponent :self (|Get%s) :Parent (Variables|Character|GetMesh) :SocketName "%s" :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepRelative" :bWeldSimulatedBodies false)"""%(c,m,c,x) for c,m,x in (("KiemTay","MeshKiem","sword_r"),("KhienTay","MeshKhien","shield_l"),("KiemVo","MeshKiem","scabbard"),("KhienLung","MeshKhien","spine_05")))+"""
      (Transformation|SetRelativeTransform (|GetKiemVo) (|GetChoDeoKiem)) (Transformation|SetRelativeTransform (|GetKhienLung) (|GetChoDeoKhien)) (|CapNhatVuKhi)"""),
    ("ChemTrenKhong",[],[],"""
      (if (|GetCoVuKhi)
        (bind p (Transformation|GetActorLocation))
        (bind (hit co) (Collision|LineTraceByChannel :Start p :End (+ p (Math|Vector|MakeVector 0.0 0.0 -600.0)) :TraceChannel "TraceTypeQuery1" :bTraceComplex false :DrawDebugType "None" :bIgnoreSelf true))
        (bind (bh io ti xa) (Collision|BreakHitResult hit))
        (bind cao (select co (- xa (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent))) 500.0))
        (Character|LaunchCharacter :LaunchVelocity (Math|Vector|MakeVector 0.0 0.0 (Math|Float|Clamp(Float) (- 261.0 (/ cao 0.533)) -300.0 220.0)) :bXYOverride false :bZOverride true)
        """+dien("NhayChem","NhayChemKhong",20,900,900,.12)+"""
        (|SetTatIK true) (|SetMocXong (+ """+NOW+""" 30.0)))"""),
    ("DonNhe",[],[],"""
      (if """+ROI+""" (|ChemTrenKhong)
       (elif (and (|GetCoVuKhi) (and (|GetDangDien) """+BAY%"LanNe"+""")) """+dien("ChemLan","ChemLan",0,22,22,.12)+"""
        (elif (and (|GetCoVuKhi) (and (|GetChayNhanh) (> (Math|Vector|VectorLengthXY (Transformation|GetVelocity)) 520.0))) """+dien("ChemChay","ChemChay",0,33,33,.12)+"""
         (elif (|GetCoVuKhi)
           (|SetBuoc (select (< """+NOW+""" (|GetHanCombo)) (Math|Integer|%(Integer) (+ (|GetBuoc) 1) 4) 0))
           """+chuoi([("DanhNhe1","DanhNhe1",0,22,30,.12)]+[("DanhNhe%d"%i,"DanhNhe%d"%i,0,22,22,.12) for i in (2,3,4)])+"""
          (else
           (|SetBuoc (select (< """+NOW+""" (|GetHanCombo)) (Math|Integer|%(Integer) (+ (|GetBuoc) 1) 3) 0))
           """+chuoi([("Dam1","TayKhong_Dam1",0,17,17,.1),("Dam2","TayKhong_Dam2",0,18,22,.1),("Da","TayKhong_Da",0,31,31,.12)])+""")))))"""),
    ("DonManh",[],[],"""
      (if """+ROI+""" (|ChemTrenKhong)
       (elif (|GetCoVuKhi) """+dien("DanhManh","DanhManh",0,42,42,.12)+""" (|SetTuLuc 1)
        (else """+dien("DamManh","TayKhong_DamManh",0,36,36,.12)+""")))"""),
    ("LanHayLui",[],[],"""
      (if (|GetCoHuong)
        (if (|GetCoVuKhi) """+dien("LanNe","LanNe",0,21,24,.08)+""" (else """+dien("LanNe","TayKhong_LanNe",0,21,21,.08)+"""))
       (else (if (|GetCoVuKhi) """+dien("NhayLui","NhayLui",0,20,20,.08)+""" (else """+dien("NhayLui","TayKhong_NhayLui",0,19,19,.08)+"""))))
      (|SetTatIK true)"""),
    ("ThucHien",[("Ten","name")],[],"""
      (if (== Ten "Danh") (|DonNhe)
       (elif (== Ten "Manh") (|DonManh)
        (elif (== Ten "Ne") (|LanHayLui)
         (elif (and (== Ten "Gat") (|GetCoVuKhi)) """+dien("GatDon","GatDon",0,20,20,.08)+"""
          (elif (and (== Ten "Huc") (|GetCoVuKhi)) """+dien("HucKhien","HucKhien",0,23,23,.1)+"""
           (elif (== Ten "CatRut") (|ThoiDien 0.2) (|SetCoVuKhi (not (|GetCoVuKhi))) (|CapNhatVuKhi)))))))"""),
    ("DuocRa",[("Ten","name")],[("Duoc","bool")],"""
      (bind danh (or (== Ten "Danh") (== Ten "Manh")))
      (return (and (or (not """+ROI+""") (and danh (|GetCoVuKhi))) (or (not (|GetDangDien)) (> """+NOW+""" (select danh (|GetMocDon) (|GetMocLan))))))"""),
    ("YeuCau",[("Ten","name")],[],"""(|SetCho Ten) (|SetChoHet (+ """+NOW+""" 0.75))"""),
    ("BamDanh",[],[],"""(|SetGiuDanh true) (if (|GetGiuManh) (|YeuCau "Manh") (else (|YeuCau "Danh")))"""),
    ("NhaDanh",[],[],"(|SetGiuDanh false)"),("BamManh",[],[],"(|SetGiuManh true)"),("NhaManh",[],[],"(|SetGiuManh false)"),("BamDo",[],[],"(|SetGiuDo true)"),("NhaDo",[],[],"(|SetGiuDo false)"),
    ("BamNe",[],[],"(|SetGiuNe true) (|SetLucNe "+NOW+")"),
    ("NhaNe",[],[],"""(if (< (- """+NOW+""" (|GetLucNe)) 0.22) (|YeuCau "Ne")) (|SetGiuNe false) (|SetChayNhanh false)"""),
    ("BamCatRut",[],[],'(|YeuCau "CatRut")'),("BamGat",[],[],'(|YeuCau "Gat")'),("BamHuc",[],[],'(|YeuCau "Huc")'),
    ("ChamDat",[],[],"""
      (if (and (|GetDangDien) """+BAY%"NhayChem"+""")
        (Animation|Montage|MontageResume """+AI+""" (|GetMontage)) (Animation|Montage|MontageSetPosition """+AI+""" (|GetMontage) 1.183)
        (bind now """+NOW+""")
        (|SetMocDon (+ now 0.52)) (|SetMocLan (+ now 0.52)) (|SetMocXong (+ now 0.9))
       (elif (< (.z (Transformation|GetVelocity)) -900.0)
         (if (|GetCoVuKhi) """+dien("TiepDatManh","TiepDatManh",0,24,24,.06)+""" (else """+dien("TiepDatManh","TayKhong_TiepDatManh",0,24,24,.06)+"""))))"""),
    ("GanPhim",[("NguoiChoi",unreal.Controller)],[],"""
      (bind pc (Utilities|Casting|CastToPlayerController :Object NguoiChoi)
        (:then (Input|AddMappingContext :self (PlayerController|LocalPlayerSubsystems|GetEnhancedInputLocalPlayerSubsystem pc) :MappingContext \""""+CHUNG+"""Phim/IMC_ChienDau.IMC_ChienDau" :Priority 1)))"""),
    ("MoiKhung",[("Giay","float")],[],"""
      (bind now """+NOW+""")
      (bind huong (Pawn|Input|GetLastMovementInputVector))
      (|SetCoHuong (> (Math|Vector|VectorLengthXY huong) 0.1))
      (if (|GetCoHuong) (|SetHuong huong))
      (if (and (|GetGiuNe) (> (- now (|GetLucNe)) 0.22)) (|SetChayNhanh true))
      (if (and (|GetDangDien) (< now (|GetHetQuay))) (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterptoConstant (Transformation|GetActorRotation) (|GetHuongQuay) Giay 1400.0) :bTeleportPhysics false))
      (if (and (|GetDangDien) (> now (|GetMocXong))) (|SetDangDien false) (|SetDongTac "None") (|SetTatIK false))
      (if (and (and """+BAY%"DanhManh"+""" (|GetGiuDanh)) (and (== (|GetTuLuc) 1) (> (- now (|GetBatDau)) 0.2)))
        (|Dien :Ten "DanhTuLuc" :DongTacMoi """+A_("DanhTuLuc")+""" :TuKhung (* (- now (|GetBatDau)) 30.0) :NoiDon 77.0 :NoiLan 77.0 :Tron 0.15) (|SetTuLuc 2))
      (bind cho_toi (Animation|Montage|MontageGetPosition """+AI+""" (|GetMontage)))
      (if (and (and """+BAY%"DanhTuLuc"+""" (not (|GetGiuDanh))) (and (== (|GetTuLuc) 2) (and (> cho_toi 0.55) (< cho_toi 1.5)))) """+dien("DanhTuLuc","DanhTuLuc",46,77,77,.1)+""")
      (if (and """+BAY%"NhayChem"+""" (and """+ROI+""" (> cho_toi 1.1))) (Animation|Montage|MontagePause """+AI+""" (|GetMontage)))
      (if (!= (|GetCho) "None")
        (if (> now (|GetChoHet)) (|SetCho "None")
         (elif (|DuocRa :Ten (|GetCho)) (|ThucHien :Ten (|GetCho)) (|SetCho "None"))))
      (if (and (and (|GetDangDien) (not """+ROI+""")) (and (> now (+ (|GetMocLan) 0.08)) (or (|GetCoHuong) (and (|GetGiuDo) (|GetCoVuKhi))))) (|ThoiDien 0.25))
      (|SetDangDo (and (and (|GetGiuDo) (|GetCoVuKhi)) (and (not """+ROI+""") (not (|GetDangDien)))))
      (Class|CharacterMovementComponent|SetMaxWalkSpeed :self """+GOI["mv"]+""" :MaxWalkSpeed (select (|GetDangDo) (|GetTocDoDo) (select (|GetChayNhanh) (|GetTocDoNhanh) (|GetTocDoChay))))
      (Class|CharacterMovementComponent|SetOrientRotationtoMovement :self """+GOI["mv"]+""" :bOrientRotationToMovement (not (|GetDangDo)))
      (Class|CharacterMovementComponent|SetUseControllerDesiredRotation :self """+GOI["mv"]+""" :bUseControllerDesiredRotation (and (|GetDangDo) (|GetCoHuong)))
      (bind hc (ABP|Cast :Object """+AI+""")
        (:then (ABP|SetCoVuKhi :self hc :CoVuKhi (|GetCoVuKhi)) (ABP|SetDangDo :self hc :DangDo (|GetDangDo)) (ABP|SetTatIK :self hc :TatIK (|GetTatIK))))"""),
    ]

def nhan_vat_chung(abp):
    p=CHUNG+"BP_NhanVatChung"; cha=unreal.load_object(None,"/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter_C")
    if eal.does_asset_exist(p): bao("giu BP_NhanVatChung dang co"); return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,cha)
    # bon vat gan vao xuong: kiem va khien tren tay, kiem trong vo, khien sau lung
    sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); F=unreal.SubobjectDataBlueprintFunctionLibrary; H=sub.k2_gather_subobject_data_for_blueprint(bp); goc=next(h for h in H if "Mesh" in str(F.get_variable_name(F.get_data(h))))
    for t in ("KiemTay","KhienTay","KiemVo","KhienLung"):
        h,loi=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=goc,new_class=unreal.StaticMeshComponent,blueprint_context=bp)); sub.rename_subobject(h,unreal.Text(t)); o=F.get_object_for_blueprint(F.get_data(h),bp)
        o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); o.set_editor_property("generate_overlap_events",False); o.set_editor_property("can_character_step_up_on",unreal.CanBeCharacterBase.ECB_NO)
    for t,k,_,hien,ghi in BIEN:
        BT.add_variable(bp,t,k)
        if hien: BT.set_variable_instance_editable(bp,t,True); BT.set_variable_category(bp,t,"Nhan vat")
    for t in ("MeshKiem","MeshKhien"): BT.add_object_variable(bp,t,unreal.StaticMesh.static_class()); BT.set_variable_instance_editable(bp,t,True); BT.set_variable_category(bp,t,"Nhan vat")
    BT.add_object_variable(bp,"Montage",unreal.AnimMontage.static_class()); BL.compile_blueprint(bp); D={}
    for t,vao,ra,_ in ham():
        TS[t]=[n for n,_ in vao]
        g=D[t]=BT.add_function_graph(bp,t)
        for huong,ds in ((True,vao),(False,ra)):
            for n,k in ds: BT.add_function_param(g,n,k,huong) if isinstance(k,str) else BT.add_object_function_param(g,n,k.static_class(),huong)
    BL.compile_blueprint(bp)
    for t,vao,_,noi_dung in ham():
        try: viet(D[t],"(fn %s (%s)\n%s)"%(t," ".join(n for n,_ in vao),noi_dung))
        except Exception as e: raise RuntimeError("HH ham %s: %s"%(t,str(e)[-900:]))
    # noi cac ham vao su kien
    eg=BL.find_event_graph(bp); y=[600]
    def goi(t,tu,ra,**vao):
        """noi chan chay `ra` cua nut `tu` vao ham t"""
        n=tao_nut(eg,"|"+t,unreal.IntPoint(900,y[0])); y[0]+=180; noi(tu,ra,n,"execute")
        for a,b in vao.items(): noi(b[0],b[1],n,a)
        return n
    def su_kien(ten):
        e=BT.add_event(bp,ten); q=chan(e,"then",True).list_connected_pins(); return e,(q[0].get_owning_node() if q else e)          # sau khi goi ban cua lop cha
    e,c=su_kien("ReceiveTick"); goi("MoiKhung",c,"then",Giay=(e,"DeltaSeconds")); e,c=su_kien("OnLanded"); goi("ChamDat",c,"then"); e,c=su_kien("OnJumped"); n=goi("ThoiDien",c,"then"); chan(n,"Tron").set_pin_value("0.1")
    e,c=su_kien("ReceiveControllerChanged"); goi("GanPhim",c,"then",NguoiChoi=(e,"NewController"))
    for ia,bam,nha in (("IA_Danh","BamDanh","NhaDanh"),("IA_Manh","BamManh","NhaManh"),("IA_Do","BamDo","NhaDo"),("IA_Ne","BamNe","NhaNe"),("IA_CatRut","BamCatRut",None),("IA_GatDon","BamGat",None),("IA_HucKhien","BamHuc",None)):
        n=BT.create_node(eg,"Input|EnhancedActionEvents|"+ia,unreal.IntPoint(300,y[0])); goi(bam,n,"Started")
        if nha: goi(nha,n,"Completed")
    g=BT.add_function_graph(bp,"UserConstructionScript"); c=next((n for n in BT.find_nodes(g) if "CallParent" in n.get_class().get_name()),None) or next(n for n in BT.find_nodes(g) if "Entry" in n.get_class().get_name()); n=tao_nut(g,"|LapVuKhi",unreal.IntPoint(500,0)); noi(c,"then",n,"execute")
    g=BT.add_function_graph(bp,"CanJumpInternal"); viet(g,"(fn CanJump () (return (and (not "+ROI+") (or (not (|GetDangDien)) (> "+NOW+" (|GetMocLan))))))")
    BL.compile_blueprint(bp); o=unreal.get_default_object(bp.generated_class())
    for t,k,v,_,_ in BIEN:
        if v is not None: o.set_editor_property(t,v)
    m=o.get_editor_property("mesh"); m.set_editor_property("anim_class",abp.generated_class()); mv=o.get_editor_property("character_movement"); mv.set_editor_property("max_walk_speed",CHAY["toc"])
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("BP_NhanVatChung xong"); return bp


def nhan_vat(ten,thu_muc,chung):
    """Nhan vat cu the: chi chon mo hinh va vu khi."""
    p=thu_muc+"BP_"+ten
    if eal.does_asset_exist(p): bao("giu BP_%s dang co"%ten); return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,chung.generated_class()); BL.compile_blueprint(bp); o=unreal.get_default_object(bp.generated_class()); o.get_editor_property("mesh").set_skinned_asset_and_update(unreal.load_asset(thu_muc+"SKM_"+ten))
    o.set_editor_property("MeshKiem",unreal.load_asset(thu_muc+"SM_Kiem")); o.set_editor_property("MeshKhien",unreal.load_asset(thu_muc+"SM_Khien"))
    f=os.path.join(NGUON,"fbx","cho_deo.json"); J=json.load(open(f)) if os.path.isfile(f) else {}
    for b,k in (("ChoDeoKiem","kiem"),("ChoDeoKhien","khien")):
        if k in J: q=J[k]; M=unreal.Matrix(unreal.Plane(*q["truc"][0],0),unreal.Plane(*q["truc"][1],0),unreal.Plane(*q["truc"][2],0),unreal.Plane(*q["cho"],1)); o.set_editor_property(b,unreal.MathLibrary.conv_matrix_to_transform(M))
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("BP_%s xong"%ten); return bp


def dung_lam_nguoi_choi(bp):
    m=unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"); o=unreal.get_default_object(m.generated_class()); o.set_editor_property("default_pawn_class",bp.generated_class()); BL.compile_blueprint(m); eal.save_loaded_asset(m); bao("nguoi choi:",o.get_editor_property("default_pawn_class").get_name())


HERE=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(HERE,"..",".."); NGUON=os.path.join(os.environ.get("NV_NGUON") or next((os.path.join(GOC,d) for d in ("mystic-seal-blender","mystic-seal") if os.path.isdir(os.path.join(GOC,d))),""),"blender","nhan_vat","hoang_hiep")
if __name__=="__main__":
    with toolset_registry.tool_raising_exceptions():
        khong_gian_tron(); phim(); B=nhan_vat_chung(hoat_canh()); dung_lam_nguoi_choi(nhan_vat("HoangHiep",G,B)); bao("XONG")
