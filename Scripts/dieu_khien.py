# Dung phan dieu khien cho nhan vat: khong gian tron (di, chay), Blueprint hoat canh, phim bam, Blueprint nhan vat. Chay sau Scripts/nhan_vat.py.
#   ABP_NhanVat     may trang thai: dung, di, chay, do khien, nhay (ban sao ABP_Unarmed cua Unreal, doi dong tac)
#   CR_BanChan      phan chinh ban chan theo mat dat (ban sao cua Unreal, them cau thang bac: doc duong cong DoDoc trong dong tac)
#   BP_Thang        cai thang leo duoc, keo vao map la dung; SoBac = so thanh ngang
#   BP_NhanVatChung moi nhan vat deu la con cua no: don danh, lan, do, cat rut vu khi, len xuong bac thang, leo thang. Ke thua BP_ThirdPersonCharacter nen giu nguyen camera va phan lam muot khi buoc len bac
#   BP_HoangHiep    chi chon mo hinh, kiem, khien. Nhan vat moi lam tuong tu
#   BP_NguoiMacDinh nguoi khong mac do. Nhan vat moi = nguoi nay + do mac (Toc, Mu, Giap, Tay, Chan trong Class Defaults) + AnDa (phan da bi do che)
#   BP_Samurai      nguoi mac dinh mac giap samurai. DangMoi = moi dong tac co ban TN_ thi dien ban do (dang tu nhien, kiem huong ra truoc, khien cam o giua)
# Chay khi da dong Unreal (phai la -ExecutePythonScript, khong phai -run=pythonscript, vi can mo cua so soan thao khong gian tron):
#   UnrealEditor-Cmd.exe <duong dan day du>/MysticSealUE.uproject -EnablePlugins=EditorToolset -ExecutePythonScript=<duong dan day du>/Scripts/dieu_khien.py -unattended -nullrhi
# Cac Blueprint da co thi KHONG dung toi, de giu nhung gi ban da sua trong Unreal. Muon dung lai cai nao tu dau thi xoa file .uasset cua no trong Content/NhanVat roi chay lai (mat phan sua tay trong do).
import unreal, os, json, toolset_registry
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from editor_toolset.toolsets import blueprint_dsl as DSL, blueprint as BP_
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); BL=unreal.BlueprintEditorLibrary
CHUNG="/Game/NhanVat/Chung/"; THANG="/Game/DoVat/Thang/"; G="/Game/NhanVat/HoangHiep/"; DT=CHUNG+"DongTac/"; XUONG="/Game/Characters/Mannequins/Meshes/SK_Mannequin"
bao=lambda *a: unreal.log_warning("HH "+" ".join(str(x) for x in a))
dt=lambda t: unreal.load_asset(DT+t) or _thieu(t)
def _thieu(t): raise RuntimeError("HH thieu dong tac "+t)
CHAY=dict(toc=450.,nhanh=680.,do=130.,di=140.,ngoi=150.,bac_di=75.,bac_chay=330.,bac_nhanh=430.)          # cm/giay; bac_: toc do ngang khi len xuong cau thang. Toc do that cua dong tac: di 141, chay 420, chay nhanh 650; do khien: toi 93, lui 86, ngang 81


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


SAU_BAC=32.; TRE_LUOI=1.          # mat bac sau bao nhieu cm; duong cong doc duoc tre may khung
DOC=62.5; BAC=dict(LenBac=60.,XuongBac=64.,ChayLenBac=320.,ChayXuongBac=320.)          # do doc cau thang cua cac dong tac bac thang (cao / sau x 100) va toc do ngang that cua chung, cm/giay
def khong_gian_tron():
    def mot(ten,truc,mau,gioi_han,o,truc2=None):
        """truc2: them chieu do doc (-62.5 xuong cau thang, 0 dat bang, 62.5 len cau thang)."""
        p=CHUNG+ten; L=unreal.BlendSpace if truc2 else unreal.BlendSpace1D; b=unreal.load_asset(p) if eal.does_asset_exist(p) else None
        if b and (b.get_class().get_name()=="BlendSpace1D")!=(not truc2): eal.delete_asset(p); b=None          # ban cu chi co mot chieu
        if not b: f=(unreal.BlendSpaceFactoryNew if truc2 else unreal.BlendSpaceFactory1D)(); f.set_editor_property("target_skeleton",unreal.load_asset(XUONG)); b=at.create_asset(ten,CHUNG[:-1],L,f)
        P=list(b.get_editor_property("blend_parameters"))
        for i,(t,(a,z),n) in enumerate([(truc,gioi_han,o)]+([(truc2,(-DOC,DOC),2)] if truc2 else [])): q=P[i]; q.import_text('(DisplayName="%s",Min=%f,Max=%f,GridNum=%d,bSnapToGrid=False,bWrapInput=False)'%(t,a,z,n)); P[i]=q
        b.set_editor_property("blend_parameters",P); S=[]
        for t,x,toc,*y in mau: q=unreal.BlendSample(); q.import_text('(Animation="%s",SampleValue=(X=%f,Y=%f,Z=0),RateScale=%f)'%(dt(t).get_path_name(),x,y[0] if y else 0,toc)); S.append(q)
        b.set_editor_property("sample_data",S); b.set_editor_property("target_weight_interpolation_speed_per_sec",5. if truc=="Direction" else 0.)
        a=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem); a.open_editor_for_assets([b]); a.close_all_editors_for_asset(b)          # Unreal chi chia doan tron khi cua so soan thao mo len; thieu buoc nay nhan vat dung do dang goc khi di
        eal.save_loaded_asset(b,False); return b
    V=CHAY; cham=lambda t,x,that,y=0: (t,x,x/that,y)
    def di_lai(ten,dau,dung,nhip=1):          # nhip: dong tac dung dien nhanh may lan; no cang dai thi chan cang cham luc moi bat dau di
        M=[(dung,0,nhip,0),cham(dau+"Di",V["di"],141),cham(dau+"Chay",V["toc"],420),cham(dau+"ChayNhanh",V["nhanh"],650)]
        for h,y in (("LenBac",DOC),("XuongBac",-DOC)): M+=[(dung,0,nhip,y),cham(dau+h,V["bac_di"],BAC[h],y),cham(dau+"Chay"+h,V["bac_chay"],BAC["Chay"+h],y),cham(dau+"Chay"+h,V["bac_nhanh"],BAC["Chay"+h],y)]
        mot(ten,"Speed",M,(0,700),7,"DoDoc")
    di_lai("BS_TayKhong","TayKhong_","TayKhong_DungTho"); di_lai("BS_CoKiem","","DungTho",1.5)
    di_lai("BS_TN_TayKhong","TN_TayKhong_","TN_TayKhong_DungTho",1.5); di_lai("BS_TN_CoKiem","TN_","TN_DungTho",1.5)          # bo dang tu nhien
    for a,b in (("",""),("TayKhong_","TayKhong")): mot("BS_TN_%sNgoi"%b,"Speed",[("TN_%sNgoi"%a,0,1.),cham("TN_%sNgoiDi"%a,V["ngoi"],150)],(0,150),3)
    d=V["do"]; mot("BS_DoKhien","Direction",[("DiLui",-180,d/86),("DiTrai",-90,d/81),("DiToi",0,d/93),("DiPhai",90,d/81),("DiLui",180,d/86)],(-180,180),4)
    mot("BS_TN_DoKhien","Direction",[("TN_DiLui",-180,d/86),("TN_DiTrai",-90,d/81),("TN_DiToi",0,d/93),("TN_DiPhai",90,d/81),("TN_DiLui",180,d/86)],(-180,180),4)


