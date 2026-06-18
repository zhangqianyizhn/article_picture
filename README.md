# 论文实验图片生成脚本使用说明

本目录包含一组用于生成 RAG 实验结果图的 Python 脚本。所有脚本统一使用 **Times New Roman** 字体、matplotlib 绘图，并输出 PNG（300 dpi）和 PDF 到 `result/` 目录。

---

## 1. 环境准备

推荐使用项目自带的虚拟环境：

```bash
# 进入项目根目录
cd /Users/zhangqianyi/Desktop/article_pic

# 激活虚拟环境（若已存在）
source .venv/bin/activate

# 安装依赖
pip install matplotlib numpy
```

> 若环境中尚未创建 `.venv`，可直接使用系统 Python，只要确保已安装 `matplotlib` 和 `numpy` 即可。

---

## 2. 批量跑图

在项目根目录下依次运行各脚本：

```bash
python3 plot_retrieval_performance.py
python3 plot_accuracy_vs_token.py
python3 plot_different_llms.py
python3 plot_impact_of_doc_nums.py
python3 plot_impact_of_slice_size.py
python3 plot_impact_of_topk.py
python3 plot_storage_update_performance.py
```

所有脚本均会：

- 自动读取 `original_data/` 下的对应 `.md` 数据文件；
- 自动创建 `result/` 目录（如不存在）；
- 输出同名 `.png` 和 `.pdf` 到 `result/`。

---

## 3. 公共图例颜色表

所有脚本共用同一套 10 色颜色板，按方法顺序依次分配：

