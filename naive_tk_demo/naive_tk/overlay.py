# -*- coding: utf-8 -*-
"""
naive_tk.overlay
================

浮层类组件：NTooltip / NPopover / NDropdown / NModal / NDrawer / message / notification

实现要点
--------
* 浮层用 ``overrideredirect`` 的 Toplevel + Canvas 自绘圆角卡片与柔和投影。
* ``backdrop`` 参数指定"卡片外面那一圈颜色"，由触发控件自动传入（通常是它自己的背景色），
  这样圆角外侧与底层背景完全融合。
* 点击浮层外部 / Esc 会自动关闭。
"""

import tkinter as tk

from . import base, draw, icons
from . import theming as _theme
from .button import NButton

__all__ = ['NTooltip', 'NPopover', 'NDropdown', 'NModal', 'NDrawer',
           'message', 'notification']


# ---------------------------------------------------------------------------
# 浮层基类
# ---------------------------------------------------------------------------
def _top(widget):
    """把控件提到同级最上层（Canvas.lift 被 tag_raise 覆盖，需要直接调用 raise）。"""
    try:
        widget.tk.call('raise', widget._w)
    except Exception:
        pass


class _BasePopup(tk.Toplevel):
    def __init__(self, master, width, height, radius=6, shadow=12,
                 backdrop=None, border=None, theme=None):
        tk.Toplevel.__init__(self, master)
        self.t = theme if theme is not None else _theme.theme
        self.withdraw()
        try:
            self.overrideredirect(True)
        except Exception:
            pass
        self._pw = width
        self._ph = height
        self._radius = radius
        self._shadow = shadow
        self._backdrop = backdrop or self.t['card']
        self._border = border if border is not None else self.t['border']
        self._closed = False
        self._bind_id = None
        self._rootw = master.winfo_toplevel() if master is not None else self
        total_w = width + shadow * 2
        total_h = height + shadow * 2
        self.canvas = tk.Canvas(self, width=total_w, height=total_h, bd=0,
                                highlightthickness=0, bg=self._backdrop)
        self.canvas.pack()
        self.body = tk.Frame(self.canvas, bg=self.t['popup'], bd=0,
                             highlightthickness=0)
        self._draw_bg()
        self.canvas.create_window(shadow, shadow, window=self.body, anchor='nw',
                                  width=width, height=height)
        self.bind('<Escape>', lambda e: self.close())

    def _draw_bg(self):
        c = self.canvas
        c.delete('all')
        s = self._shadow
        if s > 0:
            draw.shadow(c, s, s, s + self._pw, s + self._ph, self._radius,
                        bg=self._backdrop, color='#000000', spread=s,
                        steps=6, strength=0.11, dy=3)
        draw.rr(c, s, s, s + self._pw, s + self._ph, self._radius,
                fill=self.t['popup'], outline=self._border, width=1)

    def _position(self, x, y):
        """把浮层左上角放到屏幕坐标 (x, y)，自动贴边翻转。"""
        s = self._shadow
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        w = self._pw + s * 2
        h = self._ph + s * 2
        px = x - s
        py = y - s
        if px + w > sw - 4:
            px = sw - 4 - w
        if px < 4:
            px = 4
        if py + h > sh - 4:
            py = y - h - s * 2 + (s)     # 向上翻转
        if py < 4:
            py = 4
        self.geometry('%dx%d+%d+%d' % (w, h, px, py))

    def show_at(self, widget=None, x=None, y=None, w=None, h=None,
                gap=4, prefer='below', focus=True):
        if widget is not None:
            wx = widget.winfo_rootx()
            wy = widget.winfo_rooty()
            ww = widget.winfo_width()
            wh = widget.winfo_height()
        else:
            wx, wy, ww, wh = 0, 0, 0, 0
        if x is None:
            x = wx
        if y is None:
            y = wy + wh + gap if prefer == 'below' else wy - self._ph - gap
            if y < 4:
                y = wy + wh + gap
        if w is not None and w > self._pw:
            self._pw = w
        self._position(x, y)
        self.deiconify()
        try:
            self.lift()
        except Exception:
            pass
        if focus:
            try:
                self.focus_force()
            except Exception:
                pass
        self._bind_outside()
        return self

    def _bind_outside(self):
        if self._bind_id is not None or self._rootw is None:
            return
        try:
            self._bind_id = self._rootw.bind('<Button-1>', self._on_outside, add='+')
        except Exception:
            self._bind_id = None

    def _on_outside(self, event):
        try:
            if self._closed:
                return
            x0 = self.winfo_rootx()
            y0 = self.winfo_rooty()
            if not (x0 <= event.x_root <= x0 + self.winfo_width() and
                    y0 <= event.y_root <= y0 + self.winfo_height()):
                self.close()
        except Exception:
            pass

    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            if self._bind_id is not None:
                self._rootw.unbind('<Button-1>', self._bind_id)
        except Exception:
            pass
        self._bind_id = None
        try:
            self.destroy()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Tooltip
