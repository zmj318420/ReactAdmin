# -*- coding: utf-8 -*-
"""
naive_tk.navigation
===================

NTabs / NMenu / NBreadcrumb / NPagination
"""

import tkinter as tk

from . import base, draw, icons
from . import theming as _theme

__all__ = ['NTabs', 'NMenu', 'NBreadcrumb', 'NPagination']


class NTabs(tk.Frame):
    """标签页。``type='line'`` 下划线风格，``type='segment'`` 胶囊风格。"""

    def __init__(self, master, tabs=None, value=0, type='line', header_height=44,
                 theme=None, bg=None, padding=0):
        self.t = theme if theme is not None else _theme.theme
        self._bg = bg or self.t['card']
        tk.Frame.__init__(self, master, bg=self._bg, bd=0, highlightthickness=0)
        self.n_bg = self._bg
        self._type = type
        self._titles = []
        self._pages = []
        self._builders = []
        self._value = value
        self._hover = -1
        self._indicator_x = 0.0
        self._header_h = header_height
        self.header = tk.Canvas(self, height=header_height, bg=self._bg, bd=0,
                                highlightthickness=0)
        self.header.pack(fill='x')
        self.content = tk.Frame(self, bg=self._bg)
        self.content.pack(fill='both', expand=True, padx=padding, pady=padding)
        for t in (tabs or []):
            self.add_tab(t)
        self.header.bind('<Configure>', lambda e: self._draw_header())
        self.header.bind('<Motion>', self._on_motion)
        self.header.bind('<Leave>', lambda e: self._set_hover(-1))
        self.header.bind('<Button-1>', self._on_click)
        self.after(10, self._draw_header)
        self.set_value(self._value, animate=False)
        _theme.on_theme_change(self)

    # ------------------------------------------------------------------
    def add_tab(self, title, builder=None):
        self._titles.append(title if isinstance(title, str) else title.get('title', ''))
        self._builders.append(builder)
        self._pages.append(None)
        return len(self._titles) - 1

    def _ensure_page(self, i):
        if self._pages[i] is None:
            page = tk.Frame(self.content, bg=self._bg)
            self._pages[i] = page
            b = self._builders[i]
            if callable(b):
                b(page)
        return self._pages[i]

    def _tab_widths(self):
        fnt = _theme.font('body', root=self.winfo_toplevel())
        widths = [draw.text_width(t, fnt, self.winfo_toplevel()) + 32 for t in self._titles]
        return widths

    def _positions(self):
        widths = self._tab_widths()
        xs = []
        x = 2
        for wd in widths:
            xs.append((x, x + wd))
            x += wd
        return xs

    def _draw_header(self):
        c = self.header
        c.delete('all')
        t = self.t
        h = self._header_h
        fnt = _theme.font('body', root=self.winfo_toplevel())
        pos = self._positions()
        if self._type == 'segment':
            c.configure(bg=self._bg)
            if pos:
                x_end = pos[-1][1] + 2
                draw.rr(c, 1, 5, x_end, h - 5, 7, fill=t['fill'], outline='')
            for i, (x1, x2) in enumerate(pos):
                active = i == self._value
                if active:
                    draw.rr(c, x1 + 3, 7, x2 - 3, h - 7, 5, fill=t['card'],
                            outline=t['border'])
                elif i == self._hover:
                    draw.rr(c, x1 + 3, 7, x2 - 3, h - 7, 5,
                            fill=draw.mix(t['fill'], t['text'], 0.05), outline='')
                fg = t['primary'] if active else (t['text'] if i == self._hover else t['text2'])
                draw.text(c, (x1 + x2) / 2.0, h / 2.0 + 1, self._titles[i], font=fnt,
                          fill=fg, anchor='c')
            return
        for i, (x1, x2) in enumerate(pos):
            active = i == self._value
            fg = t['primary'] if active else (t['text'] if i == self._hover else t['text2'])
            draw.text(c, (x1 + x2) / 2.0, h / 2.0 - 2, self._titles[i], font=fnt,
                      fill=fg, anchor='c')
        c.create_line(0, h - 1, self.header.winfo_width(), h - 1, fill=t['divider'])
        if pos and 0 <= self._value < len(pos):
            x1, x2 = pos[self._value]
            ix = self._indicator_x if self._indicator_x else x1 + 10
            iw = max(24, (x2 - x1) - 20)
            draw.rr(c, ix, h - 4, ix + iw, h - 1, 1.5,
                    fill=t['primary'], outline='')

    def _on_motion(self, event):
        idx = -1
        for i, (x1, x2) in enumerate(self._positions()):
            if x1 <= event.x <= x2:
                idx = i
                break
        self._set_hover(idx)

    def _set_hover(self, idx):
        if idx != self._hover:
            self._hover = idx
            self._draw_header()

    def _on_click(self, event):
        for i, (x1, x2) in enumerate(self._positions()):
            if x1 <= event.x <= x2:
                self.set_value(i)
                break

    def set_value(self, i, animate=True):
        if not self._titles:
            return
        i = max(0, min(len(self._titles) - 1, i))
        self._value = i
        for j, page in enumerate(self._pages):
            if page is not None:
                page.pack_forget()
        page = self._ensure_page(i)
        page.pack(fill='both', expand=True)
        self._draw_header()
        if animate and self._type == 'line':
            self._animate_indicator()
        return self

    def _animate_indicator(self):
        pos = self._positions()
        if not (0 <= self._value < len(pos)):
            return
        x1, x2 = pos[self._value]
        target = (x1 + 10, max(24, (x2 - x1) - 20))
        cur = self._indicator_x or x1 + 10
        nxt = cur + (target[0] - cur) * 0.5
        if abs(target[0] - nxt) < 0.6:
            nxt = target[0]
        self._indicator_x = nxt
        self._draw_header()
        if nxt != target[0]:
            self.after(12, self._animate_indicator)

    def get_value(self):
        return self._value

    def _ntk_apply_theme(self):
        self._bg = self.t['card']
        self.configure(bg=self._bg)
        self.header.configure(bg=self._bg if self._type != 'segment' else self.t['fill'])
        self.content.configure(bg=self._bg)
        for p in self._pages:
            if p is not None:
                p.configure(bg=self._bg)
        self._draw_header()