def chinh_ban_chan():
    """CR_BanChan: chep phan chinh ban chan cua Unreal, them do doc. Dong tac cau thang dat ban chan san theo mat phang doc noi cac bac, nen tren cau thang chi con phai chinh phan lech giua mat phang do va mat bac that.
    Do doc doc tu duong cong DoDoc nam trong cac dong tac do (tron bao nhieu phan thi do doc bay nhieu). Dat bang: DoDoc = 0, y het ban cua Unreal."""
    p=CHUNG+"CR_BanChan"
    if eal.does_asset_exist(p): return unreal.load_asset(p)
    cr=eal.duplicate_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK",p); cr.get_hierarchy_controller().add_curve("DoDoc",0.); cr.get_hierarchy_controller().add_curve("DungYen",0.); T="/Script/RigVM.RigVMFunction_MathFloat"; O=unreal.Vector2D
    def them(c,loai,ten,**k):
        if not c.add_unit_node_from_struct_path(loai,"Execute",O(0,0),ten): raise RuntimeError("HH CR khong tao duoc "+loai)
        for a,b in k.items(): (c.add_link if isinstance(b,str) else lambda v,q: c.set_pin_default_value(q,str(v)))(b,ten+"."+a) or (_ for _ in ()).throw(RuntimeError("HH CR khong noi duoc %s.%s <- %s"%(ten,a,b)))
    def noi_(c,a,b): c.break_all_links(b,True); (c.add_link(a,b) or (_ for _ in ()).throw(RuntimeError("HH CR khong noi duoc %s -> %s"%(a,b))))
    c=cr.get_controller(cr.get_local_function_library().get_nodes()[0].get_contained_graph()); tr="SphereTraceByTraceChannel_1."
    them(c,"/Script/ControlRig.RigUnit_GetCurveValue","Doc"); c.set_pin_default_value("Doc.Curve","DoDoc")
    X="GetTransform.Item"; nguon=c.get_graph().find_pin(X).get_linked_source_pins()          # moc la khop mui ban chan: luc got nhac len no van dung yen, con co chan thi nhich toi truoc
    if not nguon: raise RuntimeError("HH CR khong thay ten ban chan")
    R="/Script/ControlRig.RigUnit_"
    c.add_unit_node_from_struct_path(R+"ItemReplace","Execute",O(0,0),"TenMui"); noi_(c,nguon[0].get_pin_path(),"TenMui.Item"); c.set_pin_default_value("TenMui.Old","ik_foot"); c.set_pin_default_value("TenMui.New","ball"); c.add_unit_node_from_struct_path(R+"GetTransform","Execute",O(0,0),"Mui"); noi_(c,"TenMui.Result","Mui.Item")
    them(c,T+"Sub","TuMui",A="Mui.Transform.Translation.Y",B=MUI); them(c,T+"Mul","Lech",A="TuMui.Result",B="Doc.Value"); them(c,T+"Add","MatDoc",A="GetTransform_1.Transform.Translation.Z",B="Lech.Result")          # mat phang doc ngay duoi ban chan
    for q in ("MathVectorAdd.A.Z","MathVectorSub.A.Z"): noi_(c,"MatDoc.Result",q)
    them(c,T+"Sub","ConLai",A=tr+"HitLocation.Z",B="Lech.Result"); them(c,T+"SelectBool","TrungDat",Condition=tr+"bHit",IfTrue="ConLai.Result",IfFalse=0.); c.break_all_links("Return.Hit Location",True)
    for x in "XY": noi_(c,tr+"HitLocation."+x,"Return.Hit Location."+x)
    noi_(c,"TrungDat.Result","Return.Hit Location.Z")
    # tren cau thang ban chan phai bat kip mat bac nhanh hon
    c=cr.get_controller(cr.get_default_model() if hasattr(cr,"get_default_model") else None) or cr.get_controller(); them(c,"/Script/ControlRig.RigUnit_GetCurveValue","Doc"); c.set_pin_default_value("Doc.Curve","DoDoc"); them(c,T+"Abs","DocDuong",Value="Doc.Value"); them(c,T+"Mul","Nhanh",A="DocDuong.Result",B=NHANH_IK); them(c,T+"Add","TocBatKip",A="Nhanh.Result",B=11.)
    for n in ("AlphaInterp","AlphaInterp_1"):
        for q in ("InterpSpeedIncreasing","InterpSpeedDecreasing"): noi_(c,"TocBatKip.Result",n+"."+q)
    # hong: tren cau thang thi di theo tu tu (HONG_IK), de buoc dau tien len bac va luc dung lai giua cau thang khong giat ca nguoi; dang di tren dat bang thi gan nhu tuc thi
    c.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_GetCurveValue","Execute",O(0,0),"Yen"); c.set_pin_default_value("Yen.Curve","DungYen"); them(c,T+"Max","BacHayYen",A="DocDuong.Result",B="Yen.Value"); them(c,T+"Greater","TrenBac",A="BacHayYen.Result",B=.02); them(c,T+"SelectBool","TocHong",Condition="TrenBac.Result",IfTrue=HONG_IK,IfFalse=25.); nguon=c.get_graph().find_pin("VariableNode_4.Value").get_linked_source_pins()[0].get_pin_path()
    them(c,"/Script/RigVM.RigVMFunction_AlphaInterp","HongDan",Value=nguon,InterpSpeedIncreasing="TocHong.Result",InterpSpeedDecreasing="TocHong.Result"); c.set_pin_default_value("HongDan.bInterpResult","True"); noi_(c,"HongDan.Result","VariableNode_4.Value")
    # chan dang vung qua cac bac: giu phan chinh cua lan cham truoc (cac bac deu nhau), khong thi ban chan va hong nhap nho theo tung bac. Dat bang: luon do lai nhu cu
    for b,ft,dat in (("l","FootTrace","VariableNode"),("r","FootTrace_1","VariableNode_8")):
        g="Chan_"+b; c.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_GetTransform","Execute",O(0,0),g); c.set_pin_default_value(g+".Item",'(Type=Bone,Name="ik_foot_%s")'%b); m="Mui_"+b; c.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_GetTransform","Execute",O(0,0),m); c.set_pin_default_value(m+".Item",'(Type=Bone,Name="ball_%s")'%b); them(c,T+"Sub","Tu"+m,A=m+".Transform.Translation.Y",B=MUI); them(c,T+"Mul","Doc_"+b,A="Tu%s.Result"%m,B="Doc.Value"); them(c,T+"Sub","Ho_"+b,A=g+".Transform.Translation.Z",B="Doc_%s.Result"%b)
        them(c,T+"Sub","Du_"+b,A="Ho_%s.Result"%b,B=CHAM_IK); them(c,T+"Mul","Xet_"+b,A="Du_%s.Result"%b,B="DocDuong.Result"); them(c,T+"Less","Cham_"+b,A="Xet_%s.Result"%b,B=.3); v="Cu_"+b; t="ZOffset_%s_Target"%b.upper(); c.add_variable_node(t,"float",None,True,"",O(0,0),v)
        them(c,T+"SelectBool","Lay_"+b,Condition="Cham_%s.Result"%b,IfTrue=ft+".Hit Location.Z",IfFalse=v+".Value"); noi_(c,"Lay_%s.Result"%b,dat+".Value")
    # dung yen ma hai chan roi vao hai bac chenh nhau nhieu thi thu chan lai gan nhau, khong thi phai khuyu sau moi cham toi. Chi trong dong tac dung (duong cong DungYen)
    cr.add_member_variable("Thu","float",False,False,"0.0"); R="/Script/ControlRig.RigUnit_"; U="/Script/RigVM.RigVMFunction_"
    ex=lambda n: next(n+"."+q for q in ("ExecutePin","ExecuteContext") if c.get_graph().find_pin(n+"."+q)); bien=lambda t,doc,ten: c.add_variable_node(t,"float",None,doc,"",O(0,0),ten)
    c.add_unit_node_from_struct_path(R+"GetCurveValue","Execute",O(0,0),"Dung"); c.set_pin_default_value("Dung.Curve","DungYen"); them(c,T+"Greater","DangDung",A="Dung.Value",B=.5)
    bien("ZOffset_L_Target",True,"ChL"); bien("ZOffset_R_Target",True,"ChR"); them(c,T+"Sub","Chenh",A="ChL.Value",B="ChR.Value"); them(c,T+"Abs","ChenhDuong",Value="Chenh.Result"); them(c,T+"Greater","XaQua",A="ChenhDuong.Result",B=24.); bien("Thu",True,"ThuCu"); them(c,T+"Greater","DaThu",A="ThuCu.Value",B=.02)
    them(c,T+"SelectBool","Giu",Condition="DaThu.Result",IfTrue=THU,IfFalse=0.); them(c,T+"SelectBool","Can",Condition="XaQua.Result",IfTrue=THU,IfFalse="Giu.Result"); them(c,T+"SelectBool","Dich",Condition="DangDung.Result",IfTrue="Can.Result",IfFalse=0.)
    them(c,U+"AlphaInterp","ThuDan",Value="Dich.Result",InterpSpeedIncreasing=9.,InterpSpeedDecreasing=9.); c.set_pin_default_value("ThuDan.bInterpResult","True"); bien("Thu",False,"GhiThu"); noi_(c,"ThuDan.Result","GhiThu.Value"); truoc="RigUnit_BeginExecution.ExecutePin"; sau="SequenceExecution.ExecuteContext"; c.break_all_links(sau,True); noi_(c,truoc,ex("GhiThu")); cu=ex("GhiThu")
    for b in "lr": c.add_unit_node_from_struct_path(R+"GetTransform","Execute",O(0,0),"Goc_"+b); c.set_pin_default_value("Goc_%s.Item"%b,'(Type=Bone,Name="ik_foot_%s")'%b)
    for q in "XY": them(c,T+"Add","Tong"+q,A="Goc_l.Transform.Translation."+q,B="Goc_r.Transform.Translation."+q); them(c,T+"Mul","Giua"+q,A="Tong%s.Result"%q,B=.5)
    for b in "lr":
        n="Dat_"+b; c.add_unit_node_from_struct_path(R+"SetTranslation","Execute",O(0,0),n); c.set_pin_default_value(n+".Item",'(Type=Bone,Name="ik_foot_%s")'%b); noi_(c,"Goc_%s.Transform.Translation.Z"%b,n+".Value.Z")
        for q in "XY": them(c,T+"Lerp","Lai%s_%s"%(q,b),A="Goc_%s.Transform.Translation.%s"%(b,q),B="Giua%s.Result"%q,T="ThuDan.Result"); noi_(c,"Lai%s_%s.Result"%(q,b),n+".Value."+q)
        noi_(c,cu,ex(n)); cu=ex(n)
    noi_(c,cu,sau)
    cr.recompile_vm(); eal.save_loaded_asset(cr,False); bao("CR_BanChan xong"); return cr
NHANH_IK=30.; HONG_IK=9.; MUI=14.6; THU=.63; CHAM_IK=14.          # co chan cao hon mat phang doc chua toi chung nay (cm) thi coi nhu dang cham bac


def hoat_canh():
    """ABP_NhanVat: chep ABP_Unarmed roi thay dong tac trong tung trang thai."""
    p=CHUNG+"ABP_NhanVat"
    if eal.does_asset_exist(p): bao("giu ABP_NhanVat dang co"); return unreal.load_asset(p)
    bp=eal.duplicate_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",p)
    for v in ("CoVuKhi","DangDo","TatIK","SanSang","DangMoi","DangNgoi"): BT.add_variable(bp,v,"bool")
    BT.add_variable(bp,"DoDoc","float")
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
    def chay(g,t,x,y,bien,bien2=None):
        n=nut(g,"Animation|BlendSpaces|BlendspacePlayer'%s'"%t,x,y); v=nut(g,"|Get"+bien,x-220,y); noi(v,bien,n,"X")
        if bien2: v=nut(g,"|Get"+bien2,x-220,y+60); noi(v,bien2,n,"Y")
        return n
    g=tim("Idle"); don(g); moi=lambda a,b,x,y,giay=.15: tron(g,"DangMoi",a,b,x,y,giay)          # DangMoi: bo dang tu nhien TN_, khong thi bo cu
    dung=tron(g,"CoVuKhi",tron(g,"DangDo",moi(dien(g,"TN_DoKhien",-1500,-400),dien(g,"DoKhien",-1500,-250),-1200,-300),tron(g,"SanSang",moi(dien(g,"TN_ChienDau",-1800,-200),dien(g,"ChienDau",-1800,-50),-1500,-100),moi(dien(g,"TN_DungTho",-1800,100),dien(g,"DungTho",-1800,250),-1500,100),-1200,0),-900,-100),moi(tron(g,"SanSang",dien(g,"TN_TayKhong_ChienDau",-1500,250),dien(g,"TN_TayKhong_DungTho",-1500,400),-1200,300),dien(g,"TayKhong_DungTho",-1200,450),-900,350),-600,0,.3)
    noi(tron(g,"DangNgoi",tron(g,"CoVuKhi",dien(g,"TN_Ngoi",-900,-700),dien(g,"TN_TayKhong_Ngoi",-900,-550),-600,-600),dung,-300,0,.28),"Pose",ket(g),"Result")
    g=tim("Walk / Run"); don(g)
    L=nut(g,"Animation|Blends|Layeredblendperbone",-900,-300); q=L.get_editor_property("node"); q.import_text('(LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0)))),bMeshSpaceRotationBlend=True)'); L.set_editor_property("node",q)      # chan di theo dong tac, than tren giu the gio khien
    noi(chay(g,"BS_DoKhien",-1250,-350,"Direction"),"Pose",L,"BasePose"); noi(dien(g,"DoKhien",-1250,-150),"Pose",L,"BlendPoses_0")
    di=tron(g,"CoVuKhi",tron(g,"DangDo",moi(chay(g,"BS_TN_DoKhien",-1250,-550,"Direction"),L,-900,-500),moi(chay(g,"BS_TN_CoKiem",-1250,0,"GroundSpeed","DoDoc"),chay(g,"BS_CoKiem",-1250,150,"GroundSpeed","DoDoc"),-900,0),-600,-100),moi(chay(g,"BS_TN_TayKhong",-1250,350,"GroundSpeed","DoDoc"),chay(g,"BS_TayKhong",-1250,500,"GroundSpeed","DoDoc"),-900,350),-400,0)
    noi(tron(g,"DangNgoi",tron(g,"CoVuKhi",chay(g,"BS_TN_Ngoi",-900,-900,"GroundSpeed"),chay(g,"BS_TN_TayKhongNgoi",-900,-750,"GroundSpeed"),-600,-800),di,-200,0,.28),"Pose",ket(g),"Result")
    for duoi,t,lap,tu in (("Jump","NhayLen",False,8/30.),("Fall Loop","TrenKhong",True,0.),("Land","TiepDat",False,0.)):
        g=tim(duoi); don(g); noi(tron(g,"CoVuKhi",moi(dien(g,"TN_"+t,-900,-200,lap,tu),dien(g,t,-900,-50,lap,tu),-600,-80),dien(g,"TayKhong_"+t,-600,100,lap,tu),-300,0),"Pose",ket(g),"Result")
    # chan bam dat: tat them khi lan, nhay lui
    g=D["AnimGraph"]; ck=next(n for n in BT.find_nodes(g) if n.get_class().get_name()=="AnimGraphNode_ControlRig"); cu=chan(ck,"ShouldDoIKTrace").list_connected_pins()[0]; c=chan(ck,"ShouldDoIKTrace"); cu.break_single_pin_link(c); q=ck.get_editor_property("node"); q.import_text(q.export_text().replace("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK.CR_Mannequin_FootIK_C",chinh_ban_chan().generated_class().get_path_name())); ck.set_editor_property("node",q)
    va=nut(g,"Math|Boolean|ANDBoolean",-300,400); kh=nut(g,"Math|Boolean|NOTBoolean",-500,460); v=nut(g,"|GetTatIK",-700,460); noi(v,"TatIK",kh,"A"); noi(kh,"ReturnValue",va,"B"); cu.try_create_connection(chan(va,"A")); noi(va,"ReturnValue",ck,"ShouldDoIKTrace")
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("ABP_NhanVat xong"); return bp


