"""Move the mouse to game-client coordinates without clicking (to read a tooltip).

    python tools/live/hover.py <x> <y>
"""
import ctypes, sys, time
from ctypes import wintypes
sys.path.insert(0, __import__('os').path.dirname(__file__))
from screen import window, focus
u = ctypes.windll.user32
focus(); time.sleep(0.2)
pt = wintypes.POINT(int(sys.argv[1]), int(sys.argv[2])); u.ClientToScreen(window()[0][0], ctypes.byref(pt))
u.SetCursorPos(pt.x, pt.y)
