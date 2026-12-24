"""Helm-Effekt: ein Koerper (z.B. Froschkopf) verdeckt immer den, der darin steckt, statt sich mit ihm zu durchdringen.
Eine Szene meldet das mit  u.vorne = lambda T: (vorne, dahinter)  oder None."""
import os, bpy, cv2, numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
def alle(o): return [o]+list(o.children_recursive)
def davor(vorne, dahinter, p, rand=.05):
    S = bpy.context.scene; R = S.render; Y = S.cycles; cam = S.camera; W, H = R.resolution_x, R.resolution_y
    bpy.context.view_layer.update(); hin = [o for o in alle(dahinter) if o.type == 'MESH' and not o.hide_render]; vor = set(alle(vorne))
    q = [world_to_camera_view(S, cam, o.matrix_world@V(c)) for o in hin for c in o.bound_box]
    x0, x1, y0, y1 = max(0, min(a.x for a in q)-rand), min(1, max(a.x for a in q)+rand), max(0, min(a.y for a in q)-rand), min(1, max(a.y for a in q)+rand)
    alt = R.filepath, R.image_settings.file_format, R.image_settings.color_mode, Y.samples, Y.use_denoising, Y.max_bounces, Y.use_adaptive_sampling
    R.use_border = True; R.use_crop_to_border = False; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0, x1, y0, y1
    for o in hin: o.hide_render = True
    R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGB'; R.filepath = p+'.b.png'; bpy.ops.render.render(write_still=True)
    hold = [o for o in S.objects if o not in vor and not o.is_holdout]
    for o in hold: o.is_holdout = True
    R.film_transparent = True; R.image_settings.color_mode = 'RGBA'; Y.samples = 24; Y.use_denoising = False; Y.max_bounces = 0; Y.use_adaptive_sampling = False; R.filepath = p+'.m.png'; bpy.ops.render.render(write_still=True)
    for o in hold: o.is_holdout = False
    for o in hin: o.hide_render = False
    R.film_transparent = False; R.use_border = False
    R.filepath, R.image_settings.file_format, R.image_settings.color_mode, Y.samples, Y.use_denoising, Y.max_bounces, Y.use_adaptive_sampling = alt
    A = cv2.imread(p).astype('float32'); B = cv2.imread(p+'.b.png').astype('float32'); M = cv2.imread(p+'.m.png', cv2.IMREAD_UNCHANGED)[..., 3].astype('float32')/255
    X0, X1, Y0, Y1 = x0*W, x1*W, (1-y1)*H, (1-y0)*H; f = rand*W*.7; xx, yy = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5)
    e = lambda d, frei: np.ones_like(d) if frei else np.clip((d-2)/f, 0, 1)   # am Bildrand nicht ausblenden
    g = np.minimum.reduce([e(xx-X0, X0 <= 0), e(X1-xx, X1 >= W), e(yy-Y0, Y0 <= 0), e(Y1-yy, Y1 >= H)]); g = g*g*(3-2*g)
    o = A+(B-A)*(M*g)[..., None]; cv2.imwrite(p, np.clip(o+.5, 0, 255).astype('uint8'), [cv2.IMWRITE_JPEG_QUALITY, 98, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    os.remove(p+'.b.png'); os.remove(p+'.m.png')
