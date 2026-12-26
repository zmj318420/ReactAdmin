# -*- coding: utf-8 -*-
"""
naive_tk.controls
=================

NCheckbox / NRadioGroup / NSwitch / NSlider / NRate / NSegmented
"""

import tkinter as tk

from . import base, draw, icons

__all__ = ['NCheckbox', 'NRadioGroup', 'NSwitch', 'NSlider', 'NRate', 'NSegmented']


class NCheckbox(base.NWidget):
    """复选框。"""

    hoverable = True

    def __init__(self, master, text='', checked=False, indeterminate=False,
                 disabled=False, size='medium', on_change=None, theme=None, **kwargs):
        self._text = text
        self._checked = bool(checked)
        self._indeterminate = bool(indeterminate)
        self._on_change_cb = on_change
        self._fnt = None
        h = base.SIZE_H.get(size, 32) - 8
        box = 16 if size in ('medium', 'large') else 14
        self._box = box
        base.NWidget.__init__(self, master, width=10, height=max(20, box + 4),
                              theme=theme, takefocus=1, **kwargs)
        self._fnt = self.tf('body')
        self.configure(width=self._calc_w())
        self._disabled = disabled
        self.bind('<Button-1>', self._toggle, add='+')
        self.bind('<space>', self._toggle, add='+')

    def _calc_w(self):
        try:
            root = self.winfo_toplevel()
        except Exception:
            root = None
        try:
            fnt = self._fnt or self.tf('body')
            tw = draw.text_width(self._text, fnt, root) if self._text else 0
        except Exception:
            tw = len(self._text) * 13
        return int(self._box + 9 + tw + 4)

    def draw(self):
        w, h = self._cw, self._ch
        if w < 4:
            return
        t = self.t
        b = self._box
        y0 = (h - b) / 2.0
        if self._disabled:
            fill = t['fill']
            border = t['border']
            fg = t['text_disabled']
        elif self._checked or self._indeterminate:
            fill = t['primary']
            border = t['primary_hover'] if self._hover else t['primary']
            fg = '#FFFFFF' if not t['is_dark'] else '#0B2A1D'
        else:
            fill = t['input']
            border = t['primary_hover'] if self._hover else t['border_strong']
            fg = t['text']
        self.rr(1, y0, b + 1, y0 + b, 3, fill=fill, outline=border, width=1)
        if self._checked:
            self.icon('check', b / 2.0 + 1, h / 2.0, b - 5, fg, width=2)
        elif self._indeterminate:
            self.create_line(b * 0.28 + 1, h / 2.0, b * 0.72 + 1, h / 2.0,
                             fill=fg, width=2, capstyle='round')
        if self._text:
            draw.text(self, b + 9, h / 2.0 + 1, self._text, font=self._fnt,
                      fill=t['text_disabled'] if self._disabled else t['text'], anchor='w')

    def _toggle(self, event=None):
        if self._disabled:
            return
        self._checked = not self._checked
        self._indeterminate = False
        self.redraw()
        if callable(self._on_change_cb):
            self._on_change_cb(self._checked)

    def get_value(self):
        return self._checked

    def set_value(self, v, notify=False):
        self._checked = bool(v)
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self._checked)
        return self

    checked = property(get_value, set_value)


