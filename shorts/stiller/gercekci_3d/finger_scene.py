"""Gerçekçi 3D sahne: parmak ucuna batmış kıymık (Blender/Cycles, bpy modülü).
Kullanım: python3 finger_scene.py <çıktı.png> [genişlik yükseklik örnek]
"""
import math, sys
import bpy
from mathutils import Vector

OUT = sys.argv[1]
RW, RH, SAMPLES = (int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1080, 1920, 128)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------------------------------------------------------- yardımcılar
def nodes_of(mat):
    mat.use_nodes = True; nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return nt, nt.nodes, nt.links

def principled(nodes):
    p = nodes.new("ShaderNodeBsdfPrincipled"); out = nodes.new("ShaderNodeOutputMaterial")
    p.id_data.links.new(p.outputs[0], out.inputs[0]); return p

# ---------------------------------------------------------------- parmak (metaball -> mesh)
mb = bpy.data.metaballs.new("finger"); mb.resolution = 0.04; mb.threshold = 0.6
e = mb.elements.new(type="CAPSULE"); e.co = (0, 0, 0); e.radius = 1.0; e.size_x = 3.2
e.rotation = (0.7071, 0, 0.7071, 0)  # X ekseni -> Z ekseni
pad = mb.elements.new(type="ELLIPSOID"); pad.co = (0, -0.28, 2.45); pad.radius = 0.95
pad.size_x, pad.size_y, pad.size_z = 0.78, 0.62, 1.0
tipb = mb.elements.new(type="BALL"); tipb.co = (0, -0.05, 3.15); tipb.radius = 0.95
mbo = bpy.data.objects.new("finger_mb", mb); sc.collection.objects.link(mbo)
bpy.context.view_layer.objects.active = mbo; mbo.select_set(True)
bpy.ops.object.convert(target="MESH")
finger = bpy.context.active_object
bpy.ops.object.shade_smooth()
sub = finger.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
finger.rotation_euler = (math.radians(-22), math.radians(-24), math.radians(8))
bpy.context.view_layer.update()

