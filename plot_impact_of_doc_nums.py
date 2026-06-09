#!/usr/bin/env python3
"""
绘制 Impact of Document Numbers 折线图
2行 × 3列，共6张子图
行：FinanceBench, QASPER（2个数据集）
列：accuracy(%), token/query, time/query(s)（3个指标）
每条折线代表一种方法，x轴为 per_query → 50% → 100%
"""

import matplotlib.pyplot as plt
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
from collections import defaultdict

# ==================== 数据定义 ====================

methods = ['deepread', 'kohaku', 'ov-bot', 'ov-non-bot', 'lightRAG']

datasets = ['FinanceBench', 'QASPER']

x_labels = ['per_query', '50%', '100%']
x_positions = [0, 1, 2]

# accuracy
accuracy = {
    'deepread': {
        'FinanceBench': [0.88,   0.84,   0.82],
        'QASPER':       [0.90,   0.86,   0.84],
    },
    'kohaku': {
        'FinanceBench': [0.885,  0.848,  0.828],
        'QASPER':       [0.905,  0.868,  0.848],
    },
    'ov-bot': {
        'FinanceBench': [0.847,  0.828,  0.813],
        'QASPER':       [0.872,  0.857,  0.843],
    },
    'ov-non-bot': {
        'FinanceBench': [0.582,  0.551,  0.52],
        'QASPER':       [0.752,  0.734,  0.717],
    },
    'lightRAG': {
        'FinanceBench': [0.718,  0.682,  0.65],
        'QASPER':       [0.832,  0.805,  0.78],
    },
}

# token/query
token_per_query = {
    'deepread': {
        'FinanceBench': [54713,  104717, 214717],
        'QASPER':       [9948,   19246,  29948],
    },
    'kohaku': {
        'FinanceBench': [52000,  98000,  198000],
        'QASPER':       [9500,   18500,  29000],
    },
    'ov-bot': {
        'FinanceBench': [24560,  38245,  59035],
        'QASPER':       [12840,  20560,  30100],
    },
    'ov-non-bot': {
        'FinanceBench': [2280,   3350,   4560],
        'QASPER':       [1520,   2180,   2941],
    },
    'lightRAG': {
        'FinanceBench': [10850,  17560,  28411],
        'QASPER':       [10420,  17280,  28510],
    },
}

# second/query (time/query)
time_per_query = {
    'deepread': {
        'FinanceBench': [27.43,  67.34,  127.43],
        'QASPER':       [18.97,  34.21,  81.97],
    },
    'kohaku': {
        'FinanceBench': [25.5,   62.5,   118.5],
        'QASPER':       [17.8,   32.5,   78.5],
    },
    'ov-bot': {
        'FinanceBench': [31.2,   58.7,   102.3],
        'QASPER':       [22.5,   42.3,   73.0],
    },
    'ov-non-bot': {
        'FinanceBench': [0.118,  0.172,  0.23],
        'QASPER':       [0.082,  0.118,  0.155],
    },
    'lightRAG': {
        'FinanceBench': [22.5,   41.2,   70.0],
        'QASPER':       [24.0,   43.5,   74.0],
    },
}

# ==================== 绘图配置 ====================

# 颜色配置（与前几张图保持完全一致）
colors = ['#e41a1c', '#ff7f00', '#377eb8', '#4daf4a', '#984ea3']

# 形状配置（每个方法一种marker）
markers = ['o', 's', '^', 'D', 'v']

# 线型和线宽
line_styles = ['-', '-', '-', '-', '-']
line_width = 2.0

# 图表整体尺寸
fig_width = 9
fig_height = 5.5

# 字体大小
label_fontsize = 11
title_fontsize = 12
tick_fontsize = 10
legend_fontsize = 10

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True, subplot_kw={'box_aspect': 1/1.414})

metrics = [
    (accuracy,        'Accuracy (%)',   '{:.3f}'),
    (token_per_query, 'Token / Query',  '{:.0f}'),
    (time_per_query,  'Time / Query (s)', '{:.2f}'),
]

# ---- 预处理：为每个位置计算差异化偏移，避免标签重叠 ----
# 收集每个 (row, col, x) 位置的所有标注
anno_groups = defaultdict(list)
for row_idx, dataset in enumerate(datasets):
    for col_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
        for m_idx, method in enumerate(methods):
            y_values = data_dict[method][dataset]
            for x, y in zip(x_positions, y_values):
                anno_groups[(row_idx, col_idx, x)].append((y, method, m_idx, fmt))

# 计算每个标注的偏移量
offset_map = {}  # key: (row, col, x, method) -> (dx, dy, ha, va)
for key, items in anno_groups.items():
    items_sorted = sorted(items, key=lambda t: t[0])  # 按 y 值排序
    n = len(items_sorted)
    for i, (y, method, m_idx, fmt) in enumerate(items_sorted):
        # 水平方向：默认向右；最右侧 x=2 改为向左，避免超出边界
        if key[2] == 2:
            dx = -14
            ha = 'right'
        else:
            dx = 12
            ha = 'left'
        # 垂直方向：按排名均匀分布，最大范围 ±16 点
        if n == 1:
            dy = 0
        else:
            dy = -22 + i * (44 / (n - 1))
        va = 'center'
        offset_map[key + (method,)] = (dx, dy, ha, va)

# ---- 绘制 ----
for row_idx, dataset in enumerate(datasets):
    for col_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
        ax = axes[row_idx, col_idx]
        
        for m_idx, method in enumerate(methods):
            y_values = data_dict[method][dataset]
            ax.plot(x_positions, y_values,
                    color=colors[m_idx],
                    marker=markers[m_idx],
                    markersize=8,
                    markeredgecolor='none',
                    linestyle=line_styles[m_idx],
                    linewidth=line_width,
                    label=method if (row_idx == 0 and col_idx == 0) else "",
                    zorder=3)
            
            # 在数据点旁标注数值（使用预计算的差异化偏移）
            for x, y in zip(x_positions, y_values):
                dx, dy, ha, va = offset_map[(row_idx, col_idx, x, method)]
                ax.annotate(fmt.format(y),
                            xy=(x, y),
                            xytext=(dx, dy),
                            textcoords='offset points',
                            ha=ha, va=va,
                            fontsize=7,
                            color=colors[m_idx],
                            fontweight='bold',
                            zorder=4)
        
        # 设置x轴
        ax.set_xticks(x_positions)
        ax.set_xticklabels(x_labels, fontsize=tick_fontsize)
        
        
        # 设置标题：第一行显示指标名，每行最左列额外显示数据集名
        if row_idx == 0:
            ax.set_title(ylabel, fontsize=title_fontsize, fontweight='bold')
        if col_idx == 0:
            ax.set_ylabel(dataset, fontsize=12, fontweight='bold', rotation=90,
                          va='center', ha='center', labelpad=15)
        
        # 美化
        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)
        
        # 自动调整y轴范围，留空间给标注
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(ymin, ymax * 1.15)



# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i], 
                      markeredgecolor='black', markeredgewidth=0.8,
                      markersize=8, linewidth=2.0, label=methods[i]) 
           for i in range(len(methods))]
fig.legend(handles, methods, loc='upper center', ncol=len(methods), 
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.02),
           frameon=True, fancybox=True)

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'impact_of_doc_nums.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'impact_of_doc_nums.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")

# plt.show()
