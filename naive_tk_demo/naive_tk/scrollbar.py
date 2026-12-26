# -*- coding: utf-8 -*-
"""
naive_tk.scrollbar
==================

NScrollBar：细长的圆角滚动条，兼容 Tk 的 scroll 协议
（``command=yview`` / ``set(first, last)``），可替代 ttk.Scrollbar。
"""

import tkinter as tk

from . import base, draw

__all__ = ['NScrollBar']


class NScrollBar(base.NWidget):
    hoverable = True

    def __init__(self, master, command=None, orient='vertical', width=10,
                 theme=None, thumb_min=24, **kwargs):
        self.command = command
        self.orient = orient
        self._first = 0.0
        self._last = 1.0
        self._drag = None
        self._thumb_min = thumb_min
        self._hover_thumb = False
        w, h = (width, 60) if orient == 'vertical' else (60, width)
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme, **kwargs)
        self.bind('<Button-1>', self._on_press, add='+')
        self.bind('<B1-Motion>', self._on_drag, add='+')
        self.bind('<ButtonRelease-1>', self._on_release, add='+')
        self.bind('<Enter>', self._on_enter_thumb, add='+')
        self.bind('<Leave>', self._on_leave_thumb, add='+')

    # -- Tk scroll 协议 -------------------------------------------------
    def set(self, first, last):
        try:
            self._first = float(first)
            self._last = float(last)
        except Exception:
            return
        self.redraw()

    def get(self):
        return (self._first, self._last)

    def _geometry(self):
        w, h = self._cw, self._ch
        vert = self.orient == 'vertical'
        length = h if vert else w
        track = length - 4
        if self._last - self._first >= 0.999:
            return None
        size = max(self._thumb_min, track * (self._last - self._first))
        start = 2 + (track - size) * self._first / max(1e-6, (1 - (self._last - self._first)))
        return size, start

    def draw(self):
        w, h = self._cw, self._ch
        vert = self.orient == 'vertical'
        track_col = self.t.get('scrollbar_track', self._bg)
        strip = min(6, (w if vert else h) - 4)
        if strip < 3:
            strip = 3
        # 轨道
        if vert:
            self.rr(w / 2.0 - strip / 2.0, 0, w / 2.0 + strip / 2.0, h,
                    strip / 2.0, fill=track_col, outline='')
        else:
            self.rr(0, h / 2.0 - strip / 2.0, w, h / 2.0 + strip / 2.0,
                    strip / 2.0, fill=track_col, outline='')
        geo = self._geometry()
        if not geo:
            return
        size, start = geo
        col = self.t['scrollbar_hover'] if (self._hover_thumb or self._drag) else self.t['scrollbar']
        if vert:
            self.rr(w / 2.0 - strip / 2.0, start, w / 2.0 + strip / 2.0, start + size,
                    strip / 2.0, fill=col, outline='')
        else:
            self.rr(start, h / 2.0 - strip / 2.0, start + size, h / 2.0 + strip / 2.0,
                    strip / 2.0, fill=col, outline='')

    # -- 交互 ----------------------------------------------------------
    def _thumb_hit(self, x, y):
        geo = self._geometry()
        if not geo:
            return False
        size, start = geo
        vert = self.orient == 'vertical'
        if vert:
            return start - 2 <= y <= start + size + 2
        return start - 2 <= x <= start + size + 2

    def _on_enter_thumb(self, event=None):
        self._hover_thumb = True
        self.redraw()

    def _on_leave_thumb(self, event=None):
        self._hover_thumb = False
        self.redraw()

    def _scroll_to(self, pos):
        """pos 为垂直方向像素位置。"""
        geo = self._geometry()
        if not geo:
            return
        size, start = geo
        vert = self.orient == 'vertical'
        length = self._ch if vert else self._cw
        track = length - 4
        frac = (pos - size / 2.0 - 2) / max(1e-6, (track - size))
        frac = max(0.0, min(1.0, frac))
        if callable(self.command):
            self.command('moveto', frac)

    def _on_press(self, event):
        vert = self.orient == 'vertical'
        if self._thumb_hit(event.x, event.y):
            self._drag = (event.y if vert else event.x) - self._geometry()[1]
        else:
            self._drag = None
            self._scroll_to(event.y if vert else event.x)

    def _on_drag(self, event):
        if self._drag is None:
            return
        self._scroll_to((event.y if self.orient == 'vertical' else event.x) - self._drag + 2)

    def _on_release(self, event=None):
        self._drag = None
        self.redraw()
