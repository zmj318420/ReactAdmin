# -*- coding: utf-8 -*-
"""
naive_tk.data
=============

NTimeline / NSteps / NDescriptions / NCollapse
"""

import tkinter as tk

from . import base, draw, icons
from . import theming as _theme

__all__ = ['NTimeline', 'NSteps', 'NDescriptions', 'NCollapse']


class NTimeline(base.NWidget):
    """时间轴。"""

    def __init__(self, master, items=None, width=360, theme=None, **kwargs):
        self._items = items or []
        fnt = _theme.font('body', root=master.winfo_toplevel())
        h = 0
        for it in self._items:
            h += 26
            if it.get('content'):
                lines = 1 + int(draw.text_width(it['content'], fnt,
                                                master.winfo_toplevel()) / max(60, width - 40))
                h += lines * 19
            h += 14
        base.NWidget.__init__(self, master, width=width, height=max(40, h), theme=theme,
                              **kwargs)

    def draw(self):
        t = self.t
        w = self._cw
        if not self._items:
            return
        x_line = 9
        y = 12
        for i, it in enumerate(self._items):
            typ = it.get('type', 'primary' if i == 0 else 'default')
            col = t.get(typ, t['primary']) if typ != 'default' else t['text3']
            draw.circle(self, x_line, y + 4, 4.5, fill=col, outline='')
            if i < len(self._items) - 1:
                self.create_line(x_line, y + 12, x_line, self._ch - 8,
                                 fill=t['divider'], width=1)
            tw = 0
            if it.get('time'):
                ttf = self.tf('small')
                tw = draw.text_width(it['time'], ttf, self.winfo_toplevel()) + 12
            draw.text(self, 26, y, it.get('title', ''), font=self.tf('body', 'bold'),
                      fill=t['text'], anchor='w')
            if it.get('time'):
                draw.text(self, w, y + 2, it['time'], font=self.tf('small'),
                          fill=t['text3'], anchor='e')
            y += 24
            if it.get('content'):
                lines = 1 + int(draw.text_width(it['content'], self.tf('small'),
                                               self.winfo_toplevel()) / max(60, w - 40))
                draw.text(self, 26, y, it['content'], font=self.tf('small'),
                          fill=t['text2'], anchor='nw', width=w - 34)
                y += lines * 19
            y += 14


