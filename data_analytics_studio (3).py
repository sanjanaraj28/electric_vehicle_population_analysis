"""
================================================================================
 DATA ANALYTICS STUDIO — Interactive Data Analysis Dashboard (Google Colab)
================================================================================
HOW TO USE
1. Open a new notebook at https://colab.research.google.com
2. Paste this ENTIRE file into a single code cell (or split at the "# CELL n"
   markers into separate cells — both work) and press Run.
3. Follow the on-screen journey: Welcome -> Upload -> Explore -> Analyze ->
   Visualize -> Insights.

This single file is written to be 100% DYNAMIC: it never hard-codes a column
name. Every chart, stat, and insight is generated from whatever CSV/Excel file
you upload, so it will work on almost any tabular dataset — not just this one.
Comments are written for beginners: what each function does, why we use it,
and the key parameters, are explained inline.
================================================================================
"""

# ============================================================================
# CELL 1 — IMPORTS & GLOBAL SETUP
# ============================================================================
# numpy      -> fast numerical arrays & math
# pandas     -> tabular data (DataFrames) — loading, cleaning, aggregating
# matplotlib -> the classic, low-level Python plotting library
# seaborn    -> a statistical-plotting library built on top of matplotlib
# ipywidgets -> interactive HTML controls (dropdowns, buttons, sliders) inside Colab
# IPython.display -> lets us render raw HTML/CSS and control widget output
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import io
from datetime import datetime

warnings.filterwarnings("ignore")

try:
    import ipywidgets as widgets
    from IPython.display import display, HTML, clear_output, Markdown
    IN_NOTEBOOK = True
except ImportError:
    IN_NOTEBOOK = False

# Global plot styling — sets a clean, consistent "house style" for every chart
sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.labelsize"] = 11
plt.rcParams["figure.dpi"] = 100

# A small color palette reused across the custom HTML cards below
BRAND = {
    "primary": "#4F46E5",
    "primary_dark": "#3730A3",
    "accent": "#06B6D4",
    "bg": "#F8FAFC",
    "card": "#FFFFFF",
    "text": "#1E293B",
    "muted": "#64748B",
    "success": "#16A34A",
    "warning": "#D97706",
    "danger": "#DC2626",
}

# Global counters — used at the end to prove we actually generated 30+ charts
MPL_PLOT_COUNT = 0
SNS_PLOT_COUNT = 0

def count_mpl(n=1):
    """Bump the matplotlib plot counter. Called after every figure we draw."""
    global MPL_PLOT_COUNT
    MPL_PLOT_COUNT += n

def count_sns(n=1):
    """Bump the seaborn plot counter. Called after every figure we draw."""
    global SNS_PLOT_COUNT
    SNS_PLOT_COUNT += n


# ============================================================================
# CELL 2 — HTML/CSS COMPONENT HELPERS
# ============================================================================
# These small functions build reusable "widgets" of HTML — section headers,
# metric/KPI cards, and alert banners — so the notebook looks like a real
# web dashboard instead of a plain script. render() just wraps IPython's
# display(HTML(...)) so we can call it from anywhere below.

def render(html):
    if IN_NOTEBOOK:
        display(HTML(html))
    else:
        print("[HTML block suppressed outside Jupyter/Colab]")

def section_header(icon, title, subtitle=""):
    return f"""
    <div style="margin:28px 0 14px 0; padding:18px 24px; border-radius:14px;
                background:linear-gradient(120deg,{BRAND['primary']},{BRAND['accent']});
                color:white; box-shadow:0 4px 14px rgba(79,70,229,0.25);">
      <div style="font-size:22px; font-weight:700;">{icon}&nbsp; {title}</div>
      <div style="font-size:14px; opacity:0.9; margin-top:4px;">{subtitle}</div>
    </div>"""

def metric_card(label, value, icon="📊", color=None):
    color = color or BRAND["primary"]
    return f"""
    <div style="flex:1; min-width:160px; background:{BRAND['card']}; border-radius:14px;
                padding:16px 18px; margin:6px; box-shadow:0 2px 8px rgba(0,0,0,0.07);
                border-left:5px solid {color};">
      <div style="font-size:13px; color:{BRAND['muted']}; font-weight:600;">{icon} {label}</div>
      <div style="font-size:24px; font-weight:800; color:{BRAND['text']}; margin-top:4px;">{value}</div>
    </div>"""

def metric_row(cards_html):
    return f"""<div style="display:flex; flex-wrap:wrap; margin:6px 0 18px 0;">{''.join(cards_html)}</div>"""

def alert_box(message, kind="success"):
    colors = {"success": BRAND["success"], "warning": BRAND["warning"], "danger": BRAND["danger"]}
    icons = {"success": "✅", "warning": "⚠️", "danger": "⛔"}
    c = colors.get(kind, BRAND["primary"])
    return f"""
    <div style="background:{c}15; border:1px solid {c}; color:{c}; padding:12px 18px;
                border-radius:10px; font-weight:600; margin:10px 0;">
      {icons.get(kind,'ℹ️')} {message}
    </div>"""

def info_card(title, body):
    return f"""
    <div style="background:{BRAND['card']}; border-radius:12px; padding:16px 20px;
                box-shadow:0 2px 8px rgba(0,0,0,0.06); margin:8px 0;">
      <div style="font-weight:700; color:{BRAND['primary_dark']}; margin-bottom:6px;">{title}</div>
      <div style="color:{BRAND['text']}; font-size:14px; line-height:1.5;">{body}</div>
    </div>"""


# ============================================================================
# CELL 3 — WELCOME / LANDING SCREEN
# ============================================================================
landing_html = f"""
<div style="font-family:'Segoe UI',Roboto,sans-serif; background:{BRAND['bg']};
            padding:36px; border-radius:20px; text-align:center;
            box-shadow:0 6px 24px rgba(0,0,0,0.08);">
  <div style="font-size:40px;">📊✨</div>
  <div style="font-size:30px; font-weight:800; color:{BRAND['primary_dark']}; margin-top:6px;">
      Welcome to Data Analytics Studio
  </div>
  <div style="font-size:15px; color:{BRAND['muted']}; max-width:640px; margin:12px auto 0 auto;">
      A beginner-friendly, fully interactive data analysis workspace. Upload any CSV or Excel
      file below and this dashboard will automatically explore, clean, analyze, and visualize
      your data — with NumPy, Pandas, Matplotlib, Seaborn, and live statistics — no coding
      required from you beyond running the cells in order.
  </div>
  <div style="margin-top:22px; display:flex; justify-content:center; gap:14px; flex-wrap:wrap;">
      {info_card("1️⃣ Upload", "Bring your own dataset")}
      {info_card("2️⃣ Explore", "Automatic overview & quality checks")}
      {info_card("3️⃣ Clean", "Handle missing data & duplicates")}
      {info_card("4️⃣ Analyze", "NumPy, Pandas & statistics")}
      {info_card("5️⃣ Visualize", "30+ Matplotlib & 30+ Seaborn charts")}
      {info_card("6️⃣ Insights", "Auto-generated key findings")}
  </div>
  <div style="margin-top:26px; padding:14px; background:{BRAND['primary']}12; border-radius:12px;
              font-weight:700; color:{BRAND['primary_dark']};">
      ⬆️ Upload Your Dataset to Begin
  </div>
</div>
"""
render(landing_html)


