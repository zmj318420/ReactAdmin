# -*- coding: utf-8 -*-
"""
naive_tk.display
================

展示类组件：
NCard / NTag / NBadge / NAvatar / NDivider / NAlert / NProgress
NStatistic / NEmpty / NResult / NSkeleton / NLoading
"""

import tkinter as tk

from . import base, draw, icons
from . import theming as _theme
from .button import NButton

__all__ = ['NCard', 'NTag', 'NBadge', 'NAvatar', 'NDivider', 'NAlert', 'NProgress',
           'NStatistic', 'NEmpty', 'NResult', 'NSkeleton', 'NLoading']


# ---------------------------------------------------------------------------
# 卡片
# ---------------------------------------------------------------------------
class NCard(tk.Frame):
    """圆角卡片容器：标题 / 副标题 / 右上角操作 / 内容区。

    ``card.body`` 是内容容器，往里 pack / grid 你的组件即可。
    """

    def __init__(self, master, title=None, subtitle=None, extra=None, padding=20,
                 radius=8, bordered=True, shadow=False, hoverable=False,
                 theme=None, bg=None, height=None, width=None):
        self.t = theme if theme is not None else _theme.theme
        self._card_bg = self.t['card'] if bg is None else bg
        tk.Frame.__init__(self, master, bg=self._card_bg, bd=0,
                          highlightthickness=0)
        self.n_bg = self._card_bg
        self._radius = radius
        self._bordered = bordered
        self._shadow = shadow
        self._hoverable = hoverable
        self._hover = False
        self._padding = padding
        if height:
            self.configure(height=height)
            if width:
                self.configure(width=width)
            self.pack_propagate(False)
        self.canvas = tk.Canvas(self, bd=0, highlightthickness=0, bg=self._card_bg)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self._wrap = tk.Frame(self, bg=self._card_bg)
        self._wrap.pack(fill='both', expand=True, padx=padding, pady=padding)
        if width and not height:
            sp = tk.Frame(self._wrap, bg=self._card_bg, height=1,
                          width=max(10, int(width) - 2 * padding))
            sp.pack_propagate(False)
            sp.pack(fill='x')
            self._spacer = sp

        self._title = title
        self._subtitle = subtitle
        self.header = None
        if title or subtitle or extra is not None:
            self.header = tk.Frame(self._wrap, bg=self._card_bg)
            self.header.pack(fill='x', pady=(0, 12))
            left = tk.Frame(self.header, bg=self._card_bg)
            left.pack(side='left', fill='x', expand=True)
            if title:
                self.title_label = tk.Label(left, text=title, bg=self._card_bg,
                                            fg=self.t['text'], anchor='w',
                                            font=_theme.font('large', 'bold'))
                self.title_label.pack(anchor='w')
            if subtitle:
                self.subtitle_label = tk.Label(left, text=subtitle, bg=self._card_bg,
                                               fg=self.t['text3'], anchor='w',
                                               font=_theme.font('small'))
                self.subtitle_label.pack(anchor='w', pady=(3, 0))
            self.extra = tk.Frame(self.header, bg=self._card_bg)
            self.extra.pack(side='right')
            if extra is not None:
                if isinstance(extra, str):
                    tk.Label(self.extra, text=extra, bg=self._card_bg,
                             fg=self.t['text3'],
                             font=_theme.font('small')).pack()
        self.body = tk.Frame(self._wrap, bg=self._card_bg)
        self.body.pack(fill='both', expand=True)
        self.canvas.bind('<Configure>', lambda e: self._draw())
        if hoverable:
            for w in (self, self.canvas):
                w.bind('<Enter>', self._on_enter, add='+')
                w.bind('<Leave>', self._on_leave, add='+')
        self.after(10, self._draw)
        _theme.on_theme_change(self)

    def _ntk_apply_theme(self):
        self._card_bg = self.t['card']
        self.n_bg = self._card_bg
        self.configure(bg=self._card_bg)
        self.canvas.configure(bg=self._card_bg)
        for w in self._walk(self):
            try:
                w.configure(bg=self._card_bg)
            except Exception:
                pass
        self._draw()

    def _walk(self, w):
        yield w
        for c in w.winfo_children():
            if isinstance(c, (tk.Frame, tk.Label)):
                for x in self._walk(c):
                    yield x

    def _on_enter(self, event=None):
        self._hover = True
        self._draw()

    def _on_leave(self, event=None):
        self._hover = False
        self._draw()

    def _draw(self):
        c = self.canvas
        try:
            w, h = c.winfo_width(), c.winfo_height()
        except Exception:
            return
        if w < 4 or h < 4:
            return
        c.delete('all')
        t = self.t
        if self._shadow:
            draw.shadow(c, 2, 2, w - 2, h - 2, self._radius, bg=self._card_bg,
                        spread=8, steps=5, strength=0.09, dy=2)
        border = t['border']
        if self._hover and self._hoverable:
            border = t['primary_hover']
        elif self._hover and self._bordered:
            border = t['border_strong']
        draw.rr(c, 1, 1, w - 1, h - 1, self._radius, fill=self._card_bg,
                outline=border if self._bordered else '', width=1)


