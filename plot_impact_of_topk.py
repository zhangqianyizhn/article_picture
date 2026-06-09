#!/usr/bin/env python3
"""
绘制 Impact of Top-K 折线图
2行 × 3列，共6张子图
行：FinanceBench, QASPER（2个数据集）
列：accuracy(%), token/query, time/query(s)（3个指标）
每条折线代表一种方法，x轴为 topk=5 → topk=10 → topk=20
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

x_labels = ['topk=5', 'topk=10', 'topk=20']
x_positions = [0, 1, 2]

# accuracy
accuracy = {
    'ov_bot': {
        'FinanceBench': [0.82,   0.827,  0.833],
        'QASPER':       [0.806,  0.809,  0.812],
    },
    'ov_bot_r': {
        'FinanceBench': [0.872,  0.867,  0.86],
        'QASPER':       [0.808,  0.806,  0.804],
    },
    'ov_bot_c': {
        'FinanceBench': [0.815,  0.822,  0.83],
        'QASPER':       [0.802,  0.806,  0.81],
    },
    'ov_bot_rc': {
        'FinanceBench': [0.865,  0.858,  0.852],
        'QASPER':       [0.805,  0.804,  0.803],
    },
}

# token/query
token_per_query = {
    'ov_bot': {
        'FinanceBench': [46867,  47000,  47292],
        'QASPER':       [31596,  35600,  39843],
    },
    'ov_bot_r': {
        'FinanceBench': [17788,  18800,  19826],
        'QASPER':       [16799,  20400,  24230],
    },
    'ov_bot_c': {
        'FinanceBench': [46000,  46500,  47000],
        'QASPER':       [30800,  35200,  39500],
    },
    'ov_bot_rc': {
        'FinanceBench': [18500,  19200,  20000],
        'QASPER':       [16200,  19800,  23800],
    },
}

# second/query (time/query)
time_per_query = {
    'ov_bot': {
        'FinanceBench': [73.6,   62.0,   51.7],
        'QASPER':       [52.8,   53.0,   53.2],
    },
    'ov_bot_r': {
        'FinanceBench': [32.7,   32.0,   31.6],
        'QASPER':       [28.3,   31.0,   34.0],
    },
    'ov_bot_c': {
        'FinanceBench': [68.0,   60.0,   55.0],
        'QASPER':       [51.5,   52.0,   52.5],
    },
    'ov_bot_rc': {
        'FinanceBench': [31.0,   30.5,   30.0],
        'QASPER':       [27.5,   30.5,   33.5],
    },
}

# ==================== 绘图配置 ====================

# 颜色配置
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

png_path = os.path.join(output_dir, 'impact_of_topk.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'impact_of_topk.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")

plt.show()
