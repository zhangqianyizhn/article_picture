#!/usr/bin/env python3
"""
绘制 Storage & Update Performance 柱状图（单栏布局）
6行 × 3列，共18张子图
行：Insert Time(s)/Doc, Insert Token/Doc, Delete Time(s)/Doc, Delete Token/Doc,
    Internal Mem. (MB), ExternalMem. (MB)
列：FinanceBench, VersionRAG, QASPER
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os

# 字体设置
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False



def parse_storage_update_performance(path):
    """从 markdown 文件解析 storage & update 性能数据。"""
    with open(path, 'r') as f:
        content = f.read()

    blocks = [b.strip() for b in content.split('\n\n') if b.strip()]

    methods = []
    datasets = None
    insert_time = {}
    insert_token = {}
    delete_time = {}
    delete_token = {}
    internal_mem = {}
    external_mem = {}

    current_method = None
    for block in blocks:
        lines = block.split('\n')
        if not lines[0].startswith('|'):
            current_method = lines[0].strip()
            if current_method.startswith('#'):
                continue
            methods.append(current_method)
            insert_time[current_method] = []
            insert_token[current_method] = []
            delete_time[current_method] = []
            delete_token[current_method] = []
            internal_mem[current_method] = []
            external_mem[current_method] = []
            continue

        header = [h.strip() for h in lines[0].split('|')[1:-1]]
        if datasets is None:
            datasets = header[1:]

        for line in lines[2:]:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            metric = cells[0]
            values = [float(c) if c else 0.0 for c in cells[1:]]
            if metric == 'insert time(s)/doc':
                insert_time[current_method] = values
            elif metric == 'insert token/doc':
                insert_token[current_method] = values
            elif metric == 'delete time(s)/doc':
                delete_time[current_method] = values
            elif metric == 'delete token/doc':
                delete_token[current_method] = values
            elif metric == 'Internal Mem. (MB)':
                internal_mem[current_method] = values
            elif metric == 'ExternalMem. (MB)':
                external_mem[current_method] = values

    return methods, datasets, insert_time, insert_token, delete_time, delete_token, internal_mem, external_mem


def align_ticks_with_limits(ax, axis='y', nbins=5, start_at_zero=True):
    """让坐标轴边界与刻度线对齐，确保两端有明确刻度值。

    对线性轴：默认将下限设为 0，上限取 nice ceil。
    对对数轴：使用 LogLocator 保持对数主刻度。
    """
    if axis == 'y':
        vmin, vmax = ax.get_ylim()
        if ax.get_yscale() == 'log':
            locator = mticker.LogLocator(base=10, numticks=nbins)
            ticks = locator.tick_values(vmin, vmax)
        else:
            if start_at_zero:
                vmin = 0
            locator = mticker.MaxNLocator(nbins=nbins, prune=None)
            ticks = locator.tick_values(vmin, vmax)
            ticks = ticks[ticks >= vmin]
        if len(ticks) == 0:
            ticks = [vmin, vmax]
        ax.set_yticks(ticks)
        ax.set_ylim(ticks[0], ticks[-1])


# ==================== 数据定义 ====================

DATA_PATH = 'original_data/storage&update_performance.md'
(methods, datasets, insert_time, insert_token, delete_time,
 delete_token, internal_mem, external_mem) = parse_storage_update_performance(DATA_PATH)

# 单栏布局只保留指定数据集，并按以下顺序排列
DATASETS_TO_KEEP = ['FinanceBench', 'VersionRAG', 'QASPER']
keep_indices = [datasets.index(d) for d in DATASETS_TO_KEEP]
datasets = DATASETS_TO_KEEP


def _filter_datasets(data_dict):
    """只保留 DATASETS_TO_KEEP 指定的列。"""
    return {m: [data_dict[m][i] for i in keep_indices] for m in methods}


insert_time = _filter_datasets(insert_time)
insert_token = _filter_datasets(insert_token)
delete_time = _filter_datasets(delete_time)
delete_token = _filter_datasets(delete_token)
internal_mem = _filter_datasets(internal_mem)
external_mem = _filter_datasets(external_mem)

# ==================== 绘图配置 ====================

# 颜色配置（10种方法，与图1一致）
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
          '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']

# 图表整体尺寸（单栏窄图）
fig_width = 9
fig_height = 11.5

# 字体大小
label_fontsize = 17
title_fontsize = 17
tick_fontsize = 17
legend_fontsize = 17
legend_y_offset = 1.11  # 图例在图上方的垂直偏移，增大可远离子图

# 子图间距（越小越紧凑，可与 legend_y_offset 一起调节）
col_gap = 0.01   # 列间距
row_gap = 0.03   # 行间距

# N/A 配置：以下方法在指定数据集上因入库时间过长无有效指标，柱状图顶满 N/A 刻度
NA_METHODS = ['lightRAG', 'hippoRAG2']
NA_DATASETS = ['FinanceBench', 'LegalBench-cuad', 'HotpotQA']

# Delete Time 行是否使用对数刻度（10 的幂次），用于缓解数值差距过大导致小值看不清的问题
DELETE_TIME_LOG_SCALE = True


def get_normal_ticks(valid_values, nbins=5):
    """根据有效数据计算常规 y 轴刻度。"""
    if not valid_values:
        return np.array([0.0, 1.0])
    valid_max = max(valid_values)
    if valid_max <= 0:
        return np.array([0.0, 1.0])
    locator = mticker.MaxNLocator(nbins=nbins)
    ticks = locator.tick_values(0, valid_max)
    ticks = ticks[ticks >= 0]
    if len(ticks) == 0:
        ticks = np.array([0.0, valid_max])
    return ticks


def format_k(x, pos):
    """将大数字格式化为 k（千）单位。"""
    if x == 0:
        return '0'
    if x < 1000:
        return f'{x:g}'
    if x % 1000 == 0:
        return f'{int(x / 1000)}k'
    return f'{x / 1000:.1f}k'


# ==================== 开始绘图 ====================

fig, axes = plt.subplots(6, 3, figsize=(fig_width, fig_height),
                         constrained_layout=True,
                         subplot_kw={'box_aspect': 1/1.414})
fig.set_constrained_layout_pads(wspace=col_gap, hspace=row_gap)

# 六行指标
metrics = [
    (insert_time,  'Ins. Time (s) / Doc', '{:.2f}'),
    (insert_token, 'Ins. Token / Doc',    '{:.0f}'),
    (delete_time,  'Del. Time (s) / Doc', '{:.3f}'),
    (delete_token, 'Del. Token / Doc',    '{:.0f}'),
    (internal_mem, 'Int. Mem. (MB)',    '{:.0f}'),
    (external_mem, 'Ext. Mem. (MB)',     '{:.0f}'),
]

n_methods = len(methods)
x = np.arange(n_methods)
bar_width = 0.7

for row_idx, (data_dict, ylabel, fmt) in enumerate(metrics):
    for col_idx, dataset in enumerate(datasets):
        ax = axes[row_idx, col_idx]

        # 提取该数据集下各方法的值
        values = [data_dict[m][col_idx] for m in methods]

        # 标记 N/A 数据
        na_mask = [m in NA_METHODS and dataset in NA_DATASETS for m in methods]
        valid_values = [v for v, is_na in zip(values, na_mask) if not is_na]
        has_na = any(na_mask)

        # 绘制柱状图
        bars = ax.bar(x, values, bar_width, color=colors, edgecolor='black', linewidth=0.5)

        # 设置x轴（不显示算法名称，避免与图例重复）
        ax.set_xticks(x)
        ax.set_xticklabels([])

        # 设置y轴标签（仅最左列显示）
        if col_idx == 0:
            ax.set_ylabel(ylabel, fontsize=label_fontsize)

        # 设置标题（仅第一行显示数据集名，居中）
        if row_idx == 0:
            ax.set_title(dataset, fontsize=title_fontsize, fontweight='bold')

        # 美化
        ax.tick_params(axis='y', labelsize=tick_fontsize)
        ax.grid(True, axis='y', linestyle='--', alpha=0.5, zorder=0)
        ax.set_axisbelow(True)

        # 判断 Delete Time 行是否使用对数刻度
        is_del_time_log = (DELETE_TIME_LOG_SCALE and data_dict is delete_time
                           and valid_values and all(v > 0 for v in valid_values))

        if is_del_time_log:
            # 使用 10 的幂次对数刻度，缓解数值差距过大
            vmin, vmax = min(valid_values), max(valid_values)
            floor_log = int(np.floor(np.log10(vmin)))
            ceil_log = int(np.ceil(np.log10(vmax)))
            normal_ticks = [10 ** i for i in range(floor_log, ceil_log + 1)]

            if has_na:
                na_value = 10 ** (ceil_log + 1)
                for bar, is_na in zip(bars, na_mask):
                    if is_na:
                        bar.set_height(na_value)
                ticks = normal_ticks + [na_value]
                ax.set_ylim(10 ** floor_log, na_value)
            else:
                ticks = normal_ticks
                ax.set_ylim(10 ** floor_log, 10 ** ceil_log)

            ax.set_yscale('log', base=10)
            ax.set_yticks(ticks)
            # 使用 matplotlib 默认的对数刻度格式化（与 impact_of_doc_nums 一致），
            # 保留上标形式且字体粗细与其他 y 轴一致；仅将 N/A 刻度替换为 N/A
            formatter = mticker.LogFormatterSciNotation(base=10)
            labels = [formatter(t, i) for i, t in enumerate(ticks)]
            if has_na:
                labels[-1] = 'N/A'
            ax.set_yticklabels(labels, fontsize=tick_fontsize)
        elif has_na:
            # 存在 N/A 时，在正常最高刻度之上额外增加一个 N/A 刻度
            normal_ticks = get_normal_ticks(valid_values, nbins=5)
            if len(normal_ticks) >= 2:
                step = normal_ticks[1] - normal_ticks[0]
            else:
                step = normal_ticks[-1] if normal_ticks[-1] > 0 else 1.0
            na_value = normal_ticks[-1] + step

            # 将 N/A 柱的高度调整到 N/A 刻度
            for bar, is_na in zip(bars, na_mask):
                if is_na:
                    bar.set_height(na_value)

            ticks = np.append(normal_ticks, na_value)
            ax.set_ylim(0, na_value)
            ax.set_yticks(ticks)
            if 'Token' in ylabel:
                labels = [format_k(t, None) for t in normal_ticks] + ['N/A']
            else:
                labels = [f'{t:g}' for t in normal_ticks] + ['N/A']
            ax.set_yticklabels(labels, fontsize=tick_fontsize)
        else:
            align_ticks_with_limits(ax, axis='y', nbins=5)
            if 'Token' in ylabel:
                ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_k))

# 全局图例
handles = [plt.Rectangle((0, 0), 1, 1, facecolor=colors[i], edgecolor='black', linewidth=0.5)
           for i in range(n_methods)]
fig.legend(handles, methods, loc='upper center', ncol=3,
           fontsize=legend_fontsize, bbox_to_anchor=(0.5, legend_y_offset),
           frameon=True, fancybox=True)

# 保存结果
os.makedirs('result', exist_ok=True)
fig.savefig('result/storage_update_performance.png', dpi=300, bbox_inches='tight')
fig.savefig('result/storage_update_performance.pdf', bbox_inches='tight')
print("PNG 已保存至: result/storage_update_performance.png")
print("PDF 已保存至: result/storage_update_performance.pdf")
