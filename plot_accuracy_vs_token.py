#!/usr/bin/env python3
"""
绘制 Accuracy vs Token/Query 散点图
2行 × 3列，共6个子图（对应6个数据集）
每种方法用不同形状+颜色区分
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

# accuracy
accuracy = {
    'deepread':     [0.82,   0.84,   0.71,   0.77,   0.92,   0.90],
    'kohaku':       [0.25,   0.38,   0.34,   0.79,   0.88,   0.50],
    'ov-bot':       [0.813,  0.843,  0.855,  0.816,  0.93,   0.89],
    'ov-non-bot':   [0.52,   0.717,  0.618,  0.681,  0.9125, 0.7675],
    'lightRAG':     [0.65,   0.78,   0.70,   0.80,   0.91,   0.89],
}

# token/query
token_per_query = {
    'deepread':     [214717, 29948,  26686,  26099,  43628,  49397],
    'kohaku':       [2578,   1919,   1366,   8722,   52672,  1825],
    'ov-bot':       [59035,  30100,  22556,  22879,  23909,  27166],
    'ov-non-bot':   [4560,   2941,   2986,   4393,   4388,   3283],
    'lightRAG':     [28411,  28510,  28686,  28145,  28819,  28443],
}

# ==================== 绘图配置 ====================

# 颜色配置（每个方法一种颜色）
colors = ['#e41a1c', '#ff7f00', '#377eb8', '#4daf4a', '#984ea3']

# 形状配置（每个方法一种marker）
markers = ['o', 's', '^', 'D', 'v']

# 点的大小
marker_size = 80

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
        
        # 在点旁边标注方法名（小字体，略微偏移）
        offset_x = 0.03
        offset_y = 0.01
        ax.annotate(method, 
                    xy=(x, y),
                    xytext=(5, 5),
                    textcoords='offset points',
                    fontsize=7,
                    alpha=0.8)
    
    # 设置标题
    ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')
    
    # 设置轴标签（仅最左列显示y轴标签，仅最下行显示x轴标签）
    if col_idx % 3 == 0:
        ax.set_ylabel('Accuracy (%)', fontsize=label_fontsize)
    if col_idx >= 3:
        ax.set_xlabel('Token / Query', fontsize=label_fontsize)
    
    # 刻度字体
    ax.tick_params(axis='both', labelsize=tick_fontsize)
    
    # 网格
    ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    
    # 自动调整范围，留边距
    ax.margins(x=0.15, y=0.15)

# 全局图例（放在图上方中央，或者右侧）
handles = [plt.Line2D([0], [0], marker=markers[i], color='w', 
                      markerfacecolor=colors[i], markeredgecolor='black',
                      markersize=10, markeredgewidth=0.5, label=methods[i]) 
           for i in range(len(methods))]

fig.legend(handles, methods, loc='upper center', ncol=len(methods), 
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.02),
           frameon=True, fancybox=True, shadow=False)

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'accuracy_vs_token.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'accuracy_vs_token.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")

plt.show()
