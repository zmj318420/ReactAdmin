# -*- coding: utf-8 -*-
"""
naive_tk 综合示例
=================

运行::

    python demo.py

包含五个页面：仪表盘 / 表单 / 展示 / 数据 / 反馈，
右上角可以切换明暗主题。全部界面由 naive_tk 组件拼装而成。
"""

import sys
import os
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import naive_tk as ntk


# ---------------------------------------------------------------------------
# 假数据
# ---------------------------------------------------------------------------
PEOPLE = [
    {'name': '张伟', 'dept': '研发中心', 'city': '合肥', 'score': 92, 'state': '在职'},
    {'name': '李思远', 'dept': '产品设计部', 'city': '上海', 'score': 88, 'state': '在职'},
    {'name': '王芳', 'dept': '市场部', 'city': '北京', 'score': 76, 'state': '试用'},
    {'name': '赵敏', 'dept': '财务部', 'city': '深圳', 'score': 95, 'state': '在职'},
    {'name': '陈晨', 'dept': '客服中心', 'city': '广州', 'score': 61, 'state': '离职'},
    {'name': '周未', 'dept': '研发中心', 'city': '杭州', 'score': 84, 'state': '在职'},
    {'name': '孙可', 'dept': '运营部', 'city': '成都', 'score': 79, 'state': '在职'},
    {'name': '吴桐', 'dept': '设计中心', 'city': '武汉', 'score': 90, 'state': '试用'},
    {'name': '郑晓', 'dept': '法务部', 'city': '南京', 'score': 87, 'state': '在职'},
    {'name': '钱进', 'dept': '研发中心', 'city': '西安', 'score': 73, 'state': '离职'},
    {'name': '冯雪', 'dept': '人力资源', 'city': '苏州', 'score': 91, 'state': '在职'},
    {'name': '褚明', 'dept': '采购部', 'city': '青岛', 'score': 68, 'state': '试用'},
]

COLUMNS = [
    {'key': 'name', 'title': '姓名', 'width': 120},
    {'key': 'dept', 'title': '部门', 'width': 160},
    {'key': 'city', 'title': '城市', 'width': 110},
    {'key': 'score', 'title': '评分', 'width': 100, 'align': 'right'},
    {'key': 'state', 'title': '状态', 'width': 110},
]


