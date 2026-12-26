# naive_tk

纯原生 tkinter 实现的 Naive UI 风格组件库 —— **零第三方依赖**（不要 Pillow、不要 ttk），
兼容 **Python 3.4 / 3.5 / 3.6**，在更高版本上同样可用。

所有组件继承 `tk.Canvas` 自绘：圆角、描边、hover / pressed 状态、焦点环、
投影、滚动条、开关、进度条、时间线、步骤条…… 全部由 `Canvas` 原语绘制，
因此**跨平台外观一致**，也不会被系统主题（Windows 经典主题 / macOS Aqua）污染。

```
┌──────────────────────────────────────────────────────────┐
│  naive_tk   纯 tkinter · Naive UI 风格组件库              │
└──────────────────────────────────────────────────────────┘
```

## 特性

- **好看**：Naive UI 的设计令牌（主色 / 悬停 / 边框 / 填充 / 三级文字 / 圆角 / 尺寸），
  统一的 4px 栅格与 6 种圆角，明暗双主题一键切换，主题切换时**所有已创建组件自动重绘**。
- **组件全**：按钮、输入框、数字框、多行文本、选择器、日期选择、复选框、单选组、
  开关、滑块、评分、分段控制器、表单、卡片、标签、徽标、头像、分割线、提示条、
  进度、统计、空状态、结果页、骨架屏、加载、时间线、步骤条、描述列表、折叠面板、
  标签页、菜单、面包屑、分页、表格、滚动条、工具提示、气泡、下拉菜单、对话框、抽屉、
  全局消息（message）与通知（notification）。
- **零资源**：约 60 个图标全部用 24×24 栅格路径 + Canvas 绘制，不依赖图片文件。
- **中文友好**：内嵌原生 `Entry` / `Text`，中文输入法（IME）可正常使用；
  宽度测量对缺失字体族做了兜底估算，不会出现文字被裁。

## 环境要求

| 项目 | 要求 |
| --- | --- |
| Python | 3.4+（代码按 3.6 语法子集书写，已用 `ast.parse(feature_version=(3,6))` 全量校验） |
| 依赖 | 仅标准库（`tkinter`） |
| 系统 | Windows / macOS / Linux，Tk 8.6 及以上 |

## 快速开始

```python
import tkinter as tk
import naive_tk as ntk

root = tk.Tk()
root.title('naive_tk 示例')
root.geometry('520x360')
root.configure(bg='#f7f8fa')

ntk.init(root)                       # 必须最先调用：注册主题、字体、全局浮层

ntk.NButton(root, '主要按钮', type='primary',
            command=lambda: ntk.message.success('你好，naive_tk')).pack(pady=20)

ntk.NInput(root, placeholder='请输入内容', clearable=True).pack(pady=6)

ntk.NSwitch(root, checked=True).pack(pady=6)

root.mainloop()
```

`ntk.init(root)` 只做三件事：绑定根窗口、解析可用中文字体、建立主题广播表。
之后 `ntk.theme['primary']` 拿到的是**当前主题**的颜色，组件在 `draw()` 里实时读取，
所以 `ntk.set_theme('dark')` 会让所有组件立刻换色。

## 主题

```python
ntk.set_theme('dark')     # 'light' | 'dark'
ntk.set_theme('light')
ntk.toggle_theme()        # 明暗互换，适合做右上角的切换按钮

ntk.theme['primary']      # 字典式访问
ntk.theme.body            # 属性式访问（同一个 dict 子类）
```

自定义主题：拷贝 `theming.py` 中的 `LIGHT` 字典，改掉主色即可。

```python
my = dict(ntk.LIGHT)          # 或 dict(ntk.DARK) 基于暗色改
my['primary'] = '#7c3aed'
my['primary_hover'] = '#6d28d9'
my['primary_pressed'] = '#5b21b6'
my['primary_bg'] = '#f3eeff'
ntk.set_theme(my)             # 传 dict 即注册并启用自定义主题
```