| 顺序 | 方法名 | 颜色（HEX） | 预览 |
|:---:|:---|:---|:---|
| 1 | deepread | `#1f77b4` | ![#1f77b4](https://via.placeholder.com/20/1f77b4/1f77b4.png) |
| 2 | vikingrag | `#ff7f0e` | ![#ff7f0e](https://via.placeholder.com/20/ff7f0e/ff7f0e.png) |
| 3 | vikingrag-r | `#2ca02c` | ![#2ca02c](https://via.placeholder.com/20/2ca02c/2ca02c.png) |
| 4 | vikingrag-rc | `#d62728` | ![#d62728](https://via.placeholder.com/20/d62728/d62728.png) |
| 5 | kohaku | `#9467bd` | ![#9467bd](https://via.placeholder.com/20/9467bd/9467bd.png) |
| 6 | lightRAG | `#8c564b` | ![#8c564b](https://via.placeholder.com/20/8c564b/8c564b.png) |
| 7 | hippoRAG2 | `#e377c2` | ![#e377c2](https://via.placeholder.com/20/e377c2/e377c2.png) |
| 8 | langchain-sql-agent | `#7f7f7f` | ![#7f7f7f](https://via.placeholder.com/20/7f7f7f/7f7f7f.png) |
| 9 | naiveRAG | `#bcbd22` | ![#bcbd22](https://via.placeholder.com/20/bcbd22/bcbd22.png) |
| 10 | （预留） | `#17becf` | ![#17becf](https://via.placeholder.com/20/17becf/17becf.png) |

> 注：当前各脚本实际使用的方法数为 9 个（前 9 色），`#17becf` 为预留色，未启用。

---

## 4. 各脚本详细说明

### 4.1 `plot_retrieval_performance.py`

- **图表类型**：柱状图（3 行 × 6 列）
- **输入数据**：`original_data/retrieval_performance.md`
- **输出文件**：
  - `result/retrieval_performance.png`
  - `result/retrieval_performance.pdf`
- **子图布局**：
  - 行：Accuracy (%)、Token / Query、Time / Query (s)
  - 列：6 个数据集（FinanceBench、QASPER、SyllabusQA、LegalBench-cuad、VersionRAG、HotpotQA）
- **字体大小**：
  - y 轴名称：`15`
  - y 轴刻度：`15`
  - x 轴名称：无（x 轴刻度标签隐藏）
  - x 轴刻度：无
  - 图例名称：`15`
- **图例位置**：`legend_y_offset = 1.15`（默认值；若增大字体后图例与子图重叠，可调大此值）
- **图例颜色**：deepread `#1f77b4`、vikingrag `#ff7f0e`、vikingrag-r `#2ca02c`、vikingrag-rc `#d62728`、kohaku `#9467bd`、lightRAG `#8c564b`、hippoRAG2 `#e377c2`、langchain-sql-agent `#7f7f7f`、naiveRAG `#bcbd22`
- **轴刻度**：y 轴顶部有明确刻度；Token / Query 行 y 轴刻度统一以 `k` 为单位显示（如 `60k`、`120k`）
- **N/A 处理**：LightRAG、HippoRAG 2 在 FinanceBench、LegalBench-cuad、HotpotQA 三个数据集上的指标视为无效。先根据有效数据生成正常的最高刻度（如 Accuracy 为 `100`），再在其上方额外增加一个 `N/A` 刻度，无效柱顶满该 `N/A` 刻度；正常最高刻度保留原标签，其余子图保持原刻度规则

---

### 4.2 `plot_accuracy_vs_token.py`

- **图表类型**：散点图（2 行 × 3 列）
- **输入数据**：`original_data/retrieval_performance.md`
- **输出文件**：
  - `result/accuracy_vs_token.png`
  - `result/accuracy_vs_token.pdf`
- **子图布局**：6 个数据集，每个子图以 Token / Query 为 x 轴、Accuracy (%) 为 y 轴
- **字体大小**（当前示例值）：
  - y 轴名称：`17`
  - y 轴刻度：`17`
  - x 轴名称：`17`
  - x 轴刻度：`17`
  - 图例名称：`17`
- **图例位置**：`legend_y_offset = 1.12`，并提供 `legend_ncol`、`legend_columnspacing`、`legend_handlelength`、`legend_handletextpad`、`legend_labelspacing`、`legend_markersize` 等参数用于紧凑化图例
- **图例颜色**：同 4.1（9 个方法）
- **轴刻度**：y 轴顶部有明确刻度；x 轴从 `0` 开始，刻度显示为 `k` 单位（如 `80k`、`160k`、`240k`），最右侧有明确刻度
- **子图间距**：`col_gap = 0.2`（列间距），`row_gap = 0.05`（行间距）；两者均可独立调节，增大则宽松、减小则紧凑

---

### 4.3 `plot_different_llms.py`

- **图表类型**：散点图（1 行 × 3 列）
- **输入数据**：`original_data/different_LLMs.md`
- **输出文件**：
  - `result/different_llms.png`
  - `result/different_llms.pdf`
- **子图布局**：3 个大模型（Seed-2.0-pro、GLM4.7、GPT4.2），x 轴为 Token / Query，y 轴为 Accuracy (%)
- **字体大小**：
  - y 轴名称：`17`
  - y 轴刻度：`17`
  - x 轴名称：`17`
  - x 轴刻度：`17`
  - 图例名称：`17`
- **图例位置**：`legend_y_offset = 1.08`，并提供 `legend_ncol`、`legend_columnspacing`、`legend_handlelength`、`legend_handletextpad`、`legend_labelspacing`、`legend_markersize` 等参数用于紧凑化图例
- **图例颜色**：deepread `#1f77b4`、vikingrag `#ff7f0e`、vikingrag-r `#2ca02c`、vikingrag-rc `#d62728`、kohaku `#9467bd`、lightRAG `#8c564b`、hippoRAG2 `#e377c2`、langchain-sql-agent `#7f7f7f`、naiveRAG `#bcbd22`
- **轴刻度**：y 轴顶部有明确刻度；x 轴从 `0` 开始，刻度以 `k` 为单位显示（如 `0`、`20k`、`40k`），最右侧有明确刻度

---

### 4.4 `plot_impact_of_doc_nums.py`

- **图表类型**：折线图（1 行 × 3 列，仅 VersionRAG）
- **输入数据**：`original_data/impact_of_doc_nums.md`
- **输出文件**：
  - `result/impact_of_doc_nums.png`
  - `result/impact_of_doc_nums.pdf`
- **子图布局**：
  - 列：Accuracy (%)、Token / Query、Time / Query (s)（作为每列左侧的 y 轴标签）
  - x 轴：per query → 50% → 100%
- **字体大小**：
  - y 轴名称：`17`
  - y 轴刻度：`17`
  - x 轴名称：无（统一显示为 x 刻度）
  - x 轴刻度：`17`
  - 图例名称：`17`
- **图例位置**：`legend_y_offset = 1.06`，并提供 `legend_ncol`、`legend_columnspacing`、`legend_handlelength`、`legend_handletextpad`、`legend_labelspacing`、`legend_markersize` 等参数用于紧凑化图例
- **图例颜色**：deepread `#1f77b4`、vikingrag `#ff7f0e`、vikingrag-r `#2ca02c`、vikingrag-rc `#d62728`、kohaku `#9467bd`、lightRAG `#8c564b`、hippoRAG2 `#e377c2`、langchain-sql-agent `#7f7f7f`、naiveRAG `#bcbd22`
- **轴刻度**：y 轴顶部有明确刻度；x 轴从 `per query` 开始，最右侧为 `100%`；Token / Query 列的 y 轴刻度统一以 `k` 为单位显示（如 `1k`、`10k`、`100k`）
- **子图间距**：`col_gap = 0.2`（列间距），`row_gap = 0.05`（行间距）；两者均可独立调节，增大则宽松、减小则紧凑
- **其他**：Token / Query 和 Time / Query (s) 两列使用对数刻度（`log`）。

---

### 4.5 `plot_impact_of_slice_size.py`

- **图表类型**：折线图（1 行 × 3 列，仅 VersionRAG）
- **输入数据**：`original_data/impact_of_slice_size.md`
- **输出文件**：
  - `result/impact_of_slice_size.png`
  - `result/impact_of_slice_size.pdf`
- **子图布局**：
  - 列：Accuracy (%)、Token / Query、Time / Query (s)（作为每列左侧的 y 轴标签）
  - x 轴：`limit=500`、`limit=1000`、`limit=2000`（等距分类刻度）
- **字体大小**：
  - y 轴名称：`17`（指标名 Accuracy (%) / Token / Query / Time / Query (s)）
  - y 轴刻度：`17`
  - x 轴名称：无
  - x 轴刻度：`17`
  - 图例名称：`17`
- **图例位置**：`legend_y_offset = 1.06`
- **图例颜色**：vikingrag `#1f77b4`、vikingrag-r `#ff7f0e`、vikingrag-rc `#2ca02c`
- **轴刻度**：y 轴顶部有明确刻度；x 轴为等距三分类刻度 `500 / 1000 / 2000`；Token / Query 列的 y 轴刻度统一以 `k` 为单位显示（如 `15k`、`30k`）
- **子图间距**：`col_gap = 0.2`（列间距），`row_gap = 0.15`（行间距）；两者均可独立调节，增大则宽松、减小则紧凑

---

### 4.6 `plot_impact_of_topk.py`

- **图表类型**：折线图（1 行 × 3 列，仅 VersionRAG）
- **输入数据**：`original_data/impact_of_topk.md`
- **输出文件**：
  - `result/impact_of_topk.png`
  - `result/impact_of_topk.pdf`
- **子图布局**：
  - 列：Accuracy (%)、Token / Query、Time / Query (s)（作为每列左侧的 y 轴标签）
  - x 轴：`K=5`、`K=10`、`K=20`（等距分类刻度）
- **字体大小**：
  - y 轴名称：`17`（指标名 Accuracy (%) / Token / Query / Time / Query (s)）
  - y 轴刻度：`17`
  - x 轴名称：无
  - x 轴刻度：`17`
  - 图例名称：`17`
- **图例位置**：`legend_y_offset = 1.06`
- **图例颜色**：vikingrag `#1f77b4`、vikingrag-r `#ff7f0e`、vikingrag-rc `#2ca02c`
- **轴刻度**：y 轴顶部有明确刻度；x 轴为等距三分类刻度 `5 / 10 / 20`；Token / Query 列的 y 轴刻度统一以 `k` 为单位显示（如 `15k`、`30k`）
- **子图间距**：`col_gap = 0.2`（列间距），`row_gap = 0.15`（行间距）；两者均可独立调节，增大则宽松、减小则紧凑

---

### 4.7 `plot_storage_update_performance.py`

- **图表类型**：柱状图（6 行 × 3 列，单栏布局）
- **输入数据**：`original_data/storage&update_performance.md`
- **输出文件**：
  - `result/storage_update_performance.png`
  - `result/storage_update_performance.pdf`
- **子图布局**：
  - 行：Insert Time (s)/Doc、Insert Token/Doc、Delete Time (s)/Doc、Delete Token/Doc、Internal Mem. (MB)、ExternalMem. (MB)
  - 列：FinanceBench、VersionRAG、SyllabusQA
- **字体大小**：
  - y 轴名称：`15`
  - y 轴刻度：`15`
  - x 轴名称：无（x 轴刻度标签隐藏）
  - x 轴刻度：无
  - 图例名称：`15`
- **图例位置**：`legend_y_offset = 1.08`，`ncol = 3`
- **图例颜色**：同 4.1（9 个方法）
- **轴刻度**：y 轴顶部有明确刻度；Insert Token / Doc、Delete Token / Doc 两行的 y 轴刻度统一以 `k` 为单位显示（如 `20k`、`40k`）
- **N/A 处理**：LightRAG、HippoRAG 2 在 FinanceBench、LegalBench-cuad、HotpotQA 三个数据集上的指标视为无效。当前仅保留 FinanceBench，因此这两个算法仅在 FinanceBench 列被标记为 N/A：先根据有效数据生成正常最高刻度，再在其上方额外增加一个 `N/A` 刻度，无效柱顶满该 `N/A` 刻度；正常最高刻度保留原标签

---

## 5. 轴刻度与边界规则

为便于论文排版与读图，所有脚本统一对坐标轴做了以下处理：

- **y 轴刻度**：
  - 下限统一固定为 `0`（所有指标均为非负值）。
  - 上限通过 `MaxNLocator(nbins=5)` 取 nice ceil，并与刻度对齐，确保最顶部出现明确刻度标签。
  - **Accuracy (%)** 子图（折线图/柱状图）上限固定为 `100`，顶部刻度始终为 `100`（除 `plot_storage_update_performance.py` 外）。
  - 对数刻度子图使用 `LogLocator` 保持对数主刻度。
  - **N/A 刻度**：`plot_retrieval_performance.py` 与 `plot_storage_update_performance.py` 中，LightRAG、HippoRAG 2 在 FinanceBench、LegalBench-cuad、HotpotQA 上的数据被视为无效。对每个包含这类数据的小图，先根据有效数据生成正常刻度（Accuracy 固定上限 `100`），再在正常最高刻度之上额外增加一个 `N/A` 刻度，将无效柱顶到该 `N/A` 刻度；正常最高刻度保留原标签（如 `100`），不被替换。不含 N/A 数据的小图保持原有刻度规则。
  - **Token 刻度统一为 k**：`plot_retrieval_performance.py`、`plot_storage_update_performance.py`、`plot_impact_of_doc_nums.py`、`plot_impact_of_topk.py`、`plot_impact_of_slice_size.py` 中所有涉及 Token 的 y 轴刻度均统一以 `k` 为单位显示（如 `0`、`10k`、`100k`）。
- **x 轴边界**：
  - `plot_accuracy_vs_token.py`：x 轴从 `0` 开始，刻度以 `k` 为单位显示（如 `80k`、`160k`），最右侧有明确刻度。
  - `plot_different_llms.py`：x 轴从 `0` 开始，刻度以 `k` 为单位显示，最右侧自动生成明确刻度。
  - `plot_impact_of_doc_nums.py`：x 轴刻度固定在 `per query`、`50%`、`100%`，两端对齐刻度线。
  - `plot_impact_of_slice_size.py`：x 轴为等距三分类刻度，标签显示为 `500 / 1000 / 2000`。
  - `plot_impact_of_topk.py`：x 轴为等距三分类刻度，标签显示为 `5 / 10 / 20`。
- **对数刻度**：`plot_impact_of_doc_nums.py` 的 Token / Query 与 Time / Query (s) 两列仍使用对数刻度，y 轴主刻度由 `LogLocator` 控制。
- **图例位置**：
  - 每个脚本顶部均提供 `legend_y_offset` 参数（默认 `1.06` 或 `1.08`）。当你增大 `legend_fontsize` 或整体字体时，若图例与子图标题/内容发生重叠，可适当增大该值（如 `1.12`、`1.15`），让图例整体上移；减小则下移。
  - `plot_accuracy_vs_token.py`、`plot_different_llms.py`、`plot_impact_of_doc_nums.py` 额外提供 `legend_ncol`、`legend_columnspacing`、`legend_handlelength`、`legend_handletextpad`、`legend_labelspacing`、`legend_markersize` 参数，用于在字体放大后进一步压缩图例宽度和高度。

---

## 6. 快速对照表

| 脚本 | 图类型 | label_fontsize | tick_fontsize | legend_fontsize | legend_y_offset | x 轴标签 |
|:---|:---|:---:|:---:|:---:|:---:|:---|
| `plot_retrieval_performance.py` | 柱状图 3×6 | 15 | 15 | 15 | 1.15 | 无 |
| `plot_accuracy_vs_token.py` | 散点图 2×3 | 17 | 17 | 17 | 1.12 | Token / Query（从 0 开始，k 单位） |
| `plot_different_llms.py` | 散点图 1×3 | 17 | 17 | 17 | 1.08 | Token / Query（从 0 开始，k 单位） |
| `plot_impact_of_doc_nums.py` | 折线图 1×3 | 17 | 17 | 17 | 1.06 | per query / 50% / 100% |
| `plot_impact_of_slice_size.py` | 折线图 1×3 | 17 | 17 | 17 | 1.06 | 无（等距：limit=500/limit=1000/limit=2000） |
| `plot_impact_of_topk.py` | 折线图 1×3 | 17 | 17 | 17 | 1.06 | 无（等距：K=5/K=10/K=20） |
| `plot_storage_update_performance.py` | 柱状图 6×3 | 15 | 15 | 15 | 1.08 | 无 |

---

## 7. 注意事项

1. 所有脚本均使用相对路径读取 `original_data/` 和写入 `result/`，因此请在项目根目录执行。
2. 若需修改字体、颜色或图例位置，请直接编辑对应脚本顶部的“绘图配置”区域。
3. 散点图/折线图中方法顺序由 markdown 文件解析得到，颜色按解析顺序从公共色板依次分配。
4. 图例统一放置在整张图的顶部（`bbox_to_anchor` 略大于 1.0），并启用半透明圆角边框。
5. `plot_accuracy_vs_token.py`、`plot_impact_of_doc_nums.py`、`plot_impact_of_topk.py`、`plot_impact_of_slice_size.py` 提供独立的 `col_gap`（列间距）和 `row_gap`（行间距）参数，用于分别调节相邻两列/两行子图之间的间距。
