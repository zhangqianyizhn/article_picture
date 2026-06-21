#!/usr/bin/env python3
"""
绘制 Different LLMs 散点图
2行 × 3列
上行：Accuracy (%) vs Token / Query
下行：Accuracy (%) vs Time(s) / Query
列：GPT-5.5、Seed-2.0、GLM-4.7
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False


def format_k(x, pos):
    """将大数字格式化为 k（千）单位；小于 1000 时直接显示原值。"""
    if x == 0:
        return '0'
    if x < 1000:
        return f'{x:g}'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


def parse_different_llms(path):
    """从 markdown 解析不同 LLM 数据。"""
    with open(path, 'r') as f:
        content = f.read()

    blocks = [b.strip() for b in content.split('\n\n') if b.strip()]
    llms = []
    methods = None
    accuracy = {}
    token_per_query = {}
    time_per_query = {}

    current_llm = None
    for block in blocks:
        lines = block.split('\n')
        if not lines[0].startswith('|'):
            name = lines[0].strip()
            if name.startswith('#'):
                continue
            current_llm = name
            llms.append(current_llm)
            accuracy[current_llm] = []
            token_per_query[current_llm] = []
            time_per_query[current_llm] = []
            continue

        header = [h.strip() for h in lines[0].split('|')[1:-1]]
        if methods is None:
            methods = header[1:]

        for line in lines[2:]:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            metric = cells[0]
            values = [float(c) if c else 0.0 for c in cells[1:]]
            if metric == 'accuracy':
                accuracy[current_llm] = [v * 100 for v in values]
            elif metric == 'token/query':
                token_per_query[current_llm] = values
            elif metric == 'second/query':
                time_per_query[current_llm] = values

    return llms, methods, accuracy, token_per_query, time_per_query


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
    else:
        vmin, vmax = ax.get_xlim()
        if start_at_zero and vmin <= 0:
            vmin = 0
        locator = mticker.MaxNLocator(nbins=nbins, prune=None)
        ticks = locator.tick_values(vmin, vmax)
        ticks = ticks[ticks >= vmin]
        if len(ticks) == 0:
            ticks = [vmin, vmax]
        ax.set_xticks(ticks)
        ax.set_xlim(ticks[0], ticks[-1])


# ==================== 数据定义 ====================

DATA_PATH = 'original_data/different_LLMs.md'
llms, methods, accuracy, token_per_query, time_per_query = parse_different_llms(DATA_PATH)

# 期望的 LLM 顺序与显示标题
LLM_ORDER = ['GPT5.5', 'Seed-2.0-pro', 'GLM4.7']
LLM_LABELS = {
    'GPT5.5': 'GPT-5.5',
    'Seed-2.0-pro': 'Seed-2.0',
    'GLM4.7': 'GLM-4.7',
}
llms = [llm for llm in LLM_ORDER if llm in llms]

# ==================== 绘图配置 ====================

colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
          '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22']

markers = ['o', 's', '^', 'D', 'v', 'p', '*', 'h', 'X']

marker_size = 80

fig_width = 9
fig_height = 5.3

label_fontsize = 17
title_fontsize = 17
tick_fontsize = 17
legend_fontsize = 17
legend_y_offset = 1.03  # 图例在图上方的垂直偏移

row_gap_abs = 0.12
col_gap_abs = 0.07

n_rows = 2
n_cols = len(llms)
left = 0.05
right = 0.95
bottom = 0.08

# 子图尺寸：先算宽度，再按物理尺寸保持 1/1.414 比例得到高度
subplot_width = (right - left - (n_cols - 1) * col_gap_abs) / n_cols
subplot_height = subplot_width * fig_width / (fig_height * 1.414)
top = bottom + n_rows * subplot_height + (n_rows - 1) * row_gap_abs

# y 轴标签与坐标轴的距离（越小越贴近 y 轴，越不易侵入相邻子图）
ylabel_labelpad = 2

legend_ncol = 5
legend_columnspacing = 0.6
legend_handlelength = 1.0
legend_handletextpad = 0.25
legend_labelspacing = 0.25
legend_markersize = 6

# ==================== 开始绘图 ====================

fig = plt.figure(figsize=(fig_width, fig_height))
axes = np.empty((n_rows, n_cols), dtype=object)
for r in range(n_rows):
    for c in range(n_cols):
        x0 = left + c * (subplot_width + col_gap_abs)
        y0 = bottom + (n_rows - 1 - r) * (subplot_height + row_gap_abs)
        axes[r, c] = fig.add_axes([x0, y0, subplot_width, subplot_height])

for row_idx, (x_data, xlabel, use_format_k) in enumerate([
    (token_per_query, 'Token / Query', True),
    (time_per_query,  'Time(s) / Query', False),
]):
    for col_idx, llm in enumerate(llms):
        ax = axes[row_idx, col_idx]

        for m_idx, method in enumerate(methods):
            x = x_data[llm][m_idx]
            y = accuracy[llm][m_idx]
            ax.scatter(x, y,
                       color=colors[m_idx],
                       marker=markers[m_idx],
                       s=marker_size,
                       edgecolors='black',
                       linewidths=0.8,
                       label=method if col_idx == 0 else "",
                       zorder=3)

        # 标题只在最上面一行显示
        if row_idx == 0:
            ax.set_title(LLM_LABELS.get(llm, llm), fontsize=title_fontsize, fontweight='bold')

        # x 轴标签只在最下面一行显示
        # if row_idx == 1:
        #     ax.set_xlabel(xlabel, fontsize=label_fontsize)
        # else:
        ax.set_xlabel(xlabel, fontsize=label_fontsize)

        # y 轴标签只在最左侧一列显示
        if col_idx == 0:
            ax.set_ylabel('Accuracy (%)', fontsize=label_fontsize, labelpad=ylabel_labelpad)

        ax.tick_params(axis='both', labelsize=tick_fontsize)
        ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)

        # 确保 x 轴从 0 开始且两端有明确刻度
        ax.set_xlim(left=0)
        align_ticks_with_limits(ax, axis='x', nbins=4)

        # Accuracy 统一使用 0-100 百分数刻度
        ax.set_ylim(0, 100)
        yticks = np.linspace(0, 100, 6)
        ax.set_yticks(yticks)
        ax.set_yticklabels([f'{t:g}' for t in yticks], fontsize=tick_fontsize)

        if use_format_k:
            ax.xaxis.set_major_formatter(mticker.FuncFormatter(format_k))

# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i],
                      markeredgecolor='black', markeredgewidth=0.8,
                      markersize=legend_markersize, linewidth=0, label=methods[i])
           for i in range(len(methods))]
fig.legend(handles, methods, loc='upper center', ncol=legend_ncol,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True,
           columnspacing=legend_columnspacing,
           handlelength=legend_handlelength,
           handletextpad=legend_handletextpad,
           labelspacing=legend_labelspacing)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/different_llms.png', dpi=300, bbox_inches='tight')
fig.savefig('result/different_llms.pdf', bbox_inches='tight')
print("PNG 已保存至: result/different_llms.png")
print("PDF 已保存至: result/different_llms.pdf")
