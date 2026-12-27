import emu,sys,threading,ctypes
from windows_capture import WindowsCapture
from PIL import Image
def shot(path,timeout=8):
    h=emu.hwnd(); res={}
    try: c=WindowsCapture(cursor_capture=False,draw_border=False,window_hwnd=h)
    except TypeError: c=WindowsCapture(cursor_capture=False,draw_border=False,window_name=None,monitor_index=None)
    @c.event
    def on_frame_arrived(f,ctl):
        res['im']=Image.fromarray(f.frame_buffer[:,:,[2,1,0]].copy()); ctl.stop()
    @c.event
    def on_closed(): pass
    t=c.start_free_threaded()
    import time; e=time.time()+timeout
    while 'im' not in res and time.time()<e: time.sleep(.05)
    if 'im' not in res: t.stop(); return None
    im=res['im']; import ctypes.wintypes as W
    r=W.RECT();emu.u32.GetClientRect(h,ctypes.byref(r)); w,hh=r.right,r.bottom
    b=(im.width-w)//2; im=im.crop((b,im.height-hh-b,b+w,im.height-b)) if im.width>=w else im
    im.save(path); return im
if __name__=='__main__': im=shot(sys.argv[1]); print(im and (im.size,im.getextrema()))
