from pathlib import Path
import random,math
root=Path(__file__).resolve().parent
def wheel(y,name):
    return f"""
    HingeJoint {{
      jointParameters HingeJointParameters {{ axis 0 1 0 anchor 0 {y} 0 }}
      device [ RotationalMotor {{ name "{name}" maxVelocity 30 maxTorque 0.25 }} ]
      endPoint Solid {{ name "{name}_wheel"
        translation 0 {y} 0
        rotation 1 0 0 1.570796327
        children [ Shape {{ appearance PBRAppearance {{ baseColor 0.04 0.04 0.05 }} geometry Cylinder {{ radius 0.035 height 0.014 }} }} ]
        boundingObject Cylinder {{ radius 0.035 height 0.014 }}
        physics Physics {{ density -1 mass 0.035 }}
      }}
    }}"""
import numpy as np
for N in [5,10]:
    rng=random.Random(2027);world="""#VRML_SIM R2027a utf8
WorldInfo {
 basicTimeStep 16
 randomSeed 23
 contactProperties [ ContactProperties { material1 "skid" material2 "ground" coulombFriction [ 0.001 ] } ]
}
Viewpoint { position 0 0 8 }
Background { skyColor [ 0.15 0.2 0.25 ] }
DirectionalLight { direction 0 0 -1 }
Solid { translation 0 0 -0.025 contactMaterial "ground" children [ Shape { appearance PBRAppearance { baseColor 0.6 0.64 0.68 } geometry Box { size 16 16 0.05 } } ] boundingObject Box { size 16 16 0.05 } }
"""
    for i in range(N):
        t=2*math.pi*i/N
        x=.2*rng.uniform(-9,9)-.055*math.cos(t)
        y=.2*rng.uniform(-9,9)-.055*math.sin(t)
        world+=f"""
DEF R{i} Robot {{ supervisor TRUE controller "ruedas"
 name "R{i}"
 translation {x} {y} 0.0351
 rotation 0 0 1 {t}

 children [
    Shape {{ appearance PBRAppearance {{ baseColor 0.02 0.48 0.7 }} geometry Box {{ size 0.12 0.09 0.048 }} }}
    {wheel(.057,f'left{i}')}
    {wheel(-.057,f'right{i}')}
    Solid {{ name "rear" translation -0.05 0 -0.025 contactMaterial "skid" boundingObject Sphere {{ radius 0.01 }} physics Physics {{ density -1 mass 0.002 }} }}
    Solid {{ name "front" translation 0.05 0 -0.025 contactMaterial "skid" boundingObject Sphere {{ radius 0.01 }} physics Physics {{ density -1 mass 0.002 }} }}
 ]
 boundingObject Box {{ size 0.12 0.09 0.048 }}
 physics Physics {{ density -1 mass 0.35 }}
}}
"""
    (root/'worlds'/f'ruedas{N}.wbt').write_text(world)

from PIL import Image,ImageDraw
im=Image.new('RGB',(2048,2048),'#e2e9ee');d=ImageDraw.Draw(im)
for i in range(0,2048,32):
 for line in [(i,0,i,2048),(0,i,2048,i)]:d.line(line,'#9db5c5' if i%128==0 else '#c8d6de',2 if i%128==0 else 1)
im.save(root/'worlds/grid.png')
for n in (5,10):
 p=root/f'worlds/ruedas{n}.wbt'
 a=p.read_text().replace('direction 0 0 -1','ambientIntensity 0.65 intensity 1 direction 0.25 0.4 -1').replace('baseColor 0.6 0.64 0.68','metalness 0 roughness 1 baseColorMap ImageTexture { url [ "grid.png" ] }').replace('baseColor 0.02 0.48 0.7','metalness 0 roughness 0.8 baseColor 0.01 0.32 0.59').replace('    HingeJoint {','    HingeJoint {')
 for i in range(n):
  col='1 0.36 0.025' if not i else '0.01 0.55 0.58'
  a=a.replace(f'name "R{i}"',f'name "R{i}"').replace(' children [\n    Shape { appearance PBRAppearance { metalness 0 roughness 0.8 baseColor 0.01 0.32 0.59',f''' children [
    Pose {{ translation 0.033 0 0.025 children [ Shape {{ appearance PBRAppearance {{ baseColor 1 1 1 metalness 0 }} geometry Box {{ size 0.015 0.08 0.002 }} }} ] }}
    Shape {{ appearance PBRAppearance {{ metalness 0 roughness 0.8 baseColor {col}''',1)
 p.write_text(a+'''
Robot { supervisor TRUE controller "studio" name "studio" children [
 DEF RIG Pose { translation 0 0 5 rotation 0 1 0 1.57 children [
 Camera { name "main" width 1080 height 810 fieldOfView 1 near 0.01 }
 ] }
 DEF CLOSE Pose { translation 0 0 5 rotation 0 1 0 1.57 children [
 Camera { name "detail" width 640 height 360 fieldOfView 1 near 0.01 }
 ] }
] }
''')
