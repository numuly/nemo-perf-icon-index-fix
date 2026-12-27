import os, sys, time, threading, json, subprocess
import pyatspi

"""
AT-SPI A/B capture for Nemo icon-view.

Usage:
  python3 perf/a11y_ab.py OUT.json

Environment (defaults match the original test machine):
  A11Y_WORKDIR      directory observed by the main Nemo window (default: /tmp/opencode/a11y-ab)
  A11Y_LARGE_DIR    directory for the 1k-child check (default: /tmp/opencode/a11y-1k)
  A11Y_LARGE_CMD    optional shell command to launch Nemo for A11Y_LARGE_DIR
                    (default: launches /usr/bin/nemo <A11Y_LARGE_DIR> with current env)
  NEMO_BIN          nemo binary (default: /usr/bin/nemo)
  DISPLAY           X11 display (default: :0)
  XDG_RUNTIME_DIR   runtime dir (default: /run/user/<uid>)
  DBUS_SESSION_BUS_ADDRESS  session bus (default: current env)

Menu labels (override for non-Chinese locales):
  A11Y_MENU_RELOAD  default: 重新加载(R)
  A11Y_MENU_BY_TYPE default: 按类型(T)
  A11Y_MENU_BY_NAME default: 按名称(N)
  A11Y_LABEL_ICON_VIEW default: 图标视图
  A11Y_LABEL_TMP    default: tmp
"""

OUT = sys.argv[1]
D = os.environ.get('A11Y_WORKDIR', '/tmp/opencode/a11y-ab')
LARGE_DIR = os.environ.get('A11Y_LARGE_DIR', '/tmp/opencode/a11y-1k')
NEMO_BIN = os.environ.get('NEMO_BIN', '/usr/bin/nemo')
DISPLAY = os.environ.get('DISPLAY', ':0')
XDG_RUNTIME_DIR = os.environ.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}')
DBUS_SESSION_BUS_ADDRESS = os.environ.get('DBUS_SESSION_BUS_ADDRESS', f'unix:path={XDG_RUNTIME_DIR}/bus')

LABEL_ICON_VIEW = os.environ.get('A11Y_LABEL_ICON_VIEW', '图标视图')
MENU_RELOAD = os.environ.get('A11Y_MENU_RELOAD', '重新加载(R)')
MENU_BY_TYPE = os.environ.get('A11Y_MENU_BY_TYPE', '按类型(T)')
MENU_BY_NAME = os.environ.get('A11Y_MENU_BY_NAME', '按名称(N)')
LABEL_TMP = os.environ.get('A11Y_LABEL_TMP', 'tmp')
LABEL_WORKDIR = os.environ.get('A11Y_LABEL_WORKDIR', os.path.basename(D.rstrip('/')))

child_env = os.environ.copy()
child_env.setdefault('DISPLAY', DISPLAY)
child_env.setdefault('XDG_RUNTIME_DIR', XDG_RUNTIME_DIR)
child_env.setdefault('DBUS_SESSION_BUS_ADDRESS', DBUS_SESSION_BUS_ADDRESS)

reg = pyatspi.Registry
EV = []
lock = threading.Lock()
def cb(e):
    try:
        c = e.any_data
        nm = c.name if c is not None else '?'
        ro = c.getRoleName() if c is not None else '?'
    except Exception: nm, ro = '?', '?'
    with lock: EV.append((e.type.split(':')[-1], e.detail1, nm, ro))
reg.registerEventListener(cb, 'object:children-changed')
threading.Thread(target=lambda: reg.start(), daemon=True).start()
time.sleep(1.5)

def find(o, pred, d=0, maxd=15):
    res=[]
    try:
        if pred(o): res.append(o)
        if d < maxd:
            for i in range(o.childCount):
                c=o.getChildAtIndex(i)
                if c: res.extend(find(c,pred,d+1,maxd))
    except Exception: pass
    return res

def app():
    d=reg.getDesktop(0)
    for i in range(d.childCount):
        a=d.getChildAtIndex(i)
        if a and (a.name or '')=='nemo': return a
    return None

def pane():
    for _ in range(20):
        a=app()
        if a:
            v=find(a, lambda o: o.getRoleName()=='layered pane' and o.name==LABEL_ICON_VIEW)
            if v: return v[0]
        time.sleep(0.3)
    raise RuntimeError('no icon view')

def act(name, role=None):
    a=app()
    items=find(a, lambda o: (o.name or '')==name and (role is None or o.getRoleName()==role))
    if not items: raise RuntimeError('action not found '+name)
    items[0].queryAction().doAction(0)

def drain():
    with lock:
        e=list(EV); EV.clear()
    return e

def snap(p, check_indices=True):
    names=[]; bad=[]
    try: cnt=p.childCount
    except Exception as e: return {'count': -1, 'error': str(e), 'names': names, 'bad_indices': bad}
    for i in range(cnt):
        try:
            c=p.getChildAtIndex(i)
            if c is None: names.append('<null>'); bad.append(i); continue
            names.append(c.name if c.name else '')
            if check_indices and c.getIndexInParent()!=i: bad.append(i)
        except Exception as e:
            names.append('<err>'); bad.append(i)
    return {'count': cnt, 'names': names, 'bad_indices': bad}

result = {'version': subprocess.check_output([NEMO_BIN,'--version'], text=True).strip(), 'steps': {}}
p = pane()
def step(label, sleep_t=1.6, check_indices=True):
    time.sleep(sleep_t)
    result['steps'][label] = {'events': drain(), 'snap': snap(p, check_indices), 'files': sorted(os.listdir(D))}

step('initial', 0.2)
open(f'{D}/new_a.txt','w').write('a'); step('single_add')
os.remove(f'{D}/new_a.txt'); step('single_del')
for i in range(1,6): open(f'{D}/burst_{i}.txt','w').write(str(i))
step('burst_add')
for i in range(1,4): os.remove(f'{D}/burst_{i}.txt')
for i in range(6,9): open(f'{D}/burst_{i}.txt','w').write(str(i))
step('burst_mixed')
act(MENU_RELOAD,'menu item'); step('reload', 2.2)
act(MENU_BY_TYPE,'check menu item'); step('sort_type', 1.8)
act(MENU_BY_NAME,'check menu item'); step('sort_name', 1.8)
# navigate: click path bar parent, then workdir
act(LABEL_TMP,'toggle button'); time.sleep(1.5)
result['steps']['nav_parent'] = {'events': drain(), 'title': None}
act(LABEL_WORKDIR,'toggle button'); step('nav_return', 1.8)

# large dir check (1000 files) in separate window
large_cmd = os.environ.get('A11Y_LARGE_CMD')
if large_cmd:
    subprocess.Popen(large_cmd, shell=True, env=child_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
else:
    subprocess.Popen([NEMO_BIN, LARGE_DIR], env=child_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
time.sleep(4)
p1k = find(app(), lambda o: o.getRoleName()=='layered pane' and o.name==LABEL_ICON_VIEW)[0]
s = snap(p1k, check_indices=False)
big_names = [n for n in s['names'] if n]
big_bad=[]
for i in [0,1,2,499,500,997,998,999]:
    if i < p1k.childCount:
        c=p1k.getChildAtIndex(i)
        if c.getIndexInParent()!=i: big_bad.append(i)
result['large_1k'] = {'expected': 1000, 'count': p1k.childCount, 'unique_names': len(set(big_names)), 'bad_index_checks': big_bad, 'first3': big_names[:3], 'last3': big_names[-3:]}

open(OUT,'w').write(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True))
print('WROTE', OUT, 'large_1k=', result['large_1k'], flush=True)