# ---------------------------------------------------------------------------
# 标签
# ---------------------------------------------------------------------------
class NTag(base.NWidget):
    """标签 / 徽标文字块。"""

    hoverable = True

    def __init__(self, master, text='', type='default', size='medium',
                 round=False, bordered=False, closable=False, on_close=None,
                 theme=None, **kwargs):
        self._text = text
        self._type = type
        self._closable = closable
        self._on_close = on_close
        self._fnt = None
        h = {'small': 20, 'medium': 24, 'large': 28}.get(size, 24)
        base.NWidget.__init__(self, master, width=10, height=h, theme=theme, **kwargs)
        self._fnt = self.tf('small' if size != 'large' else 'body')
        self._pad = 8 if size != 'large' else 10
        self._round = round
        tw = draw.text_width(text, self._fnt, self.winfo_toplevel())
        w = int(tw + self._pad * 2 + (16 if closable else 0))
        self.configure(width=max(w, h))
        self._radius = h / 2.0 if round else 4
        self.bind('<Button-1>', self._click, add='+')

    def _colors(self):
        t = self.t
        if self._type == 'default':
            return t['fill'], t['text2'], ''
        col = t.get(self._type, t['text2'])
        bg = t.get(self._type + '_bg', draw.mix(t['card'], col, 0.12))
        txt = t.get(self._type + '_text', col)
        return bg, txt, ''

    def draw(self):
        w, h = self._cw, self._ch
        if w < 4:
            return
        bg, fg, _ = self._colors()
        if self._type == 'default' and self._hover:
            bg = self.t['pressed']
        self.rr(1, 1, w - 1, h - 1, self._radius, fill=bg, outline='')
        tw = draw.text_width(self._text, self._fnt, self.winfo_toplevel())
        if self._closable:
            draw.text(self, self._pad + tw / 2.0, h / 2.0 + 1, self._text,
                      font=self._fnt, fill=fg, anchor='c')
            cx = w - self._pad - 4
            draw.text(self, cx, h / 2.0, u'\u00d7', font=self._fnt, fill=fg, anchor='c')
        else:
            draw.text(self, w / 2.0, h / 2.0 + 1, self._text, font=self._fnt,
                      fill=fg, anchor='c')

    def _click(self, event):
        if self._closable and event.x > self._cw - self._pad - 14:
            if callable(self._on_close):
                self._on_close()
            else:
                self.destroy()
        elif callable(getattr(self, 'command', None)):
            self.command()

    def set_text(self, text):
        self._text = text
        self.redraw()
        return self


class NBadge(base.NWidget):
    """数字 / 圆点角标，可单独使用，也可放在头像、图标右上角。"""

    def __init__(self, master, text='', dot=False, max_value=99, type='error',
                 theme=None, **kwargs):
        self._text = str(text)
        if not dot and self._text.isdigit() and int(self._text) > max_value:
            self._text = '%d+' % max_value
        self._dot = dot
        self._type = type
        if dot:
            w, h = 8, 8
        else:
            tw = draw.text_width(self._text, _theme.font('tiny', root=master.winfo_toplevel()))
            w = int(max(18, tw + 10))
            h = 18
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme, **kwargs)

    def draw(self):
        w, h = self._cw, self._ch
        if w < 2:
            return
        col = self.t.get(self._type, self.t['error'])
        if self._dot:
            draw.circle(self, w / 2.0, h / 2.0, min(w, h) / 2.0, fill=col, outline='')
        else:
            self.rr(0, 0, w, h, h / 2.0, fill=col, outline='')
            draw.text(self, w / 2.0, h / 2.0 + 1, self._text,
                      font=_theme.font('tiny', 'bold', self.winfo_toplevel()),
                      fill='#FFFFFF', anchor='c')