# ---------------------------------------------------------------- deri materyali
skin = bpy.data.materials.new("skin"); nt, N, L = nodes_of(skin)
p = principled(N)
p.inputs["Subsurface Weight"].default_value = 1.0
p.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.22)
p.inputs["Subsurface Scale"].default_value = 0.12
p.inputs["Roughness"].default_value = 0.42
p.inputs["Specular IOR Level"].default_value = 0.45
tc = N.new("ShaderNodeTexCoord")
# parmak izi: 3B halkalar + distorsiyon
mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.05, 0.12, -1.85); mp.inputs["Scale"].default_value = (1.0, 0.6, 0.72)
L.new(tc.outputs["Object"], mp.inputs[0])
wave = N.new("ShaderNodeTexWave"); wave.wave_type = "RINGS"
wave.inputs["Scale"].default_value = 8.0; wave.inputs["Distortion"].default_value = 2.2
wave.inputs["Detail"].default_value = 2.0; wave.inputs["Detail Scale"].default_value = 1.5
L.new(mp.outputs[0], wave.inputs[0])
# gözenekler
pores = N.new("ShaderNodeTexNoise"); pores.inputs["Scale"].default_value = 220; pores.inputs["Detail"].default_value = 4
L.new(tc.outputs["Object"], pores.inputs[0])
mixh = N.new("ShaderNodeMath"); mixh.operation = "MULTIPLY_ADD"; mixh.inputs[1].default_value = 0.25
L.new(pores.outputs[0], mixh.inputs[0]); L.new(wave.outputs[0], mixh.inputs[2])
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004
L.new(mixh.outputs[0], bump.inputs["Height"]); L.new(bump.outputs[0], p.inputs["Normal"])
# renk varyasyonu + kıymık çevresinde kızarıklık (konum aşağıda ayarlanıyor)
cnoise = N.new("ShaderNodeTexNoise"); cnoise.inputs["Scale"].default_value = 6; cnoise.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], cnoise.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(cnoise.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (0.50, 0.29, 0.21, 1); ramp.color_ramp.elements[1].color = (0.66, 0.43, 0.33, 1)
dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; L.new(tc.outputs["Object"], dist.inputs[0])
red = N.new("ShaderNodeMapRange"); red.inputs["From Min"].default_value = 0.0; red.inputs["From Max"].default_value = 0.9
red.inputs["To Min"].default_value = 0.85; red.inputs["To Max"].default_value = 0.0
L.new(dist.outputs["Value"], red.inputs["Value"])
mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.inputs["B"].default_value = (0.62, 0.08, 0.06, 1)
L.new(red.outputs[0], mixc.inputs["Factor"]); L.new(ramp.outputs[0], mixc.inputs["A"])
# sırtlarda hafif koyulaşma
dark = N.new("ShaderNodeMix"); dark.data_type = "RGBA"; dark.blend_type = "MULTIPLY"; dark.inputs["Factor"].default_value = 0.12
L.new(mixc.outputs["Result"], dark.inputs["A"]); L.new(wave.outputs[0], dark.inputs["B"])
L.new(dark.outputs["Result"], p.inputs["Base Color"])
finger.data.materials.append(skin)
skin_plain = skin.copy()
for n in skin_plain.node_tree.nodes:
    if n.type == "MAP_RANGE": n.inputs["To Min"].default_value = 0.0

# ---------------------------------------------------------------- tırnak (sırt yüzeyine oturtulur)
okn, nloc, nnrm, _ = finger.ray_cast(Vector((0, 5, 2.75)), Vector((0, -1, 0)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24)
nail = bpy.context.active_object
nail.scale = (0.5, 0.035, 0.7)
nail.location = nloc - Vector(nnrm) * 0.06 + Vector((0, 0, 0.05))
nail.rotation_euler = Vector((0, 1, 0)).rotation_difference(Vector(nnrm)).to_euler()
nail.parent = finger
bpy.ops.object.shade_smooth()
nm = bpy.data.materials.new("nail"); nt2, N2, L2 = nodes_of(nm); pn = principled(N2)
pn.inputs["Base Color"].default_value = (0.80, 0.60, 0.55, 1); pn.inputs["Roughness"].default_value = 0.15
pn.inputs["Coat Weight"].default_value = 0.6; pn.inputs["Subsurface Weight"].default_value = 0.4
pn.inputs["Subsurface Radius"].default_value = (1, .5, .4); pn.inputs["Subsurface Scale"].default_value = 0.05
nail.data.materials.append(nm)

# ---------------------------------------------------------------- diğer parmaklar (arka planda)
for i, (dx, dy, dz, rz) in enumerate(((-3.4, 1.4, -0.9, 6), (-5.6, 3.2, -2.0, 12))):
    o = finger.copy(); o.data = finger.data.copy(); sc.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(skin_plain)
    o.location = (dx, dy, dz); o.rotation_euler = (math.radians(-18), math.radians(-20), math.radians(rz))

# ---------------------------------------------------------------- kamera
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.lens = 85; cam_d.sensor_width = 36
cam.location = Vector((5.2, -6.4, 1.6))
bpy.context.view_layer.update()

# kıymık giriş noktası: kameradan yastığa ışın
mw = finger.matrix_world; inv = mw.inverted()
target = mw @ Vector((0.25, -0.9, 2.3))
dirw = (target - cam.location).normalized()
ok, loc, nrm, _ = finger.ray_cast(inv @ cam.location, (inv.to_3x3() @ dirw).normalized())
assert ok, "ray_cast başarısız"
entry_w = mw @ loc; n_w = (mw.to_3x3() @ nrm).normalized()
dist.inputs[1].default_value = loc  # kızarıklık merkezi (obje uzayı)

# kamerayı giriş noktasına hedefle
look = Vector((entry_w.x + 0.25, entry_w.y, entry_w.z + 0.05))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (entry_w - cam.location).length; cam_d.dof.aperture_fstop = 0.2

# ---------------------------------------------------------------- kıymık
up_w = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
tan = (up_w - n_w * up_w.dot(n_w)).normalized()
d_in = (tan * 0.85 - n_w * 0.38).normalized()           # deriye sığ açıyla giriyor
side = n_w.cross(tan).normalized()
d_in = (d_in + side * 0.15).normalized()
out_len, in_len = 1.05, 0.6
base = entry_w - d_in * out_len + n_w * 0.0; tip = entry_w + d_in * in_len
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.07, radius2=0.012, depth=(tip - base).length)
spl = bpy.context.active_object
spl.scale = (1.0, 0.45, 1.0); bpy.ops.object.transform_apply(scale=True)
spl.location = (base + tip) / 2
spl.rotation_euler = d_in.to_track_quat("Z", "Y").to_euler()
sub0 = spl.modifiers.new("cuts", "SUBSURF"); sub0.subdivision_type = "SIMPLE"; sub0.levels = sub0.render_levels = 4
twist = spl.modifiers.new("twist", "SIMPLE_DEFORM"); twist.deform_method = "TWIST"; twist.angle = math.radians(30); twist.deform_axis = "Z"
bend = spl.modifiers.new("bend", "SIMPLE_DEFORM"); bend.deform_method = "BEND"; bend.angle = math.radians(-12); bend.deform_axis = "X"
rough = bpy.data.textures.new("splint_noise", "CLOUDS"); rough.noise_scale = 0.05
disp = spl.modifiers.new("disp", "DISPLACE"); disp.texture = rough; disp.strength = 0.012
bpy.ops.object.shade_smooth()
wm = bpy.data.materials.new("wood"); nt3, N3, L3 = nodes_of(wm); pw = principled(N3)
tc3 = N3.new("ShaderNodeTexCoord")
wv = N3.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
wv.inputs["Scale"].default_value = 45; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 3
L3.new(tc3.outputs["Object"], wv.inputs[0])
wr = N3.new("ShaderNodeValToRGB"); L3.new(wv.outputs[0], wr.inputs[0])
wr.color_ramp.elements[0].color = (0.28, 0.15, 0.06, 1); wr.color_ramp.elements[1].color = (0.62, 0.40, 0.20, 1)
L3.new(wr.outputs[0], pw.inputs["Base Color"]); pw.inputs["Roughness"].default_value = 0.75
wb = N3.new("ShaderNodeBump"); wb.inputs["Strength"].default_value = 0.6; wb.inputs["Distance"].default_value = 0.01
L3.new(wv.outputs[0], wb.inputs["Height"]); L3.new(wb.outputs[0], pw.inputs["Normal"])
spl.data.materials.append(wm)

# ---------------------------------------------------------------- arka plan + ışıklar
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 14, 0), rotation=(math.radians(90), 0, 0))
bg = bpy.context.active_object
bm = bpy.data.materials.new("bg"); nt4, N4, L4 = nodes_of(bm); pb = principled(N4)
gtc = N4.new("ShaderNodeTexCoord"); gsep = N4.new("ShaderNodeSeparateXYZ"); L4.new(gtc.outputs["Generated"], gsep.inputs[0])
gr = N4.new("ShaderNodeValToRGB"); L4.new(gsep.outputs["Y"], gr.inputs[0])
gr.color_ramp.elements[0].color = (0.05, 0.025, 0.018, 1); gr.color_ramp.elements[1].color = (0.30, 0.14, 0.08, 1)
L4.new(gr.outputs[0], pb.inputs["Base Color"]); pb.inputs["Roughness"].default_value = 1
bg.data.materials.append(bm)

def area(name, loc, energy, size, color, target=Vector((0, 0, 2.4))):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = color
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("key", (-5, -6, 6), 900, 5, (1.0, 0.88, 0.78))
area("rim", (5, 5, 5), 1400, 3, (1.0, 0.55, 0.30))
area("fill", (6, -7, -1), 160, 8, (0.75, 0.82, 1.0))
area("bgl", (0, 8, 4), 600, 10, (1.0, 0.6, 0.35), target=Vector((0, 14, 2)))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.012, 0.01, 1)

# ---------------------------------------------------------------- render
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 4
sc.render.resolution_x, sc.render.resolution_y = RW, RH; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("rendered", OUT)
