# -*- coding: utf-8 -*-
"""
naive_tk.select
===============

NSelect / NDatePicker
"""

import calendar
import datetime
import tkinter as tk

from . import base, draw, icons
from . import theming as _theme
from .overlay import _ListPopup, _BasePopup

__all__ = ['NSelect', 'NDatePicker']


def _norm_options(options):
    out = []
    for o in options or []:
        if isinstance(o, dict):
            d = dict(o)
            if 'value' not in d:
                d['value'] = d.get('label')
            out.append(d)
        else:
            out.append({'label': str(o), 'value': o})
    return out


class NSelect(base.NWidget):
    """下拉选择器。"""

    hoverable = True

    def __init__(self, master, options=None, value=None, placeholder='请选择',
                 size='medium', width=200, clearable=False, disabled=False,
                 on_change=None, theme=None, radius=4, **kwargs):
        self._opts = _norm_options(options)
        self._placeholder = placeholder
        self._clearable = clearable
        self._on_change_cb = on_change
        self._radius = radius
        self._popup = None
        self._idx = None
        self._fnt = None
        h = base.SIZE_H.get(size, 32)
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme,
                              takefocus=1, **kwargs)
        self._fnt = self.tf('body')
        self._disabled = disabled
        self.bind('<Button-1>', self._toggle, add='+')
        self.bind('<space>', self._toggle, add='+')
        self.bind('<Return>', self._toggle, add='+')
        if value is not None:
            self.set_value(value, notify=False)

    # ------------------------------------------------------------------
    @property
    def options(self):
        return self._opts

    def set_options(self, options):
        self._opts = _norm_options(options)
        self._idx = None
        self.redraw()
        return self

    def get_label(self):
        if self._idx is not None and 0 <= self._idx < len(self._opts):
            return self._opts[self._idx]['label']
        return None

    def get_value(self):
        if self._idx is not None and 0 <= self._idx < len(self._opts):
            return self._opts[self._idx]['value']
        return None

    def set_value(self, value, notify=True):
        self._idx = None
        for i, o in enumerate(self._opts):
            if o['value'] == value:
                self._idx = i
                break
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self.get_value())
        return self

    value = property(get_value, set_value)

    def set_disabled(self, flag=True):
        self._disabled = bool(flag)
        base.safe_cursor(self, '' if self._disabled else 'hand2')
        self.redraw()
        return self

    # ------------------------------------------------------------------
    def draw(self):
        w, h = self._cw, self._ch
        if w < 8 or h < 8:
            return
        t = self.t
        bg = t['fill'] if self._disabled else t['input']
        if self._disabled:
            border = t['border']
        elif self._popup is not None:
            border = t['primary']
        elif self._hover:
            border = t['primary_hover']
        else:
            border = t['border']
        self.rr(1, 1, w - 1, h - 1, self._radius, fill=bg, outline=border, width=1)
        cy = h / 2.0
        label = self.get_label()
        if label:
            col = t['text'] if not self._disabled else t['text_disabled']
            lab = draw.fit_text(label, self._fnt, w - 58)
            draw.text(self, 12, cy + 1, lab, font=self._fnt, fill=col, anchor='w')
        else:
            draw.text(self, 12, cy + 1, self._placeholder, font=self._fnt,
                      fill=t['text3'], anchor='w')
        if self._clearable and label and self._hover and not self._disabled:
            cx = w - 30
            self.rr(cx - 8, cy - 8, cx + 8, cy + 8, 8,
                    fill=draw.mix(bg, t['text3'], 0.16), outline='')
            draw.text(self, cx, cy, u'\u00d7', font=self.tf('small'),
                      fill=t['text3'], anchor='c')
            self.icon('chevron-down', w - 16, cy, 13, t['text3'])
        else:
            self.icon('chevron-down', w - 16, cy, 13,
                      t['text_disabled'] if self._disabled else t['text3'])

    # ------------------------------------------------------------------
    def _toggle(self, event=None):
        if self._disabled:
            return
        if self._popup is not None:
            self._close()
            return
        if not self._opts:
            return
        self._popup = _ListPopup(self, self._opts, self._on_pick,
                                 width=max(self._cw, 120), theme=self.t,
                                 selected=self._idx, item_h=32,
                                 backdrop=self._bg)
        self._popup.show_at(self, x=self.winfo_rootx(),
                            y=self.winfo_rooty() + self._ch + 4)
        self.redraw()

    def _on_pick(self, option, idx):
        self._idx = idx
        self._popup = None
        self.redraw()
        if callable(self._on_change_cb):
            self._on_change_cb(option['value'])

    def _close(self):
        if self._popup is not None:
            try:
                self._popup.close()
            except Exception:
                pass
            self._popup = None
            self.redraw()


