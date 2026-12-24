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

