#!/usr/bin/env python3
"""
绘制 Impact of Slice Size 折线图
2行 × 3列，共6张子图
行：FinanceBench, QASPER（2个数据集）
列：accuracy(%), token/query, time/query(s)（3个指标）
每条折线代表一种方法，x轴为 slice_size=500 → slice_size=1000 → slice_size=2000
"""

import matplotlib.pyplot as plt
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

# ==================== 数据定义 ====================

methods = ['ov_bot', 'ov_bot_r', 'ov_bot_c', 'ov_bot_rc']
method_labels = ['ov-bot', 'ov-bot-r', 'ov-bot-c', 'ov-bot-rc']

datasets = ['FinanceBench', 'QASPER']

x_labels = ['500', '1000', '2000']
x_positions = [0, 1, 2]

# accuracy
accuracy = {
    'ov_bot': {
        'FinanceBench': [0.793,  0.808,  0.823],
        'QASPER':       [0.796,  0.809,  0.821],
    },
    'ov_bot_r': {
        'FinanceBench': [0.85,   0.842,  0.832],
        'QASPER':       [0.807,  0.807,  0.806],
    },
    'ov_bot_c': {
        'FinanceBench': [0.805,  0.815,  0.828],
        'QASPER':       [0.802,  0.812,  0.825],
    },
    'ov_bot_rc': {
        'FinanceBench': [0.848,  0.840,  0.832],
        'QASPER':       [0.805,  0.805,  0.804],
    },
}

# token/query
token_per_query = {
    'ov_bot': {
        'FinanceBench': [50080,  48200,  46298],
        'QASPER':       [36729,  34800,  32805],
    },
    'ov_bot_r': {
        'FinanceBench': [20685,  20400,  20191],
        'QASPER':       [18079,  19800,  21596],
    },
    'ov_bot_c': {
        'FinanceBench': [48500,  47200,  45800],
        'QASPER':       [35500,  34200,  32500],
    },
    'ov_bot_rc': {
        'FinanceBench': [19800,  20000,  20200],
        'QASPER':       [17500,  19500,  21200],
    },
}

# second/query (time/query)
time_per_query = {
    'ov_bot': {
        'FinanceBench': [53.1,   51.5,   49.8],
        'QASPER':       [62.4,   58.5,   54.3],
    },
    'ov_bot_r': {
        'FinanceBench': [34.5,   33.0,   31.5],
        'QASPER':       [37.9,   38.0,   38.7],
    },
    'ov_bot_c': {
        'FinanceBench': [50.5,   49.0,   47.5],
        'QASPER':       [60.5,   57.5,   53.0],
    },
    'ov_bot_rc': {
        'FinanceBench': [32.5,   31.5,   30.5],
        'QASPER':       [37.0,   37.5,   38.2],
    },
}

# ==================== 绘图配置 ====================

# 颜色配置（与第五张图保持一致）
colors = ['#377eb8', '#bae4bc', '#7bccc4', '#43a2ca']

# 形状配置（每个方法一种marker）
markers = ['o', 's', '^', 'D']

# 线型和线宽
line_styles = ['-', '-', '-', '-']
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
                    label=method_labels[m_idx] if (row_idx == 0 and col_idx == 0) else "",
                    zorder=3)
            
            # 在数据点旁标注数值（差异化右侧偏移避免重叠）
            text_offsets = [(14, 12), (14, 4), (14, -4), (14, -12), (14, 0)]
            for idx, (x, y) in enumerate(zip(x_positions, y_values)):
                dx, dy = text_offsets[m_idx % len(text_offsets)]
                # 对密集区域微调：如果是中间点且数值接近其他线，额外偏移
                ax.annotate(fmt.format(y),
                            xy=(x, y),
                            xytext=(dx, dy),
                            textcoords='offset points',
                            ha='left', va='center',
                            fontsize=7,
                            color=colors[m_idx],
                            fontweight='bold')
        
        # 设置x轴
        ax.set_xticks(x_positions)
        ax.set_xticklabels(x_labels, fontsize=tick_fontsize)
        
        
        # 设置标题（第一行显示指标名）
        if row_idx == 0:
            ax.set_title(ylabel, fontsize=title_fontsize, fontweight='bold')
        
        # 美化
        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)
        
        # 自动调整y轴范围
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(ymin, ymax * 1.15)

# 数据集名称标注
for row_idx, dataset in enumerate(datasets):
    axes[row_idx, 0].set_ylabel(dataset, fontsize=12, fontweight='bold',
                                rotation=90, va='center', ha='center', labelpad=15)

# x轴统一标签
fig.text(0.5, -0.01, 'Slice Size', fontsize=label_fontsize, ha='center', va='top')

# 全局图例
handles = [plt.Line2D([0], [0], color=colors[i], marker=markers[i], 
                      markeredgecolor='none',
                      markersize=8, linewidth=2.0, label=method_labels[i]) 
           for i in range(len(methods))]
fig.legend(handles, method_labels, loc='upper center', ncol=len(methods), 
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.02),
           frameon=True, fancybox=True)

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'impact_of_slice_size.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'impact_of_slice_size.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")