# ---------------------------------------------------------------------------
class NTooltip(object):
    """轻量文字气泡。"""

    def __init__(self, widget, text, theme=None, max_width=260):
        self.widget = widget
        self.text = text
        self.t = theme if theme is not None else _theme.theme
        self.max_width = max_width
        self.top = None
        self._after = None
        self._auto_bind()

    def _auto_bind(self):
        try:
            self.widget.bind('<Enter>', lambda e: self.show(), add='+')
            self.widget.bind('<Leave>', lambda e: self.hide(), add='+')
        except Exception:
            pass

    def show(self, delay=400, auto=True, x=None, y=None):
        if auto and self._after is None:
            try:
                self._after = self.widget.after(delay, self._show_now)
            except Exception:
                pass
        elif not auto:
            self._show_now(x, y)

    def _show_now(self, x=None, y=None):
        self._after = None
        try:
            if self.top is not None and self.top.winfo_exists():
                return
        except Exception:
            pass
        t = self.t
        fnt = _theme.font('small', root=self.widget.winfo_toplevel())
        pad_x, pad_y = 9, 6
        tw = min(self.max_width, draw.text_width(self.text, fnt,
                                                 self.widget.winfo_toplevel()))
        lines = 1
        if tw >= self.max_width:
            lines = 1 + int(len(self.text) / 26)
            tw = self.max_width
        lines = max(1, lines)
        w = int(tw + pad_x * 2)
        h = 15 * lines + pad_y * 2 + (lines - 1) * 3
        top = tk.Toplevel(self.widget)
        top.withdraw()
        try:
            top.overrideredirect(True)
            top.attributes('-topmost', True)
        except Exception:
            pass
        bg = t['text'] if not t['is_dark'] else '#2A2A30'
        fg = '#FFFFFF' if not t['is_dark'] else t['text']
        c = tk.Canvas(top, width=w + 12, height=h + 12, bd=0,
                      highlightthickness=0, bg=self.widget.winfo_toplevel().cget('bg')
                      if False else t['body'])
        c.pack()
        draw.shadow(c, 6, 6, 6 + w, 6 + h, 4, bg=c['bg'], spread=5, steps=4,
                    strength=0.12, dy=2)
        draw.rr(c, 6, 6, 6 + w, 6 + h, 4, fill=bg, outline='')
        draw.text(c, 6 + pad_x, 6 + h / 2.0 + 1, self.text, font=fnt, fill=fg,
                  anchor='w', width=self.max_width)
        if x is None or y is None:
            wx = self.widget.winfo_rootx() + self.widget.winfo_width() // 2
            wy = self.widget.winfo_rooty() - h - 4
        else:
            wx, wy = x, y
        sx = wx - w // 2 - 6
        sy = wy - 6
        c.configure(bg=t['body'])
        top.geometry('%dx%d+%d+%d' % (w + 12, h + 12, max(2, sx), max(2, sy)))
        top.deiconify()
        self.top = top

    def hide(self):
        if self._after is not None:
            try:
                self.widget.after_cancel(self._after)
            except Exception:
                pass
            self._after = None
        if self.top is not None:
            try:
                self.top.destroy()
            except Exception:
                pass
            self.top = None


