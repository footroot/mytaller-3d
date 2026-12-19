
import bpy

print("================================")
print("MYTALLER 3D WORKSHOP")
print("Blender version:", bpy.app.version_string)
print("Scene:", bpy.context.scene.name)
print("================================")

# Create an orange cube
bpy.ops.mesh.primitive_cube_add(
    size=2,
    location=(0, 0, 0)
)

cube = bpy.context.object
cube.name = "mytaller_test_cube"

print("Test cube created successfully!")