# ============================================================================
# CELL 4 — UPLOAD WIDGET
# ============================================================================
# On Colab, google.colab.files.upload() opens a native "choose file" dialog
# and returns a dict of {filename: raw_bytes}. We wrap it in a try/except so
# this same script also runs gracefully in plain Jupyter (falls back to a
# local file path you can edit).
DATASET_DF = None
DATASET_NAME = None

def _read_any(name, raw_bytes):
    """Detect CSV vs Excel from the filename and read it into a DataFrame."""
    buf = io.BytesIO(raw_bytes)
    if name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(buf)
    # default: try CSV, fall back to auto-delimiter sniffing
    try:
        return pd.read_csv(buf)
    except Exception:
        buf.seek(0)
        return pd.read_csv(buf, sep=None, engine="python")

def upload_dataset():
    global DATASET_DF, DATASET_NAME
    try:
        from google.colab import files  # only exists inside Google Colab
        render(alert_box("Choose a CSV or Excel file from the dialog that opens below.", "warning"))
        uploaded = files.upload()
        for name, raw in uploaded.items():
            DATASET_DF = _read_any(name, raw)
            DATASET_NAME = name
            break
    except ImportError:
        # Not running on Colab — edit this path to point at a local file.
        local_path = "Electric_Vehicle_Population_Data.csv"
        DATASET_DF = pd.read_csv(local_path)
        DATASET_NAME = local_path

    if DATASET_DF is not None:
        render(alert_box(
            f"Dataset uploaded successfully — <b>{DATASET_NAME}</b> "
            f"({DATASET_DF.shape[0]:,} rows × {DATASET_DF.shape[1]} columns). Let's explore your data!",
            "success"))
    return DATASET_DF

# Run the upload step.
df = upload_dataset()


# ============================================================================
# CELL 5 — AUTOMATIC COLUMN-TYPE DETECTION (fully dynamic, no hard-coded names)
# ============================================================================
def detect_column_types(data):
    """
    Classifies every column into one of: numeric, categorical, datetime, or
    high-cardinality-text (e.g. IDs, free text) — purely from dtype + the
    number of unique values relative to row count. Nothing here is tied to
    any specific dataset's column names.
    """
    numeric_cols, categorical_cols, datetime_cols, id_like_cols = [], [], [], []
    n = len(data)
    for col in data.columns:
        s = data[col]
        if pd.api.types.is_numeric_dtype(s):
            numeric_cols.append(col)
        elif pd.api.types.is_datetime64_any_dtype(s):
            datetime_cols.append(col)
        else:
            # try to parse as a date (covers date-like strings)
            parsed = pd.to_datetime(s, errors="coerce")
            if parsed.notna().mean() > 0.9 and s.nunique() > 5:
                datetime_cols.append(col)
            else:
                nunique = s.nunique(dropna=True)
                if n > 0 and nunique / n > 0.9 and nunique > 50:
                    id_like_cols.append(col)   # looks like a unique identifier / free text
                else:
                    categorical_cols.append(col)
    return numeric_cols, categorical_cols, datetime_cols, id_like_cols

numeric_cols, categorical_cols, datetime_cols, id_like_cols = detect_column_types(df)

render(section_header("🔍", "Dataset Overview", "Automatic structure detection"))
render(metric_row([
    metric_card("Rows", f"{df.shape[0]:,}", "🧾"),
    metric_card("Columns", df.shape[1], "📐"),
    metric_card("Numeric cols", len(numeric_cols), "🔢", BRAND["accent"]),
    metric_card("Categorical cols", len(categorical_cols), "🏷️", BRAND["warning"]),
    metric_card("Datetime cols", len(datetime_cols), "📅", BRAND["success"]),
    metric_card("Missing values", f"{df.isna().sum().sum():,}", "❓", BRAND["danger"]),
    metric_card("Duplicate rows", f"{df.duplicated().sum():,}", "📎", BRAND["danger"]),
    metric_card("Memory usage", f"{df.memory_usage(deep=True).sum()/1024**2:.2f} MB", "💾"),
]))

# df.info() / df.dtypes / df.head() / df.tail() — classic Pandas inspection
print("First 5 rows — df.head():")
display(df.head()) if IN_NOTEBOOK else print(df.head())
print("\nLast 5 rows — df.tail():")
display(df.tail()) if IN_NOTEBOOK else print(df.tail())
print("\nColumn info — df.info():")
df.info()
print("\nData types — df.dtypes:")
print(df.dtypes)
print("\nDescriptive statistics — df.describe(include='all').T:")
display(df.describe(include="all").T) if IN_NOTEBOOK else print(df.describe(include="all").T)

# Cardinality (how many unique values per column) — helps spot IDs vs categories
cardinality = df.nunique().sort_values(ascending=False)
print("\nCardinality (unique values per column):")
display(cardinality.to_frame("unique_values")) if IN_NOTEBOOK else print(cardinality)


# ============================================================================
# CELL 6 — DATA CLEANING DASHBOARD
# ============================================================================
render(section_header("🧹", "Data Cleaning Dashboard", "Before / after snapshot"))

before_shape = df.shape
before_missing = int(df.isna().sum().sum())
before_dupes = int(df.duplicated().sum())

df_clean = df.copy()

# 1) Remove exact duplicate rows
dupes_removed = df_clean.duplicated().sum()
df_clean = df_clean.drop_duplicates()

# 2) Datatype correction — parse any column we identified as a date
for col in datetime_cols:
    df_clean[col] = pd.to_datetime(df_clean[col], errors="coerce")

# 3) Strip whitespace / normalize casing on text (categorical) columns —
#    fixes inconsistent categories like " Yes" vs "yes" vs "YES"
for col in categorical_cols:
    if df_clean[col].dtype == object:
        df_clean[col] = df_clean[col].astype(str).str.strip()
        df_clean.loc[df_clean[col].isin(["nan", "None", ""]), col] = np.nan

