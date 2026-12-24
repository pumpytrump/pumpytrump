"""python render.py <shot> still <out.png> [frac] | python render.py <shot> anim <outdir> <fps>"""
import sys, time, os, shutil; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from importlib import import_module; globals().update(vars(import_module('shots'+os.environ.get('FOLGE', '').replace('1', ''))))
name, mode, out = sys.argv[1:4]; arg = float(sys.argv[4]) if len(sys.argv) > 4 else .6
reset(); a, b = span(name); up = globals()[name](a, b); S = bpy.context.scene; R = S.render
R.engine = 'CYCLES'; Y = S.cycles; Y.device = 'CPU'; Y.samples = int(os.environ.get('SPP', 10)); Y.use_denoising = True; Y.denoiser = 'OPENIMAGEDENOISE'; Y.max_bounces = 3; Y.diffuse_bounces = 2; Y.glossy_bounces = 2; Y.transparent_max_bounces = 6; Y.use_adaptive_sampling = True; Y.caustics_reflective = Y.caustics_refractive = False; Y.sample_clamp_indirect = 4
Y.denoising_prefilter = 'FAST'; Y.use_light_tree = False
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
R.use_persistent_data = True; R.threads_mode = 'FIXED'; R.threads = int(os.environ.get('THR', 4)); sc = float(os.environ.get('RES', 540))/540
R.resolution_x = int((300 if name.startswith('split') else 540)*sc); R.resolution_y = int(960*sc); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .25
R.image_settings.file_format = 'PNG' if mode == 'still' else 'JPEG'; R.image_settings.quality = 96
def shoot(T, p):
    up(T); R.filepath = p; q = os.environ.get('BASIS'); q = q and f'{q}/{round(T*30):05d}.jpg'   # BASIS=ordner: fertige Bilder als Grundlage, nur Helm-Effekt neu
    if q and os.path.exists(q): shutil.copy(q, p)
    else: bpy.ops.render.render(write_still=True)
    v = getattr(up, 'vorne', None); v = v and v(T)
    if v: from vorne import davor; davor(*v, p)
if mode == 'still': t = time.time(); shoot(a+(b-a)*arg, out); print('STILL', name, round(time.time()-t, 1), flush=True)
else:
    fps = int(arg); os.makedirs(out, exist_ok=True); i0, i1 = round(a*fps), round(b*fps)
    fr = list(range(i0, i1)); w = os.environ.get('BILDER'); w = w and [tuple(map(int, x.split('-'))) for x in w.split(',')]; fr = [i for i in fr if any(x[0] <= i <= x[-1] for x in w)] if w else fr   # BILDER=349-366,414-417
    fr = fr[::-1] if os.environ.get('REV') else fr; pk, pn = map(int, os.environ.get('PART', '0/1').split('/'))  # PART=1/3: jedes 3. Bild, REV=1: von hinten
    for i in fr[pk::pn]:
        p = f'{out}/{i:05d}.jpg'
        q = f'{p[:-4]}.{os.getpid()}.part.jpg'
        if not os.path.exists(p): shoot(i/fps, q); os.replace(q, p)
    print('DONE', name, i1-i0, flush=True)