令牌一览：`body / card / popup / input / hover / pressed / fill / border / border_strong /
divider / text / text2 / text3 / text_disabled / primary / primary_hover / primary_bg /
primary_text / info / success / warning / error / shadow / scrollbar / is_dark`。

字号与尺寸也是令牌：

```python
ntk.SIZE_H          # {'tiny':22,'small':26,'medium':32,'large':40}
ntk.RADIUS          # {'sm':4,'md':6,'lg':8,'xl':12,'pill':999}
ntk.PAD             # {'tiny':6,'small':9,'medium':13,'large':18}
ntk.font('h3')      # 'title' 'h1' 'h2' 'h3' 'body' 'small' 'tiny'
ntk.font('body', weight='bold')
```

## 组件速查

> 所有组件的第一个参数是父容器 `master`，其余参数均可省略；
> `on_change` / `on_click` 等回调都在 UI 线程内同步调用。

### 通用按钮

```python
NButton(master, text='', type='default', size='medium', width=None, height=None,
        radius=None, icon=None, icon_right=None, command=None, disabled=False,
        loading=False, round=False, block=False, color=None, dashed=False, tooltip=None)
# type: default | primary | tertiary | text | ghost | info | success | warning | error
NIconButton(master, icon='more', type='text', size='medium', circle=False, icon_size=None)
```

方法：`set_text(text)` / `set_type(type_)` / `set_loading(bool)` / `set_disabled(bool)` / `set_tooltip(text)`。

### 输入类

```python
NInput(master, value='', placeholder='', size='medium', width=220,
       prefix=None, suffix=None, clearable=False, show=None,
       status=None, disabled=False, readonly=False, maxlength=None,
       on_change=None, on_enter=None, radius=4)
# prefix / suffix 可传图标名（'user'）或文本（'￥'）；show='●' 表示密码框
# status: None | 'error' | 'warning' | 'success'
NTextarea(master, value='', placeholder='', width=320, height=100, rows=None,
          status=None, maxlength=None, autosize=False, on_change=None)
NInputNumber(master, value=0, min_value=None, max_value=None, step=1,
             precision=None, width=140, on_change=None)
NSelect(master, options, value=None, placeholder='请选择', width=200,
        clearable=False, on_change=None)          # options: [str] 或 [{'label','value'}]
NDatePicker(master, value=None, placeholder='选择日期', width=180,
            fmt='%Y-%m-%d', on_change=None)       # value 为 datetime.date
```

`NSelect` / `NDatePicker` 都是**自绘下拉浮层**，点击外部或按 `Esc` 自动关闭；
`on_change(value)` 中拿到的是选项值 / `datetime.date`。

### 选择与开关

```python
NCheckbox(master, text='', checked=False, indeterminate=False, on_change=None)
NRadioGroup(master, options, value=None, direction='horizontal', gap=20, on_change=None)
NSwitch(master, checked=False, size='medium', on_change=None)
NSlider(master, value=0, min_value=0, max_value=100, step=1, width=240,
        show_value=True, format=None, on_change=None)
NRate(master, value=0, count=5, size=20, allow_half=False, on_change=None)
NSegmented(master, options, value=None, size='medium', block=False, on_change=None)
```

### 表单

```python
form = NForm(master, label_width=90, label_place='left', gap=16, required_mark=True)
form.add('用户名', NInput(form, placeholder='请输入'), required=True, key='user')
form.add('备注',   NTextarea(form, height=70), help_text='最多 200 字')
form.set_error('user', '用户名已被占用')
form.clear_errors()
form.values()     # {'user': '...', ...}，只收集 NInput/NSelect 等有 get_value() 的控件
```

`label_place='top'` 时标签在控件上方（窄表单推荐）。

### 容器与布局

