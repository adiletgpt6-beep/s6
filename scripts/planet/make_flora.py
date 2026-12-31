"""python make_flora.py — все растения одним файлом: public/deep/flora.bin."""
import sys
from bl import *
from pack import *
import flora

reset(32)
kinds = list(flora.MAKE)
out = Pack()
for k in kinds:
    v, f, n, c, w, hint = flora.full(k)
    ao, = vertex_ao([(v, f)], True, 40, 1.2)
    ao = np.where(hint >= 0, hint, np.clip(0.18 + 0.95 * ao, 0, 1))
    out.mesh(k, v, f, n=(np.concatenate([n8(yup(n)), np.full((len(v), 1), 190)], 1), "u8"), c=(np.concatenate([srgb8(c), u8(w)[:, None]], 1), "u8"), m=(np.concatenate([np.tile([0, 40, 0], (len(v), 1)), u8(ao)[:, None]], 1), "u8"))
out.write("/home/user/s6/public/deep/flora.bin")
