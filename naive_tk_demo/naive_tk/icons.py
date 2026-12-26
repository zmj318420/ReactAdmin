# -*- coding: utf-8 -*-
"""
naive_tk.icons
==============

纯矢量图标：基于 24x24 栅格的路径描述，用 Canvas 图元实时绘制。

优点：无图片资源、任意尺寸清晰、颜色随主题变化。

用法::

    from naive_tk import icons
    icons.draw_icon(canvas, 'check', 20, 20, size=16, color='#18A058')
"""

import math

__all__ = ['ICONS', 'draw_icon', 'icon_names', 'has_icon']

# 路径描述格式：
#   lines   : [[(x,y), ...], ...]       折线（描边）
#   polys   : [[(x,y), ...], ...]       闭合多边形（描边）
#   fills   : [[(x,y), ...], ...]       闭合多边形（填充）
#   circles : [(cx, cy, r, mode), ...]  mode: 's' 描边 / 'f' 填充
#   arcs    : [(x1, y1, x2, y2, start, extent), ...]
#   rects   : [(x1, y1, x2, y2, radius, mode), ...]
#   smooth  : 是否对 lines 使用平滑曲线
ICONS = {
    'check': {'lines': [[(4.5, 12.5), (9.5, 17.5), (19.5, 6.5)]]},
    'close': {'lines': [[(6, 6), (18, 18)], [(18, 6), (6, 18)]]},
    'plus': {'lines': [[(12, 5), (12, 19)], [(5, 12), (19, 12)]]},
    'minus': {'lines': [[(5, 12), (19, 12)]]},
    'chevron-down': {'lines': [[(6, 9), (12, 15), (18, 9)]]},
    'chevron-up': {'lines': [[(6, 15), (12, 9), (18, 15)]]},
    'chevron-left': {'lines': [[(15, 5.5), (8.5, 12), (15, 18.5)]]},
    'chevron-right': {'lines': [[(9, 5.5), (15.5, 12), (9, 18.5)]]},
    'arrow-right': {'lines': [[(4, 12), (19.5, 12)], [(13.5, 6), (19.5, 12), (13.5, 18)]]},
    'arrow-left': {'lines': [[(20, 12), (4.5, 12)], [(10.5, 6), (4.5, 12), (10.5, 18)]]},
    'arrow-up': {'lines': [[(12, 20), (12, 4.5)], [(6, 10.5), (12, 4.5), (18, 10.5)]]},
    'arrow-down': {'lines': [[(12, 4), (12, 19.5)], [(6, 13.5), (12, 19.5), (18, 13.5)]]},
    'caret-down': {'fills': [[(7, 9.5), (17, 9.5), (12, 15.5)]]},
    'caret-up': {'fills': [[(7, 14.5), (17, 14.5), (12, 8.5)]]},
    'search': {'circles': [(10.8, 10.8, 6.6, 's')], 'lines': [[(15.6, 15.6), (20, 20)]]},
    'info': {'circles': [(12, 12, 9, 's'), (12, 7.8, 1.05, 'f')],
             'lines': [[(12, 11), (12, 16.6)]]},
    'success': {'circles': [(12, 12, 9, 's')],
                'lines': [[(7.8, 12.3), (10.8, 15.3), (16.4, 8.9)]]},
    'warning': {'polys': [[(12, 3.4), (21.6, 20.2), (2.4, 20.2)]],
                'lines': [[(12, 9), (12, 14.2)]],
                'circles': [(12, 17.2, 0.95, 'f')]},
    'error': {'circles': [(12, 12, 9, 's')],
              'lines': [[(9.2, 9.2), (14.8, 14.8)], [(14.8, 9.2), (9.2, 14.8)]]},
    'dot': {'circles': [(12, 12, 4, 'f')]},
    'more': {'circles': [(5.6, 12, 1.5, 'f'), (12, 12, 1.5, 'f'), (18.4, 12, 1.5, 'f')]},
    'more-v': {'circles': [(12, 5.6, 1.5, 'f'), (12, 12, 1.5, 'f'), (12, 18.4, 1.5, 'f')]},
    'star': {'star': (12, 12.4, 9.2, 4.1, False)},
    'star-fill': {'star': (12, 12.4, 9.2, 4.1, True)},
    'heart': {'heart': (12, 13.0, 9.2, False)},
    'heart-fill': {'heart': (12, 13.0, 9.2, True)},
    'user': {'circles': [(12, 8.2, 3.9, 's')],
             'arcs': [(4.6, 13.2, 19.4, 27.0, 0, 180)]},
    'users': {'circles': [(9.4, 8.2, 3.4, 's')],
              'arcs': [(3.2, 12.8, 15.6, 26.0, 0, 180)],
              'lines': [[(16.4, 5.2), (17.6, 5.4), (18.2, 6.2)]]},
    'settings': {'circles': [(12, 12, 3.1, 's')], 'spokes': (12, 12, 6.4, 9.4, 8)},
    'home': {'polys': [[(3.4, 11.2), (12, 3.6), (20.6, 11.2)]],
             'polys2': [[(5.6, 10.2), (5.6, 20.2), (18.4, 20.2), (18.4, 10.2)]],
             'lines': [[(10, 20.2), (10, 14.4), (14, 14.4), (14, 20.2)]]},
    'bell': {'arcs': [(6.2, 4.6, 17.8, 16.2, 0, 180)],
             'lines': [[(6.2, 10.4), (6.2, 16.4)], [(17.8, 10.4), (17.8, 16.4)],
                       [(4.8, 16.4), (19.2, 16.4)]],
             'arcs2': [(9.8, 16.2, 14.2, 20.6, 180, 180)]},
    'calendar': {'rects': [(3.8, 5.6, 20.2, 20.4, 2.6, 's')],
                 'lines': [[(3.8, 10.4), (20.2, 10.4)],
                           [(8.4, 3.2), (8.4, 7.6)], [(15.6, 3.2), (15.6, 7.6)]]},
    'menu': {'lines': [[(4, 7), (20, 7)], [(4, 12), (20, 12)], [(4, 17), (20, 17)]]},
    'edit': {'polys': [[(3.8, 20.2), (5.4, 15.2), (16.2, 4.4), (19.6, 7.8),
                        (8.8, 18.6)]],
             'lines': [[(14.4, 6.2), (17.8, 9.6)]]},
    'trash': {'lines': [[(4, 7), (20, 7)], [(9.6, 7), (9.6, 4.4), (14.4, 4.4), (14.4, 7)],
                        [(6.4, 7), (7.5, 20.6)], [(17.6, 7), (16.5, 20.6)],
                        [(7.5, 20.6), (16.5, 20.6)],
                        [(10.4, 10.6), (10.8, 17.4)], [(13.6, 10.6), (13.2, 17.4)]]},
    'download': {'lines': [[(12, 3.6), (12, 15.4)], [(7, 10.4), (12, 15.4), (17, 10.4)],
                           [(4.4, 20.2), (19.6, 20.2)]]},
    'upload': {'lines': [[(12, 15.6), (12, 3.8)], [(7, 8.8), (12, 3.8), (17, 8.8)],
                         [(4.4, 20.2), (19.6, 20.2)]]},
    'eye': {'arcs': [(2.6, 7.4, 21.4, 16.6, 0, 180), (2.6, 7.4, 21.4, 16.6, 180, 180)],
            'circles': [(12, 12, 3.1, 's')]},
    'lock': {'rects': [(5.4, 10.8, 18.6, 20.4, 2.4, 's')],
             'arcs': [(8.2, 4.2, 15.8, 13.0, 0, 180)]},
    'mail': {'rects': [(3.4, 5.8, 20.6, 18.2, 2.4, 's')],
             'lines': [[(4.4, 7.4), (12, 13.2), (19.6, 7.4)]]},
    'refresh': {'arcs': [(4.6, 4.6, 19.4, 19.4, 55, 285)],
                'lines': [[(17.2, 2.8), (18.6, 8.0), (13.4, 8.6)]]},
    'filter': {'polys': [[(3.6, 5), (20.4, 5), (14, 12.6), (14, 19.4), (10, 21.2),
                          (10, 12.6)]]},
    'grid': {'rects': [(3.8, 3.8, 10.4, 10.4, 2, 's'), (13.6, 3.8, 20.2, 10.4, 2, 's'),
                       (3.8, 13.6, 10.4, 20.2, 2, 's'), (13.6, 13.6, 20.2, 20.2, 2, 's')]},
    'dashboard': {'rects': [(3.6, 3.6, 10.6, 10.6, 2, 's'), (13.4, 3.6, 20.4, 13.2, 2, 's'),
                            (3.6, 13.4, 10.6, 20.4, 2, 's'),
                            (13.4, 16.0, 20.4, 20.4, 2, 's')]},
    'list': {'lines': [[(9, 6), (20, 6)], [(9, 12), (20, 12)], [(9, 18), (20, 18)]],
             'circles': [(5, 6, 1.4, 'f'), (5, 12, 1.4, 'f'), (5, 18, 1.4, 'f')]},
    'play': {'fills': [[(8, 5.2), (19, 12), (8, 18.8)]]},
    'pause': {'fills': [[(7.4, 5.4), (10.8, 5.4), (10.8, 18.6), (7.4, 18.6)],
                        [(13.2, 5.4), (16.6, 5.4), (16.6, 18.6), (13.2, 18.6)]]},
    'folder': {'polys': [[(3.4, 7), (9.2, 7), (11.2, 9.6), (20.6, 9.6), (20.6, 19.6),
                          (3.4, 19.6)]]},
    'file': {'polys': [[(5.8, 3.4), (13.8, 3.4), (18.6, 8.2), (18.6, 20.6), (5.8, 20.6)]],
             'lines': [[(13.6, 3.6), (13.6, 8.4), (18.4, 8.4)]]},
    'sun': {'circles': [(12, 12, 4.2, 's')],
            'rays': (12, 12, 6.8, 9.6, 8)},
    'moon': {'crescent': (12, 12, 8.4, 6.0)},
    'chart': {'lines': [[(3.6, 20.2), (20.4, 20.2)],
                        [(7.4, 20.2), (7.4, 13.4)], [(12, 20.2), (12, 8.4)],
                        [(16.6, 20.2), (16.6, 11.2)]]},
    'logout': {'polys': [[(14.2, 3.6), (4.2, 3.6), (4.2, 20.4), (14.2, 20.4)]],
               'lines': [[(10, 12), (21, 12)], [(16.8, 7.8), (21, 12), (16.8, 16.2)]]},
    'login': {'polys': [[(9.8, 3.6), (19.8, 3.6), (19.8, 20.4), (9.8, 20.4)]],
              'lines': [[(3, 12), (14.4, 12)], [(10.2, 7.8), (14.4, 12), (10.2, 16.2)]]},
    'clock': {'circles': [(12, 12, 9, 's')], 'lines': [[(12, 6.6), (12, 12), (16, 14.4)]]},
    'link': {'lines': [[(9.6, 14.4), (14.4, 9.6)]],
             'arcs': [(3.2, 9.2, 12.2, 18.2, 130, 250)],
             'arcs2': [(11.8, 5.8, 20.8, 14.8, -50, 250)]},
    'copy': {'rects': [(8.4, 8.4, 20.2, 20.2, 2.4, 's')],
             'lines': [[(5.4, 15.6), (4.2, 15.6), (4.2, 4.2), (15.6, 4.2), (15.6, 5.4)]]},
    'external': {'polys': [[(13.4, 3.8), (3.8, 3.8), (3.8, 20.2), (20.2, 20.2),
                            (20.2, 10.6)]],
                 'lines': [[(11.4, 12.6), (20.6, 3.4)], [(14.8, 3.4), (20.6, 3.4),
                                                         (20.6, 9.2)]]},
    'sort': {'lines': [[(7.6, 4.4), (7.6, 19.6)], [(4.4, 7.6), (7.6, 4.4), (10.8, 7.6)],
                       [(16.4, 19.6), (16.4, 4.4)], [(13.2, 16.4), (16.4, 19.6),
                                                     (19.6, 16.4)]]},
    'code': {'lines': [[(8.4, 7), (3.4, 12), (8.4, 17)], [(15.6, 7), (20.6, 12),
                                                           (15.6, 17)]]},
    'shield': {'polys': [[(12, 3.2), (20, 6.4), (20, 12.4), (12, 20.8), (4, 12.4),
                          (4, 6.4)]]},
    'fire': {'polys': [[(12, 2.6), (16.4, 8.6), (15.2, 12.4), (18, 14.6), (18, 17.4),
                        (15.4, 21), (8.6, 21), (6, 17.4), (7.4, 13.4), (10.4, 10.4),
                        (9.6, 6.6)]]},
}


