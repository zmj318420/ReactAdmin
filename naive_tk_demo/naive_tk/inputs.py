# -*- coding: utf-8 -*-
"""
naive_tk.inputs
===============

NInput / NTextarea / NInputNumber

思路：外层是负责圆角描边与图标绘制，内层嵌入原生
Entry / Text 负责真正的文本编辑与输入法支持（中文输入不受影响）。
"""

import tkinter as tk

from . import base, draw
from .scrollbar import NScrollBar

__all__ = ['NInput', 'NTextarea', 'NInputNumber']

_SIZE_FONT = {'tiny': 'tiny', 'small': 'small', 'medium': 'body', 'large': 'large'}


class _InputBase(base.NWidget):
    """输入类组件的公共部分：边框、状态色、主题同步。"""

    def _border_color(self, status=None):
        t = self.t
        if self._disabled:
            return t['border']
        if status == 'error':
            return t['error']
        if status == 'warning':
            return t['warning']
        if status == 'success':
            return t['success']
        if self._focus:
            return t['primary']
        if self._hover:
            return t['border_strong']
        return t['border']

    def _box(self, status=None, radius=4):
        w, h = self._cw, self._ch
        bg = self.t['fill'] if self._disabled else self.t['input']
        self.rr(1, 1, w - 1, h - 1, radius, fill=bg,
                outline=self._border_color(status), width=1)
        if self._focus and not self._disabled and not status:
            # 聚焦时向内补一圈极淡的主色，形成柔和的聚焦感
            ring = draw.mix(self.t['primary'], bg, 0.80)
            self.rr(2, 2, w - 2, h - 2, max(1, radius - 1), fill='',
                    outline=ring, width=1)
        return bg


