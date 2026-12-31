"""Shared, deterministic art direction for Vicus Bellum's pre-rendered sprites."""
import math

def surface(material, rgb, rough=0.85, metal=0.0):
    """Subtle material variation and microdetail, stable across camera directions."""
    nt = material.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    name = material.name.lower()
    organic = any(k in name for k in ("leaf", "pine", "autumn", "bark", "wood", "wool", "thatch", "hair", "pelt", "deer", "boar", "soil", "horse", "straw", "wheat"))
    stone = any(k in name for k in ("stone", "plaster", "marble", "slate", "roof"))
    skin = "skin" in name
    # Prefer broad albedo variation plus separate fine bump—not wet, plastic surfaces.
    spread = .24 if organic else (.18 if stone else .11)
    if skin: spread = .075
    if metal > .3: spread = .10
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 5.2 if organic else 7.5
    tex.inputs["Detail"].default_value = 4.0
    tex.inputs["Roughness"].default_value = .73
    coord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coord.outputs["Object"], tex.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.16
    ramp.color_ramp.elements[0].color=(*[max(.002,c*(1-spread)) for c in rgb],1)
    ramp.color_ramp.elements[1].position=.85
    ramp.color_ramp.elements[1].color=(*[min(1,c*(1+spread*.55)) for c in rgb],1)
    nt.links.new(tex.outputs["Fac"],ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"],b.inputs["Base Color"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value=38 if (stone or organic) else 65
    fine.inputs["Detail"].default_value=2.5
    nt.links.new(coord.outputs["Object"],fine.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.24 if (stone or organic) else .11
    bump.inputs["Distance"].default_value=.027 if (stone or organic) else .009
    nt.links.new(fine.outputs["Fac"],bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"],b.inputs["Normal"])

def lighting(scene, sun, background):
    # A warmer directional key and cooler sky; AgX avoids the clipped white/salmon
    # surfaces of the previous Standard workflow.
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .20
    scene.cycles.use_denoising = False # CPU Blender build may lack OpenImageDenoise
    background.inputs[0].default_value=(.62,.73,.92,1)
    background.inputs[1].default_value=.34
    sun.data.energy=2.5
    sun.data.color=(1,.90,.76)
    sun.data.angle=math.radians(15)