class NSteps(base.NWidget):
    """步骤条。"""

    def __init__(self, master, steps=None, current=0, direction='horizontal',
                 width=560, theme=None, **kwargs):
        self._steps = steps or []
        self._current = current
        self._dir = direction
        h = 78 if direction == 'horizontal' else len(self._steps) * 56
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme, **kwargs)

    def draw(self):
        t = self.t
        n = len(self._steps)
        if not n:
            return
        w, h = self._cw, self._ch
        if self._dir == 'vertical':
            x = 12
            for i, s in enumerate(self._steps):
                y = 18 + i * 56
                done = i < self._current
                active = i == self._current
                col = t['primary'] if (done or active) else t['border_strong']
                if done:
                    draw.circle(self, x, y, 10, fill=t['primary'], outline='')
                    icons.draw_icon(self, 'check', x, y, 11, '#FFFFFF', width=2)
                else:
                    draw.circle(self, x, y, 10, fill='' if not active else t['primary_bg'],
                                outline=col, width=1.5)
                    draw.text(self, x, y + 1, str(i + 1), font=self.tf('small', 'bold'),
                              fill=t['primary'] if active else t['text3'], anchor='c')
                if i < n - 1:
                    self.create_line(x, y + 12, x, y + 44, fill=t['divider'])
                draw.text(self, x + 22, y - 9, s.get('title', '') if isinstance(s, dict) else s,
                          font=self.tf('body', 'bold' if active else 'normal'),
                          fill=t['text'] if (done or active) else t['text3'], anchor='w')
                if isinstance(s, dict) and s.get('desc'):
                    draw.text(self, x + 22, y + 11, s['desc'], font=self.tf('small'),
                              fill=t['text3'], anchor='w')
            return
        seg = w / float(n)
        for i, s in enumerate(self._steps):
            cx = seg * i + seg / 2.0
            y = 22
            done = i < self._current
            active = i == self._current
            col = t['primary'] if (done or active) else t['border_strong']
            if i < n - 1:
                x2 = seg * (i + 1) + seg / 2.0 - 14
                line_col = t['primary'] if done else t['divider']
                self.create_line(cx + 14, y, x2, y, fill=line_col, width=1.5)
            if i > 0:
                x1 = seg * (i - 1) + seg / 2.0 + 14
                line_col = t['primary'] if (i - 1 < self._current) else t['divider']
                self.create_line(x1, y, cx - 14, y, fill=line_col, width=1.5)
            if done:
                draw.circle(self, cx, y, 11, fill=t['primary'], outline='')
                icons.draw_icon(self, 'check', cx, y, 12, '#FFFFFF', width=2)
            else:
                draw.circle(self, cx, y, 11,
                            fill=t['primary_bg'] if active else t['card'],
                            outline=col, width=1.5)
                draw.text(self, cx, y + 1, str(i + 1), font=self.tf('small', 'bold'),
                          fill=t['primary'] if active else t['text3'], anchor='c')
            title = s.get('title', '') if isinstance(s, dict) else str(s)
            draw.text(self, cx, y + 26, draw.fit_text(title, self.tf('small'), seg - 12),
                      font=self.tf('small', 'bold' if active else 'normal'),
                      fill=t['text'] if (done or active) else t['text3'], anchor='c')
            if isinstance(s, dict) and s.get('desc'):
                draw.text(self, cx, y + 43,
                          draw.fit_text(s['desc'], self.tf('tiny'), seg - 12),
                          font=self.tf('tiny'), fill=t['text3'], anchor='c')


class NDescriptions(base.NWidget):
    """描述列表（左标签右内容，可带边框）。"""

    def __init__(self, master, items=None, column=2, bordered=True, width=580,
                 label_width=110, row_height=40, title=None, theme=None, **kwargs):
        self._items = items or []
        self._column = max(1, column)
        self._bordered = bordered
        self._label_w = label_width
        self._row_h = row_height
        self._title = title
        rows = (len(self._items) + self._column - 1) // self._column
        h = rows * row_height + (30 if title else 0) + 2
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme, **kwargs)

    def draw(self):
        t = self.t
        w, h = self._cw, self._ch
        y0 = 0
        if self._title:
            draw.text(self, 0, 12, self._title, font=self.tf('body', 'bold'),
                      fill=t['text'], anchor='w')
            y0 = 30
        cell_w = w / float(self._column)
        rows = (len(self._items) + self._column - 1) // self._column
        if self._bordered:
            self.rr(1, y0 + 1, w - 1, y0 + rows * self._row_h + 1, 6, fill=t['card'],
                    outline=t['border'], width=1)
        for i, it in enumerate(self._items):
            r, c = i // self._column, i % self._column
            x = c * cell_w
            y = y0 + r * self._row_h
            if self._bordered:
                if c > 0:
                    self.create_line(x, y + 2, x, y + self._row_h - 2, fill=t['divider'])
                if r > 0:
                    self.create_line(x + 1, y, x + cell_w - 1, y, fill=t['divider'])
                lx1, lx2 = x + 1, x + self._label_w
                self.rr(lx1, y + 1, lx2, y + self._row_h - 1, 0, fill=t['table_head'],
                        outline='')
                draw.text(self, lx1 + 12, y + self._row_h / 2.0 + 1, it[0],
                          font=self.tf('small'), fill=t['text3'], anchor='w')
                draw.text(self, lx2 + 12, y + self._row_h / 2.0 + 1, it[1],
                          font=self.tf('body'), fill=t['text'], anchor='w')
            else:
                draw.text(self, x + 2, y + self._row_h / 2.0 + 1, it[0],
                          font=self.tf('small'), fill=t['text3'], anchor='w')
                draw.text(self, x + self._label_w, y + self._row_h / 2.0 + 1, it[1],
                          font=self.tf('body'), fill=t['text'], anchor='w')