class NAvatar(base.NWidget):
    """圆形头像：文字缩写 / 图标 / 图片。"""

    def __init__(self, master, text='', icon=None, size=40, round=True, bg=None,
                 color=None, theme=None, **kwargs):
        self._text = text
        self._icon = icon
        self._size = size
        self._round = round
        self._color = color or (bg if bg else '#18A058')
        base.NWidget.__init__(self, master, width=size, height=size, theme=theme, **kwargs)

    def draw(self):
        s = min(self._cw, self._ch)
        if s < 4:
            return
        col = self._color
        if self._round:
            draw.circle(self, self._cw / 2.0, self._ch / 2.0, s / 2.0, fill=col, outline='')
        else:
            self.rr(0, 0, s, s, s * 0.22, fill=col, outline='')
        fg = '#FFFFFF' if not draw.is_light(col) else '#1F2329'
        if self._icon:
            self.icon(self._icon, self._cw / 2.0, self._ch / 2.0, s * 0.55, fg)
        elif self._text:
            txt = self._text
            size = 'body' if s >= 36 else ('small' if s >= 26 else 'tiny')
            draw.text(self, self._cw / 2.0, self._ch / 2.0 + 1, txt,
                      font=self.tf(size, 'bold'), fill=fg, anchor='c')


class NDivider(base.NWidget):
    """分割线，可带标题。"""

    def __init__(self, master, text=None, vertical=False, dashed=False,
                 size=60, width=300, height=None, theme=None, **kwargs):
        self._text = text
        self._dashed = dashed
        self._vertical = vertical
        if vertical:
            base.NWidget.__init__(self, master, width=1, height=height or size,
                                  theme=theme, **kwargs)
        else:
            base.NWidget.__init__(self, master, width=width,
                                  height=height or 24 if text else 1,
                                  theme=theme, **kwargs)

    def draw(self):
        w, h = self._cw, self._ch
        t = self.t
        if self._vertical:
            x = w / 2.0
            if self._dashed:
                self.create_line(x, 0, x, h, fill=t['divider'], dash=(4, 4))
            else:
                self.create_line(x, 0, x, h, fill=t['divider'])
            return
        if not self._text:
            y = h / 2.0
            if self._dashed:
                self.create_line(0, y, w, y, fill=t['divider'], dash=(4, 4))
            else:
                self.create_line(0, y, w, y, fill=t['divider'])
            return
        fnt = self.tf('small')
        tw = draw.text_width(self._text, fnt, self.winfo_toplevel())
        cx = w / 2.0
        y = h / 2.0
        self.create_line(0, y, cx - tw / 2.0 - 10, y, fill=t['divider'])
        self.create_line(cx + tw / 2.0 + 10, y, w, y, fill=t['divider'])
        draw.text(self, cx, y + 1, self._text, font=fnt, fill=t['text3'], anchor='c')


class NAlert(base.NWidget):
    """提示条。"""

    hoverable = True

    def __init__(self, master, title='', content='', type='info', closable=False,
                 bordered=True, show_icon=True, width=None, theme=None, **kwargs):
        self._title = title
        self._content = content
        self._type = type
        self._closable = closable
        self._bordered = bordered
        self._show_icon = show_icon
        fnt = _theme.font('body', root=master.winfo_toplevel())
        pad = 14
        avail = (width or 420) - pad * 2 - (26 if show_icon else 0)
        lines = 1
        if content:
            lines = max(1, 1 + int(draw.text_width(content, fnt,
                                                   master.winfo_toplevel()) / max(40, avail)))
        if title and content:
            h = 42 + lines * 20
        elif content:
            h = 24 + lines * 20
        else:
            h = 44
        base.NWidget.__init__(self, master, width=width or 420, height=h, theme=theme, **kwargs)
        if closable:
            self.bind('<Button-1>', self._maybe_close, add='+')

    def _maybe_close(self, event):
        if event.x > self._cw - 34:
            self.destroy()

    def draw(self):
        w, h = self._cw, self._ch
        if w < 10:
            return
        t = self.t
        col = t.get(self._type, t['info'])
        bg = t.get(self._type + '_bg', draw.mix(t['card'], col, 0.10))
        txt = t.get(self._type + '_text', col)
        outline = draw.mix(t['card'], col, 0.28) if self._bordered else ''
        self.rr(1, 1, w - 1, h - 1, 6, fill=bg, outline=outline, width=1)
        x = 14
        if self._show_icon:
            icons.draw_icon(self, self._type if self._type in icons.ICONS else 'info',
                            x + 8, h / 2.0, 17, col)
            x += 26
        y = 12
        if self._title:
            draw.text(self, x, y + 1, self._title, font=self.tf('body', 'bold'),
                      fill=t['text'], anchor='nw')
            y += 22
        if self._content:
            draw.text(self, x, y + 1, self._content, font=self.tf('small'),
                      fill=txt if not self._title else t['text2'], anchor='nw',
                      width=w - x - 36)
        if self._closable:
            draw.text(self, w - 18, h / 2.0, u'\u00d7', font=self.tf('large'),
                      fill=draw.mix(txt, bg, 0.25), anchor='c')


