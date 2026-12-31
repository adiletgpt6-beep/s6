"""python look_car.py out.jpg [какой ракурс …]: быстрый взгляд на машину."""
import sys
from kit import *
from bl import *
import car

out, *which = sys.argv[1:]
VIEWS = {"pair": ((0.9, 2.5, 1.75), (0, -0.4, 1.17), 26), "front": ((2.7, 5.6, 2.0), (0, 0.2, 0.62), 32), "face": ((0.0, 6.6, 1.7), (0, 0, 0.62), 28), "back": ((-2.0, -6.0, 2.5), (0, -0.4, 0.66), 32), "chase": ((0.4, -7.0, 2.9), (0, 0, 0.75), 28), "side": ((7.6, 0.3, 1.1), (0, 0, 0.6), 30), "top": ((0.6, 2.6, 5.4), (0, 0, 0.5), 38), "near": ((1.5, 3.3, 1.35), (0.2, 0.8, 0.75), 38)}
reset(28)
b, bvh, whole = car.body()
car.chrome_parts(bvh)
for x, y in ((car.TRACK, car.FRONT), (-car.TRACK, car.FRONT), (car.TRACK, car.REAR), (-car.TRACK, car.REAR)):
    for o in car.wheel():
        o.matrix_world = Matrix(place(x, y, car.R, 0 if x > 0 else math.pi).tolist())
if hasattr(car, "extras"):
    car.extras(bvh)
obj("floor", (np.array([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0.0)]), np.array([(0, 1, 2, 3)])), mat("floor", "#d8c7a4", 0.9), False)
sky((0.30, 0.5, 1.0), (1.0, 0.9, 0.8), (0.32, 0.27, 0.18), 1.0)
sun(-48, 40, 4.2)
for k, name in enumerate(which or ["front", "back"]):
    camera(*VIEWS[name])
    save(render(620, 430), out.replace(".jpg", f"-{name}.jpg"))
print("вершин кузова", len(b.data.vertices))