class NCollapse(tk.Frame):
    """折叠面板（可手风琴）。"""

    def __init__(self, master, items=None, accordion=False, width=520,
                 theme=None, default_open=None, bg=None):
        self.t = theme if theme is not None else _theme.theme
        self._bg = bg or self.t['card']
        tk.Frame.__init__(self, master, bg=self._bg, bd=0, highlightthickness=0)
        self.n_bg = self._bg
        self._items = items or []
        self._accordion = accordion
        self._open = set(default_open or [])
        self._rows = []
        self.configure(width=width)
        wrap = tk.Frame(self, bg=self._bg)
        wrap.pack(fill='both', expand=True)
        for i, it in enumerate(self._items):
            row = _CollapseRow(wrap, self, i, it)
            row.pack(fill='x')
            if i < len(self._items) - 1:
                tk.Frame(wrap, bg=self.t['divider'], height=1).pack(fill='x', padx=0)
            self._rows.append(row)
        self._sync()

    def toggle(self, idx):
        if self._accordion:
            self._open = set() if idx in self._open else set([idx])
        else:
            self._open.symmetric_difference_update(set([idx]))
        self._sync()

    def _sync(self):
        for i, row in enumerate(self._rows):
            row.set_open(i in self._open)

    def open_all(self):
        self._open = set(range(len(self._items)))
        self._sync()

    def close_all(self):
        self._open = set()
        self._sync()


class _CollapseRow(tk.Frame):
    def __init__(self, master, owner, idx, item):
        t = owner.t
        tk.Frame.__init__(self, master, bg=owner._bg, bd=0, highlightthickness=0)
        self.n_bg = owner._bg
        self.owner = owner
        self.idx = idx
        self.item = item
        self._open = False
        self.head = tk.Frame(self, bg=owner._bg, height=46)
        self.head.pack(fill='x')
        self.head.pack_propagate(False)
        self.title = tk.Label(self.head, text=item.get('title', ''), bg=owner._bg,
                              fg=t['text'], font=_theme.font('body', 'bold'), anchor='w')
        self.title.pack(side='left', padx=(14, 0), pady=(14, 0))
        self.arrow = tk.Canvas(self.head, width=16, height=16, bg=owner._bg,
                               bd=0, highlightthickness=0)
        self.arrow.pack(side='right', padx=(0, 14), pady=(14, 0))
        self.content = tk.Frame(self, bg=owner._bg)
        builder = item.get('builder')
        self._inner = tk.Frame(self.content, bg=owner._bg)
        self._inner.pack(fill='both', expand=True, padx=(14, 14), pady=(0, 14))
        if builder is not None:
            builder(self._inner)
        elif item.get('content'):
            tk.Label(self._inner, text=item['content'], bg=owner._bg, fg=t['text2'],
                     font=_theme.font('body'), justify='left', anchor='w',
                     wraplength=owner.winfo_reqwidth() - 40).pack(fill='x')
        for w in (self.head, self.title, self.arrow):
            w.bind('<Button-1>', self._toggle)
        self._draw_arrow()

    def _toggle(self, event=None):
        self.owner.toggle(self.idx)

    def set_open(self, flag):
        self._open = flag
        if flag:
            self.content.pack(fill='both', expand=True, after=self.head)
        else:
            self.content.pack_forget()
        self._draw_arrow()

    def _draw_arrow(self):
        c = self.arrow
        c.delete('all')
        icons.draw_icon(c, 'chevron-down' if self._open else 'chevron-right', 8, 8, 12,
                        self.owner.t['text3'])
