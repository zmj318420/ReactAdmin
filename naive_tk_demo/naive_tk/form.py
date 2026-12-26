# -*- coding: utf-8 -*-
"""
naive_tk.form
=============

NForm / NFormItem / NSpace
"""

import tkinter as tk

from . import base, draw
from . import theming as _theme

__all__ = ['NForm', 'NFormItem', 'NSpace']


class NForm(tk.Frame):
    """表单容器：自动排布「标签 + 控件 + 错误提示」。"""

    def __init__(self, master, label_width=90, label_place='left', gap=16,
                 theme=None, bg=None, required_mark=True):
        self.t = theme if theme is not None else _theme.theme
        self._bg_user = bg
        self._bg = bg or self.t['card']
        tk.Frame.__init__(self, master, bg=self._bg, bd=0, highlightthickness=0)
        self.n_bg = self._bg
        self._label_w = label_width
        self._place = label_place
        self._gap = gap
        self._rows = []
        self._helps = []
        self._r = 0
        self._required_mark = required_mark
        self._fnt = _theme.font('body', root=self.winfo_toplevel())
        self._fnt_small = _theme.font('small', root=self.winfo_toplevel())
        self.columnconfigure(0, weight=1)
        _theme.on_theme_change(self)

    def _ntk_apply_theme(self):
        t = self.t
        if not self._bg_user:
            self._bg = t['card']
        self.n_bg = self._bg
        self.configure(bg=self._bg)
        for r in self._rows:
            r['label'].configure(bg=self._bg, fg=t['text2'])
            r['error'].configure(bg=self._bg, fg=t['error'])
        for w in self.winfo_children():
            if isinstance(w, tk.Frame):
                w.configure(bg=self._bg)
                for c in w.winfo_children():
                    if isinstance(c, tk.Label):
                        c.configure(bg=self._bg)
            elif isinstance(w, tk.Label):
                w.configure(bg=self._bg, fg=t['text3'])

    # ------------------------------------------------------------------
    def add(self, label, control, required=False, help_text=None, key=None):
        """添加一行。

        ``control`` 必须是以本表单（或表单内控件）为父容器创建的控件，
        例如 ``ntk.NInput(form, ...)``；这里只负责把它摆到正确的位置。
        """
        t = self.t
        r = self._r
        mark = u'* ' if (required and self._required_mark) else u''
        if self._place == 'left':
            wrap = tk.Frame(self, bg=self._bg, width=self._label_w, height=26)
            wrap.grid(row=r, column=0, sticky='ne', padx=(0, 12), pady=(5, 0))
            wrap.pack_propagate(False)
            lbl = tk.Label(wrap, text=mark + label, bg=self._bg, fg=t['text2'],
                           font=self._fnt, anchor='e')
            lbl.pack(fill='both', expand=True)
            control.grid(row=r, column=1, sticky='w', pady=(0, 2))
            err = tk.Label(self, text='', bg=self._bg, fg=t['error'],
                           font=self._fnt_small, anchor='w')
            err.grid(row=r + 1, column=1, sticky='w', pady=(0, 2))
            if help_text:
                hl = tk.Label(self, text=help_text, bg=self._bg, fg=t['text3'],
                              font=self._fnt_small, anchor='w')
                hl.grid(row=r + 2, column=1, sticky='w', pady=(0, 2))
                self._helps.append(hl)
                self._r = r + 3
            else:
                self._r = r + 2
        else:
            lbl = tk.Label(self, text=mark + label, bg=self._bg, fg=t['text2'],
                           font=self._fnt_small, anchor='w')
            lbl.grid(row=r, column=0, columnspan=2, sticky='w', pady=(2, 3))
            control.grid(row=r + 1, column=0, columnspan=2, sticky='w')
            err = tk.Label(self, text='', bg=self._bg, fg=t['error'],
                           font=self._fnt_small, anchor='w')
            err.grid(row=r + 2, column=0, columnspan=2, sticky='w', pady=(2, 0))
            if help_text:
                hl = tk.Label(self, text=help_text, bg=self._bg, fg=t['text3'],
                              font=self._fnt_small, anchor='w')
                hl.grid(row=r + 3, column=0, columnspan=2, sticky='w',
                        pady=(2, 0))
                self._helps.append(hl)
                self._r = r + 4 + 1
            else:
                self._r = r + 3
        err.grid_remove()
        self._rows.append({'row': None, 'control': control, 'error': err,
                           'label': lbl, 'key': key or label})
        return len(self._rows) - 1

    def item(self, idx):
        return self._rows[idx]

    def control(self, idx):
        return self._rows[idx]['control']

    def set_error(self, idx, msg):
        r = self._rows[idx]
        if msg:
            r['error'].configure(text=msg)
            r['error'].grid()
            c = r['control']
            if hasattr(c, 'set_status'):
                try:
                    c.set_status('error')
                except Exception:
                    pass
        else:
            r['error'].grid_remove()
            c = r['control']
            if hasattr(c, 'set_status'):
                try:
                    c.set_status(None)
                except Exception:
                    pass

    def clear_errors(self):
        for i in range(len(self._rows)):
            self.set_error(i, None)

    def values(self):
        out = {}
        for r in self._rows:
            c = r['control']
            if hasattr(c, 'get_value'):
                out[r['key']] = c.get_value()
        return out