def tao_nut(g,loai,pos,lop=None):
    """Bien va ham cua Blueprint vua tao chua co trong danh sach nut cua Unreal, nen tao thang: |GetX, |SetX, |Ham, ABP|SetX, ABP|Cast."""
    e=unreal.BlueprintGraphEditor.get_graph_editor(g); dau,_,t=loai.rpartition("|"); ABP=CHUNG+"ABP_NhanVat.ABP_NhanVat_C"
    if loai==DSL._ADD_RETURN_NODE: n=e.add_return_node()
    elif loai=="ABP|Cast": n=BT.create_node(g,"Utilities|Casting|CastToAnimInstance",pos); BT.retarget_node_class(n,unreal.AnimInstance.static_class(),unreal.load_object(None,ABP))
    elif dau=="THANG": n=e.add_call_function_node(THANG+"BP_Thang.BP_Thang_C:"+t)
    elif dau=="PAWN": n=e.add_call_function_node("/Script/Engine.Pawn:"+t)
    elif dau=="TEN": n=e.add_call_function_node("/Script/Engine.KismetMathLibrary:%s_NameName"%t)
    elif dau=="ABP": n=e.add_set_member_variable_node(t[3:],ABP)
    elif dau: return BT.create_node(g,loai,pos,lop)
    elif t[:3]=="Get": n=e.add_get_member_variable_node(t[3:])
    elif t[:3]=="Set": n=e.add_set_member_variable_node(t[3:])
    else: a,_,d=g.get_path_name().split(":")[0].rpartition("."); n=e.add_call_function_node("%s.SKEL_%s_C:%s"%(a,d,t)) or e.add_call_function_node("%s.%s_C:%s"%(a,d,t))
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
PHIM=[("IA_Danh",["LeftMouseButton"]),("IA_Manh",["LeftShift"]),("IA_Do",["RightMouseButton"]),("IA_Ne",["F"]),("IA_CatRut",["X"]),("IA_GatDon",["Q"]),("IA_HucKhien",["E"]),("IA_DiBo",["LeftAlt"]),("IA_Ngoi",["C"]),("IA_NhanVat1",["One"]),("IA_NhanVat2",["Two"]),("IA_NhanVat3",["Three"])]
def phim():
    c=CHUNG+"Phim/"; p=c+"IMC_ChienDau"; A={}
    for t,_ in PHIM: A[t]=unreal.load_asset(c+t) if eal.does_asset_exist(c+t) else at.create_asset(t,c[:-1],unreal.InputAction,unreal.InputAction_Factory()); eal.save_loaded_asset(A[t],False)
    co=eal.does_asset_exist(p); m=unreal.load_asset(p) if co else at.create_asset("IMC_ChienDau",c[:-1],unreal.InputMappingContext,unreal.InputMappingContext_Factory())
    cu={x.get_editor_property("action") for x in (m.get_editor_property("default_key_mappings").get_editor_property("mappings") if co else [])}          # da co thi giu phim ban da doi, chi them phim moi
    for t,K in PHIM:
        if A[t] in cu: continue
        for k in K: q=unreal.Key(); q.set_editor_property("key_name",k); m.map_key(A[t],q)
    eal.save_loaded_asset(m,False); return A          # False: map_key khong danh dau la da doi, phai ep luu


# --- Blueprint nhan vat chung -------------------------------------------------------------------------------------
# bien: ten, kieu, gia tri dau, co hien ra o Details khong, giai thich
BIEN=[("CoVuKhi","bool",True,1,"Dang cam kiem khien (bo chon: tay khong, kiem trong vo, khien sau lung)"),
      ("TocDoChay","float",CHAY["toc"],1,"cm/giay"),("TocDoNhanh","float",CHAY["nhanh"],1,"cm/giay, khi giu phim chay nhanh"),("TocDoDo","float",CHAY["do"],1,"cm/giay, khi giu khien"),
      ("ChoDeoKiem","Transform",None,1,"Cho kiem nam trong vo, tinh theo xuong scabbard"),("ChoDeoKhien","Transform",None,1,"Cho khien deo sau lung, tinh theo xuong XuongDeoKhien"),("XuongDeoKhien","name","spine_05",1,"Xuong mang khien khi deo sau lung"),
      ("DongTac","name","None",0,"Dong tac dang dien"),("DangDien","bool",False,0,"Dang dien mot don danh hay cu lan"),("Cho","name","None",0,"Phim bam som, cho toi luc duoc ra don"),("ChoHet","float",0.,0,"Qua luc nay thi bo phim bam som"),
      ("BatDau","float",0.,0,""),("MocDon","float",0.,0,"Tu luc nay duoc noi don danh"),("MocLan","float",0.,0,"Tu luc nay duoc lan, nhay, di"),("MocXong","float",0.,0,"Dien xong"),("HetQuay","float",0.,0,"Truoc luc nay con xoay nguoi theo phim di"),
      ("HuongQuay","Rotator",None,0,""),("Huong","Vector",None,0,"Huong phim di gan nhat"),("CoHuong","bool",False,0,"Dang bam phim di"),("Buoc","int",0,0,"Don thu may trong chuoi, dem tu 0"),("HanCombo","float",0.,0,"Truoc luc nay thi don sau noi tiep chuoi"),("TuLuc","int",0,0,"1: cho xem co giu phim khong, 2: dang tu luc"),
      ("GiuDanh","bool",False,0,""),("GiuManh","bool",False,0,""),("GiuDo","bool",False,0,""),("GiuNe","bool",False,0,""),("LucNe","float",0.,0,""),("ChayNhanh","bool",False,0,""),("DangDo","bool",False,0,"Dang gio khien"),("TatIK","bool",False,0,"Tat phan chinh ban chan theo mat dat"),
      ("GiayGiuThe","float",1.,1,"Danh, do, lan xong thi giu the thu bao nhieu giay roi moi ha kiem ve dang tha long"),("SanSang","bool",False,0,"Dang giu the thu"),("HetThu","float",-10.,0,"Qua luc nay thi ha kiem"),("DangHaKiem","bool",False,0,"Dang dien VeDungTho"),("DangGioKhien","bool",False,0,"Dang dien GioKhienDung"),
      ("DangMoi","bool",False,1,"Dien bo dang tu nhien TN_ (bo chon: bo dang cu)"),("TocDoNgoi","float",CHAY["ngoi"],1,"cm/giay, khi ngoi rinh"),("DangNgoi","bool",False,0,"Dang ngoi rinh"),("TruocDo","bool",False,0,"Khung hinh truoc co dang gio khien khong"),("LucGio","float",-10.,0,"Luc bat dau gio khien"),("DangDoiThe","bool",False,0,"Dang dien ngoi xuong hoac dung day"),
      ("TocDoDi","float",CHAY["di"],1,"cm/giay, khi giu phim di bo"),("TocDoBacDi","float",CHAY["bac_di"],1,"cm/giay, di bo tren cau thang"),("TocDoBacChay","float",CHAY["bac_chay"],1,"cm/giay, chay tren cau thang"),("TocDoBacNhanh","float",CHAY["bac_nhanh"],1,"cm/giay, chay nhanh tren cau thang"),
      ("TocDoLeo","float",1.35,1,"Leo thang nhanh gap may lan dong tac goc"),("TocDoLeoNhanh","float",2.1,1,"Nhu tren, khi giu phim chay nhanh"),
      ("GiuDiBo","bool",False,0,""),("DoDoc","float",0.,0,"Do doc cau thang duoi chan x 100: + len, - xuong, 0 dat bang"),("TrongBac","float",0.,0,"Dang o tren cau thang bao nhieu phan, 0..1"),("TongZ","float",0.,0,""),("TongDoc","float",0.,0,""),("ZDo","float",0.,0,""),("BuBac","float",0.,0,"Do cao mat phang cau thang so voi day khoi va cham"),("ZChanTruoc","float",0.,0,""),("NhichBac","float",0.,0,"Nhich nguoi doc theo cau thang (cm) de ban chan roi dung giua mat bac"),
      ("TrangThaiLeo","name","None",0,"None, Bam, Leo, Roi, LenDinh, XuongDinh"),("KieuThang","int",0,0,"Thang o gan: 0 khong, 1 duoi chan thang, 2 tren dinh"),("TGLeo","float",0.,0,""),("DauLeo","float",0.,0,"Dong tac leo bat dau phat tu giay thu may"),("BacLeo","int",0,0,"Dang o bac thu may"),("SoBacLeo","int",0,0,"So bac leo duoc"),("HuongBac","int",0,0,"1 dang len, -1 dang xuong, 0 dung"),("PhaLeo","float",0.,0,""),
      ("DiemLeo","Vector",None,0,""),("YawLeo","float",0.,0,""),("SaiVi","Vector",None,0,"Lech cho dung luc bat dau, bu dan"),("SaiYaw","float",0.,0,""),("DaiLeo","float",0.,0,""),("SomLeo","float",0.,0,"Tu luc nay bam phim di la di duoc"),("KiemTruocLeo","bool",False,0,"")]
GOI={"now":"(Utilities|Time|GetGameTimeinSeconds)","mv":"(Variables|Character|GetCharacterMovement)","mesh":"(Variables|Character|GetMesh)"}
def A_(t): return '"%s"'%dt(t).get_path_name()
co_moi=lambda t: eal.does_asset_exist(DT+"TN_"+t)
def dien(ten,anim,tu,don,lan,tron):
    """Dong tac co ban TN_ thi nhan vat DangMoi dien ban TN_, nhan vat khac dien ban goc."""
    f=lambda a: '(|Dien "%s" %s %s %s %s %s)'%(ten,A_(a),float(tu),float(don),float(lan),float(tron))
    return "(if (|GetDangMoi) %s (else %s))"%(f("TN_"+anim),f(anim)) if co_moi(anim) else f(anim)
def dam(ten,tu,don,lan,tron,anim=None):
    """Don tay khong cua bo dang moi: TN_TayKhong_<ten>, khong co ban cu."""
    return '(|Dien "%s" %s %s %s %s %s)'%(ten,A_("TN_TayKhong_"+(anim or ten)),float(tu),float(don),float(lan),float(tron))
