#!/usr/bin/env python3
"""
绘制 Impact of Slice Size 折线图
1行 × 3列（仅 VersionRAG）
列：Accuracy (%), Token / Query, Time(s) / Query
每条线代表一种方法，随 slice_size=100/1000/10000 变化
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

# 关键：设置 mathtext 使用自定义字体
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'          # 罗马体
plt.rcParams['mathtext.it'] = 'Times New Roman:italic'   # 斜体
plt.rcParams['mathtext.bf'] = 'Times New Roman:bold'     # 粗体


def align_ticks_with_limits(ax, axis='y', nbins=5, start_at_zero=True):
    """让坐标轴边界与刻度线对齐，确保两端有明确刻度值。

    对线性轴：默认将下限设为 0，上限取 nice ceil。
    对对数轴：使用 LogLocator 保持对数主刻度。
    """
    if axis == 'y':
        vmin, vmax = ax.get_ylim()
        if ax.get_yscale() == 'log':
            locator = mticker.LogLocator(base=10, numticks=nbins)
            ticks = locator.tick_values(vmin, vmax)
        else:
            if start_at_zero:
                vmin = 0
            locator = mticker.MaxNLocator(nbins=nbins, prune=None)
            ticks = locator.tick_values(vmin, vmax)
            ticks = ticks[ticks >= vmin]
        if len(ticks) == 0:
            ticks = [vmin, vmax]
        ax.set_yticks(ticks)
        ax.set_ylim(ticks[0], ticks[-1])


def parse_impact_param(path, known_conditions):
    """从 markdown 解析 slice_size 数据。"""
    with open(path, 'r') as f:
        content = f.read()

    blocks = [b.strip() for b in content.split('\n\n') if b.strip()]
    methods = []
    conditions = known_conditions[:]
    datasets = None
    accuracy = {}
    token_per_query = {}
    time_per_query = {}

    for block in blocks:
        lines = block.split('\n')
        if not lines[0].startswith('|'):
            name = lines[0].strip()
            if name.startswith('#'):
                continue
            method, condition = name, ''
            for cond in known_conditions:
                if name.endswith('_' + cond):
                    method = name[:-len(cond) - 1]
                    condition = cond
                    break
            if method not in methods:
                methods.append(method)
            key = (method, condition)
            accuracy[key] = []
            token_per_query[key] = []
            time_per_query[key] = []
            continue

        header = [h.strip() for h in lines[0].split('|')[1:-1]]
        if datasets is None:
            datasets = header[1:]

        for line in lines[2:]:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            metric = cells[0]
            values = [float(c) if c else 0.0 for c in cells[1:]]
            if metric == 'accuracy':
                accuracy[key] = [v * 100 for v in values]
            elif metric == 'token/query':
                token_per_query[key] = values
            elif metric == 'second/query':
                time_per_query[key] = values

    return methods, conditions, datasets, accuracy, token_per_query, time_per_query


# ==================== 数据定义 ====================

DATA_PATH = 'original_data/impact_of_slice_size.md'
CONDITIONS = ['slice_size=100', 'slice_size=1000', 'slice_size=10000']
(methods, conditions, datasets, accuracy,
 token_per_query, time_per_query) = parse_impact_param(DATA_PATH, CONDITIONS)

# 只保留在三个选定条件下都有数据的方法（过滤掉中间值对应的临时方法名）
methods = [m for m in methods if all((m, c) in accuracy for c in conditions)]

x_positions = np.arange(len(conditions))
x_labels = [r'Lim.=$10^{2}$',
            r'Lim.=$10^{3}$',
            r'Lim.=$10^{4}$']


def format_k(x, pos):
    """将大数字格式化为 k（千）单位。"""
    if x == 0:
        return '0'
    if x < 1000:
        return f'{x:g}'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


# ==================== 绘图配置 ====================

# 颜色配置（3种方法）
colors = ['#1f77b4', '#ff7f0e', '#2ca02c']

# 形状配置（3种marker）
markers = ['o', 's', '^']

# 图表整体尺寸
fig_width = 9
fig_height = 2.6

# 字体大小
label_fontsize = 17
title_fontsize = 17
tick_fontsize = 17
legend_fontsize = 17
legend_y_offset = 1.11  # 图例在图上方的垂直偏移，增大可远离子图

# 子图间距（越小越紧凑，可与 legend_y_offset 一起调节）
col_gap = 0.03   # 列间距
row_gap = 0.03   # 行间距（单行情景下不影响）

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height),
                         constrained_layout=True,
                         subplot_kw={'box_aspect': 1/1.414})
fig.set_constrained_layout_pads(wspace=col_gap, hspace=row_gap)

metrics = [
    (accuracy,        'Accuracy (%)',   '{:.2f}'),
    (token_per_query, 'Token / Query',  '{:.0f}'),
    (time_per_query,  'Time(s) / Query', '{:.2f}'),
]

n_methods = len(methods)

dataset = datasets[0]  # VersionRAG

for col_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    ax = axes[col_idx]

    for m_idx, method in enumerate(methods):
        y_values = [data_dict[(method, cond)][0] for cond in conditions]
        ax.plot(x_positions, y_values,
                color=colors[m_idx],
                marker=markers[m_idx],
                markeredgecolor='none',
                markersize=8,
                linewidth=2.5,
                label=method if col_idx == 0 else "",
                zorder=2)

    ax.set_xticks(x_positions)
    ax.set_xticklabels(x_labels, fontsize=tick_fontsize)

    # 子图顶部显示数据集名作为标题（居中）
    ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')

    # y 轴左侧显示指标名作为 ylabel
    ax.set_ylabel(ylabel, fontsize=label_fontsize)

    ax.tick_params(axis='y', labelsize=tick_fontsize)
    ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)

    ax.set_xlim(x_positions[0], x_positions[-1])
    if col_idx == 0:
        # Accuracy 统一使用 0-100 百分数刻度
        ax.set_ylim(0, 100)
        yticks = np.linspace(0, 100, 6)
        ax.set_yticks(yticks)
        ax.set_yticklabels([f'{t:g}' for t in yticks], fontsize=tick_fontsize)
    else:
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(ymin, ymax * 1.12)
        align_ticks_with_limits(ax, axis='y', nbins=5)

    # Token / Query 列的 y 轴刻度以 k 为单位显示
    if col_idx == 1:
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_k))

# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i],
                      markeredgecolor='none', markersize=8,
                      linewidth=2.5, label=methods[i])
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=3,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/impact_of_slice_size.png', dpi=300, bbox_inches='tight')
fig.savefig('result/impact_of_slice_size.pdf', bbox_inches='tight')
print("PNG 已保存至: result/impact_of_slice_size.png")
print("PDF 已保存至: result/impact_of_slice_size.pdf")