# ---------------------------------------------------------------------------
# 进度
# ---------------------------------------------------------------------------
class NProgress(base.NWidget):
    """进度条 / 环形进度。"""

    def __init__(self, master, value=0, type='line', status=None, height=None,
                 width=240, show_indicator=True, stroke=8, theme=None, **kwargs):
        self._value = max(0, min(100, value))
        self._type = type
        self._status = status
        self._show = show_indicator
        self._stroke = stroke
        if type == 'circle':
            base.NWidget.__init__(self, master, width=width if width != 240 else 96,
                                  height=width if width != 240 else 96, theme=theme, **kwargs)
        else:
            base.NWidget.__init__(self, master, width=width, height=height or 22,
                                  theme=theme, **kwargs)

    def _color(self):
        t = self.t
        if self._status:
            return t.get(self._status, t['primary'])
        return t['primary']

    def draw(self):
        w, h = self._cw, self._ch
        t = self.t
        if w < 6 or h < 6:
            return
        col = self._color()
        if self._type == 'circle':
            s = min(w, h) - 4
            cx, cy = w / 2.0, h / 2.0
            r = s / 2.0
            st = self._stroke
            self.create_oval(cx - r + st / 2, cy - r + st / 2, cx + r - st / 2,
                             cy + r - st / 2, outline=draw.mix(t['input'], t['border'], 0.85),
                             width=st)
            if self._value > 0:
                self.create_arc(cx - r + st / 2, cy - r + st / 2, cx + r - st / 2,
                                cy + r - st / 2, start=90, extent=-self._value * 3.6,
                                style='arc', outline=col, width=st)
            draw.text(self, cx, cy + 1, '%d%%' % int(self._value),
                      font=self.tf('body', 'bold'), fill=t['text'], anchor='c')
            return
        bar_h = 8
        y = h / 2.0
        tw = 0
        if self._show:
            tw = 44
        track_w = w - tw
        self.rr(0, y - bar_h / 2.0, track_w, y + bar_h / 2.0, bar_h / 2.0,
                fill=draw.mix(t['input'], t['border'], 0.8), outline='')
        bw = track_w * self._value / 100.0
        if bw > 0:
            bw = max(bw, bar_h)
            self.rr(0, y - bar_h / 2.0, bw, y + bar_h / 2.0, bar_h / 2.0,
                    fill=col, outline='')
        if self._show:
            draw.text(self, w, y + 1, '%d%%' % int(self._value), font=self.tf('small'),
                      fill=t['text2'], anchor='e')

    def set_value(self, v):
        self._value = max(0, min(100, v))
        self.redraw()
        return self


class NStatistic(base.NWidget):
    """数值展示。"""

    def __init__(self, master, label='', value='0', prefix=None, suffix=None,
                 width=170, theme=None, **kwargs):
        self._label = label
        self._value = str(value)
        self._prefix = prefix
        self._suffix = suffix
        base.NWidget.__init__(self, master, width=width, height=66, theme=theme, **kwargs)

    def draw(self):
        t = self.t
        w = self._cw
        if self._label:
            draw.text(self, 0, 10, self._label, font=self.tf('small'),
                      fill=t['text3'], anchor='w')
        y = 40 if self._label else 22
        x = 0
        if self._prefix:
            pw = draw.text_width(self._prefix, self.tf('small'), self.winfo_toplevel())
            draw.text(self, x, y + 4, self._prefix, font=self.tf('small'),
                      fill=t['text2'], anchor='w')
            x += pw + 4
        draw.text(self, x, y, self._value, font=self.tf('h3', 'bold'), fill=t['text'],
                  anchor='w')
        if self._suffix:
            vw = draw.text_width(self._value, self.tf('h3', 'bold'), self.winfo_toplevel())
            draw.text(self, x + vw + 4, y + 4, self._suffix, font=self.tf('small'),
                      fill=t['text2'], anchor='w')

    def set_value(self, v):
        self._value = str(v)
        self.redraw()
        return self