class NRadioGroup(base.NWidget):
    """单选组（自绘所有选项，整体一个画布）。"""

    hoverable = True

    def __init__(self, master, options=None, value=None, direction='horizontal',
                 disabled=False, gap=20, on_change=None, theme=None, **kwargs):
        self._opts = []
        for o in options or []:
            if isinstance(o, dict):
                self._opts.append(o)
            else:
                self._opts.append({'label': str(o), 'value': o})
        self._value = value
        self._direction = direction
        self._gap = gap
        self._on_change_cb = on_change
        self._hover_idx = None
        self._fnt = None
        if direction == 'horizontal':
            w, h = 300, 24
        else:
            w, h = 160, len(self._opts) * 28
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme, **kwargs)
        self._fnt = self.tf('body')
        self._disabled = disabled
        self.bind('<Button-1>', self._on_click, add='+')
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', lambda e: self._set_hover(None), add='+')
        self._layout()

    def _layout(self):
        """计算每个选项的位置，并按需调整控件尺寸。"""
        self._pos = []
        pad = 0
        if self._direction == 'horizontal':
            x = 0
            ht = 0
            for o in self._opts:
                tw = draw.text_width(o['label'], self._fnt, self.winfo_toplevel())
                self._pos.append((x, self._ch / 2.0, tw))
                x += 18 + 8 + tw + self._gap
                ht = max(20, self._ch)
            need_w = int(max(10, x - self._gap))
            if abs(need_w - self._cw) > 2 and self._ch <= 26:
                try:
                    self.configure(width=need_w)
                except Exception:
                    pass
        else:
            y = 0
            for o in self._opts:
                self._pos.append((0, y + 12, 0))
                y += 28
            try:
                self.configure(height=max(24, y))
            except Exception:
                pass

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self)
        self._layout()

    def _idx_at(self, x, y):
        for i, (px, py, tw) in enumerate(self._pos):
            if self._direction == 'horizontal':
                if px - 4 <= x <= px + 18 + 8 + tw + 4 and abs(y - py) < 16:
                    return i
            else:
                if -4 <= x <= self._cw and py - 12 <= y <= py + 12:
                    return i
        return None

    def _set_hover(self, idx):
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.redraw()

    def _on_motion(self, event):
        self._set_hover(self._idx_at(event.x, event.y))

    def _on_click(self, event):
        if self._disabled:
            return
        idx = self._idx_at(event.x, event.y)
        if idx is None:
            return
        self._value = self._opts[idx].get('value')
        self.redraw()
        if callable(self._on_change_cb):
            self._on_change_cb(self._value)

    def draw(self):
        t = self.t
        for i, (px, py, tw) in enumerate(self._pos):
            o = self._opts[i]
            active = (o.get('value') == self._value)
            r = 7.5
            cy = py if self._direction == 'vertical' else self._ch / 2.0
            if self._disabled:
                ring = t['border']
            elif active:
                ring = t['primary']
            elif self._hover_idx == i:
                ring = t['primary_hover']
            else:
                ring = t['border_strong']
            draw.circle(self, px + r, cy, r, fill=t['input'], outline=ring, width=1)
            if active:
                draw.circle(self, px + r, cy, r - 4.5,
                            fill=t['primary'] if not self._disabled else t['text_disabled'],
                            outline='')
            draw.text(self, px + 18 + 8, cy + 1, o['label'], font=self._fnt,
                      fill=t['text_disabled'] if self._disabled else t['text'], anchor='w')

    def get_value(self):
        return self._value

    def set_value(self, v, notify=False):
        self._value = v
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self._value)
        return self

    value = property(get_value, set_value)


class NSwitch(base.NWidget):
    """开关。"""

    hoverable = True

    def __init__(self, master, checked=False, size='medium', disabled=False,
                 on_change=None, theme=None, **kwargs):
        self._checked = bool(checked)
        self._on_change_cb = on_change
        self._anim = 0.0 if not checked else 1.0
        self._after = None
        if size == 'small':
            w, h = 36, 20
        elif size == 'large':
            w, h = 54, 30
        else:
            w, h = 44, 24
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme,
                              takefocus=1, **kwargs)
        self._disabled = disabled
        self.bind('<Button-1>', self._toggle, add='+')
        self.bind('<space>', self._toggle, add='+')
        self._anim = 1.0 if checked else 0.0

    def draw(self):
        w, h = self._cw, self._ch
        if w < 8:
            return
        t = self.t
        p = self._anim
        if self._disabled:
            off = draw.mix(t['input'], t['border'], 0.4)
            on = draw.mix(t['primary'], t['card'], 0.55)
            track = draw.mix(off, on, p)
            thumb = '#FFFFFF'
        else:
            track = draw.mix(draw.mix(t['border'], t['text3'], 0.30), t['primary'], p)
            thumb = '#FFFFFF'
        r = h / 2.0
        self.rr(1, 1, w - 1, h - 1, r - 1, fill=track, outline='')
        d = h - 6
        x = 3 + p * (w - 6 - d)
        draw.circle(self, x + d / 2.0, h / 2.0, d / 2.0, fill=thumb, outline='')
        # 极轻的内阴影，避免纯白圆片过于扁平
        if not self._disabled:
            draw.circle(self, x + d / 2.0, h / 2.0, d / 2.0,
                        fill='', outline=draw.mix(thumb, '#000000', 0.10), width=1)

    def _toggle(self, event=None):
        if self._disabled:
            return
        self._checked = not self._checked
        self._animate()
        if callable(self._on_change_cb):
            self._on_change_cb(self._checked)

    def _animate(self):
        target = 1.0 if self._checked else 0.0
        step = 0.14
        if abs(self._anim - target) <= step:
            self._anim = target
            self.redraw()
            return
        self._anim += step if target > self._anim else -step
        self.redraw()
        if self._after:
            try:
                self.after_cancel(self._after)
            except Exception:
                pass
        self._after = self.after(12, self._animate)

    def get_value(self):
        return self._checked

    def set_value(self, v, notify=False):
        self._checked = bool(v)
        self._anim = 1.0 if self._checked else 0.0
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self._checked)
        return self

    checked = property(get_value, set_value)


