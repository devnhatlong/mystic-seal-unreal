# Ham dung chung: doi toa do, doi don vi den tu Blender sang Unreal
import unreal, json, math, os
W=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/du_lieu/"
L=lambda s: unreal.log_warning("MS "+str(s))
P=lambda v: unreal.Vector(v[0]*100,-v[1]*100,v[2]*100)          # Blender m (x,y,z) -> Unreal cm (x,-y,z)
D=lambda v: unreal.Vector(v[0],-v[1],v[2])
def rot(d,up=None):
    x=D(d); return unreal.MathLibrary.make_rot_from_xz(x,D(up)) if up else unreal.MathLibrary.make_rot_from_x(x)
scene=lambda: json.load(open(W+"scene.json"))
def lin(c): return unreal.LinearColor(c[0],c[1],c[2],1)
les=lambda: unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas=lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# the danh dau vat do nhap_map.py dat; ban nhan ban chep ca the nhung khac ten doi tuong nen khong khop
cua_map=lambda a: "MS_MAP:"+a.get_name() in [str(t) for t in a.get_editor_property("tags")]
def danh_dau(a): a.set_editor_property("tags",[unreal.Name("MS_MAP:"+a.get_name())])
