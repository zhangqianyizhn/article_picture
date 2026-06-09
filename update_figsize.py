import re

# 定义新的尺寸：图1/3全宽，其他半宽
# 全宽图：width=18，半宽图：width=9
# 高度根据行列数压缩

updates = {
    'plot_retrieval_performance.py':    ('fig_width = 18',  'fig_height = 7.5'),
    'plot_storage_update_performance.py':('fig_width = 18',  'fig_height = 13'),
    'plot_accuracy_vs_token.py':        ('fig_width = 9',   'fig_height = 5.5'),
    'plot_impact_of_doc_nums.py':       ('fig_width = 9',   'fig_height = 5.5'),
    'plot_impact_of_topk.py':           ('fig_width = 9',   'fig_height = 5.5'),
    'plot_impact_of_slice_size.py':     ('fig_width = 9',   'fig_height = 5.5'),
    'plot_different_llms.py':           ('fig_width = 9',   'fig_height = 3.2'),
}

for fname, (new_w, new_h) in updates.items():
    with open(fname, 'r') as f:
        content = f.read()
    
    # 替换 fig_width
    content = re.sub(r"fig_width = \d+\.?\d*", new_w, content)
    # 替换 fig_height
    content = re.sub(r"fig_height = \d+\.?\d*", new_h, content)
    
    with open(fname, 'w') as f:
        f.write(content)
    print(f"{fname}: {new_w}, {new_h}")

print("\n所有figure尺寸已更新")
