"""Background Vita3K control: launch, send keys via PostMessage, capture via PrintWindow."""
import ctypes, ctypes.wintypes as W, subprocess, time, sys, os
from PIL import Image

u32 = ctypes.windll.user32; g32 = ctypes.windll.gdi32
u32.SetProcessDPIAware()
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'vita3k', 'Vita3K.exe')
VK = {'up': 0x26, 'down': 0x28, 'left': 0x25, 'right': 0x27, 'start': 0x0D, 'select': 0xA1,
      'circle': ord('C'), 'cross': ord('X'), 'square': ord('Z'), 'triangle': ord('V'),
      'l': ord('Q'), 'r': ord('E'), 'f12': 0x7B, 'la': 0x41, 'ld': 0x44, 'lw': 0x57, 'ls': 0x53, 'rj': 0x4A, 'rl': 0x4C, 'ri': 0x49, 'rk': 0x4B}
PIDFILE = os.path.join(HERE, '..', 'emu.pid')


def find_hwnd(pid):
    res = []
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(h, l):
        p = W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u32.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, b, 256)
            res.append((('PCSG' in b.value) * 20 + ('Vita3K' in b.value) * 10 + ('Missing' in b.value) * 5, h))
        return True
    u32.EnumWindows(cb, 0)
    return max(res)[1] if res else None


def click(h, x, y):
    lp = y << 16 | x
    for m, w in ((0x200, 0), (0x201, 1), (0x202, 0)):
        u32.PostMessageW(h, m, w, lp); time.sleep(.25)


def _env():
    e = dict(os.environ, SDL_AUDIO_DRIVER='dummy')
    if os.environ.get('V3K_ICD'):  # software Vulkan fallback (e.g. Chrome's SwiftShader) when the GPU surface fails
        e.update(VK_ICD_FILENAMES=os.environ['V3K_ICD'], VK_DRIVER_FILES=os.environ['V3K_ICD'], VK_LOADER_LAYERS_DISABLE='~implicit~')
    return e


def launch(title='PCSG00040'):
    p = subprocess.Popen([EXE, '-r', title], cwd=os.path.dirname(EXE),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=0x00000008, env=_env())  # DETACHED
    open(PIDFILE, 'w').write(str(p.pid))
    for _ in range(60):
        time.sleep(1)
        h = find_hwnd(p.pid)
        if not h: continue
        b = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, b, 256)
        if 'Missing' in b.value:
            click(h, 116, 193); continue
        if True:
            pass
            return p.pid
    return p.pid


def hwnd():
    return find_hwnd(int(open(PIDFILE).read()))


def frame_ms(h):
    import re
    b = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, b, 256)
    m = re.search(r'\((\d+) ms\)', b.value); return int(m[1]) if m else 33


def key(name, hold=0.12, n=1, gap=0.35):
    h = hwnd(); vk = VK[name]
    f = min(frame_ms(h), 1500) / 1000
    if name != 'f12' and hold < 3: hold = max(f * 2.2, .16) if name not in ('l', 'r', 'select') else max(f * 3, .3); gap = max(gap, f * 2)
    sc = u32.MapVirtualKeyW(vk, 0)
    ext = 1 << 24 if vk in (0x25, 0x26, 0x27, 0x28) else 0
    for _ in range(n):
        u32.PostMessageW(h, 0x0100, vk, 1 | (sc << 16) | ext)
        time.sleep(hold)
        u32.PostMessageW(h, 0x0101, vk, 1 | (sc << 16) | ext | (3 << 30))
        time.sleep(gap)


def shot(path):
    import glob
    sd = os.path.join(HERE, 'vita3k', 'screenshots')
    g = lambda: set(glob.glob(os.path.join(sd, '**', '*.*'), recursive=True))
    before = g(); key('f12', hold=float(os.environ.get('F12HOLD','0.12')), gap=0)
    new = []
    for _ in range(int(os.environ.get('SHOTWAIT','30'))):
        time.sleep(0.2); new = sorted(g() - before)
        if new: break
    if not new: return shot_pw(path)
    time.sleep(0.3)
    for _ in range(20):
        try: im = Image.open(new[-1]).convert('RGB'); im.save(path); os.remove(new[-1]); return im
        except OSError: time.sleep(.3)


def shot_pw(path):
    h = hwnd(); r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    w, ht = r.right, r.bottom
    hdc = u32.GetDC(h); mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, ht); g32.SelectObject(mdc, bmp)
    u32.PrintWindow(h, mdc, 3)
    buf = ctypes.create_string_buffer(w * ht * 4)
    bi = (ctypes.c_uint32 * 10)(40, w, (-ht) & 0xffffffff, 1 | (32 << 16), 0, 0, 0, 0, 0, 0)
    g32.GetDIBits(mdc, bmp, 0, ht, buf, bi, 0)
    im = Image.frombuffer('RGBA', (w, ht), buf, 'raw', 'BGRA', 0, 1).convert('RGB')
    im.save(path)
    g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
    return im


def kill():
    try:
        pid = int(open(PIDFILE).read())
        subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True)
        os.remove(PIDFILE)
    except Exception as e:
        print(e)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'launch': print(launch())
    elif cmd == 'kill': kill()
    elif cmd == 'shot': shot(sys.argv[2])
    elif cmd == 'key':
        for k in sys.argv[2:]:
            if k.startswith('w'): time.sleep(float(k[1:]))
            elif '*' in k: a, b = k.split('*'); key(a, n=int(b))
            else: key(k)
    elif cmd == 'text':     # 시스템 글자 입력창: 지우고 입력
        h = hwnd()
        for _ in range(16): u32.PostMessageW(h, 0x100, 8, 0x0e0001); time.sleep(.12); u32.PostMessageW(h, 0x101, 8, 0xc00e0001); time.sleep(.08)
        for c in sys.argv[2]: u32.PostMessageW(h, 0x102, ord(c), 1); time.sleep(.2)
    elif cmd == 'click':
        click(hwnd(), int(sys.argv[2]), int(sys.argv[3]))
