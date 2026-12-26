# -*- coding: utf-8 -*-
"""
example.py —— naive_tk 最小可用模板：左边登录表单，右边数据看板。

运行：python example.py
依赖：仅标准库（tkinter）+ 同目录下的 naive_tk 包
"""

import tkinter as tk
import naive_tk as ntk


class DemoApp(object):
    def __init__(self, root):
        self.root = root
        t = ntk.theme

        # ---------------------------------------------------------------
        # 顶部标题栏
        # ---------------------------------------------------------------
        head = tk.Frame(root, bg=t['body'])
        head.pack(fill='x', padx=24, pady=(18, 6))

        self.title = tk.Label(head, text='naive_tk · 示例应用', bg=t['body'],
                              fg=t['text'], font=ntk.font('h3'))
        self.title.pack(side='left')
        self.head = head

        ntk.NButton(head, '切换主题', type='ghost', size='small',
                    icon='moon', command=self.toggle_theme).pack(side='right')

        # ---------------------------------------------------------------
        # 主体：左右两栏
        # ---------------------------------------------------------------
        body = tk.Frame(root, bg=t['body'])
        body.pack(fill='both', expand=True, padx=24, pady=(6, 20))
        self.body = body

        self.build_login(body)
        self.build_dashboard(body)

    # ===================================================================
    # 左：登录卡片
    # ===================================================================
    def build_login(self, parent):
        card = ntk.NCard(parent, title='登录', subtitle='账号 admin / 密码 123',
                         width=360, height=460)
        card.pack(side='left', anchor='n')

        form = ntk.NForm(card.body, label_place='top', gap=14)
        form.pack(fill='both', expand=True)

        self.i_user = ntk.NInput(form, value='admin', placeholder='请输入账号',
                                 prefix='user', clearable=True, width=300)
        form.add('账号', self.i_user, required=True, key='user')

        self.i_pwd = ntk.NInput(form, placeholder='请输入密码', prefix='lock',
                                show='●', width=300,
                                on_enter=lambda e: self.do_login())
        form.add('密码', self.i_pwd, required=True, key='pwd')

        space = ntk.NSpace(form, gap=12)
        self.chk = ntk.NCheckbox(space, text='记住我', checked=True)
        space.add(self.chk)
        space.add(ntk.NButton(space, '忘记密码？', type='text', size='small',
                              command=lambda: ntk.message.info('请联系管理员重置密码')))
        form.add('', space)

        # NForm 内部用 grid 布局，按钮放在表单下方
        ntk.NButton(card.body, '登录', type='primary', block=True,
                    command=self.do_login).pack(side='bottom', fill='x',
                                                pady=(4, 0))

    def do_login(self):
        user = self.i_user.get_value()
        pwd = self.i_pwd.get_value()
        if not user or not pwd:
            ntk.message.warning('账号和密码不能为空')
            return
        if user == 'admin' and pwd == '123':
            ntk.message.success('欢迎回来，%s' % user)
        else:
            ntk.message.error('账号或密码不正确')

    # ===================================================================
    # 右：数据看板
    # ===================================================================
    def build_dashboard(self, parent):
        t = ntk.theme
        card = ntk.NCard(parent, title='今日概览', subtitle='数据每分钟刷新',
                         width=520, height=460)
        card.pack(side='left', padx=(16, 0), anchor='n')

        # 两个统计块
        row = tk.Frame(card.body, bg=t['card'])
        row.pack(fill='x')
        ntk.NStatistic(row, label='访问量', value='8,204', suffix='次',
                       width=220).pack(side='left')
        ntk.NStatistic(row, label='转化率', value='4.62', suffix='%',
                       width=220).pack(side='left')

        # 进度条
        ntk.NProgress(card.body, value=68, width=460,
                      show_indicator=True).pack(fill='x', pady=(6, 14))

        # 小表格
        cols = [
            {'key': 'name', 'title': '渠道', 'width': 140},
            {'key': 'uv', 'title': '访客', 'width': 100, 'align': 'right'},
            {'key': 'rate', 'title': '转化', 'width': 80, 'align': 'right',
             'formatter': lambda v, row: '%.1f%%' % (v * 100)},
        ]
        rows = [
            {'name': '自然搜索', 'uv': 3204, 'rate': 0.052},
            {'name': '社交媒体', 'uv': 2108, 'rate': 0.038},
            {'name': '直接访问', 'uv': 1602, 'rate': 0.071},
            {'name': '外部链接', 'uv': 1290, 'rate': 0.024},
        ]
        self.table = ntk.NTable(card.body, columns=cols, data=rows,
                                height=224, width=452, bordered=False,
                                on_row_click=self.on_row)
        self.table.pack(fill='x', pady=(4, 0))

    def on_row(self, index, row):
        if row:
            ntk.message.info('选中了：%s' % row['name'])

    def toggle_theme(self):
        ntk.toggle_theme()          # 自绘组件会收到广播并自动重绘
        t = ntk.theme
        self.root.configure(bg=t['body'])
        for f in (self.head, self.body):
            f.configure(bg=t['body'])
        self.title.configure(bg=t['body'], fg=t['text'])


def main():
    root = tk.Tk()
    root.title('naive_tk 示例')
    root.geometry('960x600+120+60')
    root.minsize(880, 480)

    ntk.init(root)
    root.configure(bg=ntk.theme['body'])

    DemoApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
