# MechaCore • MC-01

![Assembly](assembly.png)

A parametric gravity roller module concept. Eight hollow rollers sit on independent axles supported by two bored rails. The nominal roller-to-roller gap is 15 mm. A pair of plain bushings is shown in each tube.

Open assembly.glb in a glTF viewer. The scene uses numerical millimetres. Each unique part in parts/ is an STL in millimetres. The bill of materials reports mesh volumes. The illustrated PDF summarizes nominal dimensions.

Run `python -m pip install -r requirements.txt` and `python build.py` from this folder. Change N, pitch and width in the generator. The script checks closed volumes and performs boolean intersection checks on pairs with overlapping bounding boxes.

Concept only. The bushing and axle clearances are illustrative. Positive retention, frame ties, bearing selection, loads, guarding and manufacturing tolerances have not been engineered. The model is not approved for fabrication.