# ---------------------------------------------------------------------------
# Popover（可放任意内容）
# ---------------------------------------------------------------------------
class NPopover(_BasePopup):
    def __init__(self, widget, width=240, height=120, radius=6, theme=None,
                 backdrop=None, padding=12):
        t = theme if theme is not None else _theme.theme
        backdrop = backdrop or getattr(widget, 'n_bg', None) or base.resolve_bg(widget, t['body'])
        _BasePopup.__init__(self, widget, width, height, radius=radius, shadow=10,
                            backdrop=backdrop, theme=t)
        self.widget = widget
        self.body.configure(bg=t['popup'], padx=padding, pady=padding)

    def open(self, prefer='below', gap=6):
        self.show_at(self.widget, prefer=prefer, gap=gap,
                     x=self.widget.winfo_rootx(),
                     y=self.widget.winfo_rooty() + self.widget.winfo_height() + gap)
        return self


# ---------------------------------------------------------------------------
# 下拉 / 选择 的列表浮层
# ---------------------------------------------------------------------------
class _ListPopup(_BasePopup):
    """选项列表浮层（供 NSelect / NDropdown / NDatePicker 复用）。"""

    ITEM_H = 32
    PAD = 5

    def __init__(self, widget, options, on_select, width=None, theme=None,
                 item_h=32, selected=None, backdrop=None, radius=6,
                 max_height=300, searchable=False):
        self.widget = widget
        self.options = options
        self.on_select = on_select
        self.item_h = item_h
        self.selected = selected
        self._hover_idx = -1
        self._scroll = 0
        self._searchable = searchable
        self._keyword = ''
        t = theme if theme is not None else _theme.theme
        n = len(options)
        h = min(max_height, n * item_h + self.PAD * 2)
        w = width or widget.winfo_width()
        backdrop = backdrop or getattr(widget, 'n_bg', None) or base.resolve_bg(widget, t['body'])
        _BasePopup.__init__(self, widget, w, h, radius=radius, shadow=10,
                            backdrop=backdrop, theme=t)
        self.canvas.bind('<Motion>', self._on_motion)
        self.canvas.bind('<Leave>', self._on_leave)
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<MouseWheel>', self._on_wheel)
        self.canvas.bind('<Button-4>', lambda e: self._scroll_by(-1))
        self.canvas.bind('<Button-5>', lambda e: self._scroll_by(1))
        self.bind('<Up>', lambda e: self._move(-1))
        self.bind('<Down>', lambda e: self._move(1))
        self.bind('<Return>', lambda e: self._commit())
        self.draw_items()

    # -- 绘制 ----------------------------------------------------------
    def visible_count(self):
        return int((self._ph - self.PAD * 2) / self.item_h)

    def _visible_options(self):
        start = self._scroll
        end = start + self.visible_count()
        return list(enumerate(self.options))[start:end]

    def draw_items(self):
        c = self.canvas
        c.delete('all')
        s = self._shadow
        self._draw_bg()
        col_selected = self.t['primary_bg']
        col_hover = self.t['hover']
        y = s + self.PAD
        for idx, opt in self._visible_options():
            label = opt.get('label', '')
            disabled = opt.get('disabled')
            if opt.get('divider'):
                draw.line(c, (s + 8, y + self.item_h / 2.0, s + self._pw - 8,
                              y + self.item_h / 2.0), fill=self.t['divider'])
                y += self.item_h * 0.6
                continue
            if idx == self.selected:
                bg = col_selected
            elif idx == self._hover_idx:
                bg = col_hover
            else:
                bg = ''
            if bg:
                draw.rr(c, s + 4, y + 1, s + self._pw - 4, y + self.item_h - 1, 4,
                        fill=bg, outline='')
            fg = self.t['text_disabled'] if disabled else self.t['text']
            x_text = s + 12
            if opt.get('icon'):
                icons.draw_icon(c, opt['icon'], s + 20, y + self.item_h / 2.0, 15,
                                self.t['text2'])
                x_text = s + 34
            draw.text(c, x_text, y + self.item_h / 2.0 + 1,
                      draw.fit_text(label, self.tf_small(), self._pw - (x_text - s) - 34),
                      font=self.tf_small(), fill=fg, anchor='w')
            if idx == self.selected:
                icons.draw_icon(c, 'check', s + self._pw - 16,
                                y + self.item_h / 2.0, 13, self.t['primary'])
            y += self.item_h
        if len(self.options) > self.visible_count():
            self._draw_scrollbar()

    def _draw_scrollbar(self):
        c = self.canvas
        s = self._shadow
        n = len(self.options)
        vc = self.visible_count()
        track_h = self._ph - self.PAD * 2 - 4
        bar_h = max(20, track_h * vc / float(n))
        top = s + self.PAD + 2 + (track_h - bar_h) * self._scroll / float(max(1, n - vc))
        draw.rr(c, s + self._pw - 6, top, s + self._pw - 3, top + bar_h, 1.5,
                fill=self.t['scrollbar'], outline='')

    def tf_small(self):
        return _theme.font('body', 'normal', self.winfo_toplevel())

    # -- 交互 ----------------------------------------------------------
    def _idx_at(self, y):
        s = self._shadow
        rel = y - s - self.PAD
        if rel < 0:
            return -1
        idx = int(rel / self.item_h) + self._scroll
        if 0 <= idx < len(self.options):
            opt = self.options[idx]
            if opt.get('divider'):
                return -1
            return idx
        return -1

    def _on_motion(self, event):
        idx = self._idx_at(event.y)
        if idx != self._hover_idx:
            self._hover_idx = idx
            self.draw_items()

    def _on_leave(self, event=None):
        if self._hover_idx != -1:
            self._hover_idx = -1
            self.draw_items()

    def _on_click(self, event):
        idx = self._idx_at(event.y)
        if idx < 0:
            return
        opt = self.options[idx]
        if opt.get('disabled'):
            return
        self.selected = idx
        if callable(self.on_select):
            self.on_select(opt, idx)
        self.close()

    def _on_wheel(self, event):
        self._scroll_by(-1 if event.delta > 0 else 1)

    def _scroll_by(self, delta):
        n = len(self.options)
        vc = self.visible_count()
        new = max(0, min(max(0, n - vc), self._scroll + delta))
        if new != self._scroll:
            self._scroll = new
            self.draw_items()

    def _move(self, delta):
        idx = (self.selected if self.selected is not None else -1) + delta
        idx = max(0, min(len(self.options) - 1, idx))
        self.selected = idx
        vc = self.visible_count()
        if idx >= self._scroll + vc:
            self._scroll = idx - vc + 1
        elif idx < self._scroll:
            self._scroll = idx
        self.draw_items()

    def _commit(self):
        if self.selected is not None and 0 <= self.selected < len(self.options):
            opt = self.options[self.selected]
            if callable(self.on_select):
                self.on_select(opt, self.selected)
            self.close()


