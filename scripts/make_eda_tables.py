"""Write the Part A audit tables (raw data) and EDA tables (cleaned data) as Markdown."""
import glob
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from data import read_orders


def md(df, d=2):
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for idx, row in df.iterrows():
        vals = [str(idx)]
        for v in row:
            if isinstance(v, float):
                vals.append(str(int(v)) if v.is_integer() else f"{v:.{d}f}")
            else:
                vals.append(str(v))
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


raw = read_orders("data/raw/orders.csv")
files = sorted(glob.glob("data/processed/*clean*.csv"))
if files:
    clean = pd.read_csv(files[0])
    print("cleaned data from:", files[0], len(clean), "rows")
else:
    clean = raw.drop_duplicates()
    print("no cleaned file found, used raw minus duplicates:", len(clean), "rows")

# ---------- data_audit.md sections 1-5 (raw file) ----------
dt = pd.DataFrame({"dtype": raw.dtypes.astype(str), "non_null": raw.notna().sum()})
dt.index.name = "column"
mis = pd.DataFrame({"missing": raw.isna().sum(), "missing_%": raw.isna().mean() * 100})
mis.index.name = "column"
desc = raw.describe().T
desc.index.name = "column"
dups = int(raw.duplicated().sum())

audit = "\n".join([
    "## 1. Dataset Overview", "",
    "| Item | Value |", "|---|---|",
    f"| Rows | {raw.shape[0]} |", f"| Columns | {raw.shape[1]} |",
    "| Source | `data/raw/orders.csv` (raw file, before cleaning) |", "",
    "## 2. Column Data Types", "", md(dt), "",
    "## 3. Missing Values", "", md(mis), "",
    "Only restaurant_rating and customer_age have missing values. Both are filled with the median (section 6.2).", "",
    "## 4. Duplicate Records", "",
    "| Check | Value |", "|---|---|",
    f"| Fully duplicated rows | {dups} |",
    f"| Rows after removing duplicates | {raw.shape[0] - dups} |", "",
    "## 5. Descriptive Statistics", "",
    f"All {desc.shape[0]} numeric columns of the raw file (no columns hidden).", "",
    md(desc), "", "",
])
p = Path("docs/data_audit.md")
t = p.read_text()
a, b = "## 1. Dataset Overview", "## 6. Data Cleaning Decisions"
if a in t and b in t:
    t = t[:t.index(a)] + audit + t[t.index(b):]
    print("data_audit.md sections 1-5 replaced")
else:
    print("data_audit.md headings NOT found, not changed")
old = ("The 421 outliers in eda_findings.md were counted on the raw file, which still contained "
       "the 80 duplicate rows. After duplicates are removed, 410 orders are flagged.")
new = ("On the raw file, which still contained the 80 duplicate rows, the IQR rule flags 421 orders. "
       "eda_findings.md uses the 4,000 cleaned rows, where 410 orders are flagged.")
print("6.7 sentence updated" if old in t else "6.7 sentence NOT found")
p.write_text(t.replace(old, new))

# ---------- eda_findings.md (cleaned data) ----------
cols = ["order_value_inr", "delivery_distance_km", "actual_delivery_min", "restaurant_rating"]
five = clean[cols].describe().loc[["min", "25%", "50%", "75%", "max"]].T
five.index.name = "column"
rows = []
for c in cols:
    x = clean[c].dropna()
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    rows.append({"column": c, "Q1": q1, "Q3": q3, "IQR": iqr, "lower_fence": lo,
                 "upper_fence": hi, "outliers": int(((x < lo) | (x > hi)).sum())})
fences = pd.DataFrame(rows).set_index("column")
num_cols = [c for c in raw.select_dtypes("number").columns if c in clean.columns and c != "refund_requested"]
corr = clean[num_cols].corrwith(clean["refund_requested"]).sort_values(key=abs, ascending=False)
corr = corr.to_frame("correlation_with_refund")
corr.index.name = "column"


def rate(col):
    g = clean.groupby(col)["refund_requested"].agg(orders="count", refund_rate_pct="mean")
    g["refund_rate_pct"] = g["refund_rate_pct"] * 100
    return g


skew = clean[cols].skew().to_frame("skewness")
skew.index.name = "column"
most = skew["skewness"].abs().idxmax()
ov = clean["order_value_inr"]
tier, wx, pay = rate("city_tier"), rate("weather"), rate("payment_mode")
if most == "order_value_inr":
    skew_text = (f"The most skewed column is `order_value_inr` (skewness {skew.loc[most, 'skewness']:.2f}). "
                 f"It is strongly right-skewed: half of all orders are between INR {ov.quantile(.25):.0f} and "
                 f"INR {ov.quantile(.75):.0f}, but a long tail of large orders, including the 8 injected extreme "
                 f"values (INR 4,500 to 9,000), pulls the mean (INR {ov.mean():.0f}) above the median "
                 f"(INR {ov.median():.0f}). This is why the median is used for imputation and outliers are "
                 f"flagged rather than deleted.")
else:
    skew_text = f"The most skewed column is `{most}` (skewness {skew.loc[most, 'skewness']:.2f})."
top = corr.index[0]
findings = [
    f"- `{top}` has the strongest link with refunds (r = {corr.iloc[0, 0]:.3f}): late orders get more refund requests.",
    f"- Rain orders have a higher refund rate ({wx.loc['Rain', 'refund_rate_pct']:.1f}%) than clear-weather orders ({wx.loc['Clear', 'refund_rate_pct']:.1f}%).",
    f"- Tier-2 cities have a higher refund rate ({tier.loc['Tier-2', 'refund_rate_pct']:.1f}%) than Metro cities ({tier.loc['Metro', 'refund_rate_pct']:.1f}%).",
    f"- Payment mode makes little difference (from {pay['refund_rate_pct'].min():.1f}% to {pay['refund_rate_pct'].max():.1f}%).",
]
eda = "\n".join([
    "# Exploratory Data Analysis", "",
    f"All tables below use the {len(clean)} cleaned orders (80 duplicate rows removed, missing ratings and ages filled with the median). "
    "The audit of the raw file is in data_audit.md. Generated by `python scripts/make_eda_tables.py`.", "",
    "## 1. Five-Number Summary", "", md(five), "",
    "## 2. Outlier Detection Using IQR", "",
    "An order is an outlier if its value is below Q1 - 1.5 x IQR or above Q3 + 1.5 x IQR.", "",
    md(fences), "",
    "## 3. Correlation with refund_requested", "", md(corr, 4), "",
    "## 4. Refund Rate by City Tier", "", md(tier), "",
    "## 5. Refund Rate by Payment Mode", "", md(pay), "",
    "## 6. Refund Rate by Weather", "", md(wx), "",
    "## 7. Skewness", "", md(skew), "", skew_text, "",
    "## 8. Key Findings", "", *findings, "",
])
Path("docs/eda_findings.md").write_text(eda)
print("eda_findings.md written")