class NSlider(base.NWidget):
    """滑块。"""

    hoverable = True

    def __init__(self, master, value=0, min_value=0, max_value=100, step=1,
                 width=240, disabled=False, show_value=True, format=None,
                 on_change=None, theme=None, **kwargs):
        self._min = min_value
        self._max = max_value
        self._step = step
        self._value = value
        self._dragging = False
        self._show_value = show_value
        self._fmt = format
        self._on_change_cb = on_change
        base.NWidget.__init__(self, master, width=width, height=36, theme=theme, **kwargs)
        self._disabled = disabled
        self.bind('<Button-1>', self._on_press, add='+')
        self.bind('<B1-Motion>', self._on_drag, add='+')
        self.bind('<ButtonRelease-1>', self._on_release, add='+')

    def _track(self):
        pad = 8
        return pad, self._cw - pad

    def draw(self):
        w, h = self._cw, self._ch
        if w < 20:
            return
        t = self.t
        x0, x1 = self._track()
        if self._show_value:
            txt = self._fmt_value()
            tw = draw.text_width(txt, self.tf('small'))
            draw.text(self, w - 2, h / 2.0 + 1, txt, font=self.tf('small'),
                      fill=t['text2'], anchor='e')
            x1 = max(x0 + 16, w - tw - 12)
        cy = h / 2.0
        ratio = 0.0 if self._max == self._min else (self._value - self._min) / float(self._max - self._min)
        ratio = max(0.0, min(1.0, ratio))
        tx = x0 + (x1 - x0) * ratio
        track_col = t['fill'] if not self._disabled else t['fill']
        self.rr(x0, cy - 2, x1, cy + 2, 2, fill=draw.mix(t['input'], t['border'], 0.7),
                outline='')
        self.rr(x0, cy - 2, tx, cy + 2, 2,
                fill=t['primary'] if not self._disabled else t['text_disabled'], outline='')
        r = 8 if not self._dragging else 9
        thumb = t['primary'] if not self._disabled else t['text_disabled']
        draw.circle(self, tx, cy, r + 2, fill=draw.mix(self._bg, thumb, 0.15), outline='')
        draw.circle(self, tx, cy, r, fill='#FFFFFF', outline=thumb, width=2)

    def _fmt_value(self):
        v = self._value
        if self._fmt:
            try:
                return self._fmt(v)
            except Exception:
                pass
        if abs(v - int(v)) < 1e-9:
            return str(int(v))
        return ('%.2f' % v).rstrip('0').rstrip('.')

    def _set_from_x(self, x):
        x0, x1 = self._track()
        ratio = (x - x0) / float(max(1, x1 - x0))
        ratio = max(0.0, min(1.0, ratio))
        v = self._min + ratio * (self._max - self._min)
        if self._step:
            v = round(v / float(self._step)) * self._step
        v = max(self._min, min(self._max, v))
        if v != self._value:
            self._value = v
            self.redraw()
            if callable(self._on_change_cb):
                self._on_change_cb(v)

    def _on_press(self, event):
        if self._disabled:
            return
        self._dragging = True
        self._set_from_x(event.x)

    def _on_drag(self, event):
        if self._disabled or not self._dragging:
            return
        self._set_from_x(event.x)

    def _on_release(self, event=None):
        self._dragging = False
        self.redraw()

    def get_value(self):
        return self._value

    def set_value(self, v, notify=False):
        self._value = max(self._min, min(self._max, v))
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self._value)
        return self

    value = property(get_value, set_value)


