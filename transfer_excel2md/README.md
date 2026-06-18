# transfer_excel2md

本目录存放将原始 Excel 实验数据转换为 `original_data/*.md` 的脚本，供论文作图代码读取。

## 当前脚本

### `transfer_retrieval_performance.py`

将 `original_excel/RAG实验数据记录.xlsx` 中的 **"deepseek3.2 实验数据（global）"** 工作表转换为 `original_data/retrieval_performance.md`。

输出格式：

- 9 种算法（已移除 `vikingrag-c`）
- 6 个数据集：`FinanceBench`、`QASPER`、`SyllabusQA`、`LegalBench-cuad`、`VersionRAG`、`HotpotQA`
- 每个算法包含 3 行指标：`accuracy`、`token/query`、`second/query`
- 缺失值用 `0` 填充
- 每个表格前后均有空行，确保 Markdown 预览器能正确解析

### `transfer_storage_update_performance.py`

使用同一个工作表，生成 `original_data/storage&update_performance.md`。

输出格式：

- 9 种算法、6 个数据集（与 `retrieval_performance.md` 一致）
- 每个算法包含 6 行指标：
  - `insert time(s)/doc`
  - `insert token/doc`
  - `delete time(s)/doc`
  - `delete token/doc`
  - `Internal Mem. (MB)`（Excel 中 `query_ready 内存占用（MB）`）
  - `ExternalMem. (MB)`（Excel 中 `索引的硬盘占用（MB）`）
- 所有缺失值用 `0` 填充

### `transfer_impact_of_doc_nums.py`

综合三个工作表生成 `original_data/impact_of_doc_nums.md`：

- `deepseek3.2 实验数据（per query）` → `per_query`
- `deepseek3.2 实验数据（50%文档）` → `50%`
- `deepseek3.2 实验数据（global）` → `100%`

输出格式：

- 9 种算法
- 每个算法输出 3 个表格：`{method}_per_query`、`{method}_50%`、`{method}_100%`
- 1 个数据集：`VersionRAG`
- 3 行指标：`accuracy`、`token/query`、`second/query`
- 缺失值用 `0` 填充

### `transfer_impact_of_topk.py`

综合两个工作表生成 `original_data/impact_of_topk.md`：

- `deepseek3.2 实验数据（global）(变化K)` → `topk=1`、`topk=5`、`topk=20`、`topk=100`
- `deepseek3.2 实验数据（global）` → `topk=10`（baseline）

输出格式：

- 3 种算法：`vikingrag`、`vikingrag-r`、`vikingrag-rc`
- 每个算法输出 5 个表格：`{method}_topk=1`、...、`{method}_topk=100`
- 1 个数据集：`VersionRAG`
- 3 行指标：`accuracy`、`token/query`、`second/query`
- 缺失值用 `0` 填充

### `transfer_impact_of_slice_size.py`

综合两个工作表生成 `original_data/impact_of_slice_size.md`：

- `deepseek3.2 实验数据（global）(变化切片)` → `slice_size=100`、`slice_size=500`、`slice_size=2000`、`slice_size=10000`
- `deepseek3.2 实验数据（global）` → `slice_size=1000`（baseline）

输出格式：

- 3 种算法：`vikingrag`、`vikingrag-r`、`vikingrag-rc`
- 每个算法输出 5 个表格：`{method}_slice_size=100`、...、`{method}_slice_size=10000`
- 1 个数据集：`VersionRAG`
- 3 行指标：`accuracy`、`token/query`、`second/query`
- 缺失值用 `0` 填充

### `transfer_different_llms.py`

从 `deepseek3.2 实验数据（global）(变化LLM)` 工作表生成 `original_data/different_LLMs.md`。

输出格式：

- 3 种大模型：`Seed-2.0-pro`、`GLM4.7`、`GPT5.5`
- 每个大模型一个表格，列是 9 种算法
- 3 行指标：`accuracy`、`second/query`、`token/query`
- 默认使用 `VersionRAG` 数据集；如需改用其他数据集，修改脚本顶部的 `TARGET_DATASET`
- 缺失值用 `0` 填充

## 环境要求

依赖 `python-calamine` 读取 Excel（该 xlsx 文件含特殊样式，openpyxl 读取会报错）。

```bash
pip install -r transfer_excel2md/requirements.txt
```

或手动安装：

```bash
pip install python-calamine
```

## 运行方式

在项目根目录执行：

```bash
# 生成 retrieval_performance.md
python transfer_excel2md/transfer_retrieval_performance.py

# 生成 storage&update_performance.md
python transfer_excel2md/transfer_storage_update_performance.py

# 生成 impact_of_doc_nums.md
python transfer_excel2md/transfer_impact_of_doc_nums.py

# 生成 impact_of_topk.md
python transfer_excel2md/transfer_impact_of_topk.py

# 生成 impact_of_slice_size.md
python transfer_excel2md/transfer_impact_of_slice_size.py

# 生成 different_LLMs.md
python transfer_excel2md/transfer_different_llms.py
```

运行后会覆盖生成对应的 `original_data/*.md` 文件。

## 自定义配置

脚本顶部有两个可修改的配置项：

- `METHOD_NAME_MAP`：Excel 中的原始算法名 → md 中使用的算法名
- `TARGET_DATASETS`：要输出的目标数据集及其表头名称

后续实验数据更新后，若算法名或数据集有变化，直接修改上述配置即可。

## 注意事项

- 原始表格为人工填写，脚本会对数据进行清洗：
  - 提取 `(a+b)=c` 形式中的最终数值
  - 去掉 `s` 等时间单位
  - 非数字、空值统一用 `0` 填充
- 当前原始表格中 `GPT4.2` 在 `different_LLMs.md` 中未填写数据，因此全部为 `0`。
- `different_LLMs.md` 默认使用 `VersionRAG` 数据集，且不包含 `deepseek3.2`。
- `storage&update_performance.py` 中：
  - `delete time(s)/doc` 与 `delete token/doc` 直接读取 Excel 中的每文档删除时间/删除 token。
  - `Internal Mem. (MB)` 与 `ExternalMem. (MB)` 分别对应 `query_ready 内存占用（MB）` 和 `索引的硬盘占用（MB）`。
  - 对 `vikingrag-r` 与 `vikingrag-rc` 应用继承规则：前 5 个指标为空时继承 `vikingrag`；`vikingrag-rc` 的 `ExternalMem. (MB)` 为空时继承 `vikingrag-r`。
