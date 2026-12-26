# -*- coding: utf-8 -*-
"""
naive_tk.button
===============

NButton / NIconButton
"""

import tkinter as tk

from . import base, draw

__all__ = ['NButton', 'NIconButton']

_SIZE_FONT = {'tiny': 'tiny', 'small': 'small', 'medium': 'body', 'large': 'large'}
_SOLID = ('primary', 'info', 'success', 'warning', 'error')


class NButton(base.NWidget):
    """按钮。

    参数
    ----
    text       : 文本
    type       : 'default' | 'primary' | 'tertiary' | 'text' | 'ghost'
                 | 'info' | 'success' | 'warning' | 'error'
    color      : 仅 text / ghost 生效，指定强调色
    size       : 'tiny' | 'small' | 'medium' | 'large'
    icon       : 左侧图标名（见 naive_tk.icons）
    icon_right : 右侧图标名
    command    : 点击回调
    width      : 固定宽度（默认按内容自适应）
    block      : 撑满父容器宽度
    round      : 胶囊圆角
    loading    : 加载中（禁用点击 + 旋转指示器）
    """

    hoverable = True

    def __init__(self, master, text='', type='default', size='medium',
                 theme=None, width=None, height=None, radius=None, icon=None,
                 icon_right=None, command=None, disabled=False, loading=False,
                 round=False, block=False, color=None, dashed=False,
                 tooltip=None, **kwargs):
        self._text = text
        self._type = type
        self._size = size
        self._icon = icon
        self._icon_right = icon_right
        self._command = command
        self._block = block
        self._round = round
        self._color = color
        self._dashed = dashed
        self._loading = bool(loading)
        self._spin = 0
        self._after_id = None

        fnt = _SIZE_FONT.get(size, 'body')
        self._fnt = None  # 延迟到绘制时按 root 解析
        h = height or base.SIZE_H.get(size, 32)
        if radius is None:
            radius = h / 2.0 if round else base.RADIUS['sm']
        self._radius = radius

        pad = base.PAD.get(size, 13)
        if round:
            pad = int(pad * 1.25)
        self._icon_size = {'tiny': 12, 'small': 14, 'medium': 16, 'large': 18}.get(size, 16)

        w = width if width is not None else self._calc_width(pad, master)
        base.NWidget.__init__(self, master, width=w, height=h, theme=theme,
                              takefocus=1, cursor='hand2' if not disabled else '',
                              **kwargs)
        self._fnt = self.tf(fnt)
        self._pad = pad
        self._disabled = bool(disabled)
        if tooltip:
            self.set_tooltip(tooltip)

        self.bind('<Button-1>', self._on_press, add='+')
        self.bind('<ButtonRelease-1>', self._on_release, add='+')
        self.bind('<FocusIn>', self._on_focus_in, add='+')
        self.bind('<FocusOut>', self._on_focus_out, add='+')
        self.bind('<Return>', lambda e: self.invoke(), add='+')
        self.bind('<space>', lambda e: self.invoke(), add='+')
        if self._loading:
            self._start_spin()

    # ------------------------------------------------------------------
    def _calc_width(self, pad, master=None):
        root = None
        try:
            root = self.winfo_toplevel()
        except Exception:
            try:
                root = master.winfo_toplevel()
            except Exception:
                root = None
        fnt = self._fnt or base._theme.font(_SIZE_FONT.get(self._size, 'body'),
                                            'normal', root)
        tw = draw.text_width(self._text, fnt, root) if self._text else 0
        w = tw + pad * 2
        if self._icon:
            w += self._icon_size + (6 if self._text else 0)
        if self._icon_right:
            w += self._icon_size + (6 if self._text else 0)
        if not self._text and self._icon:
            w = max(w, base.SIZE_H.get(self._size, 32) + pad)
        return max(w, base.SIZE_H.get(self._size, 32))

    def _colors(self):
        t = self.t
        kind = self._type
        accent = self._color or 'primary'
        a = t.get(accent, t['primary'])
        a_hover = t.get(accent + '_hover', draw.lighten(a, 0.12))
        a_press = t.get(accent + '_pressed', draw.darken(a, 0.15))
        a_bg = t.get(accent + '_bg', draw.mix(t['card'], a, 0.10))

        if self._disabled:
            if kind in _SOLID:
                return {'bg': draw.mix(t['card'], a, 0.28), 'fg': t['card'],
                        'border': '', 'hover': None, 'press': None}
            return {'bg': t['fill'], 'fg': t['text_disabled'],
                    'border': t['border'], 'hover': None, 'press': None}

        if kind == 'primary' or kind in _SOLID:
            bg = a if kind == 'primary' else t[kind]
            hov = a_hover if kind == 'primary' else t.get(kind + '_hover', draw.lighten(bg, 0.12))
            prs = a_press if kind == 'primary' else t.get(kind + '_pressed', draw.darken(bg, 0.12))
            fg = '#FFFFFF' if not t['is_dark'] or kind != 'primary' else '#0B2A1D'
            if kind == 'primary' and t['is_dark']:
                fg = '#0B2A1D'   # 深色主题下主色很亮，用深色文字保证对比度
            return {'bg': bg, 'fg': fg, 'border': '', 'hover': hov, 'press': prs}

        if kind == 'tertiary':
            return {'bg': t['fill'], 'fg': t['text'], 'border': '',
                    'hover': t['pressed'], 'press': draw.darken(t['pressed'], 0.05)}

        if kind == 'text':
            return {'bg': self._bg, 'fg': a, 'border': '',
                    'hover': a_bg, 'press': draw.mix(a_bg, a, 0.14)}

        if kind == 'ghost':
            return {'bg': self._bg, 'fg': a, 'border': a,
                    'hover': a_bg, 'press': draw.mix(a_bg, a, 0.16)}

        # default
        return {'bg': t['card'], 'fg': t['text'], 'border': t['border'],
                'hover': t['card'], 'press': t['fill']}

    # ------------------------------------------------------------------
    def draw(self):
        w, h = self._cw, self._ch
        if w < 4 or h < 4:
            return
        c = self._colors()
        if self._type == 'default' and not self._disabled:
            # 悬停时描边变主色，与 Naive UI 一致
            if self._hover or self._focus:
                c['border'] = self.t['primary_hover']
                c['fg'] = self.t['primary']
        if self._pressed and c.get('press'):
            bg = c['press']
        elif self._hover and c.get('hover') is not None:
            bg = c['hover']
        else:
            bg = c['bg']

        r = min(self._radius, h / 2.0)
        inset = 1                      # 留 1px，避免右/下边框被画布裁掉
        if self._type in ('text',) and not (self._hover or self._pressed):
            # 纯文字按钮不需要底色
            pass
        else:
            self.rr(inset, inset, w - inset, h - inset, r, fill=bg,
                    outline=c['border'] or '', width=1)

        if self._focus and not self._disabled:
            ring = draw.mix(self.t['primary'], self._bg, 0.55)
            self.rr(inset, inset, w - inset, h - inset, max(1, r - 1), fill='',
                    outline=ring, width=1)

        # 内容布局
        fnt = self._fnt
        tw = draw.text_width(self._text, fnt, self.winfo_toplevel()) if self._text else 0
        gap = 6 if (self._text and (self._icon or self._icon_right)) else 0
        cw = tw + (self._icon_size + gap if self._icon else 0) + \
            (self._icon_size + gap if self._icon_right else 0)
        cy = h / 2.0
        x = (w - cw) / 2.0

        if self._loading:
            sp = min(16, h - 12)
            draw.spinner(self, x + sp / 2.0, cy, size=sp, color=c['fg'], angle=self._spin)
            x += sp + 8
            cw += sp + 8
            # 重新居中
            x = (w - cw + (sp + 8)) / 2.0 + sp + 8

        if self._icon:
            self.icon(self._icon, x + self._icon_size / 2.0, cy,
                      size=self._icon_size, color=c['fg'])
            x += self._icon_size + gap
        if self._text:
            draw.text(self, x + tw / 2.0, cy + 1, self._text, font=fnt,
                      fill=c['fg'], anchor='c')
            x += tw + gap
        if self._icon_right:
            self.icon(self._icon_right, x + self._icon_size / 2.0, cy,
                      size=self._icon_size, color=c['fg'])

    # ------------------------------------------------------------------
    def _on_press(self, event=None):
        if self._disabled or self._loading:
            return
        self._pressed = True
        try:
            self.focus_set()
        except Exception:
            pass
        self.redraw()

    def _on_release(self, event=None):
        if self._disabled or self._loading:
            return
        was = self._pressed
        self._pressed = False
        self.redraw()
        if not was:
            return
        if event is not None:
            if not (0 <= event.x <= self._cw and 0 <= event.y <= self._ch):
                return
        self.invoke()

    def _on_focus_in(self, event=None):
        self._focus = True
        self.redraw()

    def _on_focus_out(self, event=None):
        self._focus = False
        self.redraw()

    def invoke(self):
        if self._disabled or self._loading:
            return
        if callable(self._command):
            return self._command()

    # ------------------------------------------------------------------
    def _start_spin(self):
        if self._after_id is not None:
            return
        self._spin = (self._spin + 30) % 360
        self.redraw()
        try:
            self._after_id = self.after(50, self._start_spin)
        except Exception:
            self._after_id = None

    def _stop_spin(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    # -- 公共 API ------------------------------------------------------
    def set_text(self, text):
        self._text = text
        if not self._block:
            self.configure(width=max(self._calc_width(self._pad),
                                     base.SIZE_H.get(self._size, 32)))
        self.redraw()
        return self

    def set_loading(self, flag=True):
        self._loading = bool(flag)
        if self._loading:
            self._start_spin()
        else:
            self._stop_spin()
            self.redraw()
        return self

    def set_disabled(self, flag=True):
        self._disabled = bool(flag)
        base.safe_cursor(self, '' if self._disabled else 'hand2')
        self.redraw()
        return self

    def set_type(self, type_):
        self._type = type_
        self.redraw()
        return self

    def on_click(self, func):
        self._command = func
        return self


class NIconButton(NButton):
    """方形 / 圆形图标按钮。"""

    def __init__(self, master, icon='more', type='text', size='medium',
                 circle=False, icon_size=None, **kwargs):
        kwargs.pop('text', None)
        h = base.SIZE_H.get(size, 32)
        self._circle = circle
        NButton.__init__(self, master, text='', type=type, size=size, icon=icon,
                         width=h, height=h, radius=h / 2.0 if circle else None,
                         **kwargs)
        if icon_size:
            self._icon_size = icon_size
        self.redraw()
