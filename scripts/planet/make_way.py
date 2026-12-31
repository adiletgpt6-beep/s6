"""Дорога для сайта: сдвиг, высота и поворот на каждом метре — src/deep/way.json."""
import json
import land
from kit import *

s = np.arange(0, 403)
x, z = land.X(s), land.Z(s)
json.dump({"x": x.round(3).tolist(), "z": z.round(3).tolist()}, open("/home/user/s6/src/deep/way.json", "w"), separators=(",", ":"))