# 4) Missing-value handling:
#    numeric  -> fill with the column median (robust to outliers)
#    category -> fill with the column mode (most frequent value)
missing_report = {}
for col in numeric_cols:
    n_missing = df_clean[col].isna().sum()
    if n_missing > 0:
        median_val = df_clean[col].median()
        df_clean[col] = df_clean[col].fillna(median_val)
        missing_report[col] = f"{n_missing} filled with median ({median_val:.2f})"

for col in categorical_cols:
    n_missing = df_clean[col].isna().sum()
    if n_missing > 0 and df_clean[col].notna().any():
        mode_val = df_clean[col].mode(dropna=True)
        mode_val = mode_val.iloc[0] if len(mode_val) else "Unknown"
        df_clean[col] = df_clean[col].fillna(mode_val)
        missing_report[col] = f"{n_missing} filled with mode ('{mode_val}')"

# 5) Outlier detection using the IQR method (Interquartile Range) — flags
#    values below Q1 - 1.5*IQR or above Q3 + 1.5*IQR as potential outliers.
outlier_report = {}
for col in numeric_cols:
    q1, q3 = df_clean[col].quantile(0.25), df_clean[col].quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    n_out = ((df_clean[col] < lower) | (df_clean[col] > upper)).sum()
    if n_out > 0:
        outlier_report[col] = n_out

after_shape = df_clean.shape
after_missing = int(df_clean.isna().sum().sum())

render(metric_row([
    metric_card("Rows before → after", f"{before_shape[0]:,} → {after_shape[0]:,}", "🧾"),
    metric_card("Duplicates removed", f"{dupes_removed:,}", "📎", BRAND["danger"]),
    metric_card("Missing before → after", f"{before_missing:,} → {after_missing:,}", "❓", BRAND["warning"]),
    metric_card("Columns w/ outliers", len(outlier_report), "📈", BRAND["accent"]),
]))

if missing_report:
    render(info_card("Missing-value handling", "<br>".join(f"<b>{k}</b>: {v}" for k, v in list(missing_report.items())[:15])))
if outlier_report:
    render(info_card("Outlier counts (IQR method)", "<br>".join(f"<b>{k}</b>: {v} potential outliers" for k, v in list(outlier_report.items())[:15])))

# Simple feature engineering example (only if we found a real datetime column)
for col in datetime_cols:
    df_clean[f"{col}_year"] = df_clean[col].dt.year
    df_clean[f"{col}_month"] = df_clean[col].dt.month

render(alert_box("Cleaning complete — dataset is ready for analysis.", "success"))


# ============================================================================
# CELL 7 — NUMPY ANALYSIS
# ============================================================================
# We convert the numeric portion of the cleaned DataFrame into a NumPy array
# to demonstrate core array operations: indexing, slicing, vectorized math,
# aggregation, reshaping, broadcasting, and conditional logic.
render(section_header("🔢", "NumPy Analysis", "Array operations on the numeric columns"))

if numeric_cols:
    num_array = df_clean[numeric_cols].to_numpy(dtype=float)   # DataFrame -> ndarray
    print("Array shape (rows, columns):", num_array.shape)
    print("First 3 rows (slicing num_array[:3]):\n", num_array[:3])
    print("First column via indexing num_array[:, 0]:\n", num_array[:5, 0])

    # Vectorized statistics — computed across the whole array without loops
    col_means = np.mean(num_array, axis=0)
    col_stds = np.std(num_array, axis=0)
    col_mins = np.min(num_array, axis=0)
    col_maxs = np.max(num_array, axis=0)
    col_sums = np.sum(num_array, axis=0)
    col_medians = np.median(num_array, axis=0)

    numpy_summary = pd.DataFrame({
        "column": numeric_cols, "mean": col_means, "std": col_stds,
        "min": col_mins, "max": col_maxs, "sum": col_sums, "median": col_medians,
    })
    display(numpy_summary) if IN_NOTEBOOK else print(numpy_summary)

    # Broadcasting: standardize (z-score) every column at once — (value - mean) / std
    stds_safe = np.where(col_stds == 0, 1, col_stds)
    z_scores = (num_array - col_means) / stds_safe
    print("\nBroadcasting demo — z-score of first row:", np.round(z_scores[0], 2))

    # Conditional operations with np.where — flag values above the column mean
    above_mean_flags = np.where(num_array > col_means, 1, 0)
    print("Share of values above their column mean:",
          np.round(above_mean_flags.mean(axis=0), 2))

    # Reshaping demo
    flat = num_array[:, 0][:100]
    reshaped = flat.reshape(-1, 10) if len(flat) >= 10 else flat
    print("\nReshape demo — first numeric column reshaped to (-1, 10):", reshaped.shape)

    # Correlation matrix via NumPy
    corr_matrix = np.corrcoef(num_array, rowvar=False)
    print("\nNumPy correlation matrix shape:", corr_matrix.shape)

    # Random sampling for a quick bootstrap-style demo (uses the real data)
    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(num_array), size=min(500, len(num_array)), replace=False)
    bootstrap_sample = num_array[sample_idx]
    print("Random sample (bootstrap) mean vs full-array mean, col 0:",
          round(float(bootstrap_sample[:, 0].mean()), 2), "vs", round(float(col_means[0]), 2))
else:
    render(alert_box("No numeric columns detected — NumPy numerical demo skipped.", "warning"))


# ============================================================================
# CELL 8 — PANDAS ANALYSIS
# ============================================================================
render(section_header("🐼", "Pandas Analysis", "Filtering, grouping, reshaping"))

print("Shape:", df_clean.shape, "| Columns:", list(df_clean.columns))

# loc / iloc
print("\niloc[0:3] — first 3 rows by position:")
display(df_clean.iloc[0:3]) if IN_NOTEBOOK else print(df_clean.iloc[0:3])

# value_counts / unique / nunique on the first categorical column (if any)
if categorical_cols:
    cat0 = categorical_cols[0]
    print(f"\nvalue_counts() for '{cat0}':")
    print(df_clean[cat0].value_counts().head(10))
    print(f"unique values in '{cat0}':", df_clean[cat0].nunique())

# apply / map / lambda demo on a numeric column
if numeric_cols:
    num0 = numeric_cols[0]
    df_clean[f"{num0}_scaled"] = df_clean[num0].apply(lambda x: (x - df_clean[num0].min()) /
                                                        (df_clean[num0].max() - df_clean[num0].min() + 1e-9))
    print(f"\napply()/lambda demo — min-max scaled version of '{num0}' created.")

