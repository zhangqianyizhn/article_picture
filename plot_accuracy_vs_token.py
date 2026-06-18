#!/usr/bin/env python3
"""
绘制 Accuracy vs Token/Query 散点图
2行 × 3列，共6个子图（对应6个数据集）
每种方法用不同形状+颜色区分
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False


def parse_retrieval_performance(path):
    """从 markdown 文件解析 retrieval 性能数据。"""
    with open(path, 'r') as f:
        content = f.read()

    blocks = [b.strip() for b in content.split('\n\n') if b.strip()]

    methods = []
    datasets = None
    accuracy = {}
    token_per_query = {}
    time_per_query = {}

    current_method = None
    for block in blocks:
        lines = block.split('\n')
        if not lines[0].startswith('|'):
            current_method = lines[0].strip()
            methods.append(current_method)
            accuracy[current_method] = []
            token_per_query[current_method] = []
            time_per_query[current_method] = []
            continue

        header = [h.strip() for h in lines[0].split('|')[1:-1]]
        if datasets is None:
            datasets = header[1:]

        for line in lines[2:]:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            metric = cells[0]
            values = [float(c) if c else 0.0 for c in cells[1:]]
            if metric == 'accuracy':
                accuracy[current_method] = [v * 100 for v in values]
            elif metric == 'token/query':
                token_per_query[current_method] = values
            elif metric == 'second/query':
                time_per_query[current_method] = values

    return methods, datasets, accuracy, token_per_query, time_per_query


def format_k(x, pos):
    """将 x 轴大数字格式化为 k（千）单位，例如 80000 -> 80k。"""
    if x == 0:
        return '0'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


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

DATA_PATH = 'original_data/retrieval_performance.md'
methods, datasets, accuracy, token_per_query, _ = parse_retrieval_performance(DATA_PATH)

# ==================== 绘图配置 ====================

# 颜色配置（10种方法）
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
          '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']

# 形状配置（10种marker）
markers = ['o', 's', '^', 'D', 'v', 'p', '*', 'h', 'X', '<']

# 点的大小
marker_size = 80

# 图表整体尺寸
fig_width = 9
fig_height = 4.6

# 字体大小
label_fontsize = 17
title_fontsize = 17
tick_fontsize = 17
legend_fontsize = 17
legend_y_offset = 1.19  # 图例在图上方的垂直偏移，增大可远离子图

# 图例紧凑度（字体放大后若图例过宽，可调小这些值，或调小 legend_ncol）
legend_ncol = 5              # 图例列数，减小可让图例变窄但变高
legend_columnspacing = 0.6   # 列间距
legend_handlelength = 1.0    # 图例中 marker/线长度
legend_handletextpad = 0.25  # marker 与文字间距
legend_labelspacing = 0.25   # 行间距
legend_markersize = 6        # 图例中 marker 大小

# 子图间距（越小越紧凑，可与 legend_y_offset 一起调节）
col_gap = 0.01   # 列间距
row_gap = 0.03  # 行间距

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height),
                         constrained_layout=True,
                         subplot_kw={'box_aspect': 1/1.414})
fig.set_constrained_layout_pads(wspace=col_gap, hspace=row_gap)

# 扁平化 axes 方便遍历
axes_flat = axes.flatten()

for col_idx, dataset in enumerate(datasets):
    ax = axes_flat[col_idx]

    for m_idx, method in enumerate(methods):
        x = token_per_query[method][col_idx]
        y = accuracy[method][col_idx]
        ax.scatter(x, y,
                   color=colors[m_idx],
                   marker=markers[m_idx],
                   s=marker_size,
                   edgecolors='black',
                   linewidths=0.8,
                   label=method if col_idx == 0 else "",
                   zorder=3)

    # 设置标题（居中）
    ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')

    # 设置轴标签（仅最左列显示y轴标签，最下行显示x轴标签）
    if col_idx % 3 == 0:
        ax.set_ylabel('Accuracy (%)', fontsize=label_fontsize)
    if col_idx >= 3:
        ax.set_xlabel('Token / Query', fontsize=label_fontsize)

    # 美化
    ax.tick_params(axis='both', labelsize=tick_fontsize)
    ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)

    # 确保 y 轴顶部、x 轴左右侧有明确刻度
    ax.set_xlim(left=0)
    align_ticks_with_limits(ax, axis='x', nbins=4)
    # Accuracy 统一使用 0-100 百分数刻度
    ax.set_ylim(0, 100)
    yticks = np.linspace(0, 100, 6)
    ax.set_yticks(yticks)
    ax.set_yticklabels([f'{t:g}' for t in yticks], fontsize=tick_fontsize)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(format_k))

# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i],
                      markeredgecolor='black', markeredgewidth=0.8,
                      markersize=legend_markersize, linewidth=0, label=methods[i])
           for i in range(len(methods))]
fig.legend(handles, methods, loc='upper center', ncol=legend_ncol,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           columnspacing=legend_columnspacing,
           handlelength=legend_handlelength,
           handletextpad=legend_handletextpad,
           labelspacing=legend_labelspacing,
           frameon=True, fancybox=True)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/accuracy_vs_token.png', dpi=300, bbox_inches='tight')
fig.savefig('result/accuracy_vs_token.pdf', bbox_inches='tight')
print("PNG 已保存至: result/accuracy_vs_token.png")
print("PDF 已保存至: result/accuracy_vs_token.pdf")
