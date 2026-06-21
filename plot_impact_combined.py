#!/usr/bin/env python3
"""
合并绘制 Impact of Top-k 与 Impact of Slice Size
2行 × 3列，共6张子图
上行：Top-k（Accuracy / Token / Time）
下行：Slice Size（Accuracy / Token / Time）
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

# 设置 mathtext 使用自定义字体
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'          # 罗马体
plt.rcParams['mathtext.it'] = 'Times New Roman:italic'   # 斜体
plt.rcParams['mathtext.bf'] = 'Times New Roman:bold'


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


def parse_impact_param(path, known_conditions):
    """从 markdown 解析 topk / slice_size 数据。"""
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

TOPK_PATH = 'original_data/impact_of_topk.md'
TOPK_CONDITIONS = ['topk=1', 'topk=10', 'topk=100']
(tk_methods, tk_conditions, tk_datasets, tk_accuracy,
 tk_token, tk_time) = parse_impact_param(TOPK_PATH, TOPK_CONDITIONS)
tk_methods = [m for m in tk_methods if all((m, c) in tk_accuracy for c in tk_conditions)]

SLICE_PATH = 'original_data/impact_of_slice_size.md'
SLICE_CONDITIONS = ['slice_size=100', 'slice_size=1000', 'slice_size=10000']
(sl_methods, sl_conditions, sl_datasets, sl_accuracy,
 sl_token, sl_time) = parse_impact_param(SLICE_PATH, SLICE_CONDITIONS)
sl_methods = [m for m in sl_methods if all((m, c) in sl_accuracy for c in sl_conditions)]

# 两个数据集的方法应一致
methods = tk_methods
n_methods = len(methods)

# x 轴位置与标签
tk_x_positions = np.arange(len(tk_conditions))
tk_x_labels = ['K=1', 'K=10', 'K=100']

sl_x_positions = np.arange(len(sl_conditions))
sl_x_labels = ['Lim.=$10^2$', 'Lim.=$10^3$', 'Lim.=$10^4$']

# 两行共享的列指标信息
metric_defs = [
    ('Accuracy (%)',    '{:.2f}'),
    ('Token / Query',   '{:.0f}'),
    ('Time(s) / Query', '{:.2f}'),
]

# ==================== 绘图配置 ====================

colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
markers = ['o', 's', '^']

fig_width = 9
fig_height = 4.8

label_fontsize = 17
title_fontsize = 17
tick_fontsize = 15
legend_fontsize = 17
legend_y_offset = 0.95  # 全局图例在顶部的偏移（figure 坐标）

# 使用 fig.add_axes 手动布局，以下参数精确控制每个子图的位置（figure 坐标 0-1）
left = 0.05
right = 0.95
bottom = 0.08
row_gap_abs = 0.07
col_gap_abs = 0.105

n_rows = 2
n_cols = 3
# 先按水平空间计算子图宽度，再按物理尺寸保持 1/1.414 比例计算高度
subplot_width = (right - left - (n_cols - 1) * col_gap_abs) / n_cols
subplot_height = subplot_width * fig_width / (fig_height * 1.414)
# top 由子图高度和行间距决定，顶部留白用于放置图例
top = bottom + n_rows * subplot_height + (n_rows - 1) * row_gap_abs

# 图例紧凑化参数
legend_ncol = 3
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
        if c == 1:
            x0 += 0.0095
        y0 = bottom + (n_rows - 1 - r) * (subplot_height + row_gap_abs)
        axes[r, c] = fig.add_axes([x0, y0, subplot_width, subplot_height])


def plot_row(row_idx, x_positions, x_labels, x_rotation, accuracy, token, time,
              x_fontsize=None):
    """绘制一整行（3列指标），与原来单张图的样式保持一致（线性 y 轴）。"""
    if x_fontsize is None:
        x_fontsize = tick_fontsize
    data_list = [accuracy, token, time]
    for col_idx, (ylabel, fmt) in enumerate(metric_defs):
        ax = axes[row_idx, col_idx]
        data_dict = data_list[col_idx]

        for m_idx, method in enumerate(methods):
            y_values = [data_dict[(method, cond)][0]
                        for cond in (tk_conditions if row_idx == 0 else sl_conditions)]
            ax.plot(x_positions, y_values,
                    color=colors[m_idx],
                    marker=markers[m_idx],
                    markeredgecolor='none',
                    markersize=8,
                    linewidth=2.5,
                    label=method if col_idx == 0 else "",
                    zorder=2)

        ax.set_xticks(x_positions)
        ax.set_xticklabels(x_labels, fontsize=x_fontsize,
                           rotation=x_rotation)

        # 下行统一标注 x 轴变量 Lim.
        # if row_idx == 1:
        #     ax.set_xlabel('Lim.', fontsize=label_fontsize)

        # 标题只在最上面一行显示（避免上下行标题与刻度标签互相挤压）
        if row_idx == 0:
            ax.set_title('VersionRAG', fontsize=title_fontsize, fontweight='bold')

        if ylabel == 'Time(s) / Query':
            ax.set_ylabel(ylabel, fontsize=label_fontsize, labelpad=5)
        else:
            ax.set_ylabel(ylabel, fontsize=label_fontsize, labelpad=1)

        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)

        ax.set_xlim(x_positions[0], x_positions[-1])
        if col_idx == 0:
            ax.set_ylim(0, 100)
            yticks = np.linspace(0, 100, 6)
            ax.set_yticks(yticks)
            ax.set_yticklabels([f'{t:g}' for t in yticks], fontsize=tick_fontsize)
        else:
            ymin, ymax = ax.get_ylim()
            ax.set_ylim(ymin, ymax * 1.12)
            align_ticks_with_limits(ax, axis='y', nbins=5)

        if col_idx == 1:
            ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_k))


# 上行：Top-k
plot_row(0, tk_x_positions, tk_x_labels, 0,
         tk_accuracy, tk_token, tk_time)

# 下行：Slice Size
plot_row(1, sl_x_positions, sl_x_labels, 0,
         sl_accuracy, sl_token, sl_time)

# 全局图例（只使用第一列的 label）
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i],
                      markeredgecolor='none', markersize=legend_markersize,
                      linewidth=2.5, label=methods[i])
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=legend_ncol,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/impact_combined.png', dpi=300, bbox_inches='tight')
fig.savefig('result/impact_combined.pdf', bbox_inches='tight')
print("PNG 已保存至: result/impact_combined.png")
print("PDF 已保存至: result/impact_combined.pdf")