class NInput(_InputBase):
    """单行文本输入框。

    参数
    ----
    value        : 初始值
    placeholder  : 占位提示
    clearable    : 显示清除按钮
    prefix/suffix: 前缀图标名 / 后缀文字
    show         : 密码掩码字符，如 '●'
    status       : None | 'error' | 'warning' | 'success'
    on_change    : 值变化回调 f(value)
    on_enter     : 回车回调 f(value)
    """

    hoverable = True

    def __init__(self, master, value='', placeholder='', size='medium',
                 width=220, height=None, prefix=None, suffix=None, clearable=False,
                 show=None, status=None, disabled=False, readonly=False,
                 maxlength=None, on_change=None, on_enter=None, radius=4,
                 theme=None, **kwargs):
        self._size = size
        self._placeholder = placeholder or ''
        self._prefix = prefix
        self._suffix = suffix
        self._clearable = clearable
        self._status = status
        self._readonly = readonly
        self._maxlength = maxlength
        self._on_change_cb = on_change
        self._on_enter_cb = on_enter
        self._radius = radius
        self._ph_shown = False
        self._show = show
        self._fnt = None
        h = height or base.SIZE_H.get(size, 32)
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme,
                              takefocus=0, **kwargs)
        self._fnt = self.tf(_SIZE_FONT.get(size, 'body'))

        self._var = tk.StringVar(master=self, value=value)
        self._entry = tk.Entry(self, textvariable=self._var, bd=0, relief='flat',
                               highlightthickness=0, font=self._fnt,
                               insertwidth=1, justify='left',
                               show=self._show or '')
        self._entry.place(x=10, y=6)
        self._style_entry()
        self._var.trace('w', self._on_var)
        self._entry.bind('<FocusIn>', self._ev_focus_in, add='+')
        self._entry.bind('<FocusOut>', self._ev_focus_out, add='+')
        self._entry.bind('<Return>', self._ev_enter, add='+')
        self.bind('<Button-1>', self._ev_click, add='+')
        self.bind('<ButtonRelease-1>', self._ev_click, add='+')
        self._disabled = disabled
        if disabled:
            self._apply_state()
        self._layout()
        if not value and self._placeholder:
            self._show_placeholder()
        self.redraw()

    # ------------------------------------------------------------------
    def _style_entry(self):
        t = self.t
        if self._disabled:
            bg, fg = t['fill'], t['text_disabled']
        else:
            bg = t['input']
            fg = t['text3'] if self._ph_shown else t['text']
        try:
            self._entry.configure(bg=bg, fg=fg, disabledbackground=bg,
                                  disabledforeground=t['text_disabled'],
                                  insertbackground=t['text'],
                                  selectbackground=t['primary_bg'],
                                  selectforeground=t['text'],
                                  highlightbackground=bg,
                                  readonlybackground=t['fill'],
                                  show='' if self._ph_shown else (self._show or ''))
        except Exception:
            pass

    def _apply_state(self):
        try:
            self._entry.configure(state='disabled' if self._disabled else
                                  ('readonly' if self._readonly else 'normal'))
        except Exception:
            pass
        self._style_entry()

    def _ntk_apply_theme(self):
        base.NWidget._ntk_apply_theme(self)
        self._style_entry()

    # ------------------------------------------------------------------
    def _layout(self):
        w, h = self._cw, self._ch
        left = 11
        if self._prefix:
            left = 32
        right = 11
        if self._suffix:
            right += self.measure(self._suffix, self.tf('small')) + 6
        if self._clearable:
            right += 22
        fh = max(16, h - 14)
        try:
            self._entry.place(x=left, y=(h - fh) // 2, width=max(12, w - left - right),
                              height=fh)
        except Exception:
            pass

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self)
        self._layout()

    # ------------------------------------------------------------------
    def draw(self):
        w, h = self._cw, self._ch
        if w < 8 or h < 8:
            return
        bg = self._box(self._status, self._radius)
        cy = h / 2.0
        if self._prefix:
            col = self.t['primary'] if self._focus else self.t['text3']
            self.icon(self._prefix, 18, cy, size=15, color=col)
        if self._suffix:
            sw = self.measure(self._suffix, self.tf('small'))
            draw.text(self, w - 11 - sw, cy, self._suffix, font=self.tf('small'),
                      fill=self.t['text3'], anchor='w')
        if self._clearable and self._has_text() and not self._disabled:
            cx = w - 11 - 8
            if self._hover:
                self.rr(cx - 9, cy - 9, cx + 7, cy + 7, 8,
                        fill=draw.mix(bg, self.t['text3'], 0.16), outline='')
            draw.text(self, cx - 1, cy, u'\u00d7', font=self.tf('small'),
                      fill=self.t['text3'], anchor='c')

    # ------------------------------------------------------------------
    def _has_text(self):
        return bool(self._var.get()) and not self._ph_shown

    def _on_var(self, *args):
        if self._maxlength:
            v = self._var.get()
            if len(v) > self._maxlength:
                self._var.set(v[:self._maxlength])
                return
        if not self._ph_shown:
            self._style_entry()
            self.redraw()
            if callable(self._on_change_cb):
                self._on_change_cb(self._var.get())

    def _ev_focus_in(self, event=None):
        if self._ph_shown:
            self._ph_shown = False
            self._var.set('')
        self._focus = True
        self._style_entry()
        self.redraw()

    def _ev_focus_out(self, event=None):
        self._focus = False
        if not self._var.get() and self._placeholder:
            self._show_placeholder()
        else:
            self._style_entry()
        self.redraw()

    def _show_placeholder(self):
        self._ph_shown = True
        self._var.set(self._placeholder)
        self._style_entry()

    def _ev_enter(self, event=None):
        if callable(self._on_enter_cb):
            self._on_enter_cb(self.get_value())
        return None

    def _ev_click(self, event=None):
        if self._disabled:
            return
        w = self._cw
        if self._clearable and self._has_text() and event is not None and event.x > w - 30:
            self.set_value('')
            if callable(self._on_change_cb):
                self._on_change_cb('')
            return
        self.focus_input()

    # -- 公共 API ------------------------------------------------------
    def focus_input(self):
        try:
            self._entry.focus_set()
        except Exception:
            pass

    def get_value(self):
        return '' if self._ph_shown else self._var.get()

    def set_value(self, v):
        self._ph_shown = False
        self._var.set('' if v is None else str(v))
        if not self._var.get() and self._placeholder and not self._focus:
            self._show_placeholder()
        self.redraw()
        return self

    value = property(get_value, set_value)

    def set_status(self, status):
        self._status = status
        self.redraw()
        return self

    def set_disabled(self, flag=True):
        self._disabled = bool(flag)
        self._apply_state()
        self.redraw()
        return self

    def set_placeholder(self, text):
        self._placeholder = text or ''
        if not self._var.get():
            self._show_placeholder()
        return self

    def select_all(self):
        try:
            self._entry.select_range(0, 'end')
        except Exception:
            pass