DANH_DUOC="(or (|GetCoVuKhi) (|GetDangMoi))"          # danh duoc luc chay nhanh, sau khi lan, tren khong; co the thu. Tay khong thi chi bo dang moi co cac don nay
AI="(Components|SkeletalMesh|GetAnimInstance (Variables|Character|GetMesh))"; NOW="(Utilities|Time|GetGameTimeinSeconds)"; ROI="(AI|Components|NavMovement|IsFalling (Variables|Character|GetCharacterMovement))"; BAY="(== (|GetDongTac) \"%s\")"
def ham():
    """ten ham: (tham so vao, tham so ra, noi dung). Thu tu quan trong: ham goi ham khac phai dung sau."""
    noi_=lambda L: "(switch int (|GetBuoc) "+" ".join("(:%d %s (|SetHanCombo (+ (|GetMocLan) 0.45)))"%(i,d) for i,d in enumerate(L))+")"; chuoi=lambda D: noi_([dien(*d) for d in D])
    return [
    ("Dien",[("Ten","name"),("DongTacMoi",unreal.AnimSequence),("TuKhung","float"),("NoiDon","float"),("NoiLan","float"),("Tron","float")],[],"""
      (|SetHuongQuay (select (|GetCoHuong) (Math|Rotator|MakeRotfromX (|GetHuong)) (Transformation|GetActorRotation)))
      (|SetMontage (Animation|Montage|PlaySlotAnimationasDynamicMontage :self """+AI+""" :Asset DongTacMoi :SlotNodeName "DefaultSlot" :BlendInTime (+ Tron (select (|GetSanSang) 0.0 0.06)) :BlendOutTime 0.25 :InPlayRate 1.0 :LoopCount 1 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt (/ TuKhung 30.0)))
      (|SetDongTac Ten) (|SetDangDien true) (|SetTatIK false) (|SetTuLuc 0) (|SetHanCombo 0.0)
      (bind now """+NOW+""")
      (|SetBatDau now) (|SetHetQuay (+ now 0.15))
      (|SetMocDon (+ now (/ (- NoiDon TuKhung) 30.0))) (|SetMocLan (+ now (/ (- NoiLan TuKhung) 30.0)))
      (|SetMocXong (+ now (- (- (Animation|GetPlayLength DongTacMoi) (/ TuKhung 30.0)) 0.25)))"""),
    ("PhatThe",[("DongTacMoi",unreal.AnimSequence),("Vao","float"),("Ra","float"),("Tu","float")],[],"""
      (|SetMontage (Animation|Montage|PlaySlotAnimationasDynamicMontage :self """+AI+""" :Asset DongTacMoi :SlotNodeName "DefaultSlot" :BlendInTime Vao :BlendOutTime Ra :InPlayRate 1.0 :LoopCount 1 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt Tu))"""),
    ("ThoiDien",[("Tron","float")],[],"""
      (if (|GetDangDien) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime Tron :Montage (|GetMontage)))
      (|SetDangDien false) (|SetDongTac "None") (|SetTatIK false) (|SetTuLuc 0)"""),
    ("CapNhatVuKhi",[],[],"""
      (Rendering|SetVisibility (|GetKiemTay) (|GetCoVuKhi) false) (Rendering|SetVisibility (|GetKhienTay) (|GetCoVuKhi) false)
      (Rendering|SetVisibility (|GetKiemVo) (not (|GetCoVuKhi)) false) (Rendering|SetVisibility (|GetKhienLung) (not (|GetCoVuKhi)) false)"""),
    ("LapVuKhi",[],[],"".join("""
      (Components|StaticMesh|SetStaticMesh (|Get%s) (|Get%s)) (Transformation|AttachComponentToComponent :self (|Get%s) :Parent (Variables|Character|GetMesh) :SocketName %s :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepRelative" :bWeldSimulatedBodies false)"""%(c,m,c,x) for c,m,x in (("KiemTay","MeshKiem",'"sword_r"'),("KhienTay","MeshKhien",'"shield_l"'),("KiemVo","MeshKiem",'"scabbard"'),("KhienLung","MeshKhien","(|GetXuongDeoKhien)")))+"""
      (Transformation|SetRelativeTransform (|GetKiemVo) (|GetChoDeoKiem)) (Transformation|SetRelativeTransform (|GetKhienLung) (|GetChoDeoKhien)) (|CapNhatVuKhi)"""),
    ("LapDo",[],[],"".join("""
      (Components|SkinnedMesh|SetSkinnedAssetandUpdate (|GetDo%s) (|Get%s) true) (Components|SkinnedMesh|SetLeaderPoseComponent (|GetDo%s) (Variables|Character|GetMesh) true false)"""%(t,t,t) for t in DO)+"""
      (for n (|GetAnDa) (Rendering|Material|SetMaterialbyName (Variables|Character|GetMesh) n \""""+VL_AN+"""\"))"""),
    ("ChemTrenKhong",[],[],"""
      (if """+DANH_DUOC+"""
        (bind p (Transformation|GetActorLocation))
        (bind (hit co) (Collision|LineTraceByChannel :Start p :End (+ p (Math|Vector|MakeVector 0.0 0.0 -600.0)) :TraceChannel "TraceTypeQuery1" :bTraceComplex false :DrawDebugType "None" :bIgnoreSelf true))
        (bind (bh io ti xa) (Collision|BreakHitResult hit))
        (bind cao (select co (- xa (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent))) 500.0))
        (Character|LaunchCharacter :LaunchVelocity (Math|Vector|MakeVector 0.0 0.0 (Math|Float|Clamp(Float) (- 261.0 (/ cao 0.533)) -300.0 220.0)) :bXYOverride false :bZOverride true)
        (if (|GetCoVuKhi) """+dien("NhayChem","NhayChemKhong",20,900,900,.12)+""" (else """+dam("NhayChem",20,900,900,.12,"NhayDamKhong")+"""))          ; nhay dam cung nhip voi nhay chem nen dung chung ten, chung cho dung tren khong va cham dat
        (|SetTatIK true) (|SetMocXong (+ """+NOW+""" 30.0)))"""),
    ("DonNhe",[],[],"""
      (if """+ROI+""" (|ChemTrenKhong)
       (elif (and """+DANH_DUOC+""" (and (|GetDangDien) """+BAY%"LanNe"+""")) (if (|GetCoVuKhi) """+dien("ChemLan","ChemLan",0,22,22,.12)+""" (else """+dam("DamLan",0,18,20,.12)+"""))
        (elif (and """+DANH_DUOC+""" (and (|GetChayNhanh) (> (Math|Vector|VectorLengthXY (Transformation|GetVelocity)) 520.0))) (if (|GetCoVuKhi) """+dien("ChemChay","ChemChay",0,33,33,.12)+""" (else """+dam("DamChay",0,28,28,.12)+"""))
         (elif (|GetCoVuKhi)
           (|SetBuoc (select (< """+NOW+""" (|GetHanCombo)) (Math|Integer|%(Integer) (+ (|GetBuoc) 1) 4) 0))
           """+chuoi([("DanhNhe1","DanhNhe1",0,22,30,.12)]+[("DanhNhe%d"%i,"DanhNhe%d"%i,0,22,22,.12) for i in (2,3,4)])+"""
          (elif (|GetDangMoi)
           (|SetBuoc (select (< """+NOW+""" (|GetHanCombo)) (Math|Integer|%(Integer) (+ (|GetBuoc) 1) 5) 0))
           """+noi_([dam("Dam1",0,14,16,.1),dam("Dam2",0,16,20,.08),dam("Dam3",0,16,20,.08),dam("Dam4",0,16,21,.08),dam("Da",0,31,31,.08)])+"""
          (else
           (|SetBuoc (select (< """+NOW+""" (|GetHanCombo)) (Math|Integer|%(Integer) (+ (|GetBuoc) 1) 3) 0))
           """+noi_(['(|Dien "%s" %s 0.0 %s %s %s)'%(t,A_("TayKhong_"+t),d,l,x) for t,d,l,x in (("Dam1","17.0","17.0","0.1"),("Dam2","18.0","22.0","0.1"),("Da","31.0","31.0","0.12"))])+"""))))))"""),
    ("DonManh",[],[],"""
      (if """+ROI+""" (|ChemTrenKhong)
       (elif (|GetCoVuKhi) """+dien("DanhManh","DanhManh",0,42,42,.12)+""" (|SetTuLuc 1)
        (elif (|GetDangMoi) """+dam("DamManh",0,36,36,.12)+""" (|SetTuLuc 1)
         (else (|Dien "DamManh" """+A_("TayKhong_DamManh")+""" 0.0 36.0 36.0 0.12)))))"""),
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
           (elif (== Ten "CatRut") (|ThoiDien 0.2) (if (|GetDangMoi) (if (|GetDangHaKiem) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime 0.2 :Montage (|GetMontage)) (|SetDangHaKiem false)) (|SetHetThu -1.0)) (|SetCoVuKhi (not (|GetCoVuKhi))) (|CapNhatVuKhi)))))))"""),
    ("DuocRa",[("Ten","name")],[("Duoc","bool")],"""
      (bind danh (or (== Ten "Danh") (== Ten "Manh")))
      (return (and (or (not """+ROI+""") (and danh """+DANH_DUOC+""")) (or (not (|GetDangDien)) (> """+NOW+""" (select danh (|GetMocDon) (|GetMocLan))))))"""),
    ("YeuCau",[("Ten","name")],[],"""(|SetCho Ten) (|SetChoHet (+ """+NOW+""" 0.75))"""),
    ("DoBac",[("Giay","float")],[],"""
      (bind mv """+GOI["mv"]+""") (bind vt (Transformation|GetVelocity)) (bind van (Math|Vector|VectorLengthXY vt)) (bind truoc (Transformation|GetActorForwardVector)) (bind dat (AI|Components|NavMovement|IsMovingonGround mv))
      (bind tren (and dat (and (> van 15.0) (and (not (|GetDangDien)) (not (|GetDangDo))))))
      (bind vi (Transformation|GetActorLocation)) (bind zc (- (.z vi) (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent)))) (bind xa (* van 0.07))
      (|SetTongZ 0.0) (|SetTongDoc 0.0)
      (if tren
        (for c (range 2)
          (|SetZDo (+ zc (* (* (|GetDoDoc) 0.01) xa)))
          (for k (range 4)
            (bind d (* (- (* (Math|Conversions|ToFloat(Integer) c) 2.0) 1.0) (+ 6.0 (* (Math|Conversions|ToFloat(Integer) k) 12.0))))
            (bind q (+ vi (* truoc (+ xa d))))
            (bind (hit co) (Collision|LineTraceByChannel :Start (Math|Vector|MakeVector (.x q) (.y q) (+ (|GetZDo) 70.0)) :End (Math|Vector|MakeVector (.x q) (.y q) (- (|GetZDo) 70.0)) :TraceChannel "TraceTypeQuery1" :bTraceComplex false :DrawDebugType "None" :bIgnoreSelf true))
            (bind (bh io ti kc diem) (Collision|BreakHitResult hit))
            (if (and co (< (Math|Float|Absolute(Float) (- (.z diem) (|GetZDo))) (select (== k 0) 46.0 28.0))) (|SetZDo (.z diem)))
            (|SetTongZ (+ (|GetTongZ) (|GetZDo))) (|SetTongDoc (+ (|GetTongDoc) (* (|GetZDo) d))))))
      (bind doc (/ (|GetTongDoc) 6048.0)) (bind nhip (select (> van 15.0) 12.0 5.0))
      (bind tam (Math|Float|Clamp(Float) (/ (- (Math|Float|Absolute(Float) doc) 0.33) 0.2) 0.0 1.0))
      (|SetDoDoc (Math|Interpolation|FInterpTo (|GetDoDoc) (Math|Float|Clamp(Float) (* (* doc tam) 100.0) -62.5 62.5) Giay nhip))
      (|SetTrongBac (Math|Interpolation|FInterpTo (|GetTrongBac) tam Giay nhip))
      (bind phan (/ (Math|Float|Absolute(Float) (Animation|Curves|GetCurveValue :self """+AI+""" :CurveName "DoDoc")) 0.625))
      (if (and tren (and (> tam 0.99) (> phan 0.3)))
        (bind lechbac (- (- (+ xa (/ (- (|GetZDo) (/ (|GetTongZ) 8.0)) doc)) (- (/ (Animation|Curves|GetCurveValue :self """+AI+""" :CurveName "LuoiBac") phan) (* (* van Giay) """+"%g"%TRE_LUOI+"""))) (|GetNhichBac)))
        (bind vongbac (* """+"%g"%SAU_BAC+""" (Math|Conversions|ToFloat(Integer) (Math|Float|Floor (+ (/ lechbac """+"%g"%SAU_BAC+""") 0.5)))))
        (|SetNhichBac (Math|Float|Clamp(Float) (+ (|GetNhichBac) (* (- lechbac vongbac) (Math|Float|Clamp(Float) (* Giay 10.0) 0.0 1.0))) -30.0 30.0))
       (else (if (< (|GetTrongBac) 0.02) (|SetNhichBac 0.0))))
      (bind bu (|GetBuDoCao))
      (if (< (|GetTrongBac) 0.02) (|SetBuBac bu)
       (else
         (if (and dat (< (Math|Float|Absolute(Float) (- zc (|GetZChanTruoc))) 50.0)) (|SetBuBac (+ (- (|GetBuBac) (- zc (|GetZChanTruoc))) (* (* doc tam) (* (Math|Vector|DotProduct vt truoc) Giay)))))
         (|SetBuBac (Math|Float|Clamp(Float) (Math|Interpolation|FInterpTo (|GetBuBac) (select tren (- (- (/ (|GetTongZ) 8.0) (* doc (- xa 7.0))) zc) bu) Giay (select tren 14.0 nhip)) -45.0 45.0))
         (Transformation|SetRelativeLocation (Variables|Character|GetMesh) (+ (Character|GetBaseTranslationOffset) (Math|Vector|MakeVector (* (|GetNhichBac) (|GetTrongBac)) 0.0 (+ (Math|Float|Lerp bu (|GetBuBac) (|GetTrongBac)) (* (* (|GetNhichBac) (|GetTrongBac)) (* (|GetDoDoc) 0.01))))))))
      (|SetZChanTruoc zc)"""),
    ("PhatLeo",[("Ten","name"),("DongTacMoi",unreal.AnimSequence),("Tron","float"),("LapLai","bool")],[],"""
      (|SetMontage (Animation|Montage|PlaySlotAnimationasDynamicMontage :self """+AI+""" :Asset DongTacMoi :SlotNodeName "DefaultSlot" :BlendInTime Tron :BlendOutTime 0.25 :InPlayRate 1.0 :LoopCount (select LapLai 1000 1) :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0))
      (if (not LapLai) (Animation|Montage|MontagePause :self """+AI+""" :Montage (|GetMontage)))
      (|SetDongTac Ten) (|SetTGLeo 0.0) (|SetDaiLeo (Animation|GetPlayLength DongTacMoi))"""),
    ("DatLeo",[("T","float")],[],"""
      (bind x (Math|Float|Clamp(Float) (* T 30.0) 0.0 (- (Math|Conversions|ToFloat(Integer) (Utilities|Array|Length (|GetDuongLeo))) 1.001)))
      (bind i (Math|Float|Floor x))
      (bind p (Math|Vector|Lerp(Vector) (Utilities|Array|Get(acopy) (|GetDuongLeo) i) (Utilities|Array|Get(acopy) (|GetDuongLeo) (+ i 1)) (Math|Float|Fraction x)))
      (bind u (Math|Float|Clamp(Float) (/ (- T (|GetDauLeo)) 0.5) 0.0 1.0)) (bind w (Math|Float|Clamp(Float) (- 1.0 (* (* u u) (- 3.0 (* 2.0 u)))) 0.0 1.0))
      (bind huong (Math|Rotator|MakeRotator 0.0 0.0 (|GetYawLeo)))
      (bind cao (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent)))
      (bind lech (* (|GetSaiVi) w)) (bind goc (+ (|GetDiemLeo) lech)) (bind tien (* (Math|Vector|GetForwardVector huong) (.x p))) (bind nang (+ (.z p) cao)) (bind len (Math|Vector|MakeVector 0.0 0.0 nang)) (bind di (+ tien len)) (bind yw (* (|GetSaiYaw) w)) (bind yaw (+ (- (|GetYawLeo) (.y p)) yw))
      (Transformation|SetActorLocationAndRotation :NewLocation (+ goc di) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 yaw) :bSweep false :bTeleport true)"""),
    ("DoanLeo",[("Ten","name")],[],"""
      (bind T (Transformation|GetActorTransform (|GetThang))) (bind dinh (THANG|CaoDinh (|GetThang)))
      (bind vi (Transformation|GetActorLocation)) (bind yaw (.yaw (Transformation|GetActorRotation))) (bind cao (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent)))
      (|SetYawLeo (+ (.yaw (Transformation|GetActorRotation (|GetThang))) 180.0))
      (if (== Ten "Bam") (|SetDuongLeo (|GetDuongBam)) (|SetDiemLeo (Math|Transform|TransformLocation T (Math|Vector|MakeVector 75.0 0.0 0.0))) (|SetSomLeo 99.0) (|PhatLeo "ThangBam" """+A_("Thang_Bam")+""" 0.15 false)
       (elif (== Ten "Roi") (|SetDuongLeo (|GetDuongRoi)) (|SetDiemLeo (Math|Transform|TransformLocation T (Math|Vector|MakeVector 45.0 0.0 30.0))) (|SetSomLeo """+"%.3f"%(SOM["Thang_Roi"]/30.)+""") (|PhatLeo "ThangRoi" """+A_("Thang_Roi")+""" 0.18 false)
        (elif (== Ten "LenDinh") (|SetDuongLeo (|GetDuongLenDinh)) (|SetDiemLeo (Math|Transform|TransformLocation T (Math|Vector|MakeVector 45.0 0.0 (- dinh 180.0)))) (|SetSomLeo """+"%.3f"%(SOM["Thang_LenDinh"]/30.)+""") (|PhatLeo "ThangLenDinh" """+A_("Thang_LenDinh")+""" 0.1 false)
         (else (|SetDuongLeo (|GetDuongXuongDinh)) (|SetDiemLeo (Math|Transform|TransformLocation T (Math|Vector|MakeVector -61.0 0.0 dinh))) (|SetSomLeo 99.0) (|PhatLeo "ThangXuongDinh" """+A_("Thang_XuongDinh")+""" 0.2 false)))))
      (|SetTrangThaiLeo Ten)
      (bind khung (select (and (== Ten "XuongDinh") (> (Math|Float|Absolute(Float) (Math|Rotator|NormalizeAxis (- yaw (- (|GetYawLeo) 180.0)))) 100.0)) 16 0))
      (bind dau (Utilities|Array|Get(acopy) (|GetDuongLeo) khung)) (bind giay (/ (Math|Conversions|ToFloat(Integer) khung) 30.0)) (|SetDauLeo giay) (|SetTGLeo giay)
      (bind cho (+ (* (Math|Vector|GetForwardVector (Math|Rotator|MakeRotator 0.0 0.0 (|GetYawLeo))) (.x dau)) (Math|Vector|MakeVector 0.0 0.0 (+ (.z dau) cao))))
      (|SetSaiVi (- (- vi cho) (|GetDiemLeo)))
      (|SetSaiYaw (Math|Rotator|NormalizeAxis (- yaw (- (|GetYawLeo) (.y dau)))))"""),
    ("DungLeo",[],[],"""
      (|SetHuongBac 0) (|SetPhaLeo 0.0)
      (if (== (Math|Integer|%(Integer) (|GetBacLeo) 2) 0) (|PhatLeo "ThangDung" """+A_("Thang_Dung")+""" 0.28 true) (else (|PhatLeo "ThangDung" """+A_("Thang_DungP")+""" 0.28 true)))"""),
    ("BuocLeo",[("Len","bool")],[],"""
      (|SetHuongBac (select Len 1 -1)) (|SetPhaLeo 0.0)
      (if Len (|PhatLeo "ThangLen" """+A_("Thang_Len")+""" 0.18 false) (else (|PhatLeo "ThangXuong" """+A_("Thang_Xuong")+""" 0.18 false)))"""),
    ("BatDauLeo",[],[],"""
      (|ThoiDien 0.15)
      (|SetDangNgoi false) (|SetKiemTruocLeo (|GetCoVuKhi)) (|SetCoVuKhi false) (|CapNhatVuKhi)
      (bind so (THANG|SoThanh (|GetThang))) (|SetSoBacLeo (Math|Integer|Max(Integer) (- so 6) 0)) (|SetBacLeo (select (== (|GetKieuThang) 2) (|GetSoBacLeo) 0)) (|SetHuongBac 0)
      (Components|Movement|StopMovementImmediately """+GOI["mv"]+""") (Pawn|Components|CharacterMovement|DisableMovement """+GOI["mv"]+""") (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
      (|SetCho "None") (|SetDangDo false)
      (if (== (|GetKieuThang) 2) (|DoanLeo "XuongDinh") (else (|DoanLeo "Bam")))
      (|SetDangDien true) (|SetTatIK true) (|SetMocDon 1000000.0) (|SetMocLan 1000000.0) (|SetMocXong 1000000.0) (|SetHetQuay 0.0) (|SetTuLuc 0)"""),
    ("XongLeo",[],[],"""
      (|SetTrangThaiLeo "None") (Collision|SetActorEnableCollision :bNewActorEnableCollision true) (Pawn|Components|CharacterMovement|SetMovementMode """+GOI["mv"]+""" "MOVE_Walking")
      (|SetCoVuKhi (|GetKiemTruocLeo)) (|CapNhatVuKhi) (|ThoiDien 0.25)"""),
    ("MoiKhungLeo",[("Giay","float")],[],"""
      (|SetTGLeo (+ (|GetTGLeo) (* Giay (select (or (== (|GetTrangThaiLeo) "LenDinh") (== (|GetTrangThaiLeo) "XuongDinh")) (select (|GetGiuNe) (|GetTocDoLeoNhanh) (|GetTocDoLeo)) 1.0))))
      (bind nhap (Math|Vector|DotProduct (Pawn|Input|GetLastMovementInputVector) (Math|Vector|GetForwardVector (Math|Rotator|MakeRotator 0.0 0.0 (.yaw (PAWN|GetControlRotation))))))
      (if (!= (|GetTrangThaiLeo) "Leo")
        (Animation|Montage|MontageSetPosition """+AI+""" (|GetMontage) (Math|Float|Min(Float) (|GetTGLeo) (- (|GetDaiLeo) 0.001)))
        (|DatLeo (|GetTGLeo))
        (if (or (>= (|GetTGLeo) (|GetDaiLeo)) (and (|GetCoHuong) (> (|GetTGLeo) (|GetSomLeo))))
          (if (or (== (|GetTrangThaiLeo) "Bam") (== (|GetTrangThaiLeo) "XuongDinh"))
            (|SetTrangThaiLeo "Leo") (|SetYawLeo (+ (.yaw (Transformation|GetActorRotation (|GetThang))) 180.0))
            (|SetDiemLeo (Math|Transform|TransformLocation (Transformation|GetActorTransform (|GetThang)) (Math|Vector|MakeVector 45.0 0.0 30.0)))
            (|DungLeo)
           (else (|XongLeo))))
       (else
        (if (!= (|GetHuongBac) 0)
          (bind len (> (|GetHuongBac) 0))
          (|SetPhaLeo (+ (|GetPhaLeo) (/ (* Giay (select (|GetGiuNe) (|GetTocDoLeoNhanh) (|GetTocDoLeo))) (* (|GetDaiLeo) 0.5))))
          (if (>= (|GetPhaLeo) 1.0)
            (|SetBacLeo (+ (|GetBacLeo) (|GetHuongBac))) (|SetPhaLeo (- (|GetPhaLeo) 1.0))
            (if (not (and (> (* nhap (Math|Conversions|ToFloat(Integer) (|GetHuongBac))) 0.35) (select len (< (|GetBacLeo) (|GetSoBacLeo)) (> (|GetBacLeo) 0)))) (|DungLeo))))
        (if (== (|GetHuongBac) 0)
          (if (> nhap 0.35) (if (< (|GetBacLeo) (|GetSoBacLeo)) (|BuocLeo true) (else (|DoanLeo "LenDinh")))
           (elif (< nhap -0.35) (if (> (|GetBacLeo) 0) (|BuocLeo false) (else (|DoanLeo "Roi"))))))
        (if (and (== (|GetTrangThaiLeo) "Leo") (!= (|GetHuongBac) 0))
          (Animation|Montage|MontageSetPosition """+AI+""" (|GetMontage) (Math|Float|Min(Float) (* (* (+ (Math|Conversions|ToFloat(Integer) (Math|Integer|%(Integer) (|GetBacLeo) 2)) (|GetPhaLeo)) 0.5) (|GetDaiLeo)) (- (|GetDaiLeo) 0.001))))
        (if (== (|GetTrangThaiLeo) "Leo")
          (Transformation|SetActorLocationAndRotation :NewLocation (+ (|GetDiemLeo) (Math|Vector|MakeVector 0.0 0.0 (+ (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent)) (* 30.0 (+ (Math|Conversions|ToFloat(Integer) (|GetBacLeo)) (* (Math|Conversions|ToFloat(Integer) (|GetHuongBac)) (|GetPhaLeo))))))) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 (|GetYawLeo)) :bSweep false :bTeleport true)
         (else (|DatLeo 0.0)))))"""),
    ("TimThang",[],[],"""
      (|SetKieuThang 0)
      (bind vi (- (Transformation|GetActorLocation) (Math|Vector|MakeVector 0.0 0.0 (Components|Capsule|GetScaledCapsuleHalfHeight (Variables|Character|GetCapsuleComponent)))))
      (bind ds (Actor|GetAllActorsOfClass :ActorClass \""""+THANG+"""BP_Thang.BP_Thang_C"))
      (for t ds
        (bind k (THANG|KiemTra :self t :ViTri vi :Huong (Transformation|GetActorForwardVector)))
        (if (> k 0) (|SetThang t) (|SetKieuThang k)))"""),
    ("BamDanh",[],[],"""(|SetGiuDanh true) (if (|GetGiuManh) (|YeuCau "Manh") (else (|YeuCau "Danh")))"""),
    ("NhaDanh",[],[],"(|SetGiuDanh false)"),("BamManh",[],[],"(|SetGiuManh true)"),("NhaManh",[],[],"(|SetGiuManh false)"),("BamDo",[],[],"(|SetGiuDo true)"),("NhaDo",[],[],"(|SetGiuDo false)"),
    ("BamNe",[],[],"(|SetGiuNe true) (|SetLucNe "+NOW+")"),
    ("NhaNe",[],[],"""(if (< (- """+NOW+""" (|GetLucNe)) 0.22) (|YeuCau "Ne")) (|SetGiuNe false) (|SetChayNhanh false)"""),
    ("BamCatRut",[],[],'(if (Utilities|IsValidClass (Utilities|GetClass (|GetMeshKiem))) (|YeuCau "CatRut"))'),("BamGat",[],[],'(|YeuCau "Gat")'),
    ("BamNgoi",[],[],"""
      (if (and (== (|GetTrangThaiLeo) "None") (and (not """+ROI+""") (or (not (|GetDangDien)) (> """+NOW+""" (|GetMocLan)))))
        (if (|GetDangDien) (|ThoiDien 0.2))
        (|SetDangNgoi (not (|GetDangNgoi))) (|SetChayNhanh false)
        (if (not (|GetCoHuong))
          (if (|GetDangNgoi) (if (|GetCoVuKhi) (|PhatThe """+A_("TN_NgoiXuong")+""" 0.14 0.25 0.0) (else (|PhatThe """+A_("TN_TayKhong_NgoiXuong")+""" 0.14 0.25 0.0)))
           (else (if (|GetCoVuKhi) (|PhatThe """+A_("TN_DungDay")+""" 0.1 0.3 0.0) (else (|PhatThe """+A_("TN_TayKhong_DungDay")+""" 0.1 0.3 0.0)))))
          (|SetDangDoiThe true) (|SetHetThu -1.0) (|SetDangHaKiem false)))"""),("BamDiBo",[],[],"(|SetGiuDiBo true)"),("NhaDiBo",[],[],"(|SetGiuDiBo false)"),
    ("BamHuc",[],[],"""
      (if (== (|GetTrangThaiLeo) "None")
        (|SetKieuThang 0)
        (if (and (not """+ROI+""") (or (not (|GetDangDien)) (> """+NOW+""" (|GetMocLan)))) (|TimThang))
        (if (> (|GetKieuThang) 0) (|BatDauLeo) (else (|YeuCau "Huc"))))"""),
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
    ("MoiKhungThuong",[("Giay","float")],[],"""
      (bind now """+NOW+""")
      (bind huong (Pawn|Input|GetLastMovementInputVector))
      (|SetCoHuong (> (Math|Vector|VectorLengthXY huong) 0.1))
      (if (|GetCoHuong) (|SetHuong huong))
      (if (and (|GetGiuNe) (> (- now (|GetLucNe)) 0.22)) (|SetChayNhanh true))
      (if (and (|GetDangDien) (< now (|GetHetQuay))) (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterptoConstant (Transformation|GetActorRotation) (|GetHuongQuay) Giay 1400.0) :bTeleportPhysics false))
      (if (and (|GetDangDien) (> now (|GetMocXong))) (|SetDangDien false) (|SetDongTac "None") (|SetTatIK false))
      (if (and (and """+BAY%"DanhManh"+""" (|GetGiuDanh)) (and (== (|GetTuLuc) 1) (> (- now (|GetBatDau)) 0.2)))
        (if (|GetDangMoi) (|Dien :Ten "DanhTuLuc" :DongTacMoi """+A_("TN_DanhTuLuc")+""" :TuKhung (* (- now (|GetBatDau)) 30.0) :NoiDon 77.0 :NoiLan 77.0 :Tron 0.15) (else (|Dien :Ten "DanhTuLuc" :DongTacMoi """+A_("DanhTuLuc")+""" :TuKhung (* (- now (|GetBatDau)) 30.0) :NoiDon 77.0 :NoiLan 77.0 :Tron 0.15))) (|SetTuLuc 2))
      (if (and (and """+BAY%"DamManh"+""" (|GetGiuDanh)) (and (== (|GetTuLuc) 1) (> (- now (|GetBatDau)) 0.2)))
        (|Dien :Ten "DamTuLuc" :DongTacMoi """+A_("TN_TayKhong_DamTuLuc")+""" :TuKhung (* (- now (|GetBatDau)) 30.0) :NoiDon 76.0 :NoiLan 76.0 :Tron 0.15) (|SetTuLuc 2))
      (bind cho_toi (Animation|Montage|MontageGetPosition """+AI+""" (|GetMontage)))
      (if (and (and """+BAY%"DanhTuLuc"+""" (not (|GetGiuDanh))) (and (== (|GetTuLuc) 2) (and (> cho_toi 0.55) (< cho_toi 1.5)))) """+dien("DanhTuLuc","DanhTuLuc",46,77,77,.1)+""")
      (if (and (and """+BAY%"DamTuLuc"+""" (not (|GetGiuDanh))) (and (== (|GetTuLuc) 2) (and (> cho_toi 0.55) (< cho_toi 1.5)))) """+dam("DamTuLuc",46,76,76,.1)+""")
      (if (and """+BAY%"NhayChem"+""" (and """+ROI+""" (> cho_toi 1.1))) (Animation|Montage|MontagePause """+AI+""" (|GetMontage)))
      (if (!= (|GetCho) "None")
        (if (> now (|GetChoHet)) (|SetCho "None")
         (elif (|DuocRa :Ten (|GetCho)) (|ThucHien :Ten (|GetCho)) (|SetCho "None"))))
      (if (and (and (|GetDangDien) (not """+ROI+""")) (and (> now (+ (|GetMocLan) 0.08)) (or (|GetCoHuong) (and (|GetGiuDo) (|GetCoVuKhi))))) (|ThoiDien 0.25))
      (|SetDangDo (and (and (|GetGiuDo) (|GetCoVuKhi)) (and (not """+ROI+""") (not (|GetDangDien)))))
      (bind ban (or (|GetDangDien) (or (|GetDangDo) """+ROI+""")))
      (if (and (|GetDangHaKiem) (or ban (or (|GetCoHuong) (not """+DANH_DUOC+"""))))
        (if (not (|GetDangDien)) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime 0.2 :Montage (|GetMontage)))
        (|SetDangHaKiem false))
      (if (and (|GetDangGioKhien) (or (not (|GetDangDo)) (|GetCoHuong)))
        (if (not (|GetDangDien)) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime 0.2 :Montage (|GetMontage)))
        (|SetDangGioKhien false))
      (if (and (|GetDangNgoi) (or ban (|GetChayNhanh))) (|SetDangNgoi false))
      (if (and (|GetDangDoiThe) (or ban (or (|GetCoHuong) (|GetChayNhanh))))
        (if (not (or (|GetDangDien) (|GetDangDo))) (Animation|Montage|MontageStop :self """+AI+""" :InBlendOutTime 0.2 :Montage (|GetMontage)))
        (|SetDangDoiThe false))
      (if (and (and (|GetDangDo) (not (|GetTruocDo))) (and (not (|GetSanSang)) (not (|GetCoHuong))))
        (if (|GetDangMoi) (|PhatThe """+A_("TN_GioKhien")+""" 0.1 0.15 0.0) (else (|PhatThe """+A_("GioKhienDung")+""" 0.12 0.15 0.0)))
        (|SetDangGioKhien true) (|SetLucGio now))
      (if (and (and (|GetTruocDo) (not ban)) (and (|GetDangMoi) (and (|GetCoVuKhi) (not (|GetCoHuong)))))
        (|PhatThe """+A_("TN_HaKhien")+""" 0.12 0.3 (select (< (- now (|GetLucGio)) 0.48) (- 0.6 (* (- now (|GetLucGio)) 1.25)) 0.0)) (|SetDangHaKiem true))          ; moi gio nua chung da ha thi ha tiep tu doan giua, hai chan khong phai chay ra roi chay ve
      (|SetTruocDo (|GetDangDo))
      (if (and ban (or (|GetDangDien) (not (|GetDangMoi)))) (|SetHetThu (+ now (|GetGiayGiuThe)))
       (elif (or ban (|GetCoHuong)) (|SetHetThu -1.0)
        (elif (and (and (|GetSanSang) """+DANH_DUOC+""") (and (not (|GetDangHaKiem)) (> now (|GetHetThu))))
          (if (|GetDangMoi) (if (|GetCoVuKhi) (|PhatThe """+A_("TN_VeDungTho")+""" 0.25 0.3 0.0) (else (|PhatThe """+A_("TN_TayKhong_VeDungTho")+""" 0.2 0.3 0.0))) (else (|PhatThe """+A_("VeDungTho")+""" 0.25 0.3 0.0)))
          (|SetDangHaKiem true))))
      (|SetSanSang (< now (+ (|GetHetThu) 0.3)))
      (Class|CharacterMovementComponent|SetBrakingDecelerationWalking :self """+GOI["mv"]+""" :BrakingDecelerationWalking (select (or (|GetGiuDiBo) (|GetDangNgoi)) 450.0 2000.0))
      (Class|CharacterMovementComponent|SetMaxWalkSpeed :self """+GOI["mv"]+""" :MaxWalkSpeed (select (|GetDangDo) (|GetTocDoDo) (Math|Float|Lerp (select (|GetDangNgoi) (|GetTocDoNgoi) (select (|GetChayNhanh) (|GetTocDoNhanh) (select (|GetGiuDiBo) (|GetTocDoDi) (|GetTocDoChay)))) (select (|GetChayNhanh) (|GetTocDoBacNhanh) (select (or (|GetGiuDiBo) (|GetDangNgoi)) (|GetTocDoBacDi) (|GetTocDoBacChay))) (|GetTrongBac))))
      (Class|CharacterMovementComponent|SetOrientRotationtoMovement :self """+GOI["mv"]+""" :bOrientRotationToMovement (not (|GetDangDo)))
      (Class|CharacterMovementComponent|SetUseControllerDesiredRotation :self """+GOI["mv"]+""" :bUseControllerDesiredRotation (and (|GetDangDo) (|GetCoHuong)))
      (|DoBac Giay)"""),
    ("MoiKhung",[("Giay","float")],[],"""
      (if (== (|GetTrangThaiLeo) "None") (|MoiKhungThuong Giay)
       (else (|SetCoHuong (> (Math|Vector|VectorLengthXY (Pawn|Input|GetLastMovementInputVector)) 0.1)) (|MoiKhungLeo Giay)))
      (bind hc (ABP|Cast :Object """+AI+""")
        (:then (ABP|SetCoVuKhi :self hc :CoVuKhi (|GetCoVuKhi)) (ABP|SetDangDo :self hc :DangDo (|GetDangDo)) (ABP|SetTatIK :self hc :TatIK (|GetTatIK)) (ABP|SetSanSang :self hc :SanSang (|GetSanSang)) (ABP|SetDoDoc :self hc :DoDoc (|GetDoDoc)) (ABP|SetDangMoi :self hc :DangMoi (|GetDangMoi)) (ABP|SetDangNgoi :self hc :DangNgoi (|GetDangNgoi))))"""),
    ]
DO=("Toc","Mu","Giap","Tay","Chan"); VL_AN=CHUNG+"VatLieu/M_An.M_An"          # do mac roi: moi mon mot mo hinh, di theo xuong cua nguoi; M_An: vat lieu trong suot, an phan da bi do che
SOM={"Thang_Roi":24,"Thang_LenDinh":76}          # khung som nhat duoc di tiep khi roi thang

def duong_goc(ten):
    """Duong di cua goc nhan vat trong dong tac, moi khung mot diem: X ve phia truoc, Z len cao (cm). Do lap_rap ben Blender ghi ra."""
    J=json.load(open(os.path.join(NGUON,"fbx","duong_goc.json"))); return [unreal.Vector(*p) for p in J[ten]]


def cai_thang():
    """BP_Thang: thang go leo duoc. Diem goc nam tren mat dat, ngay duoi cac thanh ngang; mui ten X chi ve phia nguoi leo. SoBac = so thanh ngang (chan, it nhat 8), cach nhau 30 cm; san tren dinh phai cao (SoBac + 1) x 30 cm."""
    p=THANG+"BP_Thang"; T=THANG
    if eal.does_asset_exist(p): return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,unreal.Actor.static_class()); sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); F=unreal.SubobjectDataBlueprintFunctionLibrary; goc=sub.k2_gather_subobject_data_for_blueprint(bp)[0]
    def them(cha,lop,ten,**k):
        h,loi=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=cha,new_class=lop,blueprint_context=bp)); sub.rename_subobject(h,unreal.Text(ten)); o=F.get_object_for_blueprint(F.get_data(h),bp)
        for a,b in k.items(): o.set_editor_property(a,b)
        return h,o
    g,_=them(goc,unreal.SceneComponent,"Goc"); quay=unreal.Rotator(0,0,90); CE=unreal.CollisionEnabled          # mat nguoi leo cua mo hinh la -Y
    for t,m in (("DoanA","SM_Thang_Doan_A"),("DoanB","SM_Thang_Doan_B"),("DoanC","SM_Thang_Doan_C")): _,o=them(g,unreal.InstancedStaticMeshComponent,t,static_mesh=unreal.load_asset(T+m),relative_rotation=quay); o.set_collision_enabled(CE.NO_COLLISION)
    for t,m in (("Chan","SM_Thang_Chan"),("Dinh","SM_Thang_Dinh")): _,o=them(g,unreal.StaticMeshComponent,t,static_mesh=unreal.load_asset(T+m),relative_rotation=quay,relative_location=unreal.Vector(0,0,15)); o.set_collision_enabled(CE.NO_COLLISION)
    _,o=them(g,unreal.BoxComponent,"ChanNguoi"); o.set_collision_profile_name("InvisibleWallDynamic"); o.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)
    _,o=them(g,unreal.TextRenderComponent,"Chu",text="E   Leo thang",world_size=11.,horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER,vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER,text_render_color=unreal.Color(214,222,235,255),visible=False)
    BT.add_variable(bp,"SoBac","int"); BT.set_variable_instance_editable(bp,"SoBac",True); BT.set_variable_category(bp,"SoBac","Thang"); BL.compile_blueprint(bp); D={}
    H=[("SoThanh",[],[("So","int")],"(return (* 2 (Math|Integer|Max(Integer) (Math|Float|Floor (/ (Math|Conversions|ToFloat(Integer) (|GetSoBac)) 2.0)) 4)))"),
       ("CaoDinh",[],[("Cao","float")],"(bind n (|SoThanh)) (return (* 30.0 (Math|Conversions|ToFloat(Integer) (+ n 1))))"),
       ("KiemTra",[("ViTri","Vector"),("Huong","Vector")],[("Kieu","int")],"""
         (bind p (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) ViTri)) (bind h (Math|Transform|InverseTransformDirection (Transformation|GetActorTransform) Huong))
         (bind dinh (|CaoDinh))
         (bind duoi (and (and (> (.x p) 15.0) (< (.x p) 135.0)) (and (< (Math|Float|Absolute(Float) (.y p)) 55.0) (and (< (Math|Float|Absolute(Float) (.z p)) 70.0) (< (.x h) -0.2)))))
         (bind tren (and (and (> (.x p) -125.0) (< (.x p) 15.0)) (and (< (Math|Float|Absolute(Float) (.y p)) 75.0) (< (Math|Float|Absolute(Float) (- (.z p) dinh)) 50.0))))
         (return (select duoi 1 (select tren 2 0)))"""),
       ("Dung",[],[],"""
         (bind so (|SoThanh)) (bind dinh (|CaoDinh)) (bind n (Math|Float|Floor (/ (Math|Conversions|ToFloat(Integer) so) 2.0)))
         (Components|InstancedStaticMesh|ClearInstances (|GetDoanA)) (Components|InstancedStaticMesh|ClearInstances (|GetDoanB)) (Components|InstancedStaticMesh|ClearInstances (|GetDoanC))
         (for i (range n)
           (bind cho (Math|Transform|MakeTransform (Math|Vector|MakeVector 0.0 0.0 (+ 15.0 (* 60.0 (Math|Conversions|ToFloat(Integer) i))))))
           (switch int (Math|Integer|%(Integer) i 3) (:0 (Components|InstancedStaticMesh|AddInstance (|GetDoanA) cho)) (:1 (Components|InstancedStaticMesh|AddInstance (|GetDoanB) cho)) (:2 (Components|InstancedStaticMesh|AddInstance (|GetDoanC) cho))))
         (Transformation|SetRelativeLocation (|GetDinh) (Math|Vector|MakeVector 0.0 0.0 (- dinh 15.0)))
         (Components|Box|SetBoxExtent (|GetChanNguoi) (Math|Vector|MakeVector 4.0 27.0 (- (/ dinh 2.0) 4.0)))
         (Transformation|SetRelativeLocation (|GetChanNguoi) (Math|Vector|MakeVector 0.0 0.0 (- (/ dinh 2.0) 4.0)))"""),
       ("MoiKhung",[],[],"""
         (bind nv (Utilities|Casting|CastToCharacter :Object (Game|GetPlayerPawn 0))
           (:then
             (bind dinh (|CaoDinh)) (bind k (|KiemTra (- (Transformation|GetActorLocation nv) (Math|Vector|MakeVector 0.0 0.0 (Components|Capsule|GetScaledCapsuleHalfHeight (Class|Character|GetCapsuleComponent nv)))) (Transformation|GetActorForwardVector nv)))
             (Rendering|SetVisibility (|GetChu) (and (> k 0) (AI|Components|NavMovement|IsMovingonGround (Class|Character|GetCharacterMovement nv))) false)
             (Transformation|SetRelativeLocation (|GetChu) (select (== k 2) (Math|Vector|MakeVector 0.0 0.0 (+ dinh 62.0)) (Math|Vector|MakeVector 8.0 0.0 205.0)))
             (Transformation|SetWorldRotation (|GetChu) (Math|Rotator|FindLookatRotation (Transformation|GetWorldLocation (|GetChu)) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))))))""")]
    for t,vao,ra,_ in H:
        TS[t]=[n for n,_ in vao]; q=D[t]=BT.add_function_graph(bp,t)
        for huong,ds in ((True,vao),(False,ra)):
            for n,k in ds: BT.add_function_param(q,n,k,huong)
    BL.compile_blueprint(bp)
    for t,vao,_,nd in H:
        try: viet(D[t],"(fn %s (%s)\n%s)"%(t," ".join(n for n,_ in vao),nd))
        except Exception as e: raise RuntimeError("HH BP_Thang ham %s: %s"%(t,str(e)[-900:]))
    eg=BL.find_event_graph(bp); e=BT.add_event(bp,"ReceiveTick"); n=tao_nut(eg,"|MoiKhung",unreal.IntPoint(700,0)); noi(e,"then",n,"execute")
    q=BT.add_function_graph(bp,"UserConstructionScript"); c=next(n for n in BT.find_nodes(q) if "Entry" in n.get_class().get_name()); n=tao_nut(q,"|Dung",unreal.IntPoint(500,0)); noi(c,"then",n,"execute")
    BL.compile_blueprint(bp); unreal.get_default_object(bp.generated_class()).set_editor_property("SoBac",12); BL.compile_blueprint(bp); eal.save_loaded_asset(bp); TS.clear(); bao("BP_Thang xong"); return bp


DUONG={"DuongLeo":None,"DuongBam":"Thang_Bam","DuongRoi":"Thang_Roi","DuongLenDinh":"Thang_LenDinh","DuongXuongDinh":"Thang_XuongDinh"}
def nhan_vat_chung(abp,thang):
    p=CHUNG+"BP_NhanVatChung"; cha=unreal.load_object(None,"/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter_C")
    if eal.does_asset_exist(p): bao("giu BP_NhanVatChung dang co"); return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,cha)
    # bon vat gan vao xuong: kiem va khien tren tay, kiem trong vo, khien sau lung
    sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); F=unreal.SubobjectDataBlueprintFunctionLibrary; H=sub.k2_gather_subobject_data_for_blueprint(bp); goc=next(h for h in H if "Mesh" in str(F.get_variable_name(F.get_data(h))))
    for t in ("KiemTay","KhienTay","KiemVo","KhienLung"):
        h,loi=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=goc,new_class=unreal.StaticMeshComponent,blueprint_context=bp)); sub.rename_subobject(h,unreal.Text(t)); o=F.get_object_for_blueprint(F.get_data(h),bp)
        o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); o.set_editor_property("generate_overlap_events",False); o.set_editor_property("can_character_step_up_on",unreal.CanBeCharacterBase.ECB_NO)
    for t in DO:
        h,loi=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=goc,new_class=unreal.SkeletalMeshComponent,blueprint_context=bp)); sub.rename_subobject(h,unreal.Text("Do"+t)); o=F.get_object_for_blueprint(F.get_data(h),bp)
        o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); o.set_editor_property("generate_overlap_events",False); o.set_editor_property("can_character_step_up_on",unreal.CanBeCharacterBase.ECB_NO); o.set_editor_property("use_bounds_from_leader_pose_component",True)
        BT.add_object_variable(bp,t,unreal.SkeletalMesh.static_class()); BT.set_variable_instance_editable(bp,t,True); BT.set_variable_category(bp,t,"Do mac")
    BT.add_variable(bp,"AnDa","name",container_type=BP_.ContainerType.ARRAY); BT.set_variable_instance_editable(bp,"AnDa",True); BT.set_variable_category(bp,"AnDa","Do mac")
    for t,k,_,hien,ghi in BIEN:
        BT.add_variable(bp,t,k)
        if hien: BT.set_variable_instance_editable(bp,t,True); BT.set_variable_category(bp,t,"Nhan vat")
    for t in ("MeshKiem","MeshKhien"): BT.add_object_variable(bp,t,unreal.StaticMesh.static_class()); BT.set_variable_instance_editable(bp,t,True); BT.set_variable_category(bp,t,"Nhan vat")
    BT.add_object_variable(bp,"Montage",unreal.AnimMontage.static_class()); BT.add_object_variable(bp,"Thang",thang.generated_class())
    for t in DUONG: BT.add_variable(bp,t,"Vector",container_type=BP_.ContainerType.ARRAY)
    BL.compile_blueprint(bp); D={}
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
    for ia,bam,nha in (("IA_Danh","BamDanh","NhaDanh"),("IA_Manh","BamManh","NhaManh"),("IA_Do","BamDo","NhaDo"),("IA_Ne","BamNe","NhaNe"),("IA_CatRut","BamCatRut",None),("IA_GatDon","BamGat",None),("IA_HucKhien","BamHuc",None),("IA_DiBo","BamDiBo","NhaDiBo"),("IA_Ngoi","BamNgoi",None)):
        n=BT.create_node(eg,"Input|EnhancedActionEvents|"+ia,unreal.IntPoint(300,y[0])); goi(bam,n,"Started")
        if nha: goi(nha,n,"Completed")
    g=BT.add_function_graph(bp,"UserConstructionScript"); c=next((n for n in BT.find_nodes(g) if "CallParent" in n.get_class().get_name()),None) or next(n for n in BT.find_nodes(g) if "Entry" in n.get_class().get_name()); n=tao_nut(g,"|LapVuKhi",unreal.IntPoint(500,0)); noi(c,"then",n,"execute"); q=tao_nut(g,"|LapDo",unreal.IntPoint(800,0)); noi(n,"then",q,"execute")
    g=BT.add_function_graph(bp,"CanJumpInternal"); viet(g,"(fn CanJump () (return (and (not "+ROI+") (or (not (|GetDangDien)) (> "+NOW+" (|GetMocLan))))))")
    BL.compile_blueprint(bp); o=unreal.get_default_object(bp.generated_class())
    for t,k,v,_,_ in BIEN:
        if v is not None: o.set_editor_property(t,v)
    for t,d in DUONG.items():
        if d: o.set_editor_property(t,duong_goc(d))
    m=o.get_editor_property("mesh"); m.set_editor_property("anim_class",abp.generated_class()); mv=o.get_editor_property("character_movement"); mv.set_editor_property("max_walk_speed",CHAY["toc"])
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("BP_NhanVatChung xong"); return bp


def nhan_vat(ten,thu_muc,chung):
    """Nhan vat cu the: chi chon mo hinh va vu khi."""
    p=thu_muc+"BP_"+ten
    if eal.does_asset_exist(p): bao("giu BP_%s dang co"%ten); return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,chung.generated_class()); BL.compile_blueprint(bp); o=unreal.get_default_object(bp.generated_class()); o.get_editor_property("mesh").set_skinned_asset_and_update(unreal.load_asset(thu_muc+"SKM_"+ten))
    cho_vu_khi(o,thu_muc,os.path.join(NGUON,"fbx","cho_deo.json"))
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("BP_%s xong"%ten); return bp


def cho_vu_khi(o,thu_muc,f):
    """Kiem, khien va cho deo chung khi tay khong."""
    o.set_editor_property("MeshKiem",unreal.load_asset(thu_muc+"SM_Kiem")); o.set_editor_property("MeshKhien",unreal.load_asset(thu_muc+"SM_Khien"))
    J=json.load(open(f)) if os.path.isfile(f) else {}
    if "khien" in J: o.set_editor_property("XuongDeoKhien",J["khien"]["xuong"])
    for b,k in (("ChoDeoKiem","kiem"),("ChoDeoKhien","khien")):
        if k in J: q=J[k]; M=unreal.Matrix(unreal.Plane(*q["truc"][0],0),unreal.Plane(*q["truc"][1],0),unreal.Plane(*q["truc"][2],0),unreal.Plane(*q["cho"],1)); o.set_editor_property(b,unreal.MathLibrary.conv_matrix_to_transform(M))


# nhan vat = nguoi mac dinh + do mac. do: mon -> mo hinh; an_da: phan da bi do che (ten vat lieu cua SKM_Nguoi); cam: co kiem khien khong
NV="/Game/NhanVat/"; NGUOI=NV+"NguoiMacDinh/"
NHAN_VAT={"NguoiMacDinh":dict(do={"Toc":NGUOI+"SKM_Toc"},an_da=[],vu_khi=None),
          "Samurai":dict(do={t:NV+"Samurai/SKM_"+t for t in ("Mu","Giap","Tay","Chan")},an_da=["MB_da_than","MB_da_canh_tay","MB_da_cang_tay","MB_da_hong","MB_da_dui","MB_da_cang_chan","MB_da_ban_chan","MB_kho"],vu_khi=NV+"Samurai/")}
def nhan_vat_do(ten,chung):
    thu_muc=NV+ten+"/"; p=thu_muc+"BP_"+ten; Q=NHAN_VAT[ten]
    if eal.does_asset_exist(p): bao("giu BP_%s dang co"%ten); return unreal.load_asset(p)
    bp=BL.create_blueprint_asset_with_parent(p,chung.generated_class()); BL.compile_blueprint(bp); o=unreal.get_default_object(bp.generated_class()); o.get_editor_property("mesh").set_skinned_asset_and_update(unreal.load_asset(NGUOI+"SKM_Nguoi"))
    for mon,mh in Q["do"].items(): o.set_editor_property(mon,unreal.load_asset(mh) or _thieu(mh))
    o.set_editor_property("AnDa",[unreal.Name(x) for x in Q["an_da"]]); o.set_editor_property("DangMoi",True); o.set_editor_property("GiayGiuThe",.35)
    if Q["vu_khi"]: cho_vu_khi(o,Q["vu_khi"],os.path.join(NGUON,"..",ten.lower(),"fbx","cho_deo.json"))
    else: o.set_editor_property("CoVuKhi",False)
    BL.compile_blueprint(bp); eal.save_loaded_asset(bp); bao("BP_%s xong"%ten); return bp


def vat_lieu_an():
    """M_An: khong ve gi ca. Gan cho phan da bi do che de khong loi qua do."""
    if eal.does_asset_exist(VL_AN): return
    m=at.create_asset("M_An",CHUNG+"VatLieu",unreal.Material,unreal.MaterialFactoryNew()); m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("used_with_skeletal_mesh",True); mel=unreal.MaterialEditingLibrary; n=mel.create_material_expression(m,unreal.MaterialExpressionConstant,-300,0); n.set_editor_property("r",0.); mel.connect_material_property(n,"",unreal.MaterialProperty.MP_OPACITY_MASK); mel.recompile_material(m); eal.save_loaded_asset(m,False)


def doi_nhan_vat(ds):
    """Phim 1 2 3: doi nhan vat ngay trong luc choi. Danh sach nam o DanhSachNhanVat trong Class Defaults cua BP_ThirdPersonGameMode."""
    m=unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"); co="DanhSachNhanVat" in BT.list_variables(m)
    if not co:
        BL.add_member_variable(m,"DanhSachNhanVat",BL.get_array_type(BL.get_class_reference_type(unreal.Pawn.static_class()))); BT.set_variable_instance_editable(m,"DanhSachNhanVat",True); BT.set_variable_category(m,"DanhSachNhanVat","Nhan vat"); BL.compile_blueprint(m)
        g=BT.add_function_graph(m,"DoiNhanVat"); BT.add_function_param(g,"So","int",True); BL.compile_blueprint(m); TS["DoiNhanVat"]=["So"]
        viet(g,"""(fn DoiNhanVat (So)
          (bind cu (Utilities|Casting|CastToCharacter :Object (Game|GetPlayerPawn 0))
            (:then
              (if (and (< So (Utilities|Array|Length (|GetDanhSachNhanVat))) (AI|Components|NavMovement|IsMovingonGround (Class|Character|GetCharacterMovement cu)))
                (bind lop (Utilities|Array|Get(acopy) (|GetDanhSachNhanVat) So))
                (if (!= (Utilities|GetClass cu) lop)
                  (bind nhin (PAWN|GetControlRotation cu)) (bind pc (Game|GetPlayerController 0))
                  (Collision|SetActorEnableCollision :self cu :bNewActorEnableCollision false)
                  (bind moi (Game|SpawnActorfromClass :Class lop :SpawnTransform (Transformation|GetActorTransform cu) :CollisionHandlingOverride "AlwaysSpawn"))
                  (Pawn|Possess :self pc :InPawn moi) (Pawn|SetControlRotation :self pc :NewRotation nhin) (Actor|DestroyActor cu))))))""")
        eg=BL.find_event_graph(m)
        for i in range(3): n=BT.create_node(eg,"Input|EnhancedActionEvents|IA_NhanVat%d"%(i+1),unreal.IntPoint(300,600+i*200)); q=tao_nut(eg,"|DoiNhanVat",unreal.IntPoint(700,600+i*200)); chan(q,"So").set_pin_value(str(i)); noi(n,"Started",q,"execute")
        TS.clear(); BL.compile_blueprint(m)
    o=unreal.get_default_object(m.generated_class()); o.set_editor_property("auto_receive_input",unreal.AutoReceiveInput.PLAYER0)
    if not co: o.set_editor_property("DanhSachNhanVat",[b.generated_class() for b in ds])
    BL.compile_blueprint(m); eal.save_loaded_asset(m,False); bao("doi nhan vat:",[c.get_name() for c in unreal.get_default_object(m.generated_class()).get_editor_property("DanhSachNhanVat")])


def dung_lam_nguoi_choi(bp):
    m=unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"); o=unreal.get_default_object(m.generated_class()); o.set_editor_property("default_pawn_class",bp.generated_class()); BL.compile_blueprint(m); eal.save_loaded_asset(m); bao("nguoi choi:",o.get_editor_property("default_pawn_class").get_name())


HERE=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(HERE,"..",".."); NGUON=os.path.join(os.environ.get("NV_NGUON") or next((os.path.join(GOC,d) for d in ("mystic-seal-blender","mystic-seal") if os.path.isdir(os.path.join(GOC,d))),""),"blender","nhan_vat","hoang_hiep")
if __name__=="__main__":
    with toolset_registry.tool_raising_exceptions():
        khong_gian_tron(); phim(); vat_lieu_an(); A=hoat_canh(); B=nhan_vat_chung(A,cai_thang()); du=eal.does_asset_exist(NGUOI+"SKM_Nguoi") or bao("chua co nguoi mac dinh: chay Scripts/do_mac.py truoc"); D={b.get_name()[3:]:b for b in [nhan_vat("HoangHiep",G,B)]+[nhan_vat_do(t,B) for t,q in NHAN_VAT.items() if du and all(map(eal.does_asset_exist,q["do"].values()))]}; dung_lam_nguoi_choi(D.get("Samurai") or D["HoangHiep"]); doi_nhan_vat([D[t] for t in ("Samurai","HoangHiep","NguoiMacDinh") if t in D]); bao("XONG")
