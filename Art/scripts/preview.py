"""Ink-and-cel preview renders. blender -b file.blend -P preview.py -- out.png  view..."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
def toon():
    for m in bpy.data.materials:
        if m.name.startswith("ink"): continue
        m.use_nodes = True; nt = m.node_tree; col = tuple(m.diffuse_color); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        gold = "old" in m.name
        out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); L(em.outputs[0], out.inputs[0])
        at = N("ShaderNodeAttribute"); at.attribute_name = "Mask"; sp = N("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        d = N("ShaderNodeBsdfDiffuse"); s = N("ShaderNodeShaderToRGB"); L(d.outputs[0], s.inputs[0])
        r = N("ShaderNodeValToRGB"); L(s.outputs[0], r.inputs[0]); r.color_ramp.interpolation = 'LINEAR'
        e = r.color_ramp.elements; sh = (.30, .27, .42, 1); md = (.70, .60, .62, 1); hi = (1.0, .93, .80, 1)
        e[0].position = .10; e[0].color = sh; e[1].position = .13; e[1].color = md
        for p, c in ((.42, md), (.46, hi)): x = e.new(p); x.color = c
        tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], nz.inputs["Vector"])
        cr = N("ShaderNodeValToRGB"); L(nz.outputs[0], cr.inputs[0]); q = cr.color_ramp.elements
        q[0].position = .35; q[0].color = tuple(c*.80 for c in col[:3])+(1,); q[1].position = .65; q[1].color = tuple(min(1, c*1.08) for c in col[:3])+(1,)
        def mul(a, b, f=1):
            x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = f; L(a, x.inputs[6]); L(b, x.inputs[7]); return x.outputs[2]
        def mix(a, c, f):
            x = N("ShaderNodeMix"); x.data_type = 'RGBA'; L(a, x.inputs[6]); x.inputs[7].default_value = c; L(f, x.inputs[0]); return x.outputs[2]
        if gold:                                                       # drawn gold: four clean bands off the reflected height, no grain
            ge = N("ShaderNodeNewGeometry"); rf = N("ShaderNodeVectorMath"); rf.operation = 'REFLECT'; ng = N("ShaderNodeVectorMath"); ng.operation = 'SCALE'; ng.inputs[3].default_value = -1; L(ge.outputs["Incoming"], ng.inputs[0]); L(ng.outputs[0], rf.inputs[0]); L(ge.outputs["Normal"], rf.inputs[1])
            sx = N("ShaderNodeSeparateXYZ"); L(rf.outputs[0], sx.inputs[0]); wn = N("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 1.6; wn.inputs["Detail"].default_value = 1; L(tc.outputs["Object"], wn.inputs["Vector"])
            wb = N("ShaderNodeMath"); wb.operation = 'MULTIPLY_ADD'; L(wn.outputs[0], wb.inputs[0]); wb.inputs[1].default_value = .22; wb.inputs[2].default_value = -.11; ad = N("ShaderNodeMath"); L(sx.outputs[2], ad.inputs[0]); L(wb.outputs[0], ad.inputs[1])
            mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; L(ad.outputs[0], mr.inputs[0]); gr = N("ShaderNodeValToRGB"); L(mr.outputs[0], gr.inputs[0]); e = gr.color_ramp.elements
            U, D, G_, Hi = (.20, .075, .02), (.48, .23, .04), (.82, .47, .09), (1.0, .80, .34)
            e[0].position = 0; e[0].color = (*D, 1); e[1].position = 1; e[1].color = (*G_, 1); w_ = .012
            for p, c0, c1 in ((.36, D, U), (.47, U, D), (.55, D, G_), (.76, G_, Hi), (.83, Hi, G_)):
                k_ = e.new(p-w_); k_.color = (*c0, 1); k_ = e.new(p+w_); k_.color = (*c1, 1)
            gc = gr.outputs[0]
            q0 = r.color_ramp.elements; q0[0].color = (.66, .50, .46, 1); q0[1].color = (.86, .74, .66, 1); q0[2].color = (.86, .74, .66, 1)
        c = mul(gc if gold else cr.outputs[0], r.outputs[0]); ao = N("ShaderNodeValToRGB"); L(sp.outputs[0], ao.inputs[0]); ao.color_ramp.elements[0].position = .25; ao.color_ramp.elements[0].color = (.55, .32, .22, 1) if gold else (.42, .36, .46, 1); ao.color_ramp.elements[1].position = .85
        c = mul(c, ao.outputs[0])
        im = N("ShaderNodeMath"); im.operation = 'MULTIPLY'; L(at.outputs["Alpha"], im.inputs[0]); im.inputs[1].default_value = .85
        c = mix(c, (.07, .045, .05, 1), im.outputs[0]); em2 = N("ShaderNodeMath"); em2.operation = 'MULTIPLY'; L(sp.outputs[1], em2.inputs[0]); em2.inputs[1].default_value = .35 if gold else .5
        c = mix(c, (1, .84, .42, 1) if gold else tuple(min(1, q*1.55+.03) for q in col[:3])+(1,), em2.outputs[0]); L(c, em.inputs[0])
def outline(ob, w):
    k = bpy.data.materials.get("ink_line") or bpy.data.materials.new("ink_line"); k.use_nodes = True; nt = k.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); g = nt.nodes.new("ShaderNodeNewGeometry"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.035, .02, .025, 1); t = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    n = len(ob.data.materials); ob.data.materials.append(k); s = ob.modifiers.new("ink", "SOLIDIFY"); s.thickness = -w; s.offset = 1; s.offset = -1; s.use_flip_normals = True; s.material_offset = n; s.use_rim = False
def stage(size=(1500, 1000), sun=(48, 0, 35), bg=(.42, .38, .46)):
    sc = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = size
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (*bg, 1)
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = .12
    l = bpy.data.lights.new("sun", 'SUN'); l.energy = 3; l.angle = .01; s = bpy.data.objects.new("sun", l); sc.collection.objects.link(s); s.rotation_euler = [math.radians(a) for a in sun]
    sc.render.film_transparent = False
def shot(path, eye, at, lens=50):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o)
    o.location = eye; o.rotation_euler = (Vector(at)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
