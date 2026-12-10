"""Cosmetics Shop Dashboard - single-file Streamlit app.

Deploy: put ONLY this file (app.py) in a GitHub repo, then create the app on
share.streamlit.io. No requirements.txt needed: Streamlit already ships with
pandas, numpy and altair.
"""
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# Force the dark theme even without a .streamlit/config.toml file.
for _k, _v in {
    "theme.base": "dark",
    "theme.primaryColor": "#ff4b5c",
    "theme.backgroundColor": "#0a1224",
    "theme.secondaryBackgroundColor": "#0d1730",
    "theme.textColor": "#eef2fb",
}.items():
    try:
        st._config.set_option(_k, _v)
    except Exception:
        pass

st.set_page_config(page_title="Cosmetics Shop Dashboard", page_icon="💄", layout="wide")

TEAL, ACCENT, CARD, BORDER = "#2ee6a6", "#ff4b5c", "#111c33", "#1f2f4f"
PALETTE = [TEAL, "#4cc9f0", ACCENT, "#f9c74f", "#b388ff", "#ff9f68"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

st.markdown(
    f"""
<style>
.stApp {{ background:#0a1224; color:#eef2fb; }}
[data-testid="stSidebar"] {{ background:#0d1730; border-right:1px solid {BORDER}; }}
.stApp label, .stApp p, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp li {{ color:#eef2fb; }}
[data-baseweb="select"] > div, [data-baseweb="input"] > div {{ background:#0b142a !important; border-color:{BORDER} !important; }}
[data-baseweb="tag"] {{ background:{ACCENT} !important; }}
[data-testid="stFileUploaderDropzone"] {{ background:#0b142a; border:1px dashed {BORDER}; }}
.stTabs [data-baseweb="tab"] {{ color:#cfd8ee; }}
.stTabs [aria-selected="true"] {{ color:{ACCENT}; }}
.hero {{ background:linear-gradient(135deg,#14264a 0%,#0f3a44 100%); border:1px solid {BORDER};
        border-radius:22px; padding:2rem 2.2rem; margin-bottom:1.2rem; }}
.hero h1 {{ margin:0 0 .6rem 0; font-size:2.2rem; line-height:1.15; }}
.hero p {{ margin:0; color:#b8c4dc; font-size:1.05rem; }}
.kpi {{ background:{CARD}; border:1px solid {BORDER}; border-radius:18px; padding:1rem 1.2rem; margin-bottom:.8rem; }}
.kpi .label {{ color:#9fb0cf; font-size:.9rem; }}
.kpi .value {{ font-size:2rem; font-weight:600; margin:.15rem 0 .35rem 0; }}
.kpi .badge {{ display:inline-block; font-size:.8rem; padding:.1rem .55rem; border-radius:8px;
              background:rgba(46,230,166,.12); color:{TEAL}; }}
.kpi .badge.down {{ background:rgba(255,75,92,.14); color:{ACCENT}; }}
.note {{ background:rgba(76,201,240,.10); color:#7fc8ff; border-radius:12px; padding:.9rem 1.1rem; margin:.8rem 0; }}
</style>
""",
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------- helpers
def kpi(label, value, badge=None, down=False):
    b = ""
    if badge:
        b = f'<span class="badge {"down" if down else ""}">{"↓" if down else "↑"} {badge}</span>'
    st.markdown(
        f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div>{b}</div>',
        unsafe_allow_html=True,
    )


def rs(x):
    if abs(x) >= 1e6:
        return f"Rs {x / 1e6:.2f}M"
    if abs(x) >= 1e3:
        return f"Rs {x / 1e3:.1f}K"
    return f"Rs {x:,.0f}"


def show(chart, height=340, title=None):
    chart = chart.properties(height=height, **({"title": title} if title else {}))
    chart = (
        chart.configure(background="#0f1a30")
        .configure_view(stroke=None)
        .configure_axis(labelColor="#b8c4dc", titleColor="#b8c4dc", gridColor="#1f2f4f", domainColor="#1f2f4f")
        .configure_legend(labelColor="#b8c4dc", titleColor="#b8c4dc", orient="bottom")
        .configure_title(color="#eef2fb", anchor="start", fontSize=15)
    )
    try:
        st.altair_chart(chart, width="stretch")
    except TypeError:  # older Streamlit versions
        st.altair_chart(chart, use_container_width=True)


def table(df):
    try:
        st.dataframe(df, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True)


COLOR = alt.Scale(range=PALETTE)


# ----------------------------------------------------------------- data
@st.cache_data
def sample_data():
    rng = np.random.default_rng(42)
    products = {
        "Skincare": ["Face Wash", "Moisturizer", "Sunscreen", "Serum", "Face Mask"],
        "Makeup": ["Lipstick", "Foundation", "Mascara", "Eyeliner", "Compact Powder"],
        "Haircare": ["Shampoo", "Conditioner", "Hair Oil", "Hair Serum"],
        "Fragrance": ["Perfume", "Body Mist", "Deodorant"],
        "Nails": ["Nail Polish", "Nail Remover"],
    }
    brands = ["Maybelline", "L'Oreal", "Garnier", "Nivea", "Revlon", "Local Brand"]
    cities = ["Karachi", "Lahore", "Islamabad", "Faisalabad", "Multan"]
    payments = ["Cash", "Card", "Easypaisa", "JazzCash"]
    rows = []
    for d in pd.date_range("2025-01-01", "2026-12-10", freq="D"):
        for _ in range(int(rng.integers(8, 25))):
            cat = str(rng.choice(list(products)))
            price = int(rng.integers(300, 6000))
            qty = int(rng.integers(1, 5))
            rows.append(
                {
                    "Date": d,
                    "Category": cat,
                    "Product": str(rng.choice(products[cat])),
                    "Brand": str(rng.choice(brands)),
                    "City": str(rng.choice(cities)),
                    "Payment": str(rng.choice(payments)),
                    "Price": price,
                    "Quantity": qty,
                    "Revenue": price * qty,
                    "Customer": f"C{int(rng.integers(1, 1500)):04d}",
                }
            )
    return pd.DataFrame(rows)


REQUIRED = ["Date", "Category", "Product", "Brand", "City", "Payment", "Price", "Quantity"]

with st.sidebar:
    st.markdown("## 💄 Cosmetics Intelligence")
    st.caption("Shop sales & product explorer")
    up = st.file_uploader("Replace dataset (CSV)", type="csv")

df = sample_data().copy()
if up is not None:
    try:
        u = pd.read_csv(up, parse_dates=["Date"])
        missing = [c for c in REQUIRED if c not in u.columns]
        if missing:
            st.sidebar.error("CSV mein ye columns missing hain: " + ", ".join(missing))
        else:
            if "Revenue" not in u.columns:
                u["Revenue"] = u["Price"] * u["Quantity"]
            if "Customer" not in u.columns:
                u["Customer"] = "NA"
            df = u
    except Exception as e:  # noqa: BLE001
        st.sidebar.error(f"CSV read nahi hui: {e}")

df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
df["Year"] = df["Date"].dt.year
df["Orders"] = 1

with st.sidebar:
    st.subheader("Dashboard filters")
    all_cats = sorted(df["Category"].unique())
    all_brands = sorted(df["Brand"].unique())
    all_cities = sorted(df["City"].unique())
    cats = st.multiselect("Category", all_cats, default=all_cats)
    metric_label = st.selectbox("Primary metric", ["Revenue", "Units sold", "Orders"])
    brands = st.multiselect("Brand", all_brands, default=all_brands)
    cities = st.multiselect("Cities (optional)", all_cities, default=all_cities)
    ys = sorted(df["Year"].unique())
    if len(ys) > 1:
        yr = st.slider("Year range", int(ys[0]), int(ys[-1]), (int(ys[0]), int(ys[-1])))
    else:
        yr = (int(ys[0]), int(ys[0]))
    st.caption("Tip: filters sab tabs par lagte hain.")

METRIC = {"Revenue": "Revenue", "Units sold": "Quantity", "Orders": "Orders"}[metric_label]

f = df[
    df["Category"].isin(cats)
    & df["Brand"].isin(brands)
    & df["City"].isin(cities)
    & df["Year"].between(yr[0], yr[1])
].copy()

# ----------------------------------------------------------------- hero
st.markdown(
    """
<div class="hero">
  <h1>💄 Cosmetics Shop<br>Intelligence Dashboard</h1>
  <p>Explore sales, products, brands, cities and customer behaviour of your cosmetics shop.</p>
</div>
""",
    unsafe_allow_html=True,
)

if f.empty:
    st.warning("In filters ke liye koi data nahi mila. Sidebar se filters badlein.")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Executive overview", "Sales trends", "Products & brands", "City comparison", "Data explorer"]
)

# ----------------------------------------------------------------- tab 1
with tab1:
    st.header("Executive overview")
    st.caption("Headline indicators for the currently filtered data.")

    last = int(f["Year"].max())
    cur = f.loc[f["Year"] == last, "Revenue"].sum()
    prev = f.loc[f["Year"] == last - 1, "Revenue"].sum()
    growth = (cur / prev - 1) * 100 if prev else None

    a, b, c = st.columns(3)
    with a:
        kpi("Total revenue", rs(f["Revenue"].sum()), f"{yr[0]}–{yr[1]}")
        kpi("Avg order value", rs(f["Revenue"].mean()), "per order")
    with b:
        kpi("Units sold", f"{int(f['Quantity'].sum()):,}", "units")
        kpi("Unique customers", f"{f['Customer'].nunique():,}", "customers")
    with c:
        kpi("Orders", f"{len(f):,}", "all orders")
        if growth is None:
            kpi("Year-on-year growth", "n/a")
        else:
            kpi("Year-on-year growth", f"{growth:.1f}%", str(last), down=growth < 0)

    m = f.groupby("Month")[METRIC].sum().reset_index()
    area = alt.Chart(m).mark_area(
        line={"color": TEAL, "strokeWidth": 3}, color=alt.Gradient(
            gradient="linear",
            stops=[alt.GradientStop(color="rgba(46,230,166,0.45)", offset=0),
                   alt.GradientStop(color="rgba(46,230,166,0.02)", offset=1)],
            x1=1, x2=1, y1=1, y2=0)
    ).encode(
        x=alt.X("Month:T", title=None),
        y=alt.Y(f"{METRIC}:Q", title=metric_label),
        tooltip=["Month:T", alt.Tooltip(f"{METRIC}:Q", format=",.0f")],
    )
    show(area, 360, f"Monthly {metric_label.lower()}")

    st.subheader("Top records")
    def best(col):
        s = f.groupby(col)["Revenue"].sum()
        return s.idxmax(), rs(s.max())
    recs = [("Best category", *best("Category")), ("Best product", *best("Product")),
            ("Best brand", *best("Brand")), ("Best city", *best("City"))]
    table(pd.DataFrame(recs, columns=["Indicator", "Name", "Revenue"]))
    st.markdown('<div class="note">Headline cards current filters ke mutabiq hain.</div>', unsafe_allow_html=True)

    st.subheader("Current filter snapshot")
    s1, s2, s3 = st.columns(3)
    with s1:
        kpi("Rows in selected view", f"{len(f):,}")
    with s2:
        kpi("Cities", f"{f['City'].nunique()}")
    with s3:
        kpi("Selected metric", metric_label)

# ----------------------------------------------------------------- tab 2
with tab2:
    st.header("Sales trends")
    by = st.radio("Split by", ["Category", "Brand", "Payment"], horizontal=True)
    t = f.groupby(["Month", by])[METRIC].sum().reset_index()
    stacked = alt.Chart(t).mark_area().encode(
        x=alt.X("Month:T", title=None),
        y=alt.Y(f"{METRIC}:Q", title=metric_label, stack=True),
        color=alt.Color(f"{by}:N", scale=COLOR),
        tooltip=["Month:T", f"{by}:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")],
    )
    show(stacked, 400, f"{metric_label} by month and {by.lower()}")

    c1, c2 = st.columns(2)
    with c1:
        wd = f.groupby(f["Date"].dt.day_name())[METRIC].sum().reindex(DAYS).fillna(0).reset_index()
        wd.columns = ["Day", "Value"]
        show(alt.Chart(wd).mark_bar(color=PALETTE[1], cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("Day:N", sort=DAYS, title=None), y=alt.Y("Value:Q", title=metric_label),
            tooltip=["Day:N", alt.Tooltip("Value:Q", format=",.0f")]), 320, "Weekday pattern")
    with c2:
        pay = f.groupby("Payment")[METRIC].sum().reset_index()
        show(alt.Chart(pay).mark_arc(innerRadius=70).encode(
            theta=f"{METRIC}:Q", color=alt.Color("Payment:N", scale=COLOR),
            tooltip=["Payment:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 320, "Payment methods")

# ----------------------------------------------------------------- tab 3
with tab3:
    st.header("Products & brands")
    c1, c2 = st.columns(2)
    with c1:
        top = f.groupby("Product")[METRIC].sum().nlargest(10).reset_index()
        show(alt.Chart(top).mark_bar(color=TEAL, cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
            y=alt.Y("Product:N", sort="-x", title=None), x=alt.X(f"{METRIC}:Q", title=metric_label),
            tooltip=["Product:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 340, "Top 10 products")
    with c2:
        br = f.groupby("Brand")[METRIC].sum().reset_index()
        show(alt.Chart(br).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("Brand:N", sort="-y", title=None), y=alt.Y(f"{METRIC}:Q", title=metric_label),
            color=alt.Color("Brand:N", scale=COLOR, legend=None),
            tooltip=["Brand:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 340, "Brand performance")
    c3, c4 = st.columns(2)
    with c3:
        ct = f.groupby("Category")[METRIC].sum().reset_index()
        show(alt.Chart(ct).mark_arc(innerRadius=70).encode(
            theta=f"{METRIC}:Q", color=alt.Color("Category:N", scale=COLOR),
            tooltip=["Category:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 340, "Category mix")
    with c4:
        tq = f.groupby("Product")["Quantity"].sum().nlargest(10).reset_index()
        show(alt.Chart(tq).mark_bar(color=ACCENT, cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
            y=alt.Y("Product:N", sort="-x", title=None), x=alt.X("Quantity:Q", title="Units sold"),
            tooltip=["Product:N", "Quantity:Q"]), 340, "Top 10 products by units")

# ----------------------------------------------------------------- tab 4
with tab4:
    st.header("City comparison")
    c1, c2 = st.columns(2)
    with c1:
        cc = f.groupby("City")[METRIC].sum().reset_index()
        show(alt.Chart(cc).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("City:N", sort="-y", title=None), y=alt.Y(f"{METRIC}:Q", title=metric_label),
            color=alt.Color("City:N", scale=COLOR, legend=None),
            tooltip=["City:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 340, f"{metric_label} by city")
    with c2:
        ct = f.groupby(["Month", "City"])[METRIC].sum().reset_index()
        show(alt.Chart(ct).mark_line(strokeWidth=2).encode(
            x=alt.X("Month:T", title=None), y=alt.Y(f"{METRIC}:Q", title=metric_label),
            color=alt.Color("City:N", scale=COLOR),
            tooltip=["Month:T", "City:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 340, "City trend")
    hm = f.groupby(["City", "Category"])[METRIC].sum().reset_index()
    show(alt.Chart(hm).mark_rect().encode(
        x=alt.X("Category:N", title=None), y=alt.Y("City:N", title=None),
        color=alt.Color(f"{METRIC}:Q", scale=alt.Scale(range=["#0f2a3a", TEAL]), title=metric_label),
        tooltip=["City:N", "Category:N", alt.Tooltip(f"{METRIC}:Q", format=",.0f")]), 300, "City × category heatmap")

# ----------------------------------------------------------------- tab 5
with tab5:
    st.header("Data explorer")
    out = f.drop(columns=["Month", "Year", "Orders"]).sort_values("Date", ascending=False)
    st.caption(f"Latest 100 of {len(out):,} filtered rows.")
    table(out.head(100))
    st.download_button("Download filtered data (CSV)", out.to_csv(index=False), "cosmetics_sales.csv", "text/csv")
    st.markdown(
        '<div class="note">Apna data lagane ke liye sidebar mein CSV upload karein. '
        "Zaroori columns: Date, Category, Product, Brand, City, Payment, Price, Quantity "
        "(Revenue aur Customer optional).</div>",
        unsafe_allow_html=True,
    )