# groupby + aggregation
if categorical_cols and numeric_cols:
    grp = df_clean.groupby(categorical_cols[0])[numeric_cols[0]].agg(["count", "mean", "median", "std"]).sort_values("count", ascending=False)
    print(f"\ngroupby('{categorical_cols[0]}')['{numeric_cols[0]}'].agg(...):")
    display(grp.head(10)) if IN_NOTEBOOK else print(grp.head(10))

    # transform + rank
    df_clean["_group_mean"] = df_clean.groupby(categorical_cols[0])[numeric_cols[0]].transform("mean")
    df_clean["_rank_in_group"] = df_clean.groupby(categorical_cols[0])[numeric_cols[0]].rank(ascending=False)

# sort_values, query, conditional filtering
if numeric_cols:
    sorted_df = df_clean.sort_values(numeric_cols[0], ascending=False)
    print(f"\nTop 5 rows sorted by '{numeric_cols[0]}':")
    display(sorted_df.head()) if IN_NOTEBOOK else print(sorted_df.head())
    median0 = df_clean[numeric_cols[0]].median()
    filtered = df_clean[df_clean[numeric_cols[0]] > median0]
    print(f"query()/boolean filter — rows above median of '{numeric_cols[0]}': {len(filtered):,}")

# pivot_table / crosstab (only when we have 2 categorical + 1 numeric column)
if len(categorical_cols) >= 2 and numeric_cols:
    try:
        pt = pd.pivot_table(df_clean, index=categorical_cols[0], columns=categorical_cols[1],
                             values=numeric_cols[0], aggfunc="mean")
        print("\npivot_table() preview:")
        display(pt.iloc[:5, :5]) if IN_NOTEBOOK else print(pt.iloc[:5, :5])
        ct = pd.crosstab(df_clean[categorical_cols[0]], df_clean[categorical_cols[1]])
        print("\ncrosstab() preview:")
        display(ct.iloc[:5, :5]) if IN_NOTEBOOK else print(ct.iloc[:5, :5])
    except Exception as e:
        print("Pivot/crosstab skipped:", e)

# melt demo
if numeric_cols and categorical_cols:
    melted = df_clean[[categorical_cols[0]] + numeric_cols[:2]].melt(id_vars=categorical_cols[0])
    print("\nmelt() preview (wide -> long):")
    display(melted.head()) if IN_NOTEBOOK else print(melted.head())

# rolling / expanding / cumulative — only meaningful if we have a datetime column
if datetime_cols and numeric_cols:
    ts = df_clean.sort_values(datetime_cols[0])[[datetime_cols[0], numeric_cols[0]]].dropna()
    if len(ts) > 5:
        ts["rolling_mean_5"] = ts[numeric_cols[0]].rolling(5).mean()
        ts["expanding_mean"] = ts[numeric_cols[0]].expanding().mean()
        ts["cumulative_sum"] = ts[numeric_cols[0]].cumsum()
        print("\nRolling / expanding / cumulative demo:")
        display(ts.head(10)) if IN_NOTEBOOK else print(ts.head(10))
else:
    print("\n(No usable datetime column found — rolling/expanding/resample demo skipped.)")

# concat demo — split the frame in half and stitch it back together
half = len(df_clean) // 2
concat_demo = pd.concat([df_clean.iloc[:half], df_clean.iloc[half:]], axis=0)
print("\nconcat() demo — recombined shape:", concat_demo.shape)


# ============================================================================
# CELL 9 — STATISTICAL ANALYSIS DASHBOARD
# ============================================================================
from scipy import stats as scipy_stats

render(section_header("📐", "Statistics Dashboard", "Descriptive & inferential statistics"))

stat_rows = []
for col in numeric_cols:
    s = df_clean[col].dropna()
    if len(s) < 2:
        continue
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    mean_ = s.mean()
    std_ = s.std()
    stat_rows.append({
        "column": col, "count": s.count(), "mean": round(mean_, 2), "median": s.median(),
        "mode": s.mode().iloc[0] if not s.mode().empty else np.nan,
        "min": s.min(), "max": s.max(), "range": s.max() - s.min(),
        "variance": round(s.var(), 2), "std": round(std_, 2),
        "Q1": q1, "Q3": q3, "IQR": round(iqr, 2),
        "coeff_of_variation": round(std_ / mean_, 3) if mean_ else np.nan,
        "skewness": round(s.skew(), 3), "kurtosis": round(s.kurt(), 3),
    })
stats_table = pd.DataFrame(stat_rows)
display(stats_table) if IN_NOTEBOOK else print(stats_table)

# Correlation & covariance matrices
if len(numeric_cols) >= 2:
    print("\nCorrelation matrix (Pearson):")
    corr_df = df_clean[numeric_cols].corr()
    display(corr_df) if IN_NOTEBOOK else print(corr_df)
    print("\nCovariance matrix:")
    cov_df = df_clean[numeric_cols].cov()
    display(cov_df) if IN_NOTEBOOK else print(cov_df)

# Z-score outlier analysis
for col in numeric_cols[:5]:
    s = df_clean[col].dropna()
    if s.std() > 0:
        z = (s - s.mean()) / s.std()
        n_out = (z.abs() > 3).sum()
        print(f"Z-score outliers (|z|>3) in '{col}': {n_out}")

# Normality test (Shapiro on a sample, since it's sensitive to large n)
for col in numeric_cols[:3]:
    s = df_clean[col].dropna()
    sample = s.sample(min(500, len(s)), random_state=42) if len(s) > 500 else s
    if len(sample) >= 3:
        stat, p = scipy_stats.shapiro(sample)
        verdict = "looks normally distributed" if p > 0.05 else "NOT normally distributed"
        print(f"Shapiro-Wilk normality test on '{col}': p={p:.4f} -> {verdict}")

# t-test: compare the first numeric column across the two most common groups
# of the first categorical column (only run if exactly a fair comparison is possible)
if categorical_cols and numeric_cols:
    top2 = df_clean[categorical_cols[0]].value_counts().head(2).index.tolist()
    if len(top2) == 2:
        g1 = df_clean[df_clean[categorical_cols[0]] == top2[0]][numeric_cols[0]].dropna()
        g2 = df_clean[df_clean[categorical_cols[0]] == top2[1]][numeric_cols[0]].dropna()
        if len(g1) > 1 and len(g2) > 1:
            t_stat, p_val = scipy_stats.ttest_ind(g1, g2, equal_var=False)
            print(f"\nIndependent t-test: '{numeric_cols[0]}' for '{top2[0]}' vs '{top2[1]}' "
                  f"-> t={t_stat:.3f}, p={p_val:.4f} "
                  f"({'significant difference' if p_val < 0.05 else 'no significant difference'} at alpha=0.05)")

