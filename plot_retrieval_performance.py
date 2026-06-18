#!/usr/bin/env python3
"""
绘制RAG系统实验结果图
3行 × 6列 柱状图
行：accuracy(%), token/query, time/query(s)
列：6个数据集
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


# ==================== 数据定义 ====================

DATA_PATH = 'original_data/retrieval_performance.md'
methods, datasets, accuracy, token_per_query, time_per_query = parse_retrieval_performance(DATA_PATH)

# ==================== 绘图配置 ====================

# 颜色配置（10种方法）
colors = ['#e41a1c', '#377eb8', '#4daf4a', '#984ea3', '#ff7f00',
          '#ffff33', '#a65628', '#f781bf', '#999999', '#17becf']

# 图表整体尺寸
fig_width = 18
fig_height = 6.0

# 字体大小
label_fontsize = 15
title_fontsize = 15
tick_fontsize = 15
legend_fontsize = 15
legend_y_offset = 1.13  # 图例在图上方的垂直偏移，增大可远离子图

# 子图间距（越小越紧凑，可与 legend_y_offset 一起调节）
col_gap = 0.03   # 列间距
row_gap = 0.03   # 行间距

# N/A 配置：以下方法在指定数据集上无有效指标，柱状图顶满 N/A 刻度
NA_METHODS = ['lightRAG', 'hippoRAG2']
NA_DATASETS = ['FinanceBench', 'LegalBench-cuad', 'HotpotQA']


def get_normal_ticks(valid_values, nbins=5, is_accuracy=False):
    """根据有效数据计算常规 y 轴刻度；Accuracy 固定上限为 100。"""
    if is_accuracy:
        return np.linspace(0, 100, nbins + 1)
    if not valid_values:
        return np.array([0.0, 1.0])
    valid_max = max(valid_values)
    if valid_max <= 0:
        return np.array([0.0, 1.0])
    locator = mticker.MaxNLocator(nbins=nbins)
    ticks = locator.tick_values(0, valid_max)
    ticks = ticks[ticks >= 0]
    if len(ticks) == 0:
        ticks = np.array([0.0, valid_max])
    return ticks


def format_k(x, pos):
    """将大数字格式化为 k（千）单位。"""
    if x == 0:
        return '0'
    if x < 1000:
        return f'{x:g}'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


# ==================== 开始绘图 ====================

fig, axes = plt.subplots(3, 6, figsize=(fig_width, fig_height),
                         constrained_layout=True,
                         subplot_kw={'box_aspect': 1/1.414})
fig.set_constrained_layout_pads(wspace=col_gap, hspace=row_gap)

# 三行指标
metrics = [
    (accuracy,        'Accuracy (%)',   '{:.2f}'),
    (token_per_query, 'Token / Query',  '{:.0f}'),
    (time_per_query,  'Time(s) / Query', '{:.2f}'),
]

n_methods = len(methods)
x = np.arange(n_methods)
bar_width = 0.7

for row_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    for col_idx, dataset in enumerate(datasets):
        ax = axes[row_idx, col_idx]

        # 提取该数据集下各方法的值
        values = [data_dict[m][col_idx] for m in methods]

        # 标记 N/A 数据
        na_mask = [m in NA_METHODS and dataset in NA_DATASETS for m in methods]
        valid_values = [v for v, is_na in zip(values, na_mask) if not is_na]
        has_na = any(na_mask)

        # 绘制柱状图
        bars = ax.bar(x, values, bar_width, color=colors, edgecolor='black', linewidth=0.5)

        # 设置x轴（不显示算法名称，避免与图例重复）
        ax.set_xticks(x)
        ax.set_xticklabels([])

        # 设置y轴标签（仅最左列显示）
        if col_idx == 0:
            ax.set_ylabel(ylabel, fontsize=label_fontsize)

        # 设置标题（仅第一行显示数据集名，居中）
        if row_idx == 0:
            ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')

        # 美化
        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(True, axis='y', linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)

        # 设置 y 轴刻度；存在 N/A 时，在正常最高刻度之上额外增加一个 N/A 刻度
        is_accuracy = ylabel == 'Accuracy (%)'
        if has_na:
            normal_ticks = get_normal_ticks(valid_values, nbins=5, is_accuracy=is_accuracy)
            if len(normal_ticks) >= 2:
                step = normal_ticks[1] - normal_ticks[0]
            else:
                step = normal_ticks[-1] if normal_ticks[-1] > 0 else 1.0
            na_value = normal_ticks[-1] + step

            # 将 N/A 柱的高度调整到 N/A 刻度
            for bar, is_na in zip(bars, na_mask):
                if is_na:
                    bar.set_height(na_value)

            ticks = np.append(normal_ticks, na_value)
            ax.set_ylim(0, na_value)
            ax.set_yticks(ticks)
            if ylabel == 'Token / Query':
                labels = [format_k(t, None) for t in normal_ticks] + ['N/A']
            else:
                labels = [f'{t:g}' for t in normal_ticks] + ['N/A']
            ax.set_yticklabels(labels, fontsize=tick_fontsize)
        else:
            if is_accuracy:
                ticks = np.linspace(0, 100, 6)
                ax.set_ylim(0, 100)
                ax.set_yticks(ticks)
                ax.set_yticklabels([f'{t:g}' for t in ticks], fontsize=tick_fontsize)
            else:
                align_ticks_with_limits(ax, axis='y', nbins=5)
                if ylabel == 'Token / Query':
                    ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_k))

# 全局图例：放置在顶部，避免遮挡标题
handles = [plt.Rectangle((0, 0), 1, 1, facecolor=colors[i], edgecolor='black', linewidth=0.5)
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=5,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/retrieval_performance.png', dpi=300, bbox_inches='tight')
fig.savefig('result/retrieval_performance.pdf', bbox_inches='tight')
print("PNG 已保存至: result/retrieval_performance.png")
print("PDF 已保存至: result/retrieval_performance.pdf")