class NFormItem(tk.Frame):
    """独立的一行表单（标签 + 控件 + 提示）。"""

    def __init__(self, master, label='', control=None, label_width=90,
                 required=False, help_text=None, theme=None, bg=None):
        self.t = theme if theme is not None else _theme.theme
        self._bg_user = bg
        self._bg = bg or self.t['card']
        tk.Frame.__init__(self, master, bg=self._bg, bd=0, highlightthickness=0)
        self.n_bg = self._bg
        self.columnconfigure(1, weight=1)
        wrap = tk.Frame(self, bg=self._bg, width=label_width, height=26)
        wrap.grid(row=0, column=0, sticky='ne', padx=(0, 12), pady=(6, 0))
        wrap.pack_propagate(False)
        self._lbl = tk.Label(wrap, text=(u'* ' if required else u'') + label,
                             bg=self._bg, fg=self.t['text2'],
                             font=_theme.font('body'), anchor='e')
        self._lbl.pack(fill='both', expand=True)
        self.control = control
        if control is not None:
            control.grid(row=0, column=1, sticky='w')
        self.error = tk.Label(self, text='', bg=self._bg, fg=self.t['error'],
                              font=_theme.font('small'), anchor='w')
        self.error.grid(row=1, column=1, sticky='w', pady=(3, 0))
        self.error.grid_remove()
        if help_text:
            tk.Label(self, text=help_text, bg=self._bg, fg=self.t['text3'],
                     font=_theme.font('small'), anchor='w').grid(row=2, column=1,
                                                                 sticky='w', pady=(3, 0))

        _theme.on_theme_change(self)

    def _ntk_apply_theme(self):
        t = self.t
        if not self._bg_user:
            self._bg = t['card']
        self.n_bg = self._bg
        for w in [self] + list(self.winfo_children()):
            try:
                w.configure(bg=self._bg)
            except Exception:
                pass
        self._lbl.configure(bg=self._bg, fg=t['text2'])
        self.error.configure(bg=self._bg, fg=t['error'])
        for c in self.winfo_children():
            if isinstance(c, tk.Label) and c is not self.error:
                c.configure(bg=self._bg, fg=t['text3'])

    def set_error(self, msg):
        if msg:
            self.error.configure(text=msg)
            self.error.grid()
            if hasattr(self.control, 'set_status'):
                self.control.set_status('error')
        else:
            self.error.grid_remove()
            if hasattr(self.control, 'set_status'):
                self.control.set_status(None)


class NSpace(tk.Frame):
    """简单的间距容器：把子组件按固定间距排成一行或一列。"""

    def __init__(self, master, direction='horizontal', gap=10, theme=None,
                 bg=None, wrap=False, **kwargs):
        self.t = theme if theme is not None else _theme.theme
        self._bg = bg or base.resolve_bg(master, self.t['body'])
        tk.Frame.__init__(self, master, bg=self._bg, bd=0, highlightthickness=0,
                          **kwargs)
        self.n_bg = self._bg
        self._dir = direction
        self._gap = gap
        self._count = 0
        self._wrap = wrap
        _theme.on_theme_change(self)

    def _ntk_apply_theme(self):
        self.configure(bg=self.n_bg)

    def add(self, widget, **pack_kw):
        if self._dir == 'horizontal':
            pad = (0, self._gap) if self._count else (0, 0)
            widget.pack(side='left', padx=pad, **pack_kw)
        else:
            pad = (0, self._gap) if self._count else (0, 0)
            widget.pack(side='top', pady=pad, **pack_kw)
        self._count += 1
        return widget

    def add_many(self, widgets):
        for w in widgets:
            self.add(w)
        return self