# Chi-square test of independence between the first two categorical columns
if len(categorical_cols) >= 2:
    try:
        contingency = pd.crosstab(df_clean[categorical_cols[0]], df_clean[categorical_cols[1]])
        chi2, p, dof, _ = scipy_stats.chi2_contingency(contingency)
        print(f"\nChi-square test between '{categorical_cols[0]}' and '{categorical_cols[1]}': "
              f"chi2={chi2:.2f}, p={p:.4f} "
              f"({'significant association' if p < 0.05 else 'no significant association'} at alpha=0.05)")
    except Exception as e:
        print("Chi-square test skipped:", e)

# One-way ANOVA: numeric column across all groups of a categorical column
if categorical_cols and numeric_cols:
    groups = [g.dropna().values for _, g in df_clean.groupby(categorical_cols[0])[numeric_cols[0]]
              if g.dropna().shape[0] > 1]
    if 2 <= len(groups) <= 20:
        f_stat, p_val = scipy_stats.f_oneway(*groups)
        print(f"\nOne-way ANOVA: '{numeric_cols[0]}' across '{categorical_cols[0]}' groups "
              f"-> F={f_stat:.3f}, p={p_val:.4f} "
              f"({'significant difference among groups' if p_val < 0.05 else 'no significant difference'})")


# ============================================================================
# CELL 10 — MATPLOTLIB VISUALIZATION DASHBOARD (30+ charts)
# ============================================================================
render(section_header("📈", "Matplotlib Visualizations", "Distribution • Categorical • Relationship • Correlation"))

MAX_NUM = numeric_cols[:6]        # cap how many columns we loop over, to keep runtime sane
MAX_CAT = categorical_cols[:6]

# --- Distribution analysis: histogram + boxplot for each numeric column -----
for col in MAX_NUM:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].hist(df_clean[col].dropna(), bins=30, color=BRAND["primary"], edgecolor="white")
    axes[0].set_title(f"Histogram of {col}")
    axes[0].set_xlabel(col); axes[0].set_ylabel("Frequency")
    axes[1].boxplot(df_clean[col].dropna(), vert=True, patch_artist=True,
                     boxprops=dict(facecolor=BRAND["accent"]))
    axes[1].set_title(f"Boxplot of {col}")
    plt.tight_layout()
    plt.savefig(f"mpl_dist_{col[:10]}.png", dpi=100)   # saving figures, as requested
    plt.show()
    count_mpl(2)

# --- Categorical analysis: bar chart of top categories for each cat column --
for col in MAX_CAT:
    vc = df_clean[col].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(vc.index.astype(str), vc.values, color=BRAND["primary"])
    ax.set_title(f"Top categories — {col}")
    ax.set_xlabel(col); ax.set_ylabel("Count")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout(); plt.show()
    count_mpl()

    # horizontal bar version
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(vc.index.astype(str), vc.values, color=BRAND["accent"])
    ax.set_title(f"Top categories (horizontal) — {col}")
    plt.tight_layout(); plt.show()
    count_mpl()

    # pie chart (only if a reasonable number of slices)
    if vc.shape[0] <= 8:
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.pie(vc.values, labels=vc.index.astype(str), autopct="%1.1f%%", startangle=90)
        ax.set_title(f"Share of {col}")
        plt.tight_layout(); plt.show()
        count_mpl()

# --- Relationship analysis: scatter plots between numeric pairs -------------
from itertools import combinations
pairs = list(combinations(MAX_NUM, 2))[:6]
for x_col, y_col in pairs:
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(df_clean[x_col], df_clean[y_col], alpha=0.4, s=12, c=BRAND["primary"])
    ax.set_title(f"{y_col} vs {x_col}")
    ax.set_xlabel(x_col); ax.set_ylabel(y_col)
    plt.tight_layout(); plt.show()
    count_mpl()

# --- Multivariate: scatter colored by a categorical column ------------------
if MAX_NUM and len(MAX_NUM) >= 2 and MAX_CAT:
    fig, ax = plt.subplots(figsize=(7, 5))
    cats = df_clean[MAX_CAT[0]].astype(str)
    top_groups = cats.value_counts().head(6).index
    for grp in top_groups:
        mask = cats == grp
        ax.scatter(df_clean.loc[mask, MAX_NUM[0]], df_clean.loc[mask, MAX_NUM[1]],
                   alpha=0.5, s=12, label=str(grp))
    ax.set_title(f"{MAX_NUM[1]} vs {MAX_NUM[0]} by {MAX_CAT[0]}")
    ax.set_xlabel(MAX_NUM[0]); ax.set_ylabel(MAX_NUM[1])
    ax.legend(fontsize=8, loc="best")
    plt.tight_layout(); plt.show()
    count_mpl()

