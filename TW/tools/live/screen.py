"""Live-test helpers for the TW window (copy of the KW edition's helper, window match changed): screenshot, click, key.

    python tools/live/screen.py shot <out.png> [x y w h]
    python tools/live/screen.py click <x> <y>          (game-client coordinates, as in the screenshots)
    python tools/live/screen.py key <vk>               (virtual-key code, decimal)
    python tools/live/screen.py window                 (print the game window rectangle)
"""
import ctypes, sys, time
from ctypes import wintypes
u = ctypes.windll.user32
ctypes.windll.shcore.SetProcessDpiAwareness(2) if hasattr(ctypes.windll, 'shcore') else None


def _exe(pid):
    k = ctypes.windll.kernel32; hp = k.OpenProcess(0x1000, False, pid); b = ctypes.create_unicode_buffer(512); n = wintypes.DWORD(512)
    k.QueryFullProcessImageNameW(hp, 0, b, ctypes.byref(n)); k.CloseHandle(hp); return b.value


def window():
    found = []
    def cb(h, _):
        n = ctypes.create_unicode_buffer(256); u.GetWindowTextW(h, n, 256)
        pid = wintypes.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if u.IsWindowVisible(h) and 'Command' in n.value and _exe(pid.value).lower().endswith('cnc3game.dat'):
            r = wintypes.RECT(); u.GetWindowRect(h, ctypes.byref(r)); found.append((h, n.value, r.left, r.top, r.right, r.bottom))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(cb), 0)
    return found


def shot(out, box=None):
    """Capture only the game window (PrintWindow), never the rest of the desktop."""
    from PIL import Image
    g = ctypes.windll.gdi32
    h = window()[0][0]
    r = wintypes.RECT(); u.GetClientRect(h, ctypes.byref(r)); w, hh = r.right, r.bottom
    dc = u.GetDC(h); mdc = g.CreateCompatibleDC(dc); bmp = g.CreateCompatibleBitmap(dc, w, hh); g.SelectObject(mdc, bmp)
    u.PrintWindow(h, mdc, 3)
    class BIH(ctypes.Structure):
        _fields_ = [('biSize', ctypes.c_uint32), ('biWidth', ctypes.c_int32), ('biHeight', ctypes.c_int32), ('biPlanes', ctypes.c_uint16),
                    ('biBitCount', ctypes.c_uint16), ('biCompression', ctypes.c_uint32), ('a', ctypes.c_uint32 * 5)]
    bi = BIH(); bi.biSize = 40; bi.biWidth = w; bi.biHeight = -hh; bi.biPlanes = 1; bi.biBitCount = 32
    buf = ctypes.create_string_buffer(w * hh * 4); g.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    Image.frombuffer('RGBA', (w, hh), buf, 'raw', 'BGRA', 0, 1).convert('RGB').save(out)
    g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(h, dc); print('saved', out, (w, hh))


def focus():
    w = window()
    if w: u.SetForegroundWindow(w[0][0])


def click(x, y):
    """x, y are game-client coordinates (as in the screenshots)."""
    focus(); time.sleep(0.3)
    pt = wintypes.POINT(x, y); u.ClientToScreen(window()[0][0], ctypes.byref(pt))
    u.SetCursorPos(pt.x, pt.y); time.sleep(0.2)
    u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.08); u.mouse_event(4, 0, 0, 0, 0)


def key(vk):
    focus(); time.sleep(0.2); u.keybd_event(vk, 0, 0, 0); time.sleep(0.05); u.keybd_event(vk, 0, 2, 0)


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'shot':
        shot(sys.argv[2], tuple(map(int, sys.argv[3:7])) and (lambda a: (a[0], a[1], a[0] + a[2], a[1] + a[3]))(list(map(int, sys.argv[3:7]))) if len(sys.argv) > 3 else None)
    elif c == 'click': click(int(sys.argv[2]), int(sys.argv[3]))
    elif c == 'key': key(int(sys.argv[2]))
    elif c == 'window': print(window())
