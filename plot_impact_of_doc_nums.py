#!/usr/bin/env python3
"""
绘制 Impact of Document Numbers 折线图
1行 × 3列（仅 VersionRAG）
列：Accuracy (%), Token / Query, Time(s) / Query
每条线代表一种方法，随 only related / 50% / 100% 变化
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False


def align_ticks_with_limits(ax, axis='y', nbins=5, start_at_zero=True):
    """让坐标轴边界与刻度线对齐，确保两端有明确刻度值。"""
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


def parse_impact_of_doc_nums(path):
    """从 markdown 解析 document nums 数据。"""
    with open(path, 'r') as f:
        content = f.read()

    blocks = [b.strip() for b in content.split('\n\n') if b.strip()]
    known_conditions = ['per_query', '50%', '100%']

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


def format_k(x, pos):
    """将大数字格式化为 k（千）单位。"""
    if x == 0:
        return '0'
    if x < 1000:
        return f'{x:g}'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


# ==================== 数据定义 ====================

DATA_PATH = 'original_data/impact_of_doc_nums.md'
(methods, conditions, datasets, accuracy,
 token_per_query, time_per_query) = parse_impact_of_doc_nums(DATA_PATH)

x_positions = np.arange(len(conditions))
x_labels = ['only related', '50%', '100%']

# ==================== 绘图配置 ====================

# 颜色配置（9种方法）
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
          '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22']

# 形状配置（9种marker）
markers = ['o', 's', '^', 'D', 'v', 'p', '*', 'h', 'X']

# 图表整体尺寸
fig_width = 9
fig_height = 2.75

# 字体大小
label_fontsize = 17
title_fontsize = 17
tick_fontsize = 16
legend_fontsize = 17
legend_y_offset = 1.025  # 图例在图上方的垂直偏移，增大可远离子图

# 图例紧凑化参数（字体调大时可缩小这些值，避免图例过宽/与子图重叠）
legend_ncol = 5
legend_columnspacing = 0.6
legend_handlelength = 1.0
legend_handletextpad = 0.25
legend_labelspacing = 0.25
legend_markersize = 6

# 手动布局参数（figure 坐标 0-1）
left = 0.05
right = 0.95
bottom = 0.08
n_rows = 1
n_cols = 3
row_gap_abs = 0.07
col_gap_abs = 0.105  # 单行情景下不影响，但保留以便统一

# 子图尺寸：先算宽度，再按物理尺寸保持 1/1.414 比例得到高度
subplot_width = (right - left - (n_cols - 1) * col_gap_abs) / n_cols
subplot_height = subplot_width * fig_width / (fig_height * 1.414)
top = bottom + n_rows * subplot_height + (n_rows - 1) * row_gap_abs

# y 轴标签与坐标轴的距离（越小越贴近 y 轴，越不易侵入相邻子图）
ylabel_labelpad = 1

# ==================== 开始绘图 ====================

fig = plt.figure(figsize=(fig_width, fig_height))
axes = np.empty((n_rows, n_cols), dtype=object)
for r in range(n_rows):
    for c in range(n_cols):
        x0 = left + c * (subplot_width + col_gap_abs)
        if c == 1:
            x0 += 0.0095
        y0 = bottom + (n_rows - 1 - r) * (subplot_height + row_gap_abs)
        axes[r, c] = fig.add_axes([x0, y0, subplot_width, subplot_height])

metrics = [
    (accuracy,        'Accuracy (%)',   '{:.2f}'),
    (token_per_query, 'Token / Query',  '{:.0f}'),
    (time_per_query,  'Time(s) / Query', '{:.2f}'),
]

n_methods = len(methods)

dataset = datasets[0]  # VersionRAG

for col_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    ax = axes[0, col_idx]

    for m_idx, method in enumerate(methods):
        y_values = [data_dict[(method, cond)][0] for cond in conditions]
        ax.plot(x_positions, y_values,
                color=colors[m_idx],
                marker=markers[m_idx],
                markeredgecolor='none',
                markersize=7,
                linewidth=2.0,
                label=method if col_idx == 0 else "",
                zorder=2)

    ax.set_xticks(x_positions)
    ax.set_xticklabels(x_labels, fontsize=tick_fontsize)

    # 子图顶部显示数据集名作为标题（居中）
    ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')

    # y 轴左侧显示指标名作为 ylabel
    if ylabel == 'Time(s) / Query':
        ax.set_ylabel(fmt, fontsize=label_fontsize, labelpad=9)
    ax.set_ylabel(ylabel, fontsize=label_fontsize, labelpad=ylabel_labelpad)

    # Token 和 Time 使用对数刻度，避免数值差异过大导致拥挤
    if col_idx > 0:
        ax.set_yscale('log')

    ax.tick_params(axis='y', labelsize=tick_fontsize)
    ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)

    # 自动调整y轴范围，给标注留空间
    if col_idx == 0:
        # Accuracy 统一使用 0-100 百分数刻度
        ax.set_ylim(0, 100)
        yticks = np.linspace(0, 100, 6)
        ax.set_yticks(yticks)
        ax.set_yticklabels([f'{t:g}' for t in yticks], fontsize=tick_fontsize)
    else:
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(ymin, ymax * 1.25)
        align_ticks_with_limits(ax, axis='y', nbins=5)

    # Token / Query 列的 y 轴刻度以 k 为单位显示
    if col_idx == 1:
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_k))

    ax.set_xlim(x_positions[0], x_positions[-1])

# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i],
                      markeredgecolor='none', markersize=legend_markersize,
                      linewidth=2.0, label=methods[i])
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=legend_ncol,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True,
           columnspacing=legend_columnspacing,
           handlelength=legend_handlelength,
           handletextpad=legend_handletextpad,
           labelspacing=legend_labelspacing)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/impact_of_doc_nums.png', dpi=300, bbox_inches='tight')
fig.savefig('result/impact_of_doc_nums.pdf', bbox_inches='tight')
print("PNG 已保存至: result/impact_of_doc_nums.png")
print("PDF 已保存至: result/impact_of_doc_nums.pdf")