# --- Correlation heatmap (matplotlib imshow) ---------------------------------
if len(MAX_NUM) >= 2:
    corr = df_clean[MAX_NUM].corr()
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(MAX_NUM))); ax.set_xticklabels(MAX_NUM, rotation=45, ha="right")
    ax.set_yticks(range(len(MAX_NUM))); ax.set_yticklabels(MAX_NUM)
    for i in range(len(MAX_NUM)):
        for j in range(len(MAX_NUM)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
    ax.set_title("Correlation Heatmap")
    fig.colorbar(im, ax=ax, shrink=0.8)
    plt.tight_layout(); plt.show()
    count_mpl()

# --- Line / area / step / stem plots on a sorted numeric series -------------
if MAX_NUM:
    series = df_clean[MAX_NUM[0]].dropna().sort_values().reset_index(drop=True)
    sample = series.iloc[::max(1, len(series)//200)]  # thin out for readability

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(sample.index, sample.values, color=BRAND["primary"])
    ax.set_title(f"Sorted line plot — {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_mpl()

    if len(MAX_NUM) >= 2:
        fig, ax = plt.subplots(figsize=(8, 4))
        s2 = df_clean[MAX_NUM[1]].dropna().sort_values().reset_index(drop=True)
        s2 = s2.iloc[::max(1, len(s2)//200)]
        ax.plot(sample.index, sample.values, label=MAX_NUM[0])
        ax.plot(s2.index, s2.values, label=MAX_NUM[1])
        ax.legend(); ax.set_title("Multiple line plot")
        plt.tight_layout(); plt.show(); count_mpl()

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(sample.index, sample.values, color=BRAND["accent"], alpha=0.5)
    ax.set_title(f"Area (filled) plot — {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_mpl()

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.step(sample.index[:60], sample.values[:60], color=BRAND["primary_dark"])
    ax.set_title(f"Step plot — {MAX_NUM[0]} (first 60 sorted pts)")
    plt.tight_layout(); plt.show(); count_mpl()

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.stem(sample.index[:40], sample.values[:40])
    ax.set_title(f"Stem plot — {MAX_NUM[0]} (first 40 sorted pts)")
    plt.tight_layout(); plt.show(); count_mpl()

    # error-bar plot: mean +/- std per group of first categorical column
    if MAX_CAT:
        grp_stats = df_clean.groupby(MAX_CAT[0])[MAX_NUM[0]].agg(["mean", "std"]).head(10)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.errorbar(grp_stats.index.astype(str), grp_stats["mean"], yerr=grp_stats["std"].fillna(0),
                    fmt="o", capsize=4, color=BRAND["primary"])
        ax.set_title(f"Mean ± Std of {MAX_NUM[0]} by {MAX_CAT[0]}")
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_mpl()

# --- Grouped & stacked bar charts (needs 2 categorical or agg by group) -----
if MAX_CAT and MAX_NUM:
    top_cats = df_clean[MAX_CAT[0]].value_counts().head(6).index
    sub = df_clean[df_clean[MAX_CAT[0]].isin(top_cats)]
    agg = sub.groupby(MAX_CAT[0])[MAX_NUM[0]].agg(["mean"])
    if len(MAX_NUM) >= 2:
        agg["b"] = sub.groupby(MAX_CAT[0])[MAX_NUM[1]].mean()
        x = np.arange(len(agg)); width = 0.35
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(x - width/2, agg["mean"], width, label=MAX_NUM[0], color=BRAND["primary"])
        ax.bar(x + width/2, agg["b"], width, label=MAX_NUM[1], color=BRAND["accent"])
        ax.set_xticks(x); ax.set_xticklabels(agg.index.astype(str), rotation=45, ha="right")
        ax.set_title("Grouped bar chart"); ax.legend()
        plt.tight_layout(); plt.show(); count_mpl()

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(agg.index.astype(str), agg["mean"], label=MAX_NUM[0], color=BRAND["primary"])
        ax.bar(agg.index.astype(str), agg["b"], bottom=agg["mean"], label=MAX_NUM[1], color=BRAND["accent"])
        ax.set_title("Stacked bar chart"); ax.legend()
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_mpl()

# --- Multiple histograms overlay (distribution comparison) ------------------
if len(MAX_NUM) >= 2:
    fig, ax = plt.subplots(figsize=(8, 4))
    for col in MAX_NUM[:3]:
        ax.hist(df_clean[col].dropna(), bins=30, alpha=0.5, label=col)
    ax.legend(); ax.set_title("Overlaid histograms")
    plt.tight_layout(); plt.show(); count_mpl()

# --- Hexbin + contour (density / 2D relationship) ---------------------------
if len(MAX_NUM) >= 2:
    x, y = df_clean[MAX_NUM[0]].dropna(), df_clean[MAX_NUM[1]].dropna()
    n = min(len(x), len(y))
    fig, ax = plt.subplots(figsize=(6, 5))
    hb = ax.hexbin(x.iloc[:n], y.iloc[:n], gridsize=30, cmap="viridis")
    fig.colorbar(hb, ax=ax); ax.set_title(f"Hexbin — {MAX_NUM[0]} vs {MAX_NUM[1]}")
    plt.tight_layout(); plt.show(); count_mpl()

    try:
        xi = np.linspace(x.min(), x.max(), 40)
        yi = np.linspace(y.min(), y.max(), 40)
        H, xedges, yedges = np.histogram2d(x.iloc[:n], y.iloc[:n], bins=40)
        fig, ax = plt.subplots(figsize=(6, 5))
        cs = ax.contourf(H.T, extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]], cmap="viridis")
        fig.colorbar(cs, ax=ax); ax.set_title(f"Contour density — {MAX_NUM[0]} vs {MAX_NUM[1]}")
        plt.tight_layout(); plt.show(); count_mpl()
    except Exception as e:
        print("Contour plot skipped:", e)

# --- Figure/Axes/subplots API demo: a 2x2 dashboard-style composite ---------
if len(MAX_NUM) >= 1:
    fig = plt.figure(figsize=(10, 8))
    ax1 = fig.add_subplot(2, 2, 1); ax1.hist(df_clean[MAX_NUM[0]].dropna(), bins=25, color=BRAND["primary"])
    ax1.set_title("Panel A — Histogram")
    ax2 = fig.add_subplot(2, 2, 2)
    if MAX_CAT:
        vc = df_clean[MAX_CAT[0]].value_counts().head(6)
        ax2.bar(vc.index.astype(str), vc.values, color=BRAND["accent"]); ax2.tick_params(axis="x", rotation=45)
    ax2.set_title("Panel B — Bar chart")
    ax3 = fig.add_subplot(2, 2, 3)
    if len(MAX_NUM) >= 2:
        ax3.scatter(df_clean[MAX_NUM[0]], df_clean[MAX_NUM[1]], alpha=0.3, s=8, color=BRAND["primary_dark"])
    ax3.set_title("Panel C — Scatter")
    ax4 = fig.add_subplot(2, 2, 4); ax4.boxplot(df_clean[MAX_NUM[0]].dropna())
    ax4.set_title("Panel D — Boxplot")
    fig.suptitle("Composite Dashboard (Figure / add_subplot demo)", fontweight="bold")
    plt.tight_layout(); plt.show(); count_mpl()

render(alert_box(f"Matplotlib charts generated so far: {MPL_PLOT_COUNT}", "success"))


# ============================================================================
# CELL 11 — SEABORN VISUALIZATION DASHBOARD (30+ charts)
# ============================================================================
render(section_header("🎨", "Seaborn Visualizations", "Advanced statistical plots"))

# --- Distribution analysis ----------------------------------------------
for col in MAX_NUM:
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(df_clean[col].dropna(), kde=True, color=BRAND["primary"], ax=ax)
    ax.set_title(f"histplot + KDE — {col}")
    plt.tight_layout(); plt.show(); count_sns()

    fig, ax = plt.subplots(figsize=(7, 4))
    sns.kdeplot(df_clean[col].dropna(), fill=True, color=BRAND["accent"], ax=ax)
    ax.set_title(f"kdeplot — {col}")
    plt.tight_layout(); plt.show(); count_sns()

    fig, ax = plt.subplots(figsize=(7, 4))
    sns.ecdfplot(df_clean[col].dropna(), ax=ax)
    ax.set_title(f"ecdfplot — {col}")
    plt.tight_layout(); plt.show(); count_sns()

# rugplot on the first numeric column
if MAX_NUM:
    fig, ax = plt.subplots(figsize=(7, 2.5))
    sns.rugplot(df_clean[MAX_NUM[0]].dropna().sample(min(500, len(df_clean))), ax=ax, color=BRAND["primary_dark"])
    ax.set_title(f"rugplot — {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_sns()

# --- Categorical analysis -------------------------------------------------
for col in MAX_CAT:
    top = df_clean[col].value_counts().head(8).index
    sub = df_clean[df_clean[col].isin(top)]

    fig, ax = plt.subplots(figsize=(8, 4))
    sns.countplot(data=sub, x=col, order=top, palette="viridis", ax=ax)
    ax.set_title(f"countplot — {col}"); ax.tick_params(axis="x", rotation=45)
    plt.tight_layout(); plt.show(); count_sns()

    if MAX_NUM:
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.barplot(data=sub, x=col, y=MAX_NUM[0], order=top, palette="mako", ax=ax, errorbar="sd")
        ax.set_title(f"barplot — {MAX_NUM[0]} by {col}"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.boxplot(data=sub, x=col, y=MAX_NUM[0], order=top, palette="crest", ax=ax)
        ax.set_title(f"boxplot — {MAX_NUM[0]} by {col}"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.violinplot(data=sub, x=col, y=MAX_NUM[0], order=top, palette="flare", ax=ax)
        ax.set_title(f"violinplot — {MAX_NUM[0]} by {col}"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.boxenplot(data=sub, x=col, y=MAX_NUM[0], order=top, palette="magma", ax=ax)
        ax.set_title(f"boxenplot — {MAX_NUM[0]} by {col}"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.pointplot(data=sub, x=col, y=MAX_NUM[0], order=top, color=BRAND["primary"], ax=ax)
        ax.set_title(f"pointplot — {MAX_NUM[0]} by {col}"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        # strip/swarm on a sample (swarm is slow on big data)
        sample_sub = sub.sample(min(400, len(sub)), random_state=1)
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.stripplot(data=sample_sub, x=col, y=MAX_NUM[0], order=top, alpha=0.5, ax=ax)
        ax.set_title(f"stripplot — {MAX_NUM[0]} by {col} (sample)"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.swarmplot(data=sample_sub.sample(min(150, len(sample_sub))), x=col, y=MAX_NUM[0], order=top, ax=ax, size=3)
        ax.set_title(f"swarmplot — {MAX_NUM[0]} by {col} (small sample)"); ax.tick_params(axis="x", rotation=45)
        plt.tight_layout(); plt.show(); count_sns()

# --- Relational plots ------------------------------------------------------
if len(MAX_NUM) >= 2:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.scatterplot(data=df_clean.sample(min(2000, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1],
                     hue=MAX_CAT[0] if MAX_CAT else None, alpha=0.5, ax=ax)
    ax.set_title(f"scatterplot — {MAX_NUM[1]} vs {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_sns()

    sample_line = df_clean[MAX_NUM[:2]].dropna().sort_values(MAX_NUM[0]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.lineplot(x=sample_line.index[:300], y=sample_line[MAX_NUM[1]][:300], ax=ax, color=BRAND["primary"])
    ax.set_title(f"lineplot — {MAX_NUM[1]} (sorted by {MAX_NUM[0]})")
    plt.tight_layout(); plt.show(); count_sns()

    sns.relplot(data=df_clean.sample(min(1500, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1],
                hue=MAX_CAT[0] if MAX_CAT else None, kind="scatter", height=4)
    plt.suptitle(f"relplot — {MAX_NUM[1]} vs {MAX_NUM[0]}", y=1.03)
    plt.show(); count_sns()

    # regression plots
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.regplot(data=df_clean.sample(min(1500, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1],
                scatter_kws={"alpha": 0.3, "s": 10}, line_kws={"color": BRAND["danger"]}, ax=ax)
    ax.set_title(f"regplot — {MAX_NUM[1]} vs {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_sns()

    sns.lmplot(data=df_clean.sample(min(1500, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1], height=4,
               scatter_kws={"alpha": 0.3, "s": 10})
    plt.suptitle(f"lmplot — {MAX_NUM[1]} vs {MAX_NUM[0]}", y=1.03)
    plt.show(); count_sns()

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.residplot(data=df_clean.sample(min(1500, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1],
                  scatter_kws={"alpha": 0.3, "s": 10}, ax=ax)
    ax.set_title(f"residplot — {MAX_NUM[1]} vs {MAX_NUM[0]}")
    plt.tight_layout(); plt.show(); count_sns()

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.jointplot(data=df_clean.sample(min(1500, len(df_clean))), x=MAX_NUM[0], y=MAX_NUM[1], kind="hex")
    plt.show(); count_sns()

# --- Correlation & multivariate --------------------------------------------
if len(MAX_NUM) >= 2:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.heatmap(df_clean[MAX_NUM].corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Correlation heatmap (seaborn)")
    plt.tight_layout(); plt.show(); count_sns()

    try:
        cg = sns.clustermap(df_clean[MAX_NUM].corr(), annot=True, fmt=".2f", cmap="vlag", figsize=(7, 7))
        plt.show(); count_sns()
    except Exception as e:
        print("clustermap skipped:", e)

    pair_cols = MAX_NUM[:4]
    pp = sns.pairplot(df_clean[pair_cols].sample(min(800, len(df_clean))).dropna(),
                       diag_kind="kde", plot_kws={"alpha": 0.4, "s": 10})
    pp.fig.suptitle("Pairplot of numeric columns", y=1.02)
    plt.show(); count_sns()

    try:
        g = sns.PairGrid(df_clean[pair_cols].sample(min(500, len(df_clean))).dropna())
        g.map_upper(sns.scatterplot, alpha=0.4, s=10)
        g.map_lower(sns.kdeplot)
        g.map_diag(sns.histplot)
        g.fig.suptitle("PairGrid — custom upper/lower/diag", y=1.02)
        plt.show(); count_sns()
    except Exception as e:
        print("PairGrid skipped:", e)

# --- catplot facet demo (categorical faceting with col/row) ----------------
if MAX_CAT and MAX_NUM:
    facet_col = MAX_CAT[1] if len(MAX_CAT) > 1 else None
    top = df_clean[MAX_CAT[0]].value_counts().head(6).index
    sub = df_clean[df_clean[MAX_CAT[0]].isin(top)]
    g = sns.catplot(data=sub.sample(min(2000, len(sub))), x=MAX_CAT[0], y=MAX_NUM[0],
                     kind="box", col=facet_col if facet_col else None, col_wrap=3 if facet_col else None,
                     height=3.5)
    g.set_xticklabels(rotation=45)
    plt.show(); count_sns()

render(alert_box(f"Seaborn charts generated so far: {SNS_PLOT_COUNT}", "success"))
render(metric_row([
    metric_card("Total Matplotlib charts", MPL_PLOT_COUNT, "📈"),
    metric_card("Total Seaborn charts", SNS_PLOT_COUNT, "🎨"),
]))


# ============================================================================
# CELL 12 — INTERACTIVE CHART BUILDER (ipywidgets)
# ============================================================================
render(section_header("🕹️", "Interactive Chart Builder", "Pick your own columns & chart type"))

if IN_NOTEBOOK:
    all_cols = list(df_clean.columns)
    x_dropdown = widgets.Dropdown(options=all_cols, description="X-axis:")
    y_dropdown = widgets.Dropdown(options=["(none)"] + all_cols, description="Y-axis:")
    chart_dropdown = widgets.Dropdown(
        options=["Histogram", "Bar (counts)", "Scatter", "Box", "Line", "Violin"],
        description="Chart:")
    hue_dropdown = widgets.Dropdown(options=["(none)"] + categorical_cols, description="Color by:")
    agg_dropdown = widgets.Dropdown(options=["mean", "median", "sum", "count"], description="Aggregate:")
    run_button = widgets.Button(description="Generate Chart", button_style="primary", icon="bar-chart")
    output_area = widgets.Output()

    def on_generate(_):
        with output_area:
            clear_output(wait=True)
            x_col = x_dropdown.value
            y_col = None if y_dropdown.value == "(none)" else y_dropdown.value
            hue_col = None if hue_dropdown.value == "(none)" else hue_dropdown.value
            kind = chart_dropdown.value
            plot_df = df_clean.sample(min(3000, len(df_clean)), random_state=0)
            fig, ax = plt.subplots(figsize=(8, 5))
            try:
                if kind == "Histogram":
                    sns.histplot(plot_df[x_col].dropna(), kde=True, hue=plot_df[hue_col] if hue_col else None, ax=ax)
                elif kind == "Bar (counts)":
                    vc = plot_df[x_col].value_counts().head(15)
                    sns.barplot(x=vc.index.astype(str), y=vc.values, ax=ax)
                    ax.tick_params(axis="x", rotation=45)
                elif kind == "Scatter" and y_col:
                    sns.scatterplot(data=plot_df, x=x_col, y=y_col, hue=hue_col, alpha=0.5, ax=ax)
                elif kind == "Box" and y_col:
                    sns.boxplot(data=plot_df, x=x_col, y=y_col, ax=ax)
                    ax.tick_params(axis="x", rotation=45)
                elif kind == "Line" and y_col:
                    tmp = plot_df[[x_col, y_col]].dropna().sort_values(x_col)
                    ax.plot(tmp[x_col], tmp[y_col])
                elif kind == "Violin" and y_col:
                    sns.violinplot(data=plot_df, x=x_col, y=y_col, ax=ax)
                    ax.tick_params(axis="x", rotation=45)
                else:
                    ax.text(0.5, 0.5, "Pick a Y-axis column for this chart type.",
                            ha="center", va="center")
                ax.set_title(f"{kind}: {x_col}" + (f" vs {y_col}" if y_col else ""))
                plt.tight_layout()
                plt.show()
            except Exception as e:
                print("Could not build that chart with these columns:", e)

    run_button.on_click(on_generate)
    controls = widgets.HBox([x_dropdown, y_dropdown, hue_dropdown, chart_dropdown, run_button])
    display(widgets.VBox([controls, output_area]))
else:
    print("Interactive widgets require a live Jupyter/Colab kernel.")


# ============================================================================
# CELL 13 — FINAL INSIGHTS & CONCLUSION DASHBOARD (auto-generated, no invented facts)
# ============================================================================
render(section_header("💡", "Final Insights & Conclusion", "Automatically generated from your data"))

insights = []

insights.append(f"The dataset contains {before_shape[0]:,} rows and {before_shape[1]} columns; "
                 f"after cleaning it has {after_shape[0]:,} rows ({dupes_removed:,} exact duplicates removed).")

if before_missing:
    pct_missing = before_missing / (before_shape[0]*before_shape[1]) * 100
    insights.append(f"{before_missing:,} missing values were found originally ({pct_missing:.2f}% of all cells) "
                     f"and were imputed using median (numeric) / mode (categorical) strategies.")
else:
    insights.append("No missing values were found in the original dataset.")

if len(numeric_cols) >= 2:
    corr_raw = df_clean[numeric_cols].corr()
    corr_vals = np.array(corr_raw.values, copy=True)
    np.fill_diagonal(corr_vals, 0)
    corr = pd.DataFrame(corr_vals, index=corr_raw.index, columns=corr_raw.columns)
    max_pair = corr.stack().idxmax()
    max_val = corr.loc[max_pair]
    insights.append(f"The strongest correlation among numeric columns is between "
                     f"'{max_pair[0]}' and '{max_pair[1]}' (r = {df_clean[numeric_cols].corr().loc[max_pair[0], max_pair[1]]:.2f}).")

if outlier_report:
    worst_col = max(outlier_report, key=outlier_report.get)
    insights.append(f"'{worst_col}' has the most IQR-based outliers ({outlier_report[worst_col]:,} values), "
                     f"suggesting a right/left-skewed or heavy-tailed distribution worth reviewing.")

if categorical_cols:
    top_col = categorical_cols[0]
    top_val = df_clean[top_col].mode().iloc[0] if not df_clean[top_col].mode().empty else "N/A"
    top_share = (df_clean[top_col] == top_val).mean() * 100
    insights.append(f"For '{top_col}', the most common category is '{top_val}', representing "
                     f"{top_share:.1f}% of all records.")

if numeric_cols:
    skewed = stats_table.reindex(stats_table["skewness"].abs().sort_values(ascending=False).index).iloc[0] \
        if not stats_table.empty else None
    if skewed is not None:
        direction = "right" if skewed["skewness"] > 0 else "left"
        insights.append(f"'{skewed['column']}' is the most skewed numeric column (skewness = {skewed['skewness']:.2f}, "
                         f"{direction}-skewed), meaning its mean and median differ noticeably.")

render(metric_row([
    metric_card("Final row count", f"{after_shape[0]:,}", "✅"),
    metric_card("Matplotlib charts", MPL_PLOT_COUNT, "📈"),
    metric_card("Seaborn charts", SNS_PLOT_COUNT, "🎨"),
    metric_card("Numeric / Categorical", f"{len(numeric_cols)} / {len(categorical_cols)}", "🔢"),
]))

render(info_card("Key Findings", "<br><br>".join(f"• {i}" for i in insights)))
render(alert_box("Analysis complete — thanks for exploring your data with Data Analytics Studio!", "success"))
