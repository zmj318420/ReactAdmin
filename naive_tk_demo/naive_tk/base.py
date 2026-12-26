# -*- coding: utf-8 -*-
"""
naive_tk.base
=============

所有组件共用的基类与几何常量。

* 组件统一继承自 ``tk.Canvas``：只有一块画布，重绘即 ``delete('all')``，
  没有 ttk 的样式限制，也没有嵌套 Frame 的层层背景色问题。
* 背景色自动继承父级（``resolve_bg``），所以在卡片、深色面板里都能自然地"透明"。
* 主题切换时自动重绘（通过 ``theme.on_theme_change`` 注册）。
"""

import os
import tkinter as tk

from . import theming as _theme
from . import draw
from . import icons

__all__ = ['NWidget', 'resolve_bg', 'SIZE_H', 'RADIUS', 'PAD', 'safe_cursor']

# 某些精简 Linux 环境（容器 / 无光标主题）没有 X 光标字体，
# 设置 cursor 会让进程直接崩溃，这里提供开关：
#     export NAIVE_TK_NO_CURSOR=1
CURSOR_OK = os.environ.get('NAIVE_TK_NO_CURSOR', '') not in ('1', 'true', 'yes', 'True')


def safe_cursor(widget, name):
    """安全地设置鼠标指针样式。"""
    if not CURSOR_OK:
        return
    try:
        widget.configure(cursor=name or '')
    except Exception:
        pass


# 控件高度（px）：与 Naive UI 的 small / medium / large 对齐
SIZE_H = {'tiny': 22, 'small': 26, 'medium': 32, 'large': 40}
RADIUS = {'sm': 4, 'md': 6, 'lg': 8, 'xl': 12, 'pill': 999}
PAD = {'tiny': 6, 'small': 9, 'medium': 13, 'large': 18}


def resolve_bg(master, fallback='#FFFFFF'):
    """向上查找父级背景色，让画布与父容器"融为一体"。"""
    w = master
    depth = 0
    while w is not None and depth < 40:
        try:
            nbg = getattr(w, 'n_bg', None)
            if nbg:
                return nbg
        except Exception:
            pass
        try:
            c = w.cget('bg')
            if c:
                try:
                    r, g, b = w.winfo_rgb(c)
                    return '#%02X%02X%02X' % (r // 257, g // 257, b // 257)
                except Exception:
                    return fallback
        except Exception:
            pass
        w = getattr(w, 'master', None)
        depth += 1
    return fallback


class NWidget(tk.Canvas):
    """所有 naive_tk 组件的基类。"""

    # 子类可覆盖：是否响应 hover
    hoverable = True

    def __init__(self, master, width=100, height=32, theme=None, bg=None,
                 **kwargs):
        self.t = theme if theme is not None else _theme.theme
        self._bg = bg if bg is not None else resolve_bg(master, self.t.get('body', '#FFFFFF'))
        # 允许外部覆盖背景（透明效果）
        kwargs.setdefault('bd', 0)
        kwargs.setdefault('highlightthickness', 0)
        kwargs.pop('bg', None)
        # cursor 单独处理：某些环境没有光标字体，直接传给 Tk 会崩
        cursor = kwargs.pop('cursor', None)
        tk.Canvas.__init__(self, master, width=width, height=height,
                           bg=self._bg, **kwargs)
        self._cursor = cursor
        if cursor:
            safe_cursor(self, cursor)
        self.n_bg = self._bg          # 供子组件继承
        self._cw = width
        self._ch = height
        self._hover = False
        self._pressed = False
        self._focus = False
        self._disabled = False
        self.tooltip_text = None
        self._tip = None
        if self.hoverable:
            self.bind('<Enter>', self._ev_enter, add='+')
            self.bind('<Leave>', self._ev_leave, add='+')
        self.bind('<Configure>', self._ev_config, add='+')
        _theme.on_theme_change(self)

    # -- 主题 ----------------------------------------------------------
    def _ntk_apply_theme(self):
        """主题变化回调：同步颜色、背景与重绘。"""
        self._bg = resolve_bg(self.master, self.t.get('body', '#FFFFFF'))
        self.n_bg = self._bg
        try:
            self.configure(bg=self._bg)
        except Exception:
            pass
        self.redraw()

    # -- 尺寸 ----------------------------------------------------------
    def _ev_config(self, event=None):
        if event is not None:
            self._cw = max(1, event.width)
            self._ch = max(1, event.height)
        else:
            self._cw = max(1, self.winfo_width())
            self._ch = max(1, self.winfo_height())
        self.redraw()

    def redraw(self):
        try:
            self.delete('all')
        except Exception:
            return
        try:
            self.draw()
        except tk.TclError:
            pass

    def draw(self):
        """子类实现具体绘制。"""
        pass

    # -- 交互 ----------------------------------------------------------
    def _ev_enter(self, event=None):
        if self._disabled:
            return
        self._hover = True
        self.redraw()
        self.after_idle(self._maybe_show_tooltip)

    def _ev_leave(self, event=None):
        self._hover = False
        self._pressed = False
        self.redraw()
        self._hide_tooltip()

    def is_enabled(self):
        return not self._disabled

    def set_disabled(self, flag=True):
        self._disabled = bool(flag)
        safe_cursor(self, '' if self._disabled else self._cursor_name())
        self.redraw()

    def _cursor_name(self):
        return 'hand2'

    def set_cursor(self, name='hand2'):
        self._cursor = name
        safe_cursor(self, name)

    # -- tooltip -------------------------------------------------------
    def set_tooltip(self, text):
        self.tooltip_text = text
        return self

    def _maybe_show_tooltip(self):
        if not self.tooltip_text or not self.winfo_exists():
            return
        from .overlay import NTooltip
        if self._tip is not None:
            try:
                self._tip.destroy()
            except Exception:
                pass
            self._tip = None
        self._tip = NTooltip(self, self.tooltip_text)
        self._tip.show(delay=350, auto=False)

    def _hide_tooltip(self):
        if self._tip is not None:
            try:
                self._tip.hide()
            except Exception:
                pass
            self._tip = None

    # -- 字体 ----------------------------------------------------------
    def tf(self, key='body', weight='normal'):
        return _theme.font(key, weight, self.winfo_toplevel())

    def measure(self, s, fnt):
        return draw.text_width(s, fnt, self.winfo_toplevel())

    def icon(self, name, cx, cy, size=16, color=None, tags=None, width=None):
        return icons.draw_icon(self, name, cx, cy, size=size,
                               color=color or self.t['text'], width=width,
                               tags=tags)

    def rr(self, x1, y1, x2, y2, r=4, fill='', outline='', width=1, tags=None):
        return draw.rr(self, x1, y1, x2, y2, r, fill, outline, width, tags)

    def txt(self, x, y, s, font=None, fill=None, anchor='w', tags=None, width=None):
        return draw.text(self, x, y, s, font or self.tf('body'),
                         fill if fill is not None else self.t['text'],
                         anchor, tags, width)
