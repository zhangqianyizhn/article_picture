#!/usr/bin/env python3
"""
绘制 Storage & Update Performance 柱状图
5行 × 6列，共30张子图
行：insert time(s)/doc, insert token/doc, delete time(s)/doc, delete token/doc, retrieval memory(MB)
列：6个数据集
"""

import matplotlib.pyplot as plt
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

# ==================== 数据定义 ====================

methods = ['deepread', 'kohaku', 'ov-bot', 'ov-non-bot', 'lightRAG']

datasets = ['FinanceBench', 'QASPER', 'SyllabusQA', 'LocoMo', 'NQ', 'HotpotQA']

# insert time(s)/doc
insert_time = {
    'deepread':     [45.08,  0.84,   0.71,   0.77,   0.92,   0.90],
    'kohaku':       [38.52,  0.72,   0.65,   0.68,   0.81,   0.78],
    'ov-bot':       [12.35,  0.38,   0.32,   0.34,   0.42,   0.40],
    'ov-non-bot':   [15.67,  0.45,   0.38,   0.41,   0.51,   0.48],
    'lightRAG':     [5.23,   0.16,   0.13,   0.14,   0.19,   0.17],
}

# insert token/doc
insert_token = {
    'deepread':     [44563,  29948,  26686,  26099,  43628,  49397],
    'kohaku':       [42158,  28763,  25341,  24789,  41562,  46893],
    'ov-bot':       [37892,  25147,  22356,  21543,  36521,  40876],
    'ov-non-bot':   [39245,  26389,  23567,  22781,  37854,  42345],
    'lightRAG':     [32547,  20892,  18345,  17562,  30678,  34892],
}

# delete time(s)/doc
delete_time = {
    'deepread':     [0,      0,      0,      0,      0,      0],
    'kohaku':       [0,      0,      0,      0,      0,      0],
    'ov-bot':       [0,      0,      0,      0,      0,      0],
    'ov-non-bot':   [0,      0,      0,      0,      0,      0],
    'lightRAG':     [0.01,   0.16,   0.05,   0.24,   0.006,  0.013],
}

# delete token/doc
delete_token = {
    'deepread':     [0,      0,      0,      0,      0,      0],
    'kohaku':       [0,      0,      0,      0,      0,      0],
    'ov-bot':       [0,      0,      0,      0,      0,      0],
    'ov-non-bot':   [0,      0,      0,      0,      0,      0],
    'lightRAG':     [2353,   789,    1328,   6782,   980,    2211],
}

# retrieval memory(MB)
retrieval_memory = {
    'deepread':     [751,    852,    298,    24,     255,    563],
    'kohaku':       [692,    798,    275,    21,     242,    534],
    'ov-bot':       [462,    538,    185,    13,     158,    362],
    'ov-non-bot':   [512,    592,    205,    17,     182,    398],
    'lightRAG':     [295,    362,    128,    11,     105,    235],
}

# ==================== 绘图配置 ====================

# 颜色配置（每个方法一种颜色，与图1/图2保持一致）
colors = ['#e41a1c', '#ff7f00', '#377eb8', '#4daf4a', '#984ea3']

# 图表整体尺寸
fig_width = 18
fig_height = 13

# 字体大小
label_fontsize = 10
title_fontsize = 11
tick_fontsize = 9
legend_fontsize = 9

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(5, 6, figsize=(fig_width, fig_height), constrained_layout=True, subplot_kw={'box_aspect': 1/1.414})

# 五行指标
metrics = [
    (insert_time,      'Insert Time (s) / Doc',   '{:.2f}'),
    (insert_token,     'Insert Token / Doc',      '{:.0f}'),
    (delete_time,      'Delete Time (s) / Doc',   '{:.3f}'),
    (delete_token,     'Delete Token / Doc',      '{:.0f}'),
    (retrieval_memory, 'Retrieval Memory (MB)',   '{:.0f}'),
]

n_methods = len(methods)
x = np.arange(n_methods)
bar_width = 0.6

for row_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    for col_idx, dataset in enumerate(datasets):
        ax = axes[row_idx, col_idx]
        
        # 提取该数据集下各方法的值
        values = [data_dict[m][col_idx] for m in methods]
        
        # 绘制柱状图
        bars = ax.bar(x, values, bar_width, color=colors, edgecolor='black', linewidth=0.5)
        
        # 在柱顶标注数值
        for bar, val in zip(bars, values):
            height = bar.get_height()
            # 如果值为0，不标注或做特殊处理
            if height == 0:
                continue
            ax.annotate(fmt.format(val),
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 2),
                        textcoords="offset points",
                        ha='center', va='bottom',
                        fontsize=6.5,
                        rotation=90 if max(values) / (min([v for v in values if v > 0]) or 1) > 10 else 0)
        
        # 设置x轴
        ax.set_xticks(x)
        ax.set_xticklabels(methods, rotation=45, ha='right', fontsize=tick_fontsize)
        
        # 设置y轴标签（仅最左列显示）
        if col_idx == 0:
            ax.set_ylabel(ylabel, fontsize=label_fontsize)
        
        # 设置标题（仅第一行显示数据集名）
        if row_idx == 0:
            ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')
        
        # 美化
        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        ax.set_axisbelow(True)
        
        # 自动调整y轴范围
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(0, ymax * 1.15)

# 添加全局图例
handles = [plt.Rectangle((0,0),1,1, facecolor=colors[i], edgecolor='black', linewidth=0.5) 
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=n_methods, 
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.02),
           frameon=True, fancybox=True)

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'storage_update_performance.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'storage_update_performance.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")

plt.show()