```python
NCard(master, title=None, subtitle=None, extra=None, padding=20, radius=8,
      bordered=True, shadow=False, hoverable=False, height=None, width=None)
# 内容放在 card.body 里：tk.Label(card.body, ...).pack()

NSpace(master, direction='horizontal', gap=10, wrap=False)
NTag(master, text='', type='default', size='medium', round=False,
     bordered=False, closable=False, on_close=None)
NDivider(master, text=None, vertical=False, dashed=False, size=60, width=300)
```

### 展示

```python
NBadge(master, text='', dot=False, max_value=99, type='error')
NAvatar(master, text='张', icon=None, size=40, round=True, bg=None)
NAlert(master, title='', content='', type='info', closable=False,
       bordered=True, show_icon=True, width=None)
NProgress(master, value=0, type='line', status=None, height=None,
          width=240, show_indicator=True, stroke=8)   # type: line | circle | dashboard
NStatistic(master, label='', value='0', prefix=None, suffix=None, width=170)
NEmpty(master, text='暂无数据', description=None, width=280, height=160)
NResult(master, status='success', title='操作成功', description='', width=420)
NSkeleton(master, rows=3, width=320, avatar=False)
NLoading(master, text='', size=22, color=None, width=None, height=None)
NTimeline(master, items, width=360)      # items: [{'title','time','content','type'}]
NSteps(master, steps, current=0, direction='horizontal', width=560)
NDescriptions(master, items, column=2, bordered=True, width=580, label_width=110)
```

### 导航

```python
NTabs(master, tabs=['概览','配置'], value=0, type='line', header_height=44)
tabs.add_tab('日志', builder)      # builder(parent) -> 页面内容，首次切换时惰性构建
tabs.set_value(1)

NMenu(master, items, value=None, width=200, item_height=38, collapsed=False,
      on_change=None)              # items: [{'key','label','icon'} | {'group':'标题'}]
NBreadcrumb(master, items=['首页','列表','详情'], separator='/')
NPagination(master, total=120, page_size=10, page=1, on_change=None)
```

### 数据

```python
NTable(master, columns, data, height=320, row_height=44, header_height=44,
       striped=True, bordered=True, selectable=True, sortable=False,
       empty_text='暂无数据', on_row_click=None, on_sort=None)
# columns: [{'key','title','width','align','formatter'}]
# formatter(value, row) -> str，例如 lambda v, row: '%.1f%%' % (v * 100)
# data:    [{'name':'张伟','age':28}, ...]
```

方法：`set_data(rows)` / `set_columns(cols)` / `get_selected()`（返回行下标）。
支持滚轮滚动、自绘滚动条、行 hover、点击选中、点表头排序（`sortable=True` 时回调 `on_sort(key, asc)`）。

### 浮层与反馈

```python
NTooltip(widget, text, max_width=260)          # 悬停 400ms 自动出现，超出屏幕自动翻转
NPopover(widget, width=240, height=120, padding=12)   # pop.open() / pop.close()，内容放 pop.body
NDropdown(widget, options, on_select=None, trigger='click', gap=5)   # open() / toggle()
NModal(master, title, content='', width=420, positive_text='确定',
       negative_text='取消', on_result=None, builder=None, closable=True).show()
NDrawer(master, title, width=380, builder=None, content='').show()

ntk.message.success('保存成功')
ntk.message.error('请求失败')
ntk.notification.show('新消息', '你有一条待办', type_='info', duration=4500)
```

`message` / `notification` 在**根窗口右上角**堆叠显示，自动消失，带滑入动画与倒计时。

## 组合示例

一个「设置面板」的典型写法：