class NMenu(base.NWidget):
    """侧边菜单。"""

    hoverable = True

    def __init__(self, master, items=None, value=None, width=200, item_height=38,
                 collapsed=False, on_change=None, theme=None, indent=10, **kwargs):
        self._items = items or []
        self._value = value
        self._on_change_cb = on_change
        self._collapsed = collapsed
        self._item_h = item_height
        self._indent = indent
        self._hover_idx = -1
        h = 0
        for it in self._items:
            h += 26 if it.get('group') else item_height
        base.NWidget.__init__(self, master, width=width, height=max(h + 8, 40),
                              theme=theme, **kwargs)
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', lambda e: self._set_hover(-1), add='+')
        self.bind('<Button-1>', self._on_click, add='+')
        self._rows = self._layout_rows()

    def _layout_rows(self):
        rows = []
        y = 4
        for i, it in enumerate(self._items):
            if it.get('group'):
                rows.append((i, y, 26))
                y += 26
            else:
                rows.append((i, y, self._item_h))
                y += self._item_h
        return rows

    def _on_motion(self, event):
        idx = -1
        for i, y, hh in self._rows:
            if y <= event.y <= y + hh and not self._items[i].get('group'):
                idx = i
                break
        self._set_hover(idx)

    def _set_hover(self, idx):
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.redraw()

    def _on_click(self, event):
        for i, y, hh in self._rows:
            if y <= event.y <= y + hh and not self._items[i].get('group'):
                it = self._items[i]
                if it.get('disabled'):
                    return
                self._value = it.get('key', i)
                self.redraw()
                if callable(self._on_change_cb):
                    self._on_change_cb(self._value, it)
                return

    def draw(self):
        t = self.t
        w = self._cw
        for i, y, hh in self._rows:
            it = self._items[i]
            if it.get('group'):
                draw.text(self, self._indent + 2, y + 16,
                          it['group'].upper() if isinstance(it['group'], str) else '',
                          font=self.tf('tiny', 'bold'), fill=t['text3'], anchor='w')
                continue
            key = it.get('key', i)
            active = key == self._value
            hover = i == self._hover_idx
            x1, x2 = 4, w - 4
            if active:
                self.rr(x1, y + 1, x2, y + hh - 1, 6, fill=t['primary_bg'], outline='')
            elif hover:
                self.rr(x1, y + 1, x2, y + hh - 1, 6, fill=t['hover'], outline='')
            fg = t['primary'] if active else (t['text_disabled'] if it.get('disabled')
                                              else t['text'])
            cy = y + hh / 2.0
            x = self._indent + 6
            if it.get('icon'):
                icons.draw_icon(self, it['icon'], x + 8, cy, 16, fg)
                x += 28
            draw.text(self, x, cy + 1, it.get('label', ''), font=self.tf('body'),
                      fill=fg, anchor='w')
            if it.get('badge'):
                bw = draw.text_width(str(it['badge']), self.tf('tiny'),
                                     self.winfo_toplevel()) + 12
                self.rr(w - 16 - bw, cy - 8, w - 16, cy + 8, 8, fill=t['error'], outline='')
                draw.text(self, w - 16 - bw / 2.0, cy + 1, str(it['badge']),
                          font=self.tf('tiny'), fill='#FFFFFF', anchor='c')

    def get_value(self):
        return self._value

    def set_value(self, v):
        self._value = v
        self.redraw()
        return self


