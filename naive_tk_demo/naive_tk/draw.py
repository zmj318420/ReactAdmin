# -*- coding: utf-8 -*-
"""
naive_tk.draw
=============

纯 tkinter Canvas 的绘制原语：圆角矩形、伪模糊阴影、文本截断、颜色运算。

tkinter 的 Canvas 没有抗锯齿，也没有阴影 API。这里用「多段圆弧采样构建圆角
多边形」+「多层半透明近似叠色」的方式，得到视觉上干净、柔和的效果，
不依赖 PIL 或任何第三方库。
"""

import math

__all__ = ['mix', 'lighten', 'darken', 'alpha_blend', 'is_light', 'luminance',
           'rr', 'rr_points', 'shadow', 'circle', 'line', 'text', 'fit_text',
           'text_width', 'dash', 'arc']


# ---------------------------------------------------------------------------
# 颜色
# ---------------------------------------------------------------------------
def _rgb(c):
    c = c.strip()
    if c.startswith('#'):
        c = c[1:]
    if len(c) == 3:
        c = ''.join([ch * 2 for ch in c])
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _hex(rgb):
    return '#%02X%02X%02X' % (int(rgb[0]), int(rgb[1]), int(rgb[2]))


def mix(c1, c2, t=0.5):
    """按比例混合两种颜色，t=0 取 c1，t=1 取 c2。"""
    r1, g1, b1 = _rgb(c1)
    r2, g2, b2 = _rgb(c2)
    return _hex((r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t))


def lighten(c, t=0.2):
    return mix(c, '#FFFFFF', t)


def darken(c, t=0.2):
    return mix(c, '#000000', t)


def alpha_blend(fg, bg, alpha):
    """等价于把 fg 以 alpha 不透明度叠加在 bg 上。"""
    return mix(bg, fg, alpha)


def luminance(c):
    r, g, b = _rgb(c)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def is_light(c):
    return luminance(c) > 0.62


# ---------------------------------------------------------------------------
# 圆角矩形
# ---------------------------------------------------------------------------
def rr_points(x1, y1, x2, y2, r, steps=7):
    """生成圆角矩形的多边形顶点（顺时针，从右上角开始采样圆弧）。"""
    if x2 < x1:
        x1, x2 = x2, x1
    if y2 < y1:
        y1, y2 = y2, y1
    w = x2 - x1
    h = y2 - y1
    if r <= 0:
        return [x1, y1, x2, y1, x2, y2, x1, y2]
    r = min(r, w / 2.0, h / 2.0)
    pts = []
    # (圆心, 起始角, 结束角)，角度为数学坐标系（屏幕 y 向下，故取负）
    corners = ((x2 - r, y1 + r, -90.0, 0.0),
               (x2 - r, y2 - r, 0.0, 90.0),
               (x1 + r, y2 - r, 90.0, 180.0),
               (x1 + r, y1 + r, 180.0, 270.0))
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / float(steps))
            pts.append(cx + r * math.cos(a))
            pts.append(cy + r * math.sin(a))
    return pts


def rr(canvas, x1, y1, x2, y2, r=4, fill='', outline='', width=1, tags=None,
       smooth=False):
    """在 canvas 上绘制一个圆角矩形，返回 item id。"""
    x1, y1, x2, y2 = round(x1), round(y1), round(x2), round(y2)
    if x2 - x1 <= 0 or y2 - y1 <= 0:
        return None
    if r <= 0.5:
        kw = {}
        if tags:
            kw['tags'] = tags
        return canvas.create_rectangle(x1, y1, x2, y2, fill=fill,
                                       outline=outline, width=width, **kw)
    pts = rr_points(x1, y1, x2, y2, r)
    kw = {}
    if tags:
        kw['tags'] = tags
    if width > 1 or outline:
        try:
            return canvas.create_polygon(pts, fill=fill, outline=outline or '',
                                         width=width, joinstyle='round',
                                         smooth=smooth, **kw)
        except Exception:
            return canvas.create_polygon(pts, fill=fill, outline=outline or '',
                                         width=width, **kw)
    return canvas.create_polygon(pts, fill=fill, outline='', **kw)


def shadow(canvas, x1, y1, x2, y2, r=6, bg='#FFFFFF', color='#000000',
           spread=10, steps=7, strength=0.10, dy=2, dx=0, tags=None):
    """伪模糊投影：由外向内绘制多层圆角矩形，颜色逐渐加深。

    视觉上等价于一个柔和的外发光/投影，性能远好于位图模糊。
    """
    if spread <= 0 or strength <= 0:
        return
    for k in range(steps, 0, -1):
        t = k / float(steps)                  # 1 = 最外层
        grow = spread * t
        a = strength * (1.0 - t) ** 1.35
        if a <= 0.002:
            continue
        col = alpha_blend(color, bg, a)
        rr(canvas, x1 - grow + dx, y1 - grow + dy, x2 + grow + dx,
           y2 + grow + dy, r + grow, fill=col, outline='', tags=tags)


def circle(canvas, cx, cy, r, fill='', outline='', width=1, tags=None):
    kw = {'fill': fill, 'outline': outline, 'width': width}
    if tags:
        kw['tags'] = tags
    return canvas.create_oval(cx - r, cy - r, cx + r, cy + r, **kw)


def line(canvas, pts, fill='#000000', width=1, smooth=False, cap='round',
         tags=None):
    kw = {'fill': fill, 'width': width, 'capstyle': cap,
          'joinstyle': 'round', 'smooth': smooth}
    if tags:
        kw['tags'] = tags
    return canvas.create_line(pts, **kw)