# ---------------------------------------------------------------------------
# Dropdown（右键 / 点击菜单）
# ---------------------------------------------------------------------------
class NDropdown(object):
    """把一组操作挂在某个控件上，点击 / 右键弹出菜单。"""

    def __init__(self, widget, options, on_select=None, trigger='click',
                 width=None, theme=None, backdrop=None, gap=5):
        self.widget = widget
        self.options = options
        self.on_select = on_select
        self.trigger = trigger
        self.width = width
        self.t = theme if theme is not None else _theme.theme
        self.backdrop = backdrop
        self.gap = gap
        self.popup = None
        self._bind()

    def _bind(self):
        if self.trigger == 'click':
            self.widget.bind('<Button-1>', self.toggle, add='+')
        elif self.trigger == 'right':
            self.widget.bind('<Button-3>', self._popup_at, add='+')
        elif self.trigger == 'hover':
            self.widget.bind('<Enter>', lambda e: self.open(), add='+')

    def _width(self):
        if self.width:
            return self.width
        fnt = _theme.font('body', root=self.widget.winfo_toplevel())
        w = max([draw.text_width(o.get('label', ''), fnt, self.widget.winfo_toplevel())
                 for o in self.options] + [60])
        return int(w + 60)

    def _popup_at(self, event):
        self.open(x=event.x_root, y=event.y_root)

    def toggle(self, event=None):
        if self.popup is not None:
            self.popup.close()
            self.popup = None
        else:
            self.open()
        return 'break'

    def open(self, x=None, y=None):
        if self.popup is not None:
            try:
                self.popup.close()
            except Exception:
                pass
        self.popup = _ListPopup(self.widget, self.options, self._on_pick,
                                width=self._width(), theme=self.t,
                                backdrop=self.backdrop)
        if x is None:
            self.popup.show_at(self.widget, x=self.widget.winfo_rootx(),
                               y=self.widget.winfo_rooty() + self.widget.winfo_height() + self.gap)
        else:
            self.popup.show_at(self.widget, x=x, y=y, focus=False)
        return self.popup

    def _on_pick(self, option, idx):
        self.popup = None
        if callable(self.on_select):
            self.on_select(option.get('key', idx), option)


