# -*- coding: utf-8 -*-
"""
naive_tk
========

纯原生 tkinter 实现的 Naive UI 风格组件库。

* 零第三方依赖，兼容 Python 3.4+ / Python 3.6 及以下版本
* 所有组件自绘（Canvas），支持圆角、柔和阴影、矢量图标、明暗主题
* 控件遵循 Naive UI 的尺寸体系：small / medium / large

快速开始::

    import tkinter as tk
    import naive_tk as ntk

    root = tk.Tk()
    ntk.init(root)
    card = ntk.NCard(root, title='你好 naive_tk')
    card.pack(fill='both', expand=True, padx=24, pady=24)
    ntk.NButton(card.body, '点我', type='primary',
                command=lambda: ntk.message.success('操作成功')).pack(anchor='w')
    root.mainloop()
"""

from .theming import (theme, set_theme, toggle_theme, font, on_theme_change,
                    LIGHT, DARK, Theme)
from .base import SIZE_H, RADIUS, PAD, NWidget, safe_cursor
from . import draw
from . import icons

from .button import NButton, NIconButton
from .inputs import NInput, NTextarea, NInputNumber
from .select import NSelect, NDatePicker
from .controls import (NCheckbox, NRadioGroup, NSwitch, NSlider, NRate,
                       NSegmented)
from .scrollbar import NScrollBar
from .display import (NCard, NTag, NBadge, NAvatar, NDivider, NAlert, NProgress,
                      NStatistic, NEmpty, NResult, NSkeleton, NLoading)
from .data import NTimeline, NSteps, NDescriptions, NCollapse
from .navigation import NTabs, NMenu, NBreadcrumb, NPagination
from .table import NTable
from .form import NForm, NFormItem, NSpace
from .overlay import (NTooltip, NPopover, NDropdown, NModal, NDrawer,
                      message, notification)

__version__ = '1.0.0'

__all__ = [
    # 主题
    'theme', 'set_theme', 'toggle_theme', 'font', 'on_theme_change',
    'LIGHT', 'DARK', 'Theme', 'init',
    'SIZE_H', 'RADIUS', 'PAD', 'NWidget', 'draw', 'icons', 'safe_cursor',
    # 按钮
    'NButton', 'NIconButton',
    # 表单
    'NInput', 'NTextarea', 'NInputNumber', 'NSelect', 'NDatePicker',
    'NCheckbox', 'NRadioGroup', 'NSwitch', 'NSlider', 'NRate', 'NSegmented',
    'NForm', 'NFormItem', 'NSpace',
    # 展示
    'NCard', 'NTag', 'NBadge', 'NAvatar', 'NDivider', 'NAlert', 'NProgress',
    'NStatistic', 'NEmpty', 'NResult', 'NSkeleton', 'NLoading',
    'NTimeline', 'NSteps', 'NDescriptions', 'NCollapse',
    # 导航
    'NTabs', 'NMenu', 'NBreadcrumb', 'NPagination',
    # 数据
    'NTable', 'NScrollBar',
    # 浮层
    'NTooltip', 'NPopover', 'NDropdown', 'NModal', 'NDrawer',
    'message', 'notification',
]


def init(root=None, theme_name='light', font_family=None):
    """初始化：解析字体族、应用主题，返回 root。

    Tk 必须先创建 root 才能枚举字体，因此建议在 ``tk.Tk()`` 之后调用一次。
    """
    import tkinter as tk
    if root is None:
        root = getattr(tk, '_default_root', None)
    from .theming import reset_family, set_font_family, _resolve_family
    if font_family:
        set_font_family(font_family)
    else:
        reset_family()
    _resolve_family(root)
    set_theme(theme_name)
    return root
