#!/usr/bin/env python3
"""
绘制 Different LLMs 散点图
1行 × 3列，共3张子图（对应3种模型）
每种方法用不同形状+颜色区分
x轴：Token / Query，y轴：Accuracy (%)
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

models = ['deepseek3.2', 'GPT4.2', 'Seed-2.0-pro']

# accuracy
accuracy = {
    'ov_bot':     [0.813,  0.828,  0.821],
    'ov_bot_r':   [0.847,  0.862,  0.855],
    'ov_bot_c':   [0.828,  0.842,  0.835],
    'ov_bot_rc':  [0.858,  0.872,  0.865],
}

# token/query
token_per_query = {
    'ov_bot':     [59035,  58500,  58800],
    'ov_bot_r':   [24560,  24200,  24400],
    'ov_bot_c':   [58200,  57200,  57800],
    'ov_bot_rc':  [23900,  23800,  24000],
}

# ==================== 绘图配置 ====================

# 颜色配置
colors = ['#377eb8', '#bae4bc', '#7bccc4', '#43a2ca']

# 形状配置
markers = ['o', 's', '^', 'D']

# 点的大小
marker_size = 100

# 图表整体尺寸
fig_width = 9
fig_height = 3.2

# 字体大小
label_fontsize = 11
title_fontsize = 12
tick_fontsize = 10
legend_fontsize = 10

# ==================== 开始绘图 ====================

fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height), constrained_layout=True, subplot_kw={'box_aspect': 1/1.414})

for col_idx, model in enumerate(models):
    ax = axes[col_idx]
    
    for m_idx, method in enumerate(methods):
        x = token_per_query[method][col_idx]
        y = accuracy[method][col_idx]
        ax.scatter(x, y,
                   color=colors[m_idx],
                   marker=markers[m_idx],
                   s=marker_size,
                   edgecolors='black',
                   linewidths=0.8,
                   label=method_labels[m_idx] if col_idx == 0 else "",
                   zorder=3)
        
        # 在点旁边标注方法名
        ax.annotate(method_labels[m_idx],
                    xy=(x, y),
                    xytext=(8, 5),
                    textcoords='offset points',
                    fontsize=8,
                    alpha=0.85)
    
    # 设置标题
    ax.set_title(model, fontsize=title_fontsize, fontweight='bold')
    
    # 设置轴标签
    ax.set_xlabel('Token / Query', fontsize=label_fontsize)
    if col_idx == 0:
        ax.set_ylabel('Accuracy (%)', fontsize=label_fontsize)
    
    # 刻度字体
    ax.tick_params(axis='both', labelsize=tick_fontsize)
    
    # 网格
    ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    
    # 自动调整范围，留边距
    ax.margins(x=0.2, y=0.15)

# 全局图例
handles = [plt.Line2D([0], [0], marker=markers[i], color='w',
                      markerfacecolor=colors[i], markeredgecolor='black',
                      markersize=10, label=method_labels[i])
           for i in range(len(methods))]

fig.legend(handles, method_labels, loc='upper center', ncol=len(methods),
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, 1.08),
           frameon=True, fancybox=True, shadow=False)

# 保存
output_dir = '/Users/zhangqianyi/Desktop/article_pic/result'
os.makedirs(output_dir, exist_ok=True)

png_path = os.path.join(output_dir, 'different_llms.png')
plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"PNG 已保存至: {png_path}")

pdf_path = os.path.join(output_dir, 'different_llms.pdf')
plt.savefig(pdf_path, bbox_inches='tight', facecolor='white')
print(f"PDF 已保存至: {pdf_path}")