class NTextarea(_InputBase):
    """多行文本域。"""

    hoverable = True

    def __init__(self, master, value='', placeholder='', size='medium',
                 width=320, height=100, rows=None, status=None, disabled=False,
                 readonly=False, maxlength=None, autosize=False,
                 on_change=None, radius=4, theme=None, **kwargs):
        self._placeholder = placeholder or ''
        self._status = status
        self._readonly = readonly
        self._maxlength = maxlength
        self._on_change_cb = on_change
        self._radius = radius
        self._ph_shown = False
        self._fnt = None
        if rows:
            height = rows * 22 + 16
        base.NWidget.__init__(self, master, width=width, height=height, theme=theme,
                              **kwargs)
        self._fnt = self.tf(_SIZE_FONT.get(size, 'body'))
        self._text = tk.Text(self, bd=0, relief='flat', highlightthickness=0,
                             font=self._fnt, wrap='word', undo=True, spacing1=2,
                             spacing3=2, padx=0, pady=0, insertwidth=1)
        self._text.place(x=10, y=9, width=width - 20, height=height - 18)
        self._sb = NScrollBar(self, command=self._text.yview, width=10,
                              theme=self.t, bg=self.t['input'])
        self._text.configure(yscrollcommand=self._on_scroll_cmd)
        if value:
            self._text.insert('1.0', value)
        if disabled:
            self._text.configure(state='disabled')
        self._disabled = disabled
        self._style_text()
        self._text.bind('<FocusIn>', self._ev_focus_in, add='+')
        self._text.bind('<FocusOut>', self._ev_focus_out, add='+')
        self._text.bind('<KeyRelease>', self._ev_change, add='+')
        self._text.bind('<<Modified>>', self._ev_modified, add='+')
        self.bind('<Button-1>', lambda e: self._text.focus_set(), add='+')
        self._text.edit_modified(False)
        if not value and self._placeholder:
            self._show_placeholder()
        self.redraw()

    def _style_text(self):
        t = self.t
        bg = t['fill'] if self._disabled else t['input']
        fg = t['text3'] if self._ph_shown else t['text']
        try:
            self._text.configure(bg=bg, fg=fg, insertbackground=t['text'],
                                 selectbackground=t['primary_bg'],
                                 selectforeground=t['text'])
            if self._sb.winfo_exists():
                self._sb.configure(bg=bg)
                self._sb.n_bg = bg
        except Exception:
            pass

    def _on_scroll_cmd(self, first, last):
        try:
            self._sb.set(first, last)
            if float(first) <= 0.0 and float(last) >= 1.0:
                self._sb.place_forget()
            else:
                self._sb.place(x=self._cw - 12, y=8, width=10, height=self._ch - 16)
                self._sb.tk.call('raise', self._sb._w)
        except Exception:
            pass

    def _layout(self):
        w, h = self._cw, self._ch
        try:
            self._text.place(x=10, y=9, width=max(20, w - 20), height=max(16, h - 18))
        except Exception:
            pass

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self)
        self._layout()

    def draw(self):
        w, h = self._cw, self._ch
        if w < 8 or h < 8:
            return
        self._box(self._status, self._radius)

    def _ev_focus_in(self, event=None):
        if self._ph_shown:
            self._ph_shown = False
            self._text.delete('1.0', 'end')
        self._focus = True
        self._style_text()
        self.redraw()

    def _ev_focus_out(self, event=None):
        self._focus = False
        if not self._text.get('1.0', 'end-1c').strip() and self._placeholder:
            self._show_placeholder()
        else:
            self._style_text()
        self.redraw()

    def _show_placeholder(self):
        self._ph_shown = True
        self._text.delete('1.0', 'end')
        self._text.insert('1.0', self._placeholder)
        self._style_text()

    def _ev_modified(self, event=None):
        if self._text.edit_modified():
            self._text.edit_modified(False)
            self._ev_change()

    def _ev_change(self, event=None):
        if self._ph_shown:
            return
        if callable(self._on_change_cb):
            self._on_change_cb(self.get_value())

    def get_value(self):
        if self._ph_shown:
            return ''
        return self._text.get('1.0', 'end-1c')

    def set_value(self, v):
        self._ph_shown = False
        self._text.delete('1.0', 'end')
        if v:
            self._text.insert('1.0', v)
        if not v and self._placeholder and not self._focus:
            self._show_placeholder()
        return self

    value = property(get_value, set_value)


