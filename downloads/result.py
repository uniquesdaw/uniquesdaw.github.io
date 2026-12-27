# -*- coding: utf-8 -*-
"""
《劳动教育》中间课时 · 上海餐饮数据清洗

运行方式：
    python result.py

输入：
    data/上海餐饮数据.csv

输出：
    data/上海餐饮_清洗后.csv
    data/上海餐饮_清洗后.xlsx

说明：
    本脚本按课程六项任务处理数据，输出与最终提交的
    《上海餐饮_清洗后.xlsx》保持同一口径。
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
RAW = DATA / "上海餐饮数据.csv"
OUT_CSV = DATA / "上海餐饮_清洗后.csv"
OUT_XLSX = DATA / "上海餐饮_清洗后.xlsx"

# 任务 1：读取数据并复制副本，先看规模、列名和缺失情况
df = pd.read_csv(RAW, encoding="utf-8-sig")
df_clean = df.copy()
print("原始数据形状：", df_clean.shape)
print("列名：", list(df_clean.columns))
print("原始缺失值：\n", df_clean.isna().sum())
print(df_clean.head())

# 任务 2：删除全空列、常量“城市”列，并去掉行政区前后的空格
all_empty_cols = [c for c in df_clean.columns if df_clean[c].isna().all()]
df_clean = df_clean.dropna(axis=1, how="all")
print("已删除全空列：", all_empty_cols)
if "城市" in df_clean.columns:
    print("城市列唯一值：", df_clean["城市"].unique())
    df_clean = df_clean.drop(columns=["城市"])
df_clean["行政区"] = df_clean["行政区"].str.strip()
print("任务 2 处理后形状：", df_clean.shape)

# 任务 3：先去整行重复，再按“类别+行政区+经纬度”判定同店重复
before = len(df_clean)
full_dup = int(df_clean.duplicated().sum())
df_clean = df_clean.drop_duplicates()
subset_dup = int(df_clean.duplicated(subset=["类别", "行政区", "Lng", "Lat"]).sum())
df_clean = df_clean.drop_duplicates(subset=["类别", "行政区", "Lng", "Lat"], keep="first")
print(f"整行重复 {full_dup} 条；业务字段重复 {subset_dup} 条；去重后 {len(df_clean)} 行（原 {before} 行）")

# 任务 4：类别、行政区缺失直接删行；口味/环境/服务中的 0 是“伪缺失”
before = len(df_clean)
df_clean = df_clean.dropna(subset=["类别", "行政区"])
print(f"删除类别/行政区缺失行：{before - len(df_clean)} 条")
for col in ["口味", "环境", "服务"]:
    median = df_clean[col].median()
    df_clean[col] = df_clean[col].replace(0, np.nan).fillna(median)
    print(f"{col} 列 0 值按 NaN 处理后，用中位数 {median} 填充")
print("任务 4 处理后形状：", df_clean.shape)

# 任务 5：过滤超出上海正常经纬度范围的坐标
before = len(df_clean)
mask = (
    (df_clean["Lng"] >= 120.85)
    & (df_clean["Lng"] <= 122.12)
    & (df_clean["Lat"] >= 30.68)
    & (df_clean["Lat"] <= 31.88)
)
df_clean = df_clean[mask]
print(f"删除越界坐标 {before - len(df_clean)} 条")

# 任务 6：导出清洗结果，保留原始文件不覆盖
df_clean.to_excel(OUT_XLSX, index=False)
df_clean.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
print("最终形状：", df_clean.shape)
print("输出文件：", OUT_CSV.name, OUT_XLSX.name)

# 自检：关键字段无缺失、无业务重复、坐标在范围内
assert df_clean[["类别", "行政区"]].isna().sum().sum() == 0
assert df_clean.duplicated(subset=["类别", "行政区", "Lng", "Lat"]).sum() == 0
assert df_clean["Lng"].between(120.85, 122.12).all()
assert df_clean["Lat"].between(30.68, 31.88).all()
print("自检通过：无关键缺失、无业务重复、坐标均在范围内。")