```python
import tkinter as tk
import naive_tk as ntk

root = tk.Tk()
root.geometry('560x420')
root.configure(bg='#f7f8fa')
ntk.init(root)

card = ntk.NCard(root, title='个人设置', subtitle='修改后立即生效')
card.pack(padx=24, pady=24, fill='both', expand=True)

form = ntk.NForm(card.body, label_width=80)
form.pack(fill='both', expand=True)
form.add('昵称', ntk.NInput(form, value='豆豆', clearable=True), required=True, key='nick')
form.add('城市', ntk.NSelect(form, ['合肥', '上海', '北京'], value='合肥'), key='city')
form.add('接收通知', ntk.NSwitch(form, checked=True), key='notify')
# 注意：NSpace 里的控件要以 NSpace 为父容器创建
space = ntk.NSpace(form, gap=8)
space.add(ntk.NButton(space, '保存', type='primary',
                      command=lambda: ntk.message.success('已保存')))
space.add(ntk.NButton(space, '重置', command=form.clear_errors))
form.add('', space)

root.mainloop()
```

完整可运行的示例见：

- `demo.py` —— 5 个页面（仪表盘 / 表单 / 展示 / 数据 / 反馈浮层）的完整演示，
  可切换明暗主题。`python demo.py` 或 `python demo.py form`（`dash|form|show|data|feed`），
  加 `--dark` 直接以暗色启动。
- `example.py` —— 100 多行的「登录 + 数据看板」小应用，适合当模板抄。

## 设计说明

1. **为什么全自绘**：ttk 的主题控件在各平台差异极大，且无法做圆角 / 阴影 / 自定义焦点环。
   把每个组件做成 `tk.Canvas`，在 `<Configure>` 时 `delete('all')` 后整体重绘，
   逻辑简单且像素级可控。
2. **容器组件**：`NCard` / `NTabs` / `NCollapse` / `NForm` 需要承载子控件，
   所以内部是 `tk.Frame` + 一个铺满的背景 `Canvas`（`place` 到最底层），
   子控件正常 `pack` / `grid`，事件由 `Canvas` 的 `bind('<Configure>')` 驱动重绘。
3. **浮层**：提示 / 下拉 / 气泡 / 菜单用 `overrideredirect(True)` 的 `Toplevel` + 自绘 `Canvas`；
   对话框与抽屉用**根窗口内铺满的 Canvas 遮罩**（`stipple='gray50'` 实现半透明），
   这样不会被窗口管理器抢焦点，也不会在 Linux 上出现黑底。
4. **输入控件**：外框自绘，内层嵌入原生 `tk.Entry` / `tk.Text`，
   因此 IME、选中、复制粘贴、光标闪烁全部由 Tk 负责，中文输入无问题。

## 已知限制

- 只支持 Tk 8.6+；Tk 8.5 上 `stipple` 与部分 `create_polygon` 行为不同。
- 遮罩使用 `stipple` 模拟半透明，不是真正的 alpha，深浅主题下观感略有差异。
- 表格为自绘虚拟化渲染，万行级数据建议自行分页（`NPagination` 已内置）。
- 组件不继承 `ttk`，因此不能与 `ttk.Style` 混用主题。

## 目录结构

```
naive_tk/
├── __init__.py        # 统一导出，ntk.NButton ...
├── theming.py         # 明暗主题令牌、字号、字体解析、主题广播
├── draw.py            # 圆角矩形、投影、文本测量等绘制原语
├── icons.py           # 60 个图标的栅格路径 + 绘制
├── base.py            # NWidget 基类（Canvas 自绘 + 重绘调度 + 光标）
├── button.py          # NButton / NIconButton
├── inputs.py          # NInput / NTextarea / NInputNumber
├── select.py          # NSelect / NDatePicker
├── controls.py        # Checkbox / Radio / Switch / Slider / Rate / Segmented
├── form.py            # NForm / NFormItem
├── display.py         # Card / Tag / Badge / Avatar / Divider / Alert / Progress / ...
├── data.py            # Statistic / Empty / Result / Skeleton / Loading / Timeline / Steps / Descriptions
├── navigation.py      # Tabs / Menu / Breadcrumb / Pagination
├── table.py           # NTable
├── scrollbar.py       # NScrollBar
└── overlay.py         # Tooltip / Popover / Dropdown / Modal / Drawer / message / notification
```