class NInputNumber(_InputBase):
    """数字输入框，左右各一个步进按钮。"""

    hoverable = True

    def __init__(self, master, value=0, min_value=None, max_value=None, step=1,
                 precision=None, size='medium', width=140, disabled=False,
                 on_change=None, theme=None, **kwargs):
        self._min = min_value
        self._max = max_value
        self._step = step
        self._precision = precision
        self._on_change_cb = on_change
        self._fnt = None
        self._btn_hover = None
        self._value = self._coerce(value)
        h = base.SIZE_H.get(size, 32)
        base.NWidget.__init__(self, master, width=width, height=h, theme=theme, **kwargs)
        self._fnt = self.tf(_SIZE_FONT.get(size, 'body'))
        self._var = tk.StringVar(master=self, value=self._fmt(self._value))
        self._entry = tk.Entry(self, textvariable=self._var, bd=0, relief='flat',
                               highlightthickness=0, font=self._fnt, justify='center')
        self._entry.place(x=31, y=6, width=max(20, width - 62), height=h - 12)
        self._disabled = disabled
        self._style_entry()
        self._entry.bind('<FocusIn>', self._ev_focus_in, add='+')
        self._entry.bind('<FocusOut>', self._ev_focus_out, add='+')
        self._entry.bind('<Return>', self._ev_commit, add='+')
        self._entry.bind('<Up>', lambda e: self.step_by(self._step), add='+')
        self._entry.bind('<Down>', lambda e: self.step_by(-self._step), add='+')
        self.bind('<Button-1>', self._ev_click, add='+')
        self.bind('<Motion>', self._ev_motion, add='+')
        self.bind('<Leave>', self._ev_leave_btn, add='+')
        self._layout()

    def _style_entry(self):
        t = self.t
        bg = t['fill'] if self._disabled else t['input']
        self._entry.configure(bg=bg, fg=t['text_disabled'] if self._disabled else t['text'],
                              disabledbackground=bg, disabledforeground=t['text_disabled'],
                              insertbackground=t['text'],
                              selectbackground=t['primary_bg'],
                              selectforeground=t['text'])
        if self._disabled:
            self._entry.configure(state='disabled')

    def _ntk_apply_theme(self):
        base.NWidget._ntk_apply_theme(self)
        self._style_entry()

    def _layout(self):
        w, h = self._cw, self._ch
        try:
            self._entry.place(x=31, y=(h - max(16, h - 14)) // 2,
                              width=max(20, w - 62), height=max(16, h - 14))
        except Exception:
            pass

    def _ev_config(self, event=None):
        base.NWidget._ev_config(self)
        self._layout()

    # -- 数值 ----------------------------------------------------------
    def _coerce(self, v):
        try:
            v = float(v)
        except Exception:
            v = 0.0
        if self._min is not None:
            v = max(self._min, v)
        if self._max is not None:
            v = min(self._max, v)
        return v

    def _fmt(self, v):
        if self._precision is not None:
            return ('%.' + str(self._precision) + 'f') % v
        if abs(v - int(v)) < 1e-9:
            return str(int(v))
        return ('%g' % v)

    def get_value(self):
        return self._value

    def set_value(self, v, notify=True):
        self._value = self._coerce(v)
        self._var.set(self._fmt(self._value))
        self.redraw()
        if notify and callable(self._on_change_cb):
            self._on_change_cb(self._value)
        return self

    value = property(get_value, set_value)

    def step_by(self, delta):
        self.set_value(self._value + delta)
        return 'break'

    # -- 绘制 ----------------------------------------------------------
    def _zone(self, x):
        if x < 28:
            return 'down'
        if x > self._cw - 28:
            return 'up'
        return None

    def draw(self):
        w, h = self._cw, self._ch
        if w < 8 or h < 8:
            return
        bg = self._box(None, 4)
        down_act = self._btn_hover == 'down' or self._pressed == 'down'
        up_act = self._btn_hover == 'up' or self._pressed == 'up'
        if down_act:
            self.rr(2, 2, 27, h - 2, 3, fill=draw.mix(bg, self.t['text'], 0.08), outline='')
        if up_act:
            self.rr(w - 27, 2, w - 2, h - 2, 3,
                    fill=draw.mix(bg, self.t['text'], 0.08), outline='')
        col = self.t['text2'] if not self._disabled else self.t['text_disabled']
        self.icon('minus', 14, h / 2.0, size=13, color=col)
        self.icon('plus', w - 14, h / 2.0, size=13, color=col)
        if not down_act:
            self.create_line(28, 6, 28, h - 6, fill=self.t['divider'])
        if not up_act:
            self.create_line(w - 28, 6, w - 28, h - 6, fill=self.t['divider'])

    # -- 交互 ----------------------------------------------------------
    def _ev_motion(self, event):
        z = self._zone(event.x)
        if z != self._btn_hover:
            self._btn_hover = z
            self.redraw()

    def _ev_leave_btn(self, event=None):
        if self._btn_hover:
            self._btn_hover = None
            self.redraw()

    def _ev_click(self, event):
        if self._disabled:
            return
        z = self._zone(event.x)
        if z == 'up':
            self.step_by(self._step)
        elif z == 'down':
            self.step_by(-self._step)
        else:
            self._entry.focus_set()
            try:
                self._entry.select_range(0, 'end')
            except Exception:
                pass

    def _ev_focus_in(self, event=None):
        self._focus = True
        self.redraw()

    def _ev_focus_out(self, event=None):
        self._focus = False
        self._ev_commit()
        self.redraw()

    def _ev_commit(self, event=None):
        try:
            v = float(self._var.get())
        except Exception:
            v = self._value
        self.set_value(v)
        return 'break' if event is not None else None