class NBreadcrumb(base.NWidget):
    """面包屑。"""

    hoverable = True

    def __init__(self, master, items=None, separator='/', width=400, theme=None, **kwargs):
        self._items = []
        for it in (items or []):
            if isinstance(it, dict):
                self._items.append(it)
            else:
                self._items.append({'label': str(it)})
        self._sep = separator
        self._hover_idx = -1
        base.NWidget.__init__(self, master, width=width, height=24, theme=theme, **kwargs)
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', lambda e: self._set_hover(-1), add='+')
        self.bind('<Button-1>', self._on_click, add='+')
        self._spans = []

    def _compute(self):
        fnt = self.tf('body')
        spans = []
        x = 0
        for i, it in enumerate(self._items):
            tw = draw.text_width(it['label'], fnt, self.winfo_toplevel())
            spans.append((x, x + tw))
            x += tw
            if i < len(self._items) - 1:
                x += 20
        return spans

    def _on_motion(self, event):
        idx = -1
        for i, (x1, x2) in enumerate(self._spans):
            if x1 - 2 <= event.x <= x2 + 2 and i < len(self._items) - 1:
                idx = i
                break
        self._set_hover(idx)

    def _set_hover(self, idx):
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.redraw()

    def _on_click(self, event):
        for i, (x1, x2) in enumerate(self._spans):
            if x1 - 2 <= event.x <= x2 + 2:
                it = self._items[i]
                if callable(it.get('on_click')):
                    it['on_click'](it)
                break

    def draw(self):
        t = self.t
        self._spans = self._compute()
        fnt = self.tf('body')
        last = len(self._items) - 1
        for i, it in enumerate(self._items):
            x1, x2 = self._spans[i]
            if i == last:
                fg = t['text']
            elif i == self._hover_idx:
                fg = t['primary']
            else:
                fg = t['text3']
            draw.text(self, x1, self._ch / 2.0 + 1, it['label'], font=fnt, fill=fg,
                      anchor='w')
            if i < last:
                draw.text(self, x2 + 10, self._ch / 2.0 + 1, self._sep,
                          font=self.tf('small'), fill=t['text3'], anchor='c')


