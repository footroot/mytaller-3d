
import bpy
import math
from mathutils import Vector

# ==========================================
# MYTALLER - FIRST RIBBON PROTOTYPE
# ==========================================

# Clear the scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ------------------------------------------
# MATERIALS
# ------------------------------------------

def create_material(name, color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness

    return mat


graphite = create_material(
    "Mytaller - Graphite", # name
    (0.045, 0.055, 0.07), #color rgb
    0.85, # metallic
    0.24 # Roughtness
)

orange = create_material(
    "Mytaller - Orange",
    (1.0, 0.22, 0.015),
    0.65,
    0.22
)

# ------------------------------------------
# RIBBON PATH
# ------------------------------------------

segments = [
    (
        (-2.2, 0, -0.55),
        (-2.0, 0, 0.05),
        (-1.55, 0, 1.25),
        (-1.2, 0, 1.25)
    ),
    (
        (-1.2, 0, 1.25),
        (-0.85, 0, 1.25),
        (-0.35, 0, -0.55),
        (0, 0, -0.55)
    ),
    (
        (0, 0, -0.55),
        (0.35, 0, -0.55),
        (0.85, 0, 1.25),
        (1.2, 0, 1.25)
    ),
    (
        (1.2, 0, 1.25),
        (1.55, 0, 1.25),
        (2.0, 0, 0.05),
        (2.2, 0, -0.55)
    )
]

# ------------------------------------------
# GENERATE RIBBON GEOMETRY
# ------------------------------------------

vertices = []
faces = []

steps = 30
width = 0.42

for segment_index, segment in enumerate(segments):

    p0, p1, p2, p3 = [Vector(p) for p in segment]

    for i in range(steps + 1):

        if segment_index > 0 and i == 0:
            continue

        t = i / steps
        u = 1 - t

        # Cubic Bezier position
        point = (
            u**3 * p0
            + 3 * u**2 * t * p1
            + 3 * u * t**2 * p2
            + t**3 * p3
        )

        # Bezier tangent
        tangent = (
            3 * u**2 * (p1 - p0)
            + 6 * u * t * (p2 - p1)
            + 3 * t**2 * (p3 - p2)
        ).normalized()

        # Ribbon width direction
        side = tangent.cross(Vector((0, 1, 0))).normalized()

        # Add a slight depth variation
        point.y += 0.12 * math.sin(
            (segment_index + t) * math.pi
        )

        left = point + side * width / 2
        right = point - side * width / 2

        vertices.extend([left, right])

# Connect the ribbon vertices
for i in range(len(vertices) // 2 - 1):

    a = i * 2

    faces.append((
        a,
        a + 1,
        a + 3,
        a + 2
    ))

# Create mesh
mesh = bpy.data.meshes.new("Mytaller Ribbon Mesh")
mesh.from_pydata(vertices, [], faces)
mesh.update()

ribbon = bpy.data.objects.new(
    "MYTALLER - Ribbon",
    mesh
)

bpy.context.collection.objects.link(ribbon)

# ------------------------------------------
# APPLY MATERIALS
# ------------------------------------------

ribbon.data.materials.append(graphite)
ribbon.data.materials.append(orange)

# ------------------------------------------
# SOLIDIFY: GIVE THE RIBBON THICKNESS
# ------------------------------------------

solidify = ribbon.modifiers.new(
    "Ribbon Thickness",
    "SOLIDIFY"
)

solidify.thickness = 0.12
solidify.offset = 0
solidify.material_offset = 1
solidify.material_offset_rim = 1

# ------------------------------------------
# BEVEL: SOFTEN THE EDGES
# ------------------------------------------

bevel = ribbon.modifiers.new(
    "Soft Edges",
    "BEVEL"
)

bevel.width = 0.045
bevel.segments = 4

# Smooth shading
for polygon in ribbon.data.polygons:
    polygon.use_smooth = True

# ------------------------------------------
# FINISH
# ------------------------------------------

bpy.context.view_layer.objects.active = ribbon
ribbon.select_set(True)

print("================================")
print("MYTALLER RIBBON CREATED!")
print("Vertices:", len(vertices))
print("Faces:", len(faces))
print("================================")