class NRate(base.NWidget):
    """评分（星星）。"""

    hoverable = True

    def __init__(self, master, value=0, count=5, size=20, color=None, disabled=False,
                 allow_half=False, on_change=None, theme=None, **kwargs):
        self._value = value
        self._count = count
        self._size = size
        self._color = color
        self._hover_star = None
        self._on_change_cb = on_change
        base.NWidget.__init__(self, master, width=count * (size + 6) + 4, height=size + 8,
                              theme=theme, **kwargs)
        self._disabled = disabled
        self.bind('<Button-1>', self._on_click, add='+')
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', self._on_leave, add='+')

    def _star_center(self, i):
        return 4 + self._size / 2.0 + i * (self._size + 6)

    def draw(self):
        col = self._color or self.t['warning']
        inactive = draw.mix(self.t['text3'], self._bg, 0.45)
        shown = self._hover_star if self._hover_star is not None else self._value
        for i in range(self._count):
            cx = self._star_center(i)
            cy = self._ch / 2.0
            if i < shown:
                self.icon('star-fill', cx, cy, self._size, col)
            else:
                self.icon('star', cx, cy, self._size, inactive)

    def _idx_at(self, x):
        for i in range(self._count):
            if abs(x - self._star_center(i)) <= (self._size + 6) / 2.0:
                return i + 1
        return 0

    def _on_motion(self, event):
        if self._disabled:
            return
        v = self._idx_at(event.x)
        if v != self._hover_star:
            self._hover_star = v
            self.redraw()

    def _on_leave(self, event=None):
        self._hover_star = None
        self.redraw()

    def _on_click(self, event):
        if self._disabled:
            return
        self._value = self._idx_at(event.x)
        self.redraw()
        if callable(self._on_change_cb):
            self._on_change_cb(self._value)

    def get_value(self):
        return self._value

    def set_value(self, v, notify=False):
        self._value = v
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(v)
        return self

    value = property(get_value, set_value)


class NSegmented(base.NWidget):
    """分段控制器。"""

    hoverable = True

    def __init__(self, master, options=None, value=None, size='medium',
                 block=False, on_change=None, theme=None, **kwargs):
        self._opts = []
        for o in options or []:
            if isinstance(o, dict):
                self._opts.append(o)
            else:
                self._opts.append({'label': str(o), 'value': o})
        self._value = value if value is not None else (
            self._opts[0].get('value') if self._opts else None)
        self._on_change_cb = on_change
        self._hover_idx = -1
        self._fnt = None
        h = base.SIZE_H.get(size, 32)
        base.NWidget.__init__(self, master, width=320 if block else 10, height=h,
                              theme=theme, **kwargs)
        self._fnt = self.tf('small' if size == 'small' else 'body')
        self._block = block
        self.bind_events()
        self._layout()

    def _layout(self):
        pad = 3
        widths = []
        total = pad * 2
        for o in self._opts:
            tw = draw.text_width(o['label'], self._fnt, self.winfo_toplevel()) + 26
            widths.append(tw)
            total += tw
        if self._block:
            avail = self._cw - pad * 2
            if avail > 10 and widths:
                sc = avail / float(sum(widths))
                widths = [w * sc for w in widths]
            total = self._cw
        self._widths = widths
        self._pad = pad
        if not self._block and total > 10 and abs(total - self._cw) > 2:
            try:
                self.configure(width=int(total))
            except Exception:
                pass

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self)
        self._layout()

    def _rects(self):
        x = self._pad
        out = []
        for wd in self._widths:
            out.append((x, x + wd))
            x += wd
        return out

    def draw(self):
        w, h = self._cw, self._ch
        if w < 10:
            return
        t = self.t
        self.rr(1, 1, w - 1, h - 1, 5, fill=t['fill'], outline='')
        rects = self._rects()
        for i, (x1, x2) in enumerate(rects):
            o = self._opts[i]
            active = o.get('value') == self._value
            if active:
                self.rr(x1, 3, x2, h - 3, 4, fill=t['card'], outline=t['border'])
                fg = t['primary']
            elif self._hover_idx == i:
                self.rr(x1, 3, x2, h - 3, 4, fill=draw.mix(t['fill'], t['text'], 0.05),
                        outline='')
                fg = t['text']
            else:
                fg = t['text2']
            draw.text(self, (x1 + x2) / 2.0, h / 2.0 + 1,
                      draw.fit_text(o['label'], self._fnt, x2 - x1 - 10),
                      font=self._fnt, fill=fg, anchor='c')

    def _on_motion_impl(self, event):
        idx = -1
        for i, (x1, x2) in enumerate(self._rects()):
            if x1 <= event.x <= x2:
                idx = i
                break
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.redraw()

    def _on_leave_impl(self, event=None):
        if self._hover_idx != -1:
            self._hover_idx = -1
            self.redraw()

    def bind_events(self):
        self.bind('<Motion>', self._on_motion_impl, add='+')
        self.bind('<Leave>', self._on_leave_impl, add='+')
        self.bind('<Button-1>', self._click, add='+')

    def _click(self, event):
        for i, (x1, x2) in enumerate(self._rects()):
            if x1 <= event.x <= x2:
                self._value = self._opts[i].get('value')
                self.redraw()
                if callable(self._on_change_cb):
                    self._on_change_cb(self._value)
                break

    def get_value(self):
        return self._value

    def set_value(self, v, notify=False):
        self._value = v
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(v)
        return self

    value = property(get_value, set_value)
