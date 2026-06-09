import os

# 新的标注逻辑：更大的差异化偏移 + 只在必要时标注
new_annotate_block = '''            # 在数据点旁标注数值（差异化右侧偏移避免重叠）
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
                            fontweight='bold')'''

for fname in ['plot_impact_of_doc_nums.py', 'plot_impact_of_topk.py', 'plot_impact_of_slice_size.py']:
    with open(fname, 'r') as f:
        content = f.read()
    
    # 找到并替换标注块
    old = '''            # 在数据点旁标注数值（右侧偏移避免重叠）
            text_offsets = [(12, 10), (12, 0), (12, -10), (12, 5), (12, -5)]
            for x, y in zip(x_positions, y_values):
                dx, dy = text_offsets[m_idx % len(text_offsets)]
                ax.annotate(fmt.format(y),
                            xy=(x, y),
                            xytext=(dx, dy),
                            textcoords='offset points',
                            ha='left', va='center',
                            fontsize=7,
                            color=colors[m_idx],
                            fontweight='bold')'''
    
    if old in content:
        content = content.replace(old, new_annotate_block)
        with open(fname, 'w') as f:
            f.write(content)
        print(f"{fname} 标注已更新")
    else:
        print(f"{fname} 未找到目标块，跳过")

