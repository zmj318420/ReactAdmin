# -*- coding: utf-8 -*-
"""
naive_tk.table
==============

NTable：纯 Canvas 绘制的数据表格。

* 固定表头、斑马纹、行悬停、单选高亮、鼠标滚轮滚动
* 列宽自适应 / 固定、对齐方式、单元格自定义格式化
* 点击表头排序（可选）
"""

import tkinter as tk

from . import base, draw, icons
from . import theming as _theme
from .scrollbar import NScrollBar

__all__ = ['NTable']


class NTable(base.NWidget):
    hoverable = True

    def __init__(self, master, columns=None, data=None, height=320, width=None,
                 row_height=44, header_height=44, striped=True, bordered=True,
                 selectable=True, sortable=False, empty_text='暂无数据',
                 on_row_click=None, on_sort=None, theme=None, theme_colors=None,
                 **kwargs):
        self._columns = self._norm_columns(columns or [])
        self._data = list(data or [])
        self._row_h = row_height
        self._head_h = header_height
        self._striped = striped
        self._bordered = bordered
        self._selectable = selectable
        self._sortable = sortable
        self._empty_text = empty_text
        self._on_row_click = on_row_click
        self._on_sort = on_sort
        self._offset = 0
        self._hover_row = -1
        self._selected = None
        self._sort_key = None
        self._sort_desc = False
        self._need_w = width or sum(c.get('width') or 120 for c in self._columns) or 600
        base.NWidget.__init__(self, master, width=self._need_w, height=height,
                              theme=theme, **kwargs)
        self._sb_on = None
        self._sb = NScrollBar(self, command=self._yview, width=10,
                              bg=self.t['card'])
        self._fnt = self.tf('body')
        self._fnt_head = self.tf('body', 'bold')
        self.bind('<Motion>', self._on_motion, add='+')
        self.bind('<Leave>', lambda e: self._set_hover(-1), add='+')
        self.bind('<Button-1>', self._on_click, add='+')
        self.bind('<MouseWheel>', self._on_wheel, add='+')
        self.bind('<Button-4>', lambda e: self._scroll_by(-2), add='+')
        self.bind('<Button-5>', lambda e: self._scroll_by(2), add='+')
        self.after(20, self._sync_scrollbar)

    # ------------------------------------------------------------------
    @staticmethod
    def _norm_columns(columns):
        out = []
        for c in columns:
            if isinstance(c, str):
                c = {'key': c, 'title': c}
            d = dict(c)
            d.setdefault('key', d.get('title', ''))
            d.setdefault('title', d.get('key', ''))
            d.setdefault('align', 'left')
            d.setdefault('width', None)
            d.setdefault('formatter', None)
            out.append(d)
        return out

    def _col_widths(self):
        n = len(self._columns)
        if not n:
            return []
        fixed = [c.get('width') for c in self._columns]
        known = sum(w for w in fixed if w)
        unknown = [i for i, w in enumerate(fixed) if not w]
        avail = max(120, self._cw - 2 - (10 if self._need_scroll() else 0))
        if unknown:
            rest = max(60, avail - known)
            each = rest / float(len(unknown))
            return [w if w else each for w in fixed]
        total = sum(fixed)
        if total < avail:
            # 按比例撑满
            return [w * avail / float(total) for w in fixed]
        return fixed

    # ------------------------------------------------------------------
    def set_data(self, data):
        self._data = list(data or [])
        self._offset = 0
        self._selected = None
        self.redraw()
        self._sync_scrollbar()
        return self

    def set_columns(self, columns):
        self._columns = self._norm_columns(columns)
        self.redraw()
        return self

    def get_selected(self):
        if self._selected is None:
            return None
        return self._data[self._selected]

    # ------------------------------------------------------------------
    def _body_h(self):
        return max(10, self._ch - self._head_h)

    def _content_h(self):
        return len(self._data) * self._row_h

    def _max_offset(self):
        return max(0, self._content_h() - (self._body_h() - 2))

    def _need_scroll(self):
        return self._content_h() > self._body_h()

    def _sync_scrollbar(self):
        total = float(max(1, self._content_h()))
        view = min(total, float(self._body_h()))
        first = self._offset / total if total else 0.0
        self._sb.set(first, min(1.0, first + view / total))
        need = self._need_scroll()
        if need:
            self._sb.place(x=self._cw - 11, y=self._head_h + 2, width=9,
                           height=self._body_h() - 4)
            self._sb.tk.call('raise', self._sb._w)
        else:
            self._sb.place_forget()
        # 滚动条出现/消失会改变可用列宽，需要重排一次
        if self._sb_on != need:
            self._sb_on = need
            self.redraw()

    def _yview(self, *args):
        if not args:
            return
        if args[0] == 'moveto':
            self._offset = float(args[1]) * self._max_offset()
        elif args[0] == 'scroll':
            self._scroll_by(int(args[1]))
        self._offset = max(0, min(self._max_offset(), self._offset))
        self.redraw()
        self._sync_scrollbar()

    def _scroll_by(self, steps):
        self._offset = max(0, min(self._max_offset(), self._offset + steps * self._row_h / 2.0))
        self.redraw()
        self._sync_scrollbar()

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self, event)
        # 尺寸变化后重新定位滚动条，否则它会停在旧的 x 上盖住最后一列
        self._sync_scrollbar()

    def _on_wheel(self, event):
        self._scroll_by(-3 if event.delta > 0 else 3)

    # ------------------------------------------------------------------
    def draw(self):
        t = self.t
        w, h = self._cw, self._ch
        if w < 20 or h < 20:
            return
        widths = self._col_widths()
        # 背景
        self.rr(1, 1, w - 1, h - 1, 6, fill=t['card'],
                outline=t['border'] if self._bordered else '', width=1)
        top = self._head_h
        # 行
        if not self._data:
            draw.text(self, w / 2.0, top + self._body_h() / 2.0, self._empty_text,
                      font=self.tf('small'), fill=t['text3'], anchor='c')
        start_idx = int(self._offset // self._row_h)
        delta = self._offset - start_idx * self._row_h
        y = top + 1 - delta
        i = start_idx
        while y < h - 1 and i < len(self._data):
            row = self._data[i]
            if i % 2 == 1 and self._striped:
                self.create_rectangle(2, y, w - 2, y + self._row_h,
                                      fill=t['table_stripe'], outline='')
            if i == self._selected:
                self.create_rectangle(2, y, w - 2, y + self._row_h,
                                      fill=t['primary_bg'], outline='')
            elif i == self._hover_row:
                self.create_rectangle(2, y, w - 2, y + self._row_h,
                                      fill=t['table_hover'], outline='')
            x = 1
            for ci, col in enumerate(self._columns):
                cw = widths[ci]
                val = row.get(col['key'], '')
                if col['formatter'] is not None:
                    val = col['formatter'](val, row)
                fg = col.get('color') or (t['primary'] if col.get('primary') else t['text'])
                if i == self._selected and not col.get('color'):
                    fg = t['primary_text']
                txt = draw.fit_text(str(val), self._fnt, cw - 26)
                align = col.get('align', 'left')
                if align == 'center':
                    tx, anchor = x + cw / 2.0, 'c'
                elif align == 'right':
                    tx, anchor = x + cw - 13, 'e'
                else:
                    tx, anchor = x + 13, 'w'
                draw.text(self, tx, y + self._row_h / 2.0 + 1, txt, font=self._fnt,
                          fill=fg, anchor=anchor)
                x += cw
            y += self._row_h
            i += 1
        # 表头（最后画，盖住滚上去的行）
        self.rr(2, 2, w - 2, top, 5, fill=t['table_head'], outline='')
        self.create_rectangle(2, top - 6, w - 2, top, fill=t['table_head'], outline='')
        self.create_line(1, top, w - 1, top, fill=t['border'])
        x = 1
        for ci, col in enumerate(self._columns):
            cw = widths[ci]
            align = col.get('align', 'left')
            label = str(col['title'])
            if self._sortable and self._sort_key == col['key']:
                label_w = draw.text_width(label, self._fnt_head, self.winfo_toplevel())
                if align == 'left':
                    tx = x + 13
                    draw.text(self, tx, top / 2.0 + 1, label, font=self._fnt_head,
                              fill=t['text'], anchor='w')
                else:
                    tx = x + cw / 2.0 if align == 'center' else x + cw - 13
                    draw.text(self, tx, top / 2.0 + 1, label, font=self._fnt_head,
                              fill=t['text'], anchor='c' if align == 'center' else 'e')
                icons.draw_icon(self, 'caret-down' if self._sort_desc else 'caret-up',
                                tx + label_w + 14 if align == 'left' else tx + 10,
                                top / 2.0, 11, t['primary'])
            else:
                if align == 'center':
                    tx, anchor = x + cw / 2.0, 'c'
                elif align == 'right':
                    tx, anchor = x + cw - 13, 'e'
                else:
                    tx, anchor = x + 13, 'w'
                draw.text(self, tx, top / 2.0 + 1,
                          draw.fit_text(label, self._fnt_head, cw - 20),
                          font=self._fnt_head, fill=t['text2'], anchor=anchor)
            x += cw
        self.create_line(1, top, w - 1, top, fill=t['border'])

    # ------------------------------------------------------------------
    def _row_at(self, y):
        if y < self._head_h:
            return -1
        idx = int((y - self._head_h + self._offset - 1) // self._row_h)
        if 0 <= idx < len(self._data):
            return idx
        return -1

    def _header_col_at(self, x):
        widths = self._col_widths()
        cx = 1
        for i, cw in enumerate(widths):
            if cx <= x <= cx + cw:
                return i
            cx += cw
        return None

    def _set_hover(self, idx):
        if idx != self._hover_row:
            self._hover_row = idx
            self.redraw()

    def _on_motion(self, event):
        self._set_hover(self._row_at(event.y))

    def _on_click(self, event):
        if event.y < self._head_h:
            if not self._sortable:
                return
            ci = self._header_col_at(event.x)
            if ci is None:
                return
            key = self._columns[ci]['key']
            if self._sort_key == key:
                self._sort_desc = not self._sort_desc
            else:
                self._sort_key = key
                self._sort_desc = False
            self._data.sort(key=lambda r: (r.get(key) is None, r.get(key)),
                            reverse=self._sort_desc)
            self.redraw()
            if callable(self._on_sort):
                self._on_sort(key, self._sort_desc)
            return
        idx = self._row_at(event.y)
        if idx < 0:
            return
        if self._selectable:
            self._selected = idx
            self.redraw()
        if callable(self._on_row_click):
            self._on_row_click(self._data[idx], idx)

    def _ntk_apply_theme(self):
        base.NWidget._ntk_apply_theme(self)
        self._sb.configure(bg=self.t['card'])
        self._sb.n_bg = self.t['card']
        self._sb.redraw()