class NPagination(base.NWidget):
    """分页器。"""

    hoverable = True

    def __init__(self, master, total=0, page_size=10, page=1, theme=None,
                 on_change=None, width=None, **kwargs):
        self._total = total
        self._page_size = max(1, page_size)
        self._page = page
        self._on_change_cb = on_change
        self._hover_idx = None
        self._btn = 30
        base.NWidget.__init__(self, master, width=width or 380, height=34, theme=theme,
                              **kwargs)
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', lambda e: self._set_hover(None), add='+')
        self.bind('<Button-1>', self._on_click, add='+')

    @property
    def page_count(self):
        return max(1, int((self._total + self._page_size - 1) // self._page_size))

    def _pages(self):
        n = self.page_count
        if n <= 7:
            return list(range(1, n + 1))
        out = [1]
        cur = self._page
        if cur > 3:
            out.append('...')
        for p in range(max(2, cur - 1), min(n, cur + 1) + 1):
            out.append(p)
        if cur < n - 2:
            out.append('...')
        out.append(n)
        return out

    def _layout(self):
        items = [('prev', 30)] + [(str(p), 30 if p != '...' else 24) for p in self._pages()] + \
                [('next', 30)]
        gap = 6
        total_w = sum(w for _, w in items) + gap * (len(items) - 1)
        x = (self._cw - total_w) / 2.0
        out = []
        for key, w in items:
            out.append((key, x, x + w))
            x += w + gap
        return out

    def draw(self):
        t = self.t
        y = self._ch / 2.0
        h = 30
        for key, x1, x2 in self._layout():
            on = self._hover_idx == key
            if key == 'prev':
                bg = t['hover'] if on else ''
                self.rr(x1, y - h / 2.0, x2, y + h / 2.0, 5, fill=bg, outline='')
                col = t['text_disabled'] if self._page <= 1 else t['text2']
                icons.draw_icon(self, 'chevron-left', (x1 + x2) / 2.0, y, 13, col)
            elif key == 'next':
                bg = t['hover'] if on else ''
                self.rr(x1, y - h / 2.0, x2, y + h / 2.0, 5, fill=bg, outline='')
                col = t['text_disabled'] if self._page >= self.page_count else t['text2']
                icons.draw_icon(self, 'chevron-right', (x1 + x2) / 2.0, y, 13, col)
            elif key == '...':
                draw.text(self, (x1 + x2) / 2.0, y + 1, u'\u2026', font=self.tf('body'),
                          fill=t['text3'], anchor='c')
            else:
                active = int(key) == self._page
                if active:
                    self.rr(x1, y - h / 2.0, x2, y + h / 2.0, 5, fill=t['primary'],
                            outline='')
                elif on:
                    self.rr(x1, y - h / 2.0, x2, y + h / 2.0, 5, fill=t['hover'], outline='')
                draw.text(self, (x1 + x2) / 2.0, y + 1, key, font=self.tf('body'),
                          fill='#FFFFFF' if active else t['text2'], anchor='c')

    def _hit(self, x, y):
        for key, x1, x2 in self._layout():
            if x1 <= x <= x2:
                return key
        return None

    def _on_motion(self, event):
        self._set_hover(self._hit(event.x, event.y))

    def _set_hover(self, idx):
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.redraw()

    def _on_click(self, event):
        key = self._hit(event.x, event.y)
        if key is None or key == '...':
            return
        if key == 'prev':
            self.set_page(self._page - 1)
        elif key == 'next':
            self.set_page(self._page + 1)
        else:
            self.set_page(int(key))

    def set_page(self, p, notify=True):
        p = max(1, min(self.page_count, int(p)))
        if p == self._page:
            return
        self._page = p
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(p)
        return self

    def get_page(self):
        return self._page

    def set_total(self, total, page_size=None):
        self._total = total
        if page_size:
            self._page_size = max(1, page_size)
        self.redraw()
        return self
