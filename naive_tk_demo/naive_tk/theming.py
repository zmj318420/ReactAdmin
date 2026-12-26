# -*- coding: utf-8 -*-
"""
naive_tk.theme
==============

全局主题（设计令牌）管理。

设计语言参考 Naive UI：
    * 中性灰阶背景 + 纯白卡片
    * 绿色主色，四个语义色（info / success / warning / error）
    * 小圆角（4px）、1px 描边、极轻阴影
    * 字重与字号的层级克制

用法::

    import naive_tk as ntk
    ntk.set_theme('dark')      # 运行期切换主题，所有组件自动重绘

本模块只依赖标准库，兼容 Python 3.4+（不使用 f-string / dataclass）。
"""

import sys
import weakref

__all__ = ['Theme', 'LIGHT', 'DARK', 'theme', 'set_theme', 'toggle_theme',
           'on_theme_change', 'font', 'FONT_STACK']


# ---------------------------------------------------------------------------
# 颜色令牌
# ---------------------------------------------------------------------------
# 浅色：Naive UI 默认亮色主题的近似还原
LIGHT = {
    'name': 'light',
    'is_dark': False,

    # 背景层
    'body': '#F5F7FA',          # 页面底色
    'card': '#FFFFFF',          # 卡片 / 容器
    'popup': '#FFFFFF',         # 浮层
    'input': '#FFFFFF',         # 输入框
    'hover': '#F2F4F7',         # 中性悬停底色
    'pressed': '#E8EBEF',       # 中性按下底色
    'fill': '#F0F2F5',          # 次级填充（如 tertiary 按钮）
    'table_head': '#FAFBFC',    # 表头
    'table_stripe': '#FAFBFC',  # 斑马纹
    'table_hover': '#F3F7F5',   # 行悬停
    'mask': '#0B0E11',          # 遮罩

    # 文字
    'text': '#1F2329',
    'text2': '#5C636E',
    'text3': '#9AA1AB',
    'text_disabled': '#C3C8CF',
    'text_invert': '#FFFFFF',

    # 描边
    'border': '#E3E6EB',
    'border_strong': '#D2D7DE',
    'divider': '#EFF1F4',

    # 主色
    'primary': '#18A058',
    'primary_hover': '#36AD6A',
    'primary_pressed': '#0C7A43',
    'primary_bg': '#E9F7F0',
    'primary_bg_hover': '#D8F0E4',
    'primary_text': '#0C7A43',

    # 信息
    'info': '#2080F0',
    'info_hover': '#4098FC',
    'info_pressed': '#1060C9',
    'info_bg': '#EBF3FE',
    'info_text': '#1060C9',

    # 成功
    'success': '#18A058',
    'success_hover': '#36AD6A',
    'success_pressed': '#0C7A43',
    'success_bg': '#E9F7F0',
    'success_text': '#0C7A43',

    # 警告
    'warning': '#F0A020',
    'warning_hover': '#FCB040',
    'warning_pressed': '#C97C10',
    'warning_bg': '#FDF6EC',
    'warning_text': '#B87410',

    # 错误
    'error': '#D03050',
    'error_hover': '#DE576D',
    'error_pressed': '#AB1F3F',
    'error_bg': '#FCEBEE',
    'error_text': '#AB1F3F',

    # 其它
    'shadow': '#000000',
    'scrollbar': '#D5DAE0',
    'scrollbar_hover': '#BFC5CD',
    'scrollbar_track': '#F2F4F7',
    'overlay_light': '#FFFFFF',
}

# 深色：Naive UI 暗色主题的近似还原
DARK = dict(LIGHT)
DARK.update({
    'name': 'dark',
    'is_dark': True,

    'body': '#101014',
    'card': '#18181C',
    'popup': '#18181C',
    'input': '#1E1E23',
    'hover': '#232328',
    'pressed': '#2A2A30',
    'fill': '#222227',
    'table_head': '#1C1C21',
    'table_stripe': '#1B1B20',
    'table_hover': '#22262A',
    'mask': '#000000',

    'text': '#E9E9EB',
    'text2': '#A6A9AE',
    'text3': '#6E7278',
    'text_disabled': '#4A4D53',
    'text_invert': '#FFFFFF',

    'border': '#2D2D33',
    'border_strong': '#3A3A41',
    'divider': '#26262B',

    'primary': '#63E2B7',
    'primary_hover': '#7FE9C6',
    'primary_pressed': '#4CC79B',
    'primary_bg': '#182A25',
    'primary_bg_hover': '#1D3630',
    'primary_text': '#63E2B7',

    'info': '#70C0E8',
    'info_hover': '#8AD1F2',
    'info_pressed': '#50A8D2',
    'info_bg': '#16232B',
    'info_text': '#70C0E8',

    'success': '#63E2B7',
    'success_hover': '#7FE9C6',
    'success_pressed': '#4CC79B',
    'success_bg': '#182A25',
    'success_text': '#63E2B7',

    'warning': '#F2C97D',
    'warning_hover': '#F7D79B',
    'warning_pressed': '#D6A94F',
    'warning_bg': '#2A2418',
    'warning_text': '#F2C97D',

    'error': '#E88080',
    'error_hover': '#F09A9A',
    'error_pressed': '#C25B5B',
    'error_bg': '#2B1A1C',
    'error_text': '#E88080',

    'shadow': '#000000',
    'scrollbar': '#3A3A41',
    'scrollbar_hover': '#4A4A53',
    'scrollbar_track': '#1C1C21',
    'overlay_light': '#18181C',
})


