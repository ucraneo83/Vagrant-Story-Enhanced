"""Options > Look: each look and quality sets exactly its values, both ways, and a change on another page makes it "own mix".
usage: pc_look.py PORT [vulkan] [FOLDER]   with FOLDER: writes the settings files of the remastered look for new installations"""
import sys, pathlib, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
vk = 'vulkan' in sys.argv[2:]; g = P.start(f'look{sys.argv[1]}', port=int(sys.argv[1]), fast=True, wait=170, env={'ROOD_RENDERER': 'vulkan' if vk else 'null', 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} if vk else {'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); bad = 0
def lua(code):
    r = g.lua(code, plugin='enhanced.look')
    if not r.get('ok'): raise RuntimeError(r.get('output') or r)
    return r['results'][0] if r['results'] else None
L = "plugin:enhanced.look/"
READ = "local M = {} for _, k in ipairs{%s} do M[#M+1] = k .. '=' .. tostring(rood.settings.get(k)) end return table.concat(M, ' ')"
ORDER = ["lighting_preset", "gi_method", "haze", "ao", "view_aspect", "internal_resolution", "aa", "msaa", "ssaa", "perspective_textures", "subpixel", "smooth_textures", "interpolate", "dust", "ui_menus", "ui_text", "ui_upscale", "ui_lines", "ui_bubbles", "ui_subpixel", "hud_figure", "button_prompts", "enh_soft_light", "emissive", "enh_small_light"]
def state(): return dict(x.split('=', 1) for x in lua(READ % ', '.join(f'"{k}"' for k in ORDER + [L + 'look', L + 'quality'])).split())
def put(k, v): lua(f'rood.settings.set("{k}", {json.dumps(v)})'); g.run(6)
try:
    g.wait_title(timeout=170); g.pause(); wrong = [l for l in P.log_tail(g, 99999).splitlines() if l.startswith('[lua]') and ' error: ' in l]; bad += len(wrong); print('plugins that fail:', wrong or 'none', 'WRONG' if wrong else ''); print('plugins', [(p['id'], p.get('state')) for p in g.call('lua', action='plugins').get('plugins', []) if p.get('state') not in (None, 'disabled') and p['id'].startswith(('enhanced', 'rood.classic', 'rood.options', 'rood.hud'))]); start = state(); print('start', start)
    seen = {}
    for look, q in (('original', None), ('remastered', 'low'), ('remastered', 'handheld'), ('remastered', 'balanced'), ('remastered', 'fine'), ('remastered', 'high'), ('original', None), ('remastered', 'balanced')):
        lua(f'return rood.settings.get("{L}look")')
        try:
            if q: put(L + 'quality', q)
            put(L + 'look', look)
        except RuntimeError as x: print('cannot set', x); raise
        s = state(); key = (look, q); s.pop(L + 'quality') if not q else None; print(look, q, {k: v for k, v in s.items() if k not in (L + 'look', L + 'quality')}, '->', s[L + 'look'])
        if key in seen and seen[key] != s: bad += 1; print('DIFFERENT the second time', {k: (seen[key][k], s[k]) for k in s if s[k] != seen[key][k]})
        seen.setdefault(key, s); bad += s[L + 'look'] != look
    if len(sys.argv) > 3 and vk:
        for q in ('handheld', 'balanced'):
            put(L + 'look', 'original'); put(L + 'quality', q); put(L + 'look', 'remastered'); (g.out / 'settings.cfg').unlink(missing_ok=True); g.call('settings', action='save'); (pathlib.Path(sys.argv[3]) / f'{q}.cfg').write_text((g.out / 'settings.cfg').read_text(), newline='\n')
    put('ui_lines', 'legacy') if vk else put('view_aspect', '16_9'); s = state(); print('after a change on another page:', s[L + 'look']); bad += s[L + 'look'] != 'own_mix'
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: print('STOPPED', type(x).__name__, x); print(P.log_tail(g, 900))
P.finish(g)