# ---------------------------------------------------------------------------
class App(object):
    def __init__(self, root):
        self.root = root
        self.pages = {}
        self.current = None
        self.page_builders = {
            'dash': self.build_dash,
            'form': self.build_form,
            'show': self.build_show,
            'data': self.build_data,
            'feed': self.build_feed,
        }
        self._build_chrome()
        self.show_page('dash')
        self.apply_theme()

    # ---- 外框 ---------------------------------------------------------
    def _build_chrome(self):
        root = self.root
        t = ntk.theme

        self.header = tk.Frame(root, bg=t['card'], bd=0, highlightthickness=0,
                               height=58)
        self.header.pack(side='top', fill='x')
        self.header.pack_propagate(False)

        self.logo = tk.Label(self.header, text='naive_tk', bg=t['card'],
                             fg=t['primary'], font=ntk.font('h3', 'bold'),
                             anchor='w')
        self.logo.pack(side='left', padx=(22, 0), pady=(0, 2))

        self.sub = tk.Label(self.header, text='纯 tkinter · Naive UI 风格组件库',
                            bg=t['card'], fg=t['text3'], font=ntk.font('small'),
                            anchor='w')
        self.sub.pack(side='left', padx=(12, 0), pady=(2, 0))

        right = tk.Frame(self.header, bg=t['card'])
        right.pack(side='right', padx=(0, 18))
        self.theme_btn = ntk.NButton(right, '暗色主题', type='default',
                                     size='small', icon='moon',
                                     command=self.toggle)
        self.theme_btn.pack(side='right', padx=(10, 0))
        self.about = ntk.NButton(right, '关于', type='primary', size='small',
                                 command=self.about_dialog)
        self.about.pack(side='right')
        self.right_box = right

        # 侧边栏
        self.side = tk.Frame(root, bg=t['card'], bd=0, highlightthickness=0,
                             width=212)
        self.side.pack(side='left', fill='y')
        self.side.pack_propagate(False)
        self.menu = ntk.NMenu(self.side, width=212, value='dash',
                              on_change=self.on_menu,
                              items=[
                                  {'key': 'dash', 'label': '仪表盘', 'icon': 'dashboard'},
                                  {'key': 'form', 'label': '表单', 'icon': 'edit'},
                                  {'group': '组件'},
                                  {'key': 'show', 'label': '展示', 'icon': 'file'},
                                  {'key': 'data', 'label': '数据表格', 'icon': 'grid'},
                                  {'key': 'feed', 'label': '反馈与浮层', 'icon': 'bell'},
                              ])
        self.menu.pack(fill='both', expand=True, padx=8, pady=10)

        # 内容区
        self.content = tk.Frame(root, bg=t['body'], bd=0, highlightthickness=0)
        self.content.pack(side='left', fill='both', expand=True)

        self.footer = tk.Frame(root, bg=t['body'], height=1)
        self.footer.pack(side='bottom', fill='x')

    def apply_theme(self):
        t = ntk.theme
        for w in (self.header, self.logo, self.sub, self.right_box,
                  self.side, self.content):
            try:
                w.configure(bg=t['card'] if w is not self.content else t['body'])
            except Exception:
                pass
        self.sub.configure(fg=t['text3'])
        self.logo.configure(fg=t['primary'])
        for child in self.content.winfo_children():
            try:
                child.configure(bg=t['body'])
            except Exception:
                pass
        self.theme_btn.set_text('亮色主题' if t['is_dark'] else '暗色主题')

    def toggle(self):
        prev = dict(ntk.theme)
        ntk.toggle_theme()
        t = ntk.theme
        # 用一个「旧色 -> 新色」映射，把普通 tk 控件的颜色也一起换掉
        self._map = {}
        for k, v in prev.items():
            if isinstance(v, str) and v.startswith('#'):
                nv = t.get(k)
                if isinstance(nv, str):
                    self._map[v.lower()] = nv
        self.apply_theme()
        self.remap(self.root)

    def remap(self, w):
        cmap = self._map
        try:
            b = str(w.cget('bg'))
        except Exception:
            b = None
        if b and b.lower() in cmap:
            try:
                w.configure(bg=cmap[b.lower()])
            except Exception:
                pass
        try:
            f = str(w.cget('fg'))
        except Exception:
            f = None
        if f and f.lower() in cmap:
            try:
                w.configure(fg=cmap[f.lower()])
            except Exception:
                pass
        for c in w.winfo_children():
            self.remap(c)

    # ---- 页面切换 -----------------------------------------------------
    def on_menu(self, key, item):
        self.show_page(key)

    def show_page(self, key):
        if key == self.current:
            return
        page = self.pages.get(key)
        if page is None:
            page = tk.Frame(self.content, bg=ntk.theme['body'])
            self.page_builders[key](page)
            self.pages[key] = page
        if self.current is not None:
            self.pages[self.current].pack_forget()
        page.pack(fill='both', expand=True, padx=20, pady=18)
        self.current = key

    # ---- 通用小工具 ---------------------------------------------------
    def card(self, parent, title, w=None, h=None, subtitle=None, extra=None):
        c = ntk.NCard(parent, title=title, subtitle=subtitle, extra=extra,
                      width=w, height=h)
        return c

    # ===================================================================
    # 页面 1：仪表盘
    # ===================================================================
    def build_dash(self, page):
        t = ntk.theme
        row = tk.Frame(page, bg=t['body'])
        row.pack(fill='x')
        stats = [('总销售额', '¥ 128,930', '+12.4%', ntk.theme['success']),
                 ('订单数', '3,846', '+3.1%', ntk.theme['success']),
                 ('活跃用户', '2,046', '-1.8%', ntk.theme['error']),
                 ('转化率', '4.62%', '+0.6%', ntk.theme['success'])]
        for i, (lab, val, delta, col) in enumerate(stats):
            c = self.card(row, None, w=200, h=118)
            c.pack(side='left', padx=(0 if i == 0 else 12, 0))
            ntk.NStatistic(c.body, label=lab, value=val, width=160).pack(anchor='w')
            ntk.NTag(c.body, delta, type='success' if col == ntk.theme['success']
                     else 'error', size='small', bordered=True).pack(anchor='w',
                                                                     pady=(4, 0))

        mid = tk.Frame(page, bg=t['body'])
        mid.pack(fill='x', pady=(14, 0))

        c1 = self.card(mid, '本月目标', w=430)
        c1.pack(side='left')
        for name, v, st in [('销售额', 68, None), ('新客户', 45, 'info'),
                            ('回款', 92, 'success')]:
            box = tk.Frame(c1.body, bg=ntk.theme['card'])
            box.pack(fill='x', pady=(0, 10))
            ntk.NProgress(box, value=v, status=st, width=380).pack(anchor='w')

        c2 = self.card(mid, '最近动态', w=320)
        c2.pack(side='left', padx=(14, 0))
        ntk.NTimeline(c2.body, width=270, items=[
            {'title': '张伟 提交了周报', 'time': '10:24'},
            {'title': '市场部 创建了新活动', 'time': '09:12', 'type': 'info'},
            {'title': '系统 完成每日备份', 'time': '08:00', 'type': 'success'},
        ]).pack(anchor='w')

        c3 = self.card(page, '成员概览', w=None)
        c3.pack(fill='x', pady=(14, 0))
        tb = ntk.NTable(c3.body, columns=COLUMNS, data=PEOPLE[:6], sortable=True,
                        height=264, width=760)
        tb.pack(anchor='w')

    # ===================================================================
    # 页面 2：表单
    # ===================================================================
    def build_form(self, page):
        t = ntk.theme
        wrap = tk.Frame(page, bg=t['body'])
        wrap.pack(fill='both', expand=True)

        left = self.card(wrap, '新建项目', subtitle='带 * 为必填项', w=520)
        left.pack(side='left', anchor='n')
        form = ntk.NForm(left.body, label_place='left', label_width=76, gap=10)

        self.f_name = ntk.NInput(form, placeholder='例如：官网改版', width=340)
        form.add('项目名称', self.f_name, required=True)
        self.f_owner = ntk.NSelect(form, width=340, value='研发中心',
                                   options=['研发中心', '产品设计部', '市场部',
                                            '运营部'])
        form.add('所属部门', self.f_owner, required=True)
        self.f_date = ntk.NDatePicker(form, width=340)
        form.add('启动日期', self.f_date)
        self.f_level = ntk.NRadioGroup(form, options=['高', '中', '低'], value='中')
        form.add('优先级', self.f_level)
        self.f_num = ntk.NInputNumber(form, value=30, min_value=1, max_value=365,
                                      width=120)
        form.add('周期（天）', self.f_num)
        self.f_tags = ntk.NCheckbox(form, '同步到日历', checked=True)
        form.add('附加选项', self.f_tags)
        self.f_desc = ntk.NTextarea(form, placeholder='项目目标、范围说明…',
                                    width=340, height=76)
        form.add('描述', self.f_desc)
        form.pack(anchor='w')

        bar = tk.Frame(left.body, bg=t['card'])
        bar.pack(fill='x', pady=(16, 0))
        ntk.NButton(bar, '提交', type='primary', icon='check',
                    command=self.submit_form).pack(side='left')
        ntk.NButton(bar, '重置', type='default',
                    command=self.reset_form).pack(side='left', padx=(10, 0))
        ntk.NButton(bar, '纯文字按钮', type='text',
                    command=self.fake_error).pack(side='left', padx=(10, 0))

        right = self.card(wrap, '其他控件', w=330)
        right.pack(side='left', padx=(14, 0), anchor='n')
        ntk.NTag(right.body, '滑块', size='small', bordered=True).pack(anchor='w')
        self.slider = ntk.NSlider(right.body, value=60, width=260)
        self.slider.pack(anchor='w', pady=(6, 14))
        ntk.NTag(right.body, '评分', size='small', bordered=True).pack(anchor='w')
        self.rate = ntk.NSlider
        ntk.NRate(right.body, value=4, count=5).pack(anchor='w', pady=(6, 14))
        ntk.NTag(right.body, '开关 / 分段', size='small', bordered=True).pack(anchor='w')
        sw = tk.Frame(right.body, bg=t['card'])
        sw.pack(anchor='w', pady=(6, 14))
        ntk.NSwitch(sw, checked=True).pack(side='left', padx=(0, 14))
        ntk.NSwitch(sw).pack(side='left')
        ntk.NSegmented(right.body, options=['日', '周', '月'],
                       value='周').pack(anchor='w', pady=(0, 14))
        ntk.NTag(right.body, '数字输入', size='small', bordered=True).pack(anchor='w')
        ntk.NInputNumber(right.body, value=8, width=140).pack(anchor='w', pady=(6, 0))

    def submit_form(self):
        name = self.f_name.get_value()
        if not name:
            ntk.message.error('请填写项目名称')
            return
        ntk.message.success('已提交：%s' % name)
        ntk.notification.show('提交成功', '项目「%s」已创建' % name, type_='success')

    def reset_form(self):
        self.f_name.set_value('')
        self.f_desc.set_value('')
        self.f_num.set_value(30)
        ntk.message.info('已重置')

    def fake_error(self):
        ntk.message.warning('这是一条警告提示')

    # ===================================================================
    # 页面 3：展示
    # ===================================================================
    def build_show(self, page):
        t = ntk.theme
        r1 = tk.Frame(page, bg=t['body'])
        r1.pack(fill='x')

        c = self.card(r1, '标签与徽标', w=340, h=250)
        c.pack(side='left', anchor='n')
        row1 = tk.Frame(c.body, bg=t['card'])
        row1.pack(anchor='w')
        for txt, typ in [('默认', 'default'), ('主色', 'primary'), ('信息', 'info')]:
            ntk.NTag(row1, txt, type=typ, bordered=True).pack(side='left',
                                                              padx=(0, 6))
        row2 = tk.Frame(c.body, bg=t['card'])
        row2.pack(anchor='w', pady=(8, 0))
        for txt, typ in [('成功', 'success'), ('警告', 'warning'), ('错误', 'error')]:
            ntk.NTag(row2, txt, type=typ, round=True).pack(side='left',
                                                            padx=(0, 6))
        row3 = tk.Frame(c.body, bg=t['card'])
        row3.pack(anchor='w', pady=(14, 0))
        ntk.NBadge(row3, '99+').pack(side='left', padx=(0, 16))
        ntk.NBadge(row3, 'NEW', type='info').pack(side='left', padx=(0, 16))
        ntk.NAvatar(row3, '豆', size=28).pack(side='left', padx=(0, 8))
        ntk.NAvatar(row3, '包', size=28, bg=t['success']).pack(side='left',
                                                               padx=(0, 8))
        ntk.NAvatar(row3, icon='user', size=28, bg=t['info']).pack(side='left')

        c = self.card(r1, '提示条', w=520, h=250)
        c.pack(side='left', padx=(14, 0), anchor='n')
        ntk.NAlert(c.body, title='提示', content='默认信息提示，可关闭。',
                   type='info', closable=True, width=470).pack(anchor='w',
                                                               pady=(0, 6))
        ntk.NAlert(c.body, content='磁盘空间不足，请及时清理。', type='warning',
                   width=470).pack(anchor='w', pady=(0, 6))
        ntk.NAlert(c.body, content='请求失败：网络超时，请稍后重试。', type='error',
                   width=470).pack(anchor='w')

        r2 = tk.Frame(page, bg=t['body'])
        r2.pack(fill='x', pady=(14, 0))

        c = self.card(r2, '进度与加载', w=340, h=192)
        c.pack(side='left', anchor='n')
        for v, st in [(30, None), (80, 'success')]:
            ntk.NProgress(c.body, value=v, status=st, width=290).pack(anchor='w',
                                                                      pady=(0, 8))
        ntk.NSkeleton(c.body, rows=1, width=280).pack(anchor='w', pady=(2, 0))

        c = self.card(r2, '空状态 / 结果', w=520, h=192)
        c.pack(side='left', padx=(14, 0), anchor='n')
        box = tk.Frame(c.body, bg=t['card'])
        box.pack(anchor='w')
        ntk.NEmpty(box, text='暂无数据', width=190, height=130).pack(side='left')
        ntk.NResult(box, status='success', title='提交成功',
                    description='我们会尽快处理。', width=250).pack(side='left')

        r3 = tk.Frame(page, bg=t['body'])
        r3.pack(fill='x', pady=(14, 0))

        c = self.card(r3, '步骤条', w=300, h=280)
        c.pack(side='left', anchor='n')
        ntk.NSteps(c.body, current=1, width=260, steps=[
            {'title': '填写信息', 'desc': '基础资料'},
            {'title': '确认订单'},
            {'title': '完成'},
        ]).pack(anchor='w')
        ntk.NDivider(c.body).pack(fill='x', pady=(4, 8))
        ntk.NSteps(c.body, current=1, direction='vertical', steps=[
            {'title': '提交申请', 'desc': '今天 09:00'},
            {'title': '结果通知', 'desc': '预计 1 个工作日'},
        ]).pack(anchor='w')

        c = self.card(r3, '折叠面板', w=300, h=280)
        c.pack(side='left', padx=(14, 0), anchor='n')
        ntk.NCollapse(c.body, width=260, default_open=[0], items=[
            {'title': '支持哪些版本？', 'content': '3.4 ~ 3.6 均可运行。'},
            {'title': '可以换主题吗？', 'content': '支持明暗两套主题。'},
        ]).pack(anchor='w')

        c = self.card(r3, '描述列表', w=300, h=280)
        c.pack(side='left', padx=(14, 0), anchor='n')
        ntk.NDescriptions(c.body, column=1, width=258, label_width=74,
                          row_height=38, items=[
                              ('负责人', '李思远'),
                              ('所属部门', '产品设计部'),
                              ('联系电话', '138****6621'),
                          ]).pack(anchor='w')

    # ===================================================================
    # 页面 4：数据
    # ===================================================================
    def build_data(self, page):
        t = ntk.theme
        bar = tk.Frame(page, bg=t['body'])
        bar.pack(fill='x', pady=(0, 12))
        self.search = ntk.NInput(bar, placeholder='搜索姓名 / 部门', width=240,
                                 prefix='search', clearable=True,
                                 on_change=self.filter_table)
        self.search.pack(side='left')
        ntk.NSelect(bar, options=['全部状态', '在职', '试用', '离职'],
                    value='全部状态', width=140).pack(side='left', padx=(10, 0))
        ntk.NButton(bar, '导出', type='default', icon='download',
                    command=lambda: ntk.message.success('已导出 12 条记录')
                    ).pack(side='right')

        c = self.card(page, '成员列表', subtitle='点击表头可排序')
        c.pack(fill='x')
        self.table = ntk.NTable(c.body, columns=COLUMNS, data=PEOPLE, sortable=True,
                                height=308, width=820)
        self.table.pack(anchor='w')

        foot = tk.Frame(c.body, bg=t['card'])
        foot.pack(fill='x', pady=(12, 0))
        self.page_info = tk.Label(foot, text='共 12 条', bg=t['card'],
                                  fg=t['text3'], font=ntk.font('small'))
        self.page_info.pack(side='left')
        self.pager = ntk.NPagination(foot, total=len(PEOPLE), page_size=8, page=1)
        self.pager.pack(side='right')

    def filter_table(self, text):
        kw = (text or '').strip()
        if not kw:
            self.table.set_data(PEOPLE)
            return
        rows = [r for r in PEOPLE
                if kw in r['name'] or kw in r['dept'] or kw in r['city']]
        self.table.set_data(rows)

    # ===================================================================
    # 页面 5：反馈与浮层
    # ===================================================================
    def build_feed(self, page):
        t = ntk.theme
        top = tk.Frame(page, bg=t['body'])
        top.pack(fill='x')
        c = self.card(top, '浮层组件', w=460, h=300)
        c.pack(side='left', anchor='n')

        def row(label, desc):
            wrap = tk.Frame(c.body, bg=t['card'])
            wrap.pack(fill='x', pady=(0, 12))
            ntk.NTag(wrap, label, size='small', bordered=True).pack(
                side='left', padx=(0, 10), pady=(4, 0))
            b = ntk.NButton(wrap, desc, type='default', size='small')
            b.pack(side='left')
            return b

        b = row('提示', '悬停查看')
        ntk.NTooltip(b, '这是一条提示：可自动换行，超出屏幕会翻转方向。')

        b2 = row('气泡', '打开气泡')
        b2.set_type('primary')
        pop = ntk.NPopover(b2, width=220, height=110)
        tk.Label(pop.body, text='气泡里可以放任意控件', bg=ntk.theme['popup'],
                 fg=ntk.theme['text'], font=ntk.font('body')).pack(anchor='w')
        ntk.NButton(pop.body, '知道了', type='primary', size='small',
                    command=pop.close).pack(anchor='w', pady=(10, 0))

        b3 = row('下拉', '更多操作')
        ntk.NDropdown(b3, options=[
            {'key': 'edit', 'label': '编辑', 'icon': 'edit'},
            {'key': 'copy', 'label': '复制', 'icon': 'copy'},
            {'key': 'del', 'label': '删除', 'icon': 'trash', 'type': 'error'},
        ], on_select=self.on_drop)

        b4 = row('对话框', '打开对话框')
        b4.set_type('error')
        b4.bind('<Button-1>', lambda e: self.open_modal(), add='+')

        b5 = row('抽屉', '打开抽屉')
        b5.set_type('info')
        b5.bind('<Button-1>', lambda e: self.open_drawer(), add='+')

        c2 = self.card(top, '全局反馈', w=380, h=300)
        c2.pack(side='left', padx=(14, 0), anchor='n')
        grid = tk.Frame(c2.body, bg=t['card'])
        grid.pack(anchor='w')
        for i, (txt, typ) in enumerate([('成功消息', 'success'), ('错误消息', 'error'),
                                        ('警告消息', 'warning'), ('普通消息', 'info')]):
            ntk.NButton(grid, txt, type=typ, size='small',
                        command=lambda ty=typ: getattr(ntk.message, ty)(
                            '这是一条示例消息')
                        ).grid(row=i // 2, column=i % 2, padx=(0, 8), pady=(0, 8))

        ntk.NDivider(c2.body, '通知').pack(fill='x', pady=(6, 10))
        ntk.NButton(c2.body, '弹出通知',
                    command=lambda: ntk.notification.show(
                        '有一条新待办', '请在今天 18:00 前完成审批',
                        type_='warning')).pack(anchor='w')
        ntk.NButton(c2.body, '弹出长通知', type='default',
                    command=lambda: ntk.notification.show(
                        '版本更新',
                        'v1.0.0 新增：暗色主题、抽屉、表格排序等 12 项改进。',
                        type_='success')).pack(anchor='w', pady=(8, 0))

        c3 = self.card(page, '使用提示', w=None, h=180)
        c3.pack(fill='x', pady=(14, 0))
        for line in [
            '· 浮层都基于 overrideredirect 窗口自绘，圆角外缘自动取父控件背景色，不会出现白边。',
            '· 点击空白处 / 按 Esc 可关闭下拉、气泡、对话框与抽屉。',
            '· message / notification 会自动消失，也可以传入 duration 调整停留时间。',
        ]:
            tk.Label(c3.body, text=line, bg=t['card'], fg=t['text2'],
                     font=ntk.font('body'), anchor='w').pack(anchor='w', pady=(0, 6))

    def on_drop(self, key, item):
        ntk.message.info('选择了「%s」' % item.get('label', key))

    def open_modal(self):
        ntk.NModal(self.root, '删除确认', '删除后不可恢复，确定要删除这条记录吗？',
                   icon='warning',
                   on_result=lambda ok: ntk.message.success('已删除')
                   if ok else ntk.message.info('已取消')).show()

    def open_drawer(self):
        def builder(p):
            ntk.NInput(p, placeholder='姓名', width=280).pack(anchor='w',
                                                              pady=(0, 12))
            ntk.NSelect(p, options=['在职', '试用', '离职'], value='在职',
                        width=280).pack(anchor='w', pady=(0, 12))
            ntk.NTextarea(p, placeholder='备注', width=280, height=90).pack(
                anchor='w', pady=(0, 12))
            ntk.NButton(p, '保存', type='primary',
                        command=lambda: ntk.message.success('已保存')).pack(anchor='w')

        ntk.NDrawer(self.root, '编辑成员', width=340, builder=builder).show()

    def about_dialog(self):
        ntk.NModal(self.root, '关于 naive_tk',
                   'naive_tk v1.0.0\n\n纯原生 tkinter 实现的 Naive UI 风格组件库，'
                   '零第三方依赖，兼容 Python 3.6 及以下版本。',
                   show_footer=False, width=460).show()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    page = args[0] if args else 'dash'
    root = tk.Tk()
    root.title('naive_tk 示例')
    root.geometry('1180x860+60+40')
    root.minsize(1000, 700)
    ntk.init(root)
    if '--dark' in sys.argv:
        ntk.set_theme('dark')
    app = App(root)
    if page != 'dash' and page in app.page_builders:
        app.show_page(page)
    root.mainloop()


if __name__ == '__main__':
    main()