# ---------------------------------------------------------------------------
# Modal
# ---------------------------------------------------------------------------
class NModal(object):
    """默认样式的对话框：遮罩 + 居中卡片 + 底部操作按钮。

    用法::

        NModal(root, '删除确认', '确定要删除这条记录吗？',
               on_result=lambda ok: print(ok)).show()

    也可以传入 builder(parent) 自定义内容区域。
    """

    def __init__(self, master, title='提示', content='', width=420,
                 positive_text='确定', negative_text='取消', on_result=None,
                 builder=None, closable=True, theme=None, height=None,
                 show_footer=True, icon=None):
        self.master = master
        self.root = master.winfo_toplevel()
        self.t = theme if theme is not None else _theme.theme
        self.title = title
        self.content = content
        self.width = width
        self._height = height
        self.positive_text = positive_text
        self.negative_text = negative_text
        self.on_result = on_result
        self.builder = builder
        self.closable = closable
        self.show_footer = show_footer
        self.icon = icon
        self.layer = None
        self.card = None
        self.body = None
        self._result = None

    # ------------------------------------------------------------------
    def show(self):
        t = self.t
        root = self.root
        w = max(root.winfo_width(), 400)
        h = max(root.winfo_height(), 300)
        cw = self.width
        pad = 22
        content_h = 0
        if self.content:
            fnt = _theme.font('body', root=root)
            content_h = 24 * (1 + int(draw.text_width(self.content, fnt, root) / (cw - pad * 2)))
        ch = self._height or (96 + content_h + (56 if self.show_footer else 0))

        self.layer = tk.Canvas(root, width=w, height=h, bd=0, highlightthickness=0,
                               bg=t['body'])
        self.layer.place(x=0, y=0, relwidth=1, relheight=1)
        _top(self.layer)
        self._card_geom = ((w - cw) / 2.0, (h - ch) / 2.0, cw, ch)
        self._draw_layer(w, h)
        self.layer.bind('<Button-1>', self._on_layer_click)
        self.layer.bind('<Configure>', lambda e: self._draw_layer(e.width, e.height))

        # 内容区（内缩 4px，保证圆角不被方形 Frame 覆盖）
        self._inset = 4
        self.body = tk.Frame(self.layer, bg=t['card'], bd=0, highlightthickness=0)
        self._win = self.layer.create_window(self._card_geom[0] + self._inset,
                                            self._card_geom[1] + self._inset,
                                            window=self.body, anchor='nw',
                                            width=cw - self._inset * 2,
                                            height=ch - self._inset * 2,
                                            tags=('bodywin',))
        self._build_body(cw - self._inset * 2, ch - self._inset * 2, pad)
        try:
            self.root.bind('<Escape>', self._on_esc, add='+')
        except Exception:
            pass
        return self

    def _draw_layer(self, w, h):
        c = self.layer
        c.delete('mask')
        c.delete('cardface')
        c.create_rectangle(0, 0, w, h, fill='#000000', stipple='gray50',
                           outline='', tags=('mask',))
        c.tag_lower('mask')
        g = getattr(self, '_card_geom', None)
        if not g:
            return
        x, y, cw, ch = g
        if x < 0 or y < 0 or x + cw > w or y + ch > h:
            x = max(0, (w - cw) / 2.0)
            y = max(0, (h - ch) / 2.0)
            self._card_geom = (x, y, cw, ch)
        draw.rr(c, x, y, x + cw, y + ch, 10, fill=self.t['card'],
                outline=self.t['border'], width=1, tags=('cardface',))
        if getattr(self, '_win', None) is not None:
            c.coords(self._win, x + self._inset, y + self._inset)

    def _build_body(self, cw, ch, pad):
        t = self.t
        f = self.body
        f.configure(padx=0, pady=0)
        inner = tk.Frame(f, bg=t['card'])
        inner.pack(fill='both', expand=True)
        head = tk.Frame(inner, bg=t['card'], height=56)
        head.pack(fill='x')
        head.pack_propagate(False)
        title_fnt = _theme.font('large', 'bold', self.root)
        lbl = tk.Label(head, text=self.title, bg=t['card'], fg=t['text'],
                       font=title_fnt, anchor='w')
        lbl.pack(side='left', padx=(pad, 0), pady=(18, 0))

        if self.closable:
            close = tk.Label(head, text=u'\u00d7', bg=t['card'], fg=t['text3'],
                             font=_theme.font('large', root=self.root))
            close.place(relx=1.0, x=-pad + 4, y=16)
            close.bind('<Button-1>', lambda e: self.close(False))
            close.bind('<Enter>', lambda e: close.configure(fg=t['text']))
            close.bind('<Leave>', lambda e: close.configure(fg=t['text3']))

        if self.builder is not None:
            content_wrap = tk.Frame(inner, bg=t['card'])
            content_wrap.pack(fill='both', expand=True, padx=pad, pady=(4, 0))
            self.builder(content_wrap)
        elif self.content:
            msg = tk.Label(inner, text=self.content, bg=t['card'], fg=t['text2'],
                           font=_theme.font('body', root=self.root), anchor='w',
                           justify='left', wraplength=cw - pad * 2)
            msg.pack(fill='x', padx=pad, pady=(2, 0))

        if self.show_footer:
            foot = tk.Frame(inner, bg=t['card'], height=64)
            foot.pack(side='bottom', fill='x')
            foot.pack_propagate(False)
            if self.negative_text:
                neg = NButton(foot, self.negative_text, type='default',
                              command=lambda: self.close(False))
                neg.pack(side='right', padx=(8, pad), pady=(14, 0))
            pos = NButton(foot, self.positive_text, type='primary',
                          command=lambda: self.close(True))
            pos.pack(side='right', pady=(14, 0))
            self.positive_btn = pos

    def _on_esc(self, event=None):
        if self.closable:
            self.close(False)

    def _on_layer_click(self, event):
        if not self.closable or self.body is None:
            return
        bx = self.body.winfo_x()
        by = self.body.winfo_y()
        if not (bx <= event.x <= bx + self.body.winfo_width() and
                by <= event.y <= by + self.body.winfo_height()):
            self.close(False)

    def close(self, result=None):
        self._result = result
        try:
            self.root.unbind('<Escape>')
        except Exception:
            pass
        if self.layer is not None:
            try:
                self.layer.destroy()
            except Exception:
                pass
            self.layer = None
        if callable(self.on_result):
            self.on_result(result)

    @classmethod
    def confirm(cls, master, title, content, on_ok=None, **kwargs):
        def _res(ok):
            if ok and callable(on_ok):
                on_ok()
        return cls(master, title, content, on_result=_res, **kwargs).show()