def arc(canvas, x1, y1, x2, y2, start, extent, style='arc', outline='#000000',
        width=1, fill='', tags=None):
    kw = {'start': start, 'extent': extent, 'style': style,
          'outline': outline, 'width': width}
    if fill:
        kw['fill'] = fill
    if tags:
        kw['tags'] = tags
    return canvas.create_arc(x1, y1, x2, y2, **kw)


def dash(canvas, x1, y1, x2, y2, fill, width=1, pattern=(3, 3), tags=None):
    kw = {'fill': fill, 'width': width, 'dash': pattern}
    if tags:
        kw['tags'] = tags
    return canvas.create_line(x1, y1, x2, y2, **kw)


# ---------------------------------------------------------------------------
# 文本
# ---------------------------------------------------------------------------
def text(canvas, x, y, s, font=None, fill='#000000', anchor='w', tags=None,
         width=None, justify='left'):
    """绘制文本。

    Tk 在部分平台上测量字体宽度与实际渲染不一致（尤其 Linux 上的中文字体），
    这里统一把 c/e 锚点换算成"左对齐 + 估算宽度偏移"，保证视觉居中准确。
    """
    if s and anchor in ('c', 'n', 's', 'center', 'e', 'ne', 'se'):
        try:
            root = canvas.winfo_toplevel()
        except Exception:
            root = None
        tw = text_width(s, font, root)
        if anchor in ('c', 'center'):
            x = x - tw / 2.0
            anchor = 'w'
        elif anchor == 'n':
            x = x - tw / 2.0
            anchor = 'nw'
        elif anchor == 's':
            x = x - tw / 2.0
            anchor = 'sw'
        elif anchor == 'e':
            x = x - tw
            anchor = 'w'
        elif anchor == 'ne':
            x = x - tw
            anchor = 'nw'
        elif anchor == 'se':
            x = x - tw
            anchor = 'sw'
    kw = {'text': s, 'fill': fill, 'anchor': anchor}
    if font:
        kw['font'] = font
    if width:
        kw['width'] = width
        kw['justify'] = justify
    if tags:
        kw['tags'] = tags
    return canvas.create_text(round(x), round(y), **kw)


_measure_cache = {}


def _font_px(font):
    """从字体描述里取出像素字号，用于估算字宽。"""
    try:
        if isinstance(font, (tuple, list)) and len(font) >= 2:
            size = font[1]
            if isinstance(size, int):
                return -size if size < 0 else int(size * 1.33)
        if isinstance(font, str):
            import tkinter.font as tkfont
            f = tkfont.nametofont(font)
            size = f.cget('size')
            return -size if size < 0 else int(size * 1.33)
    except Exception:
        pass
    return 14


def _char_w(ch, px):
    o = ord(ch)
    if o < 0x2E80:
        if ch in 'iljI.,;:!|`\'[]()':
            return px * 0.32
        if ch in 'mwMW@%&':
            return px * 0.90
        if ch == ' ':
            return px * 0.30
        if ch.isdigit():
            return px * 0.58
        if ch.isupper():
            return px * 0.70
        return px * 0.56
    return px * 1.0


def estimate_width(s, font):
    """按字面宽度估算文本像素宽度（中英混排都能对上）。"""
    px = _font_px(font)
    return sum(_char_w(ch, px) for ch in s)


def text_width(s, font, root=None):
    """测量字符串像素宽度（带缓存）。

    取 Tk 实测值与字面估算值的较大者：Windows/macOS 上二者接近，
    Linux 上字体族未进入 X 核心字体表时实测会明显偏小，用估算兜底。
    """
    key = (tuple(font) if isinstance(font, (tuple, list)) else font, s)
    hit = _measure_cache.get(key)
    if hit is not None:
        return hit
    try:
        import tkinter.font as tkfont
        f = tkfont.Font(root=root, font=font)
        w = f.measure(s)
    except Exception:
        w = 0
    est = estimate_width(s, font)
    if w <= 0:
        w = est
    elif w < est * 0.88:
        # 实测明显偏小（字体族回退），以估算为准
        w = est
    if len(_measure_cache) > 4000:
        _measure_cache.clear()
    _measure_cache[key] = w
    return w


def spinner(canvas, cx, cy, size=16, color='#18A058', angle=0, width=None,
            track=None, tags=None):
    """环形加载指示器：一段 270° 的圆弧，angle 为旋转角（度）。"""
    r = size / 2.0 - max(1.0, size / 16.0)
    if width is None:
        width = max(1.6, size / 9.0)
    x1, y1 = cx - r, cy - r
    x2, y2 = cx + r, cy + r
    kw = {}
    if tags:
        kw['tags'] = tags
    ids = []
    if track:
        ids.append(canvas.create_oval(x1, y1, x2, y2, outline=track, width=width, **kw))
    ids.append(canvas.create_arc(x1, y1, x2, y2, start=angle, extent=280,
                                 style='arc', outline=color, width=width, **kw))
    return ids


def fit_text(s, font, max_w, root=None, ellipsis=u'\u2026'):
    """把文本裁剪到 max_w 像素内，超出部分用省略号替代。"""
    if not s:
        return s
    if text_width(s, font, root) <= max_w:
        return s
    lo, hi = 0, len(s)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if text_width(s[:mid] + ellipsis, font, root) <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return s[:lo] + ellipsis