# ---------------------------------------------------------------------------
# 字体
# ---------------------------------------------------------------------------
_WIN = 'Microsoft YaHei UI'
_MAC = 'PingFang SC'
_LINUX = 'Noto Sans CJK SC'

_platform = 'win'
if sys.platform.startswith('darwin'):
    _platform = 'mac'
elif sys.platform.startswith('linux'):
    _platform = 'linux'

# 首选字体（Windows / macOS / Linux）
FONT_STACK = {
    'win': ['Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI', 'SimHei'],
    'mac': ['PingFang SC', 'Helvetica Neue', 'Heiti SC'],
    'linux': ['Noto Sans CJK SC', 'Source Han Sans SC', 'WenQuanYi Micro Hei',
              'DejaVu Sans'],
}[_platform]


class Theme(dict):
    """字典 + 属性双访问的主题对象。"""

    def __init__(self, *args, **kwargs):
        dict.__init__(self, *args, **kwargs)
        self.__dict__ = self

    def derive(self, **kwargs):
        t = Theme(self)
        t.update(kwargs)
        return t


theme = Theme(LIGHT)


# ---------------------------------------------------------------------------
# 字体解析（需要存在 Tk root 才能枚举字体族）
# ---------------------------------------------------------------------------
_font_cache = {}
_family = [None]


def reset_family():
    """重置字体族缓存（切换 root 或自定义字体时调用）。"""
    _family[0] = None
    _font_cache.clear()


def set_font_family(name):
    """把自定义字体族插到候选列表最前面。"""
    if name:
        FONT_STACK.insert(0, name)
    reset_family()


def _resolve_family(root=None):
    if _family[0]:
        return _family[0]
    fam = None
    if root is not None:
        try:
            import tkinter.font as tkfont
            available = set(tkfont.families(root))
            for name in FONT_STACK:
                if name in available:
                    fam = name
                    break
        except Exception:
            fam = None
    if not fam:
        fam = FONT_STACK[0]
    _family[0] = fam
    return fam


# 字号（像素，负数表示像素而非磅值，保证布局稳定）
SIZE = {
    'tiny': 10,
    'small': 12,
    'body': 14,
    'large': 16,
    'title': 18,
    'h3': 20,
    'h2': 24,
    'h1': 30,
}


def font(key='body', weight='normal', root=None, family=None):
    """返回可直接传入 tkinter 的字体元组。

    key 可以是 SIZE 中的名字，也可以是整数像素字号，或已有的字体元组/字符串。
    """
    if isinstance(key, (tuple, list)):
        return tuple(key)
    if isinstance(key, str) and key not in SIZE:
        return (key, -SIZE['body'], weight)
    size = SIZE[key] if isinstance(key, str) else int(key)
    fam = family or _resolve_family(root)
    ck = (fam, size, weight)
    if ck not in _font_cache:
        _font_cache[ck] = (fam, -size, weight)
    return _font_cache[ck]


def font_obj(key='body', weight='normal', root=None):
    """返回 tkinter.font.Font 实例（用于精确测量文本宽度）。"""
    import tkinter.font as tkfont
    spec = font(key, weight, root)
    ck = ('obj',) + tuple(spec)
    if ck not in _font_cache:
        _font_cache[ck] = tkfont.Font(root=root, family=spec[0],
                                      size=spec[1], weight=spec[2])
    return _font_cache[ck]


# ---------------------------------------------------------------------------
# 主题切换广播
# ---------------------------------------------------------------------------
_listeners = []


def on_theme_change(widget):
    """注册一个需要跟随主题重绘的组件（弱引用，避免内存泄漏）。"""
    try:
        ref = weakref.ref(widget)
    except TypeError:
        return
    _listeners.append(ref)


def _broadcast():
    alive = []
    for ref in _listeners:
        w = ref()
        if w is None:
            continue
        alive.append(ref)
        fn = getattr(w, '_ntk_apply_theme', None)
        if fn is not None:
            try:
                fn()
            except Exception:
                pass
    _listeners[:] = alive


def set_theme(name_or_tokens, broadcast=True):
    """切换主题。name_or_tokens 可以是 'light' / 'dark' / 自定义 dict。"""
    global theme
    if isinstance(name_or_tokens, dict):
        tokens = name_or_tokens
    elif str(name_or_tokens).lower() == 'dark':
        tokens = DARK
    else:
        tokens = LIGHT
    theme.clear()
    theme.update(tokens)
    theme.name = tokens.get('name', 'light')
    theme.is_dark = bool(tokens.get('is_dark', False))
    if broadcast:
        _broadcast()
    return theme


def toggle_theme():
    return set_theme('light' if theme.is_dark else 'dark')