class NEmpty(base.NWidget):
    """空状态。"""

    def __init__(self, master, text='暂无数据', description=None, width=280,
                 height=160, theme=None, **kwargs):
        self._text = text
        self._desc = description
        base.NWidget.__init__(self, master, width=width, height=height, theme=theme, **kwargs)

    def draw(self):
        w, h = self._cw, self._ch
        t = self.t
        cx = w / 2.0
        cy = h / 2.0 - (12 if self._desc else 0)
        # 简笔画：一个空盒子
        bx, by = cx - 26, cy - 30
        self.rr(bx, by, bx + 52, by + 34, 4, fill='', outline=t['text3'], width=1.6)
        self.create_line(bx, by + 12, bx + 52, by + 12, fill=t['text3'], width=1.6)
        self.create_line(bx + 16, by - 8, bx + 36, by - 8, fill=t['text3'], width=1.6)
        self.create_line(bx + 16, by - 8, bx + 12, by, fill=t['text3'], width=1.6)
        self.create_line(bx + 36, by - 8, bx + 40, by, fill=t['text3'], width=1.6)
        draw.text(self, cx, cy + 34, self._text, font=self.tf('body'),
                  fill=t['text3'], anchor='c')
        if self._desc:
            draw.text(self, cx, cy + 54, self._desc, font=self.tf('small'),
                      fill=t['text3'], anchor='c')


class NResult(base.NWidget):
    """结果页：图标 + 标题 + 描述 + 操作区（frame）。"""

    def __init__(self, master, status='success', title='操作成功', description='',
                 width=420, theme=None, **kwargs):
        self._status = status
        self._title = title
        self._desc = description
        base.NWidget.__init__(self, master, width=width, height=190, theme=theme, **kwargs)
        self.actions = tk.Frame(self, bg=self.n_bg)
        self.actions.place(relx=0.5, y=152, anchor='n')

    def draw(self):
        w = self._cw
        t = self.t
        cx = w / 2.0
        col = t.get(self._status, t['success'])
        bg = t.get(self._status + '_bg', draw.mix(t['card'], col, 0.12))
        draw.circle(self, cx, 46, 26, fill=bg, outline='')
        icon = {'success': 'success', 'error': 'error', 'warning': 'warning',
                'info': 'info', '404': 'error', '403': 'lock'}.get(self._status, 'success')
        icons.draw_icon(self, icon, cx, 46, 28, col)
        draw.text(self, cx, 92, self._title, font=self.tf('h3', 'bold'),
                  fill=t['text'], anchor='c')
        if self._desc:
            draw.text(self, cx, 118, self._desc, font=self.tf('small'),
                      fill=t['text3'], anchor='c', width=w - 40)


class NSkeleton(base.NWidget):
    """骨架屏占位。"""

    def __init__(self, master, rows=3, width=320, avatar=False, theme=None, **kwargs):
        self._rows = rows
        self._avatar = avatar
        h = rows * 20 + (18 if avatar else 0) + 8
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme, **kwargs)
        self._phase = 0
        self._loop()

    def _loop(self):
        if not self.winfo_exists():
            return
        self._phase = (self._phase + 1) % 2
        self.redraw()
        self.after(700, self._loop)

    def draw(self):
        t = self.t
        base_col = t['fill'] if self._phase else draw.mix(t['fill'], t['border'], 0.5)
        w = self._cw
        y = 4
        if self._avatar:
            draw.circle(self, 20, y + 16, 16, fill=base_col, outline='')
            x = 46
        else:
            x = 0
        for i in range(self._rows):
            rw = (w - x) * (0.95 if i % 2 == 0 else 0.7)
            self.rr(x, y + 8, x + rw, y + 22, 4, fill=base_col, outline='')
            y += 20
        if self._avatar:
            self.rr(46, 40, min(w, 46 + (w - 46) * 0.6), 54, 4, fill=base_col, outline='')


class NLoading(base.NWidget):
    """加载指示器（旋转圆弧）。"""

    def __init__(self, master, text='', size=22, color=None, width=None,
                 height=None, theme=None, **kwargs):
        self._text = text
        self._size = size
        self._color = color
        self._angle = 0
        fnt = _theme.font('body', root=master.winfo_toplevel())
        tw = draw.text_width(text, fnt, master.winfo_toplevel()) if text else 0
        w = width or int(size + (tw + 10 if tw else 0))
        h = height or max(size + 8, 34)
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme, **kwargs)
        self._loop()

    def _loop(self):
        if not self.winfo_exists():
            return
        self._angle = (self._angle - 40) % 360
        self.redraw()
        self.after(45, self._loop)

    def draw(self):
        h = self._ch
        col = self._color or self.t['primary']
        cy = h / 2.0
        draw.spinner(self, self._size / 2.0 + 2, cy, self._size, col, angle=self._angle)
        if self._text:
            draw.text(self, self._size + 10, cy + 1, self._text, font=self.tf('body'),
                      fill=self.t['text2'], anchor='w')