class _CalendarPopup(_BasePopup):
    WEEK = [u'一', u'二', u'三', u'四', u'五', u'六', u'日']

    def __init__(self, widget, on_pick, value=None, theme=None):
        t = theme if theme is not None else _theme.theme
        self.widget = widget
        self.on_pick = on_pick
        self._hover_day = None
        today = datetime.date.today()
        if isinstance(value, datetime.date):
            self.cur = datetime.date(value.year, value.month, 1)
            self.sel = value
        else:
            self.cur = datetime.date(today.year, today.month, 1)
            self.sel = None
            if isinstance(value, str) and value:
                try:
                    d = datetime.datetime.strptime(value[:10], '%Y-%m-%d').date()
                    self.cur = datetime.date(d.year, d.month, 1)
                    self.sel = d
                except Exception:
                    pass
        backdrop = getattr(widget, 'n_bg', None) or base.resolve_bg(widget, t['body'])
        _BasePopup.__init__(self, widget, 268, 292, radius=6, shadow=10,
                            backdrop=backdrop, theme=t)
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<Motion>', self._on_motion)
        self.canvas.bind('<Leave>', lambda e: self._set_hover(None))
        self.draw_cal()

    # 布局参数
    CELL = 34

    def _grid_origin(self):
        return self._shadow + 8, self._shadow + 82

    def _day_at(self, x, y):
        ox, oy = self._grid_origin()
        col = int((x - ox) // self.CELL)
        row = int((y - oy) // self.CELL)
        if 0 <= col < 7 and 0 <= row < 6:
            return (row, col)
        return None

    def _set_hover(self, hd):
        if hd != self._hover_day:
            self._hover_day = hd
            self.draw_cal()

    def _on_motion(self, event):
        self._set_hover(self._day_at(event.x, event.y))

    def draw_cal(self):
        c = self.canvas
        c.delete('all')
        s = self._shadow
        self._draw_bg()
        t = self.t
        w = self._pw
        fnt = _theme.font('body', root=self.winfo_toplevel())
        # 头部
        cy = s + 30
        draw.text(c, s + w / 2.0, cy, u'%d 年 %d 月' % (self.cur.year, self.cur.month),
                  font=_theme.font('body', 'bold', self.winfo_toplevel()),
                  fill=t['text'], anchor='c')
        for icon_name, cx in (('chevron-left', s + 26), ('chevron-right', s + w - 26)):
            draw.circle(c, cx, cy, 12, fill=t['hover'], outline='')
            icons.draw_icon(c, icon_name, cx, cy, 13, t['text2'])
        # 星期
        ox, oy = self._grid_origin()
        wfnt = _theme.font('small', root=self.winfo_toplevel())
        for i, wd in enumerate(self.WEEK):
            draw.text(c, ox + self.CELL * i + self.CELL / 2.0, s + 64, wd,
                      font=wfnt, fill=t['text3'], anchor='c')
        # 日期
        first = self.cur.weekday()          # 周一为 0
        ndays = calendar.monthrange(self.cur.year, self.cur.month)[1]
        today = datetime.date.today()
        for d in range(1, ndays + 1):
            idx = first + d - 1
            row, col = idx // 7, idx % 7
            if row > 5:
                continue
            cx = ox + col * self.CELL + self.CELL / 2.0
            cyy = oy + row * self.CELL + self.CELL / 2.0
            day = datetime.date(self.cur.year, self.cur.month, d)
            selected = (self.sel is not None and day == self.sel)
            is_today = (day == today)
            if selected:
                draw.circle(c, cx, cyy, 13, fill=t['primary'], outline='')
            elif self._hover_day == (row, col):
                draw.circle(c, cx, cyy, 13, fill=t['hover'], outline='')
            if is_today and not selected:
                draw.circle(c, cx, cyy, 13, fill='', outline=t['primary'], width=1)
            fg = '#FFFFFF' if selected else (t['primary'] if is_today else t['text'])
            draw.text(c, cx, cyy + 1, str(d), font=fnt, fill=fg, anchor='c')
        # 底部：今天
        draw.line(c, (s + 10, s + 282, s + w - 10, s + 282), fill=t['divider'])
        draw.text(c, s + 14, s + 270, u'今天', font=wfnt, fill=t['primary'], anchor='w')

    def _on_click(self, event):
        s = self._shadow
        cy = s + 30
        if abs(event.y - cy) < 16:
            if abs(event.x - (s + 26)) < 16:
                self._shift(-1)
                return
            if abs(event.x - (s + self._pw - 26)) < 16:
                self._shift(1)
                return
        if event.y > s + 256:
            self.on_pick(datetime.date.today())
            self.close()
            return
        hd = self._day_at(event.x, event.y)
        if hd:
            row, col = hd
            first = self.cur.weekday()
            d = row * 7 + col - first + 1
            ndays = calendar.monthrange(self.cur.year, self.cur.month)[1]
            if 1 <= d <= ndays:
                day = datetime.date(self.cur.year, self.cur.month, d)
                self.sel = day
                self.on_pick(day)
                self.close()

    def _shift(self, delta):
        y, m = self.cur.year, self.cur.month + delta
        if m < 1:
            y, m = y - 1, 12
        elif m > 12:
            y, m = y + 1, 1
        self.cur = datetime.date(y, m, 1)
        self.draw_cal()


class NDatePicker(base.NWidget):
    """日期选择器（弹层日历）。"""

    hoverable = True

    def __init__(self, master, value=None, placeholder='选择日期', size='medium',
                 width=180, fmt='%Y-%m-%d', disabled=False, on_change=None,
                 theme=None, radius=4, **kwargs):
        self._fmt = fmt
        self._placeholder = placeholder
        self._on_change_cb = on_change
        self._radius = radius
        self._popup = None
        h = base.SIZE_H.get(size, 32)
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme, **kwargs)
        self._fnt = self.tf('body')
        self._disabled = disabled
        self._value = None
        if value:
            self.set_value(value, notify=False)
        self.bind('<Button-1>', self._toggle, add='+')

    def get_value(self):
        if self._value is None:
            return None
        return self._value.strftime(self._fmt)

    def set_value(self, value, notify=True):
        if isinstance(value, datetime.date):
            self._value = value
        elif isinstance(value, str) and value:
            try:
                self._value = datetime.datetime.strptime(value[:10], '%Y-%m-%d').date()
            except Exception:
                self._value = None
        else:
            self._value = None
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self.get_value())
        return self

    value = property(get_value, set_value)

    def draw(self):
        w, h = self._cw, self._ch
        if w < 8 or h < 8:
            return
        t = self.t
        bg = t['fill'] if self._disabled else t['input']
        border = t['primary'] if self._popup is not None else (
            t['primary_hover'] if self._hover and not self._disabled else t['border'])
        self.rr(1, 1, w - 1, h - 1, self._radius, fill=bg, outline=border, width=1)
        cy = h / 2.0
        self.icon('calendar', 18, cy, 15, t['text3'])
        if self._value is not None:
            draw.text(self, 33, cy + 1, self.get_value(), font=self._fnt,
                      fill=t['text'], anchor='w')
        else:
            draw.text(self, 33, cy + 1, self._placeholder, font=self._fnt,
                      fill=t['text3'], anchor='w')

    def _toggle(self, event=None):
        if self._disabled:
            return
        if self._popup is not None:
            self._popup.close()
            self._popup = None
            self.redraw()
            return
        self._popup = _CalendarPopup(self, self._on_pick, self._value, self.t)
        self._popup.show_at(self, x=self.winfo_rootx(),
                            y=self.winfo_rooty() + self._ch + 4)
        self.redraw()

    def _on_pick(self, day):
        self._value = day
        self._popup = None
        self.redraw()
        if callable(self._on_change_cb):
            self._on_change_cb(self.get_value())
