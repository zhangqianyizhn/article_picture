#!/usr/bin/env python3
"""
绘制RAG系统实验结果图
3行 × 6列 柱状图
行：accuracy(%), token/query, time/query(s)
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
# 如需6种方法，请在此追加，例如：methods.append('new_method')

datasets = ['FinanceBench', 'QASPER', 'SyllabusQA', 'LocoMo', 'NQ', 'HotpotQA']

# 指标数据：每个方法对应一个列表，顺序与 datasets 一致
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

# second/query (time/query)
time_per_query = {
    'deepread':     [127.43, 81.97,  58.57,  41.78,  47.97,  54.23],
    'kohaku':       [18.57,  19.74,  13.86,  12.62,  12.88,  13.26],
    'ov-bot':       [102.3,  73.0,   61.1,   47.6,   54.2,   54.1],
    'ov-non-bot':   [0.23,   0.155,  0.133,  0.127,  0.151,  0.175],
    'lightRAG':     [70.0,   74.0,   59.0,   53.0,   58.81,  75.0],
}

# ==================== 绘图配置 ====================

# 颜色配置（每个方法一种颜色）
colors = ['#e41a1c', '#ff7f00', '#377eb8', '#4daf4a', '#984ea3']
# 如需6种颜色，追加即可，例如：colors.append('#70AD47')

# 图表整体尺寸（可根据需要调整）
fig_width = 18   # 英寸
fig_height = 7.5   # 英寸

# 字体大小
label_fontsize = 10
title_fontsize = 11
tick_fontsize = 9
legend_fontsize = 9

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(3, 6, figsize=(fig_width, fig_height), constrained_layout=True, subplot_kw={'box_aspect': 1/1.414})

# 三行指标
metrics = [
    (accuracy,        'Accuracy (%)',   '{:.2f}'),
    (token_per_query, 'Token / Query',  '{:.0f}'),
    (time_per_query,  'Time / Query (s)', '{:.2f}'),
]

n_methods = len(methods)
x = np.arange(n_methods)  # x轴刻度位置
bar_width = 0.6

for row_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    for col_idx, dataset in enumerate(datasets):
        ax = axes[row_idx, col_idx]
        
        # 提取该数据集下各方法的值
        values = [data_dict[m][col_idx] for m in methods]
        
        # 绘制柱状图
        bars = ax.bar(x, values, bar_width, color=colors, edgecolor='black', linewidth=0.5)
        
        # 在柱顶标注数值（小字体，防止重叠）
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.annotate(fmt.format(val),
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 2),
                        textcoords="offset points",
                        ha='center', va='bottom',
                        fontsize=7, rotation=90 if max(values) / min(values) > 10 else 0)
        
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
        
        # 自动调整y轴范围，留一些顶部空间给标注
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(0, ymax * 1.15)

# 添加全局图例（图例说明各颜色对应的方法）
handles = [plt.Rectangle((0,0),1,1, facecolor=colors[i], edgecolor='black', linewidth=0.5) 
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=n_methods, 
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.08))

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'retrieval_performance.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'retrieval_performance.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")

plt.show()