# ---------------------------------------------------------------------------
# 复杂形状的几何生成
# ---------------------------------------------------------------------------
def _star_points(cx, cy, r_out, r_in, n=5):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / n
        pts.append(cx + r * math.cos(a))
        pts.append(cy + r * math.sin(a))
    return pts


def _heart_points(cx, cy, s):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40.0
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
              - math.cos(4 * t))
        pts.append(cx + x * s / 16.0 * 0.92)
        pts.append(cy + y * s / 16.0 * 0.92)
    return pts


def _crescent_points(cx, cy, r, offset):
    """月牙：大圆右侧 + 内切圆反向。"""
    pts = []
    for i in range(25):
        a = math.radians(-62 + 124.0 * i / 24.0)
        pts.append(cx + r * math.sin(a))
        pts.append(cy - r * math.cos(a))
    for i in range(25):
        a = math.radians(62 - 124.0 * i / 24.0)
        pts.append(cx + offset + (r * 0.86) * math.sin(a))
        pts.append(cy - (r * 0.86) * math.cos(a))
    return pts


def draw_icon(canvas, name, cx, cy, size=16, color='#333', width=None,
              tags=None, bg=None):
    """在 (cx, cy) 处绘制大小为 size 的图标，返回创建的 item id 列表。"""
    spec = ICONS.get(name)
    if spec is None:
        return []
    k = size / 24.0
    ox, oy = cx - size / 2.0, cy - size / 2.0
    if width is None:
        width = max(1.2, 2.0 * k * 1.05)
    ids = []
    kw = {}
    if tags:
        kw['tags'] = tags

    def P(x, y):
        return (ox + x * k, oy + y * k)

    for path in spec.get('lines', []):
        pts = []
        for x, y in path:
            px, py = P(x, y)
            pts.extend((px, py))
        ids.append(canvas.create_line(pts, fill=color, width=width,
                                      capstyle='round', joinstyle='round', **kw))
    for path in spec.get('polys', []) + spec.get('polys2', []):
        pts = []
        for x, y in path:
            px, py = P(x, y)
            pts.extend((px, py))
        ids.append(canvas.create_polygon(pts, fill='', outline=color,
                                         width=width, joinstyle='round', **kw))
    for path in spec.get('fills', []):
        pts = []
        for x, y in path:
            px, py = P(x, y)
            pts.extend((px, py))
        ids.append(canvas.create_polygon(pts, fill=color, outline=color,
                                         width=max(1.0, width * 0.6), **kw))
    for item in spec.get('circles', []):
        ccx, ccy, r, mode = item
        px, py = P(ccx, ccy)
        r = r * k
        fill = color if mode == 'f' else ''
        ids.append(canvas.create_oval(px - r, py - r, px + r, py + r, fill=fill,
                                      outline=color if mode == 's' else '',
                                      width=width if mode == 's' else 0, **kw))
    for item in spec.get('arcs', []) + spec.get('arcs2', []):
        x1, y1, x2, y2, start, extent = item
        p1 = P(x1, y1)
        p2 = P(x2, y2)
        ids.append(canvas.create_arc(p1[0], p1[1], p2[0], p2[1], start=start,
                                     extent=extent, style='arc', outline=color,
                                     width=width, **kw))
    for item in spec.get('rects', []):
        x1, y1, x2, y2, r, mode = item
        p1 = P(x1, y1)
        p2 = P(x2, y2)
        pts = _rr_pts(p1[0], p1[1], p2[0], p2[1], r * k)
        ids.append(canvas.create_polygon(pts, fill=color if mode == 'f' else '',
                                         outline=color, width=width,
                                         joinstyle='round', **kw))
    if 'spokes' in spec:
        ccx, ccy, r1, r2, n = spec['spokes']
        c = P(ccx, ccy)
        for i in range(n):
            a = math.radians(360.0 * i / n)
            ids.append(canvas.create_line(
                c[0] + r1 * k * math.cos(a), c[1] + r1 * k * math.sin(a),
                c[0] + r2 * k * math.cos(a), c[1] + r2 * k * math.sin(a),
                fill=color, width=width, capstyle='round', **kw))
    if 'rays' in spec:
        ccx, ccy, r1, r2, n = spec['rays']
        c = P(ccx, ccy)
        for i in range(n):
            a = math.radians(360.0 * i / n)
            ids.append(canvas.create_line(
                c[0] + r1 * k * math.cos(a), c[1] + r1 * k * math.sin(a),
                c[0] + r2 * k * math.cos(a), c[1] + r2 * k * math.sin(a),
                fill=color, width=width, capstyle='round', **kw))
    if 'star' in spec:
        ccx, ccy, ro, ri, filled = spec['star']
        c = P(ccx, ccy)
        pts = _star_points(c[0], c[1], ro * k, ri * k)
        ids.append(canvas.create_polygon(pts, fill=color if filled else '',
                                         outline=color, width=width,
                                         joinstyle='round', **kw))
    if 'heart' in spec:
        ccx, ccy, s, filled = spec['heart']
        c = P(ccx, ccy)
        pts = _heart_points(c[0], c[1], s * k)
        ids.append(canvas.create_polygon(pts, fill=color if filled else '',
                                         outline=color, width=width,
                                         joinstyle='round', smooth=True, **kw))
    if 'crescent' in spec:
        ccx, ccy, r, off = spec['crescent']
        c = P(ccx, ccy)
        pts = _crescent_points(c[0], c[1], r * k, off * k)
        ids.append(canvas.create_polygon(pts, fill=color, outline=color,
                                         width=max(1.0, width * 0.5),
                                         smooth=True, **kw))
    return ids


def _rr_pts(x1, y1, x2, y2, r, steps=5):
    import math as _m
    r = min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0)
    pts = []
    for cx, cy, a0, a1 in ((x2 - r, y1 + r, -90.0, 0.0), (x2 - r, y2 - r, 0.0, 90.0),
                           (x1 + r, y2 - r, 90.0, 180.0), (x1 + r, y1 + r, 180.0, 270.0)):
        for i in range(steps + 1):
            a = _m.radians(a0 + (a1 - a0) * i / float(steps))
            pts.append(cx + r * _m.cos(a))
            pts.append(cy + r * _m.sin(a))
    return pts


def icon_names():
    return sorted(ICONS.keys())


def has_icon(name):
    return name in ICONS