# ---------------------------------------------------------------------------
# Drawer
# ---------------------------------------------------------------------------
class NDrawer(object):
    """从右侧滑出的抽屉面板。"""

    def __init__(self, master, title='', width=380, builder=None, content='',
                 theme=None, closable=True, on_close=None):
        self.master = master
        self.root = master.winfo_toplevel()
        self.t = theme if theme is not None else _theme.theme
        self.title = title
        self.width = width
        self.builder = builder
        self.content = content
        self.closable = closable
        self.on_close = on_close
        self.layer = None
        self.body = None
        self._x = 0

    def show(self):
        t = self.t
        root = self.root
        w = max(root.winfo_width(), 400)
        h = max(root.winfo_height(), 300)
        self.layer = tk.Canvas(root, width=w, height=h, bd=0, highlightthickness=0,
                               bg=t['body'])
        self.layer.place(x=0, y=0, relwidth=1, relheight=1)
        _top(self.layer)
        self.layer.create_rectangle(0, 0, w, h, fill='#000000', stipple='gray25',
                                    outline='', tags='mask')
        self.layer.bind('<Button-1>', self._on_click)
        self.layer.bind('<Configure>', lambda e: self._on_resize(e.width, e.height))
        self.body = tk.Frame(self.layer, bg=t['card'], bd=0, highlightthickness=0)
        self.layer.create_window(w, 0, window=self.body, anchor='nw',
                                 width=self.width, height=h, tags='panel')
        self._build_body(h)
        self._w, self._h = w, h
        self._animate(w, w - self.width)
        try:
            self.root.bind('<Escape>', lambda e: self.close(), add='+')
        except Exception:
            pass
        return self

    def _build_body(self, h):
        t = self.t
        head = tk.Frame(self.body, bg=t['card'], height=58)
        head.pack(fill='x')
        head.pack_propagate(False)
        tk.Label(head, text=self.title, bg=t['card'], fg=t['text'],
                 font=_theme.font('large', 'bold', self.root),
                 anchor='w').pack(side='left', padx=(20, 0), pady=(18, 0))
        if self.closable:
            close = tk.Label(head, text=u'\u00d7', bg=t['card'], fg=t['text3'],
                             font=_theme.font('large', root=self.root))
            close.pack(side='right', padx=(0, 18), pady=(14, 0))
            close.bind('<Button-1>', lambda e: self.close())
        tk.Frame(self.body, bg=t['divider'], height=1).pack(fill='x')
        wrap = tk.Frame(self.body, bg=t['card'])
        wrap.pack(fill='both', expand=True, padx=20, pady=16)
        if self.builder is not None:
            self.builder(wrap)
        elif self.content:
            tk.Label(wrap, text=self.content, bg=t['card'], fg=t['text2'],
                     font=_theme.font('body', root=self.root), justify='left',
                     anchor='nw', wraplength=self.width - 40).pack(fill='both')

    def _animate(self, cur, target):
        step = max(18, abs(target - cur) // 3)
        nxt = cur - step if cur > target else cur + step
        if nxt < target:
            nxt = target
        self.layer.coords('panel', nxt, 0)
        if nxt != target:
            self.layer.after(12, lambda: self._animate(nxt, target))

    def _on_resize(self, w, h):
        self.layer.coords('panel', self.width and w - self.width, 0)
        self.layer.coords('mask', 0, 0, w, h)

    def _on_click(self, event):
        if event.x < self.layer.winfo_width() - self.width:
            self.close()

    def close(self):
        try:
            self.root.unbind('<Escape>')
        except Exception:
            pass
        if self.layer is not None:
            try:
                self.layer.destroy()
            except Exception:
                pass
            self.layer = None
        if callable(self.on_close):
            self.on_close()


# ---------------------------------------------------------------------------
# 全局消息提示
# ---------------------------------------------------------------------------
_ICON_OF = {'info': 'info', 'success': 'success', 'warning': 'warning',
            'error': 'error', 'loading': None}


class _Message(object):
    def __init__(self):
        self._items = []

    def _show(self, text, type_='info', duration=3000, root=None):
        t = _theme.theme
        root = root or getattr(tk, '_default_root', None)
        if root is None:
            return None
        root = root.winfo_toplevel()
        fnt = _theme.font('body', root=root)
        tw = draw.text_width(text, fnt, root)
        w = int(min(520, tw + 62))
        h = 44
        top = tk.Toplevel(root)
        top.withdraw()
        try:
            top.overrideredirect(True)
            top.attributes('-topmost', True)
        except Exception:
            pass
        c = tk.Canvas(top, width=w + 24, height=h + 24, bd=0, highlightthickness=0,
                      bg=t['body'])
        c.pack()
        draw.shadow(c, 12, 10, 12 + w, 10 + h, 5, bg=t['body'], spread=10,
                    steps=5, strength=0.10, dy=3)
        draw.rr(c, 12, 10, 12 + w, 10 + h, 5, fill=t['card'], outline=t['border'])
        col = t[type_] if type_ in t else t['info']
        if type_ == 'loading':
            draw.spinner(c, 30, 10 + h / 2.0, 15, t['primary'], angle=0)
        else:
            icons.draw_icon(c, _ICON_OF.get(type_, 'info'), 30, 10 + h / 2.0, 17, col)
        draw.text(c, 46, 10 + h / 2.0 + 1, text, font=fnt, fill=t['text'], anchor='w')
        sw = root.winfo_screenwidth()
        rw = root.winfo_rootx() + root.winfo_width() // 2
        x = rw - (w + 24) // 2
        base_y = root.winfo_rooty() + 24
        y = base_y + len(self._items) * (h + 30)
        top.geometry('%dx%d+%d+%d' % (w + 24, h + 24, max(4, x), max(4, y)))
        top.deiconify()
        item = {'win': top, 'h': h, 'y': y}
        self._items.append(item)
        if duration:
            top.after(duration, lambda: self._dismiss(item))
        return top

    def _dismiss(self, item):
        try:
            item['win'].destroy()
        except Exception:
            pass
        if item in self._items:
            self._items.remove(item)
        self._relayout()

    def _relayout(self):
        root = getattr(tk, '_default_root', None)
        if root is None:
            return
        y = root.winfo_rooty() + 24
        for it in self._items:
            try:
                it['win'].geometry('+%d+%d' % (it['win'].winfo_x(), y))
            except Exception:
                pass
            y += it['h'] + 30

    def info(self, text, duration=3000, root=None):
        return self._show(text, 'info', duration, root)

    def success(self, text, duration=3000, root=None):
        return self._show(text, 'success', duration, root)

    def warning(self, text, duration=3500, root=None):
        return self._show(text, 'warning', duration, root)

    def error(self, text, duration=4000, root=None):
        return self._show(text, 'error', duration, root)

    def loading(self, text, duration=0, root=None):
        return self._show(text, 'loading', duration, root)


class _Notification(object):
    def show(self, title, content='', type_='info', duration=4500, root=None):
        t = _theme.theme
        root = root or getattr(tk, '_default_root', None)
        if root is None:
            return None
        root = root.winfo_toplevel()
        w, h = 320, 96 if content else 64
        top = tk.Toplevel(root)
        top.withdraw()
        try:
            top.overrideredirect(True)
            top.attributes('-topmost', True)
        except Exception:
            pass
        c = tk.Canvas(top, width=w + 24, height=h + 24, bd=0, highlightthickness=0,
                      bg=t['body'])
        c.pack()
        draw.shadow(c, 12, 10, 12 + w, 10 + h, 6, bg=t['body'], spread=11,
                    steps=5, strength=0.11, dy=3)
        draw.rr(c, 12, 10, 12 + w, 10 + h, 6, fill=t['card'], outline=t['border'])
        col = t[type_] if type_ in t else t['info']
        icons.draw_icon(c, _ICON_OF.get(type_, 'info'), 34, 10 + 22, 18, col)
        draw.text(c, 52, 10 + 22, title, font=_theme.font('body', 'bold', root),
                  fill=t['text'], anchor='w')
        if content:
            draw.text(c, 52, 10 + 46, content, font=_theme.font('small', root=root),
                      fill=t['text2'], anchor='w', width=w - 70)
        close = tk.Label(top, text=u'\u00d7', bg=t['card'], fg=t['text3'])
        close.place(x=w - 8, y=14)

        def _kill(e=None):
            try:
                top.destroy()
            except Exception:
                pass
        close.bind('<Button-1>', _kill)
        x = root.winfo_rootx() + root.winfo_width() - w - 34
        y = root.winfo_rooty() + 20
        top.geometry('%dx%d+%d+%d' % (w + 24, h + 24, max(4, x), max(4, y)))
        top.deiconify()
        if duration:
            top.after(duration, _kill)
        return top

    def info(self, title, content='', duration=4500):
        return self.show(title, content, 'info', duration)

    def success(self, title, content='', duration=4500):
        return self.show(title, content, 'success', duration)

    def warning(self, title, content='', duration=5000):
        return self.show(title, content, 'warning', duration)

    def error(self, title, content='', duration=6000):
        return self.show(title, content, 'error', duration)


message = _Message()
notification = _Notification()
