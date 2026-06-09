import re
import os

# ==================== 通用配置 ====================
FONT_SETUP = '''# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
'''

COLORS_5 = "colors = ['#e41a1c', '#ff7f00', '#377eb8', '#4daf4a', '#984ea3']"
COLORS_4 = "colors = ['#377eb8', '#bae4bc', '#7bccc4', '#43a2ca']"
BOX_ASPECT = "subplot_kw={'box_aspect': 1/1.414}"

# ==================== 修改图1 ====================
with open('plot_retrieval_performance.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np",
    "import matplotlib.pyplot as plt\nimport numpy as np\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']",
    COLORS_5
)
content = content.replace(
    "fig, axes = plt.subplots(3, 6, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(3, 6, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)

with open('plot_retrieval_performance.py', 'w') as f:
    f.write(content)
print("图1 修改完成")

# ==================== 修改图2 ====================
with open('plot_accuracy_vs_token.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']",
    COLORS_5
)
content = content.replace(
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)

with open('plot_accuracy_vs_token.py', 'w') as f:
    f.write(content)
print("图2 修改完成")

# ==================== 修改图3 ====================
with open('plot_storage_update_performance.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']",
    COLORS_5
)
content = content.replace(
    "fig, axes = plt.subplots(5, 6, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(5, 6, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)

with open('plot_storage_update_performance.py', 'w') as f:
    f.write(content)
print("图3 修改完成")

# ==================== 修改图4 ====================
with open('plot_impact_of_doc_nums.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']",
    COLORS_5
)
content = content.replace(
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)
# 移除marker黑色边框
content = content.replace(
    "markeredgecolor='black',\n                    markeredgewidth=0.8,",
    "markeredgecolor='none',"
)
# 修改标注偏移：移到右侧，不同方法不同垂直偏移
old_annotate = """            # 在数据点旁标注数值
            for x, y in zip(x_positions, y_values):
                ax.annotate(fmt.format(y),
                            xy=(x, y),
                            xytext=(0, 10),
                            textcoords='offset points',
                            ha='center', va='bottom',
                            fontsize=7,
                            color=colors[m_idx],
                            fontweight='bold')"""
new_annotate = """            # 在数据点旁标注数值（右侧偏移避免重叠）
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
                            fontweight='bold')"""
content = content.replace(old_annotate, new_annotate)

with open('plot_impact_of_doc_nums.py', 'w') as f:
    f.write(content)
print("图4 修改完成")

# ==================== 修改图5 ====================
with open('plot_impact_of_topk.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#5B9BD5']",
    COLORS_4
)
content = content.replace(
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)
# 移除marker黑色边框
content = content.replace(
    "markeredgecolor='black',\n                    markeredgewidth=0.8,",
    "markeredgecolor='none',"
)
# 修改标注偏移
content = content.replace(old_annotate, new_annotate)

with open('plot_impact_of_topk.py', 'w') as f:
    f.write(content)
print("图5 修改完成")

# ==================== 修改图6 ====================
with open('plot_impact_of_slice_size.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#5B9BD5']",
    COLORS_4
)
content = content.replace(
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(2, 3, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)
# 移除marker黑色边框
content = content.replace(
    "markeredgecolor='black',\n                    markeredgewidth=0.8,",
    "markeredgecolor='none',"
)
# 修改标注偏移
content = content.replace(old_annotate, new_annotate)

with open('plot_impact_of_slice_size.py', 'w') as f:
    f.write(content)
print("图6 修改完成")

# ==================== 修改图7 ====================
with open('plot_different_llms.py', 'r') as f:
    content = f.read()

content = content.replace(
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os",
    "import matplotlib.pyplot as plt\nimport numpy as np\nimport os\n\n" + FONT_SETUP.strip()
)
content = content.replace(
    "colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#5B9BD5']",
    COLORS_4
)
content = content.replace(
    "fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height), constrained_layout=True)",
    "fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height), constrained_layout=True, " + BOX_ASPECT + ")"
)

with open('plot_different_llms.py', 'w') as f:
    f.write(content)
print("图7 修改完成")

print("\n所有文件修改完成！")
