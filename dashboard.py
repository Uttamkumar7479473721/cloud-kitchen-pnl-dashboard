# ============================================================
# Cloud-Kitchen-PNL-Dashboard – Kitchen PNL & Variance Dashboard
# Author  : Uttam Kumar
# Python  : 3.11.9
# Run     : streamlit run dashboard.py
# Note    : Keep Kittchen_PNL_Data.xlsx in same folder
# ============================================================

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Cloud-Kitchen-PNL-Dashboard | Kitchen PNL",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .block-container { padding-top: 1.2rem; padding-bottom: 1rem; }
    .kpi-card {
        background: #1e1e1e;
        border-radius: 8px;
        padding: 16px 14px;
        border-left: 3px solid #F5A623;
        text-align: center;
    }
    .kpi-label { font-size: 10px; color: #888; font-weight: 600;
                 text-transform: uppercase; letter-spacing: 0.8px; }
    .kpi-value { font-size: 26px; font-weight: 700; color: #ffffff; margin-top: 5px; }
    .kpi-sub   { font-size: 10px; color: #666; margin-top: 3px; }
    .sec-head {
        font-size: 14px; font-weight: 600; color: #F5A623;
        border-left: 3px solid #F5A623;
        padding-left: 8px;
        margin: 18px 0 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading data...")
def load_data():
    df = pd.read_excel("Kittchen_PNL_Data.xlsx", header=1)
    df.columns = df.columns.str.strip()

    # Calculated metrics
    df["GM%"]       = (df["GROSS MARGIN"]   / df["NET REVENUE"] * 100).round(2)
    df["CM"]        = df["GROSS MARGIN"] - df["VARIANCE"]
    df["CM%"]       = (df["CM"]             / df["NET REVENUE"] * 100).round(2)
    df["EBITDA%"]   = (df["KITCHEN EBITDA"] / df["NET REVENUE"] * 100).round(2)
    df["VARIANCE%"] = (df["VARIANCE"]       / df["NET REVENUE"] * 100).round(4)
    df["DISCOUNT%"] = (df["DISCOUNT"]       / df["CART SALES"]  * 100).round(2)

    # Variance buckets — using assignment-defined buckets
    # Note: All records in this dataset fall below 2% (range: 0.18% to 1.49%)
    # This is reflected in the dashboard with a note to the user
    def variance_bucket(v):
        if v < 2:    return "(a) Var < 2%"
        elif v < 3:  return "(b) Var 2% to 3%"
        elif v < 5:  return "(c) Var 3% to 5%"
        else:        return "(d) Var > 5%"

    df["VARIANCE BUCKET"] = df["VARIANCE%"].apply(variance_bucket)

    # Revenue buckets for Dashboard 2 sub-tables
    def revenue_bucket(r):
        lac = r / 100000
        if lac < 15:   return "(a) Below INR 15 lacs"
        elif lac < 25: return "(b) INR 15 to 25 lacs"
        elif lac < 35: return "(c) INR 25 to 35 lacs"
        elif lac < 45: return "(d) INR 35 to 45 lacs"
        else:          return "(e) Above INR 45 lacs"

    df["REV BUCKET"] = df["NET REVENUE"].apply(revenue_bucket)

    # Ordered months
    month_order = ["Oct-2023","Nov-2023","Dec-2023","Jan-2024","Feb-2024","Mar-2024"]
    df["MONTH"]  = pd.Categorical(df["MONTH"], categories=month_order, ordered=True)
    df           = df.sort_values("MONTH")
    return df


df = load_data()

# Filter option lists
ALL_MONTHS         = df["MONTH"].cat.categories.tolist()
ALL_CITIES         = sorted(df["CITY"].unique())
ALL_ZONES          = sorted(df["ZONE MAPPING"].unique())
ALL_STORES         = sorted(df["STORE"].unique())
ALL_REV_COHORTS    = sorted(df["REVENUE COHORT"].unique())
ALL_CM_COHORTS     = sorted(df["CM COHORT"].unique())
ALL_EBITDA_CATS    = sorted(df["EBITDA CATEGORY"].unique())
ALL_EBITDA_COHORTS = sorted(df["EBITDA COHORT"].unique())

VAR_BUCKETS = ["(a) Var < 2%","(b) Var 2% to 3%","(c) Var 3% to 5%","(d) Var > 5%"]
REV_BUCKETS = [
    "(a) Below INR 15 lacs","(b) INR 15 to 25 lacs",
    "(c) INR 25 to 35 lacs","(d) INR 35 to 45 lacs","(e) Above INR 45 lacs"
]

# HEADER
st.markdown("## Rebel Foods — Kitchen P&L Dashboard")
st.caption("Cloud Kitchen Performance | Financial & Variance Analysis | Oct 2023 – Mar 2024")
st.divider()

tab1, tab2, tab3 = st.tabs([
    "Dashboard 1 — Kitchen Level PNL",
    "Dashboard 2 — Variance Level PNL",
    "Bonus Insights"
])


# ═══════════════════════════════════════════════════════
# DASHBOARD 1 — KITCHEN LEVEL PNL
# All required filters:
# STORE, GM%, CM%, CM, EBITDA, NET_REVENUE, Month,
# REVENUE COHORT, CM COHORT, EBITDA CATEGORY, EBITDA COHORT
# ═══════════════════════════════════════════════════════
with tab1:

    with st.expander("Filters — Click to expand / collapse", expanded=True):

        # Row 1 — Cohort-based (fixed category) filters
        st.markdown("**Cohort Filters**")
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            sel_store = st.multiselect("Store",          ALL_STORES,         default=ALL_STORES,         key="d1_store")
            sel_month = st.multiselect("Month",          ALL_MONTHS,         default=ALL_MONTHS,         key="d1_month")
        with f2:
            sel_rc    = st.multiselect("Revenue Cohort", ALL_REV_COHORTS,    default=ALL_REV_COHORTS,    key="d1_rc")
            sel_cm    = st.multiselect("CM Cohort",      ALL_CM_COHORTS,     default=ALL_CM_COHORTS,     key="d1_cm")
        with f3:
            sel_ec    = st.multiselect("EBITDA Category",ALL_EBITDA_CATS,    default=ALL_EBITDA_CATS,    key="d1_ec")
            sel_eh    = st.multiselect("EBITDA Cohort",  ALL_EBITDA_COHORTS, default=ALL_EBITDA_COHORTS, key="d1_eh")
        with f4:
            sel_city  = st.multiselect("City",           ALL_CITIES,         default=ALL_CITIES,         key="d1_city")
            sel_zone  = st.multiselect("Zone",           ALL_ZONES,          default=ALL_ZONES,          key="d1_zone")

        # Row 2 — Range-based filters
        st.markdown("**Range Filters**")
        r1, r2, r3 = st.columns(3)
        r4, r5     = st.columns(2)

        with r1:
            rev_rng = st.slider(
                "Net Revenue Range (₹)",
                int(df["NET REVENUE"].min()), int(df["NET REVENUE"].max()),
                (int(df["NET REVENUE"].min()), int(df["NET REVENUE"].max())),
                step=50000, key="d1_rev"
            )
        with r2:
            ebitda_rng = st.slider(
                "EBITDA Range (₹)",
                int(df["KITCHEN EBITDA"].min()), int(df["KITCHEN EBITDA"].max()),
                (int(df["KITCHEN EBITDA"].min()), int(df["KITCHEN EBITDA"].max())),
                step=10000, key="d1_ebitda"
            )
        with r3:
            cm_rng = st.slider(
                "CM — Contribution Margin Range (₹)",
                int(df["CM"].min()), int(df["CM"].max()),
                (int(df["CM"].min()), int(df["CM"].max())),
                step=10000, key="d1_cm_rng"
            )
        with r4:
            gm_pct_rng = st.slider(
                "GM% Range",
                float(df["GM%"].min()), float(df["GM%"].max()),
                (float(df["GM%"].min()), float(df["GM%"].max())),
                step=0.5, key="d1_gm_pct",
                format="%.1f%%"
            )
        with r5:
            cm_pct_rng = st.slider(
                "CM% Range",
                float(df["CM%"].min()), float(df["CM%"].max()),
                (float(df["CM%"].min()), float(df["CM%"].max())),
                step=0.5, key="d1_cm_pct",
                format="%.1f%%"
            )

    # Apply ALL filters
    d1 = df[
        df["STORE"].isin(sel_store) &
        df["MONTH"].isin(sel_month) &
        df["REVENUE COHORT"].isin(sel_rc) &
        df["CM COHORT"].isin(sel_cm) &
        df["EBITDA CATEGORY"].isin(sel_ec) &
        df["EBITDA COHORT"].isin(sel_eh) &
        df["CITY"].isin(sel_city) &
        df["ZONE MAPPING"].isin(sel_zone) &
        df["NET REVENUE"].between(rev_rng[0], rev_rng[1]) &
        df["KITCHEN EBITDA"].between(ebitda_rng[0], ebitda_rng[1]) &
        df["CM"].between(cm_rng[0], cm_rng[1]) &
        df["GM%"].between(gm_pct_rng[0], gm_pct_rng[1]) &
        df["CM%"].between(cm_pct_rng[0], cm_pct_rng[1])
    ]

    # KPI Cards
    st.markdown('<div class="sec-head">KITCHEN SNAPSHOT</div>', unsafe_allow_html=True)
    k1, k2, k3, k4, k5 = st.columns(5)

    def kpi(col, label, value, sub=""):
        col.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    kpi(k1, "Total Stores",      f"{d1['STORE'].nunique()}",                 "unique kitchens")
    kpi(k2, "Avg Net Revenue",   f"₹{d1['NET REVENUE'].mean()/100000:.1f}L", "per store / month")
    kpi(k3, "Avg GM%",           f"{d1['GM%'].mean():.1f}%",                 "gross margin")
    kpi(k4, "Avg EBITDA%",       f"{d1['EBITDA%'].mean():.1f}%",             "kitchen ebitda")
    kpi(k5, "EBITDA +ve Stores", f"{(d1['EBITDA CATEGORY']=='EBITDA +ve').sum()}", f"of {len(d1)} records")

    st.markdown("<br>", unsafe_allow_html=True)

    # Pivot Table — Store × Month
    st.markdown('<div class="sec-head">Store × Month PNL Snapshot</div>', unsafe_allow_html=True)
    p1, p2 = st.columns([1, 5])
    with p1:
        metric = st.selectbox(
            "Select Metric",
            ["NET REVENUE","GM%","CM","CM%","EBITDA%","KITCHEN EBITDA"],
            key="d1_metric"
        )
    with p2:
        if d1.empty:
            st.warning("No data matches the selected filters.")
        else:
            pivot = d1.pivot_table(
                index="STORE", columns="MONTH",
                values=metric, aggfunc="mean", observed=True
            ).round(2)
            pivot.columns = [str(c) for c in pivot.columns]
            st.dataframe(pivot, use_container_width=True, height=360)

    st.markdown("<br>", unsafe_allow_html=True)

    if not d1.empty:
        c1, c2 = st.columns(2)

        with c1:
            st.markdown('<div class="sec-head">Net Revenue by Month</div>', unsafe_allow_html=True)
            rm = d1.groupby("MONTH", observed=True)["NET REVENUE"].sum().reset_index()
            fig = px.bar(rm, x="MONTH", y="NET REVENUE",
                         color_discrete_sequence=["#2E75B6"],
                         labels={"NET REVENUE":"Total Net Revenue (₹)","MONTH":""})
            fig.update_layout(plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
                              yaxis=dict(tickformat=",.0f"), margin=dict(t=10,b=10))
            fig.update_xaxes(showgrid=False)
            fig.update_yaxes(showgrid=True, gridcolor="#333")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.markdown('<div class="sec-head">Avg EBITDA% by City</div>', unsafe_allow_html=True)
            ec = d1.groupby("CITY")["EBITDA%"].mean().reset_index().sort_values("EBITDA%")
            fig2 = px.bar(ec, x="EBITDA%", y="CITY", orientation="h",
                          color_discrete_sequence=["#2E75B6"],
                          labels={"EBITDA%":"Avg EBITDA%","CITY":""})
            fig2.update_layout(plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
                               margin=dict(t=10,b=10))
            fig2.update_xaxes(showgrid=True, gridcolor="#333")
            fig2.update_yaxes(showgrid=False)
            st.plotly_chart(fig2, use_container_width=True)

        c3, c4 = st.columns(2)

        with c3:
            st.markdown('<div class="sec-head">GM% Trend by City</div>', unsafe_allow_html=True)
            gm = d1.groupby(["MONTH","CITY"], observed=True)["GM%"].mean().reset_index()
            fig3 = px.line(gm, x="MONTH", y="GM%", color="CITY", markers=True,
                           color_discrete_sequence=px.colors.qualitative.Set2,
                           labels={"GM%":"Avg GM%","MONTH":""})
            fig3.update_layout(plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
                               legend=dict(orientation="h", y=-0.3), margin=dict(t=10,b=10))
            fig3.update_xaxes(showgrid=False)
            fig3.update_yaxes(showgrid=True, gridcolor="#333")
            st.plotly_chart(fig3, use_container_width=True)

        with c4:
            st.markdown('<div class="sec-head">Revenue Cohort Distribution</div>', unsafe_allow_html=True)
            cd = d1.groupby("REVENUE COHORT")["STORE"].count().reset_index()
            fig4 = px.pie(cd, names="REVENUE COHORT", values="STORE", hole=0.45,
                          color_discrete_sequence=["#1F4E79","#2E75B6","#9DC3E6"])
            fig4.update_layout(paper_bgcolor="#111", font_color="white", margin=dict(t=10,b=10))
            st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════
# DASHBOARD 2 — VARIANCE LEVEL PNL
# ═══════════════════════════════════════════════════════
with tab2:

    st.markdown('<div class="sec-head">Variance Category Filter</div>', unsafe_allow_html=True)
    st.info(
        "ℹ️ Note: All variance values in this dataset fall below 2% (actual range: 0.18% to 1.49%). "
        "This means all records will appear under bucket (a). "
        "Other buckets are shown as per assignment definition — they return empty for this dataset.",
        icon=None
    )

    sel_var = st.multiselect(
        "Select Variance Category (filters both sub-dashboards below)",
        VAR_BUCKETS, default=VAR_BUCKETS, key="d2_var"
    )

    if not sel_var:
        st.warning("Please select at least one variance category.")
        st.stop()

    d2 = df[df["VARIANCE BUCKET"].isin(sel_var)]

    st.divider()

    # Sub-Dashboard 1 — Avg Variance % by Revenue Category × Month
    st.markdown('<div class="sec-head">Sub-Dashboard 1 — Avg Variance % by Revenue Category × Month</div>',
                unsafe_allow_html=True)
    st.caption("Average food wastage % for kitchens grouped under each revenue category per month.")

    pv = d2.pivot_table(
        index="REV BUCKET", columns="MONTH",
        values="VARIANCE%", aggfunc="mean", observed=True
    ).round(4)
    pv.columns    = [str(c) for c in pv.columns]
    pv.index.name = "Revenue Category"

    grand_avg       = d2.groupby("MONTH", observed=True)["VARIANCE%"].mean().round(4)
    grand_avg.index = [str(i) for i in grand_avg.index]
    grand_row       = pd.DataFrame(grand_avg).T
    grand_row.index = ["Grand Total"]

    valid_pv   = pv.reindex(REV_BUCKETS).dropna(how="all")
    pv_final   = pd.concat([valid_pv, grand_row]) if not valid_pv.empty else grand_row

    if not valid_pv.empty:
        st.dataframe(
            pv_final.style
                .format(lambda v: f"{v:.2f}%" if pd.notnull(v) else "—")
                .background_gradient(cmap="YlOrRd", axis=None,
                                     subset=pd.IndexSlice[valid_pv.index.tolist(), :]),
            use_container_width=True
        )

        fig_h = go.Figure(go.Heatmap(
            z=valid_pv.values,
            x=valid_pv.columns.tolist(),
            y=valid_pv.index.tolist(),
            colorscale="YlOrRd",
            text=valid_pv.values.round(2),
            texttemplate="%{text:.2f}%",
            showscale=True,
            colorbar=dict(title="Var %")
        ))
        fig_h.update_layout(
            title="Avg Variance % Heatmap — Revenue Category × Month",
            paper_bgcolor="#111", plot_bgcolor="#111", font_color="white",
            margin=dict(t=40,b=10), height=300
        )
        st.plotly_chart(fig_h, use_container_width=True)
    else:
        st.warning("No data for selected variance category. This bucket has no records in this dataset.")

    st.divider()

    # Sub-Dashboard 2 — Store Count by Revenue Bucket × Month
    st.markdown('<div class="sec-head">Sub-Dashboard 2 — Store Count by Revenue Bucket × Month</div>',
                unsafe_allow_html=True)
    st.caption("Count of kitchen stores per revenue range per month — filtered by variance category above.")

    pc = d2.pivot_table(
        index="REV BUCKET", columns="MONTH",
        values="STORE", aggfunc="count", observed=True, fill_value=0
    )
    pc.columns    = [str(c) for c in pc.columns]
    pc.index.name = "Revenue Category"

    grand_cnt       = d2.groupby("MONTH", observed=True)["STORE"].count()
    grand_cnt.index = [str(i) for i in grand_cnt.index]
    grand_cnt_row   = pd.DataFrame(grand_cnt).T
    grand_cnt_row.index = ["Grand Total"]

    valid_pc   = pc.reindex(REV_BUCKETS).fillna(0).astype(int)
    pc_final   = pd.concat([valid_pc, grand_cnt_row])

    if not valid_pc.empty and valid_pc.sum().sum() > 0:
        st.dataframe(
            pc_final.style
                .background_gradient(cmap="Blues", axis=None,
                                     subset=pd.IndexSlice[valid_pc.index.tolist(), :])
                .format("{:.0f}"),
            use_container_width=True
        )

        melted = valid_pc.reset_index().melt(
            id_vars="Revenue Category", var_name="Month", value_name="Store Count"
        )
        fig_b = px.bar(melted, x="Month", y="Store Count",
                       color="Revenue Category", barmode="stack",
                       color_discrete_sequence=px.colors.sequential.Blues_r,
                       title="Store Count by Revenue Bucket per Month",
                       labels={"Store Count":"No. of Stores","Month":""})
        fig_b.update_layout(
            plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
            legend=dict(orientation="h", y=-0.4), margin=dict(t=40,b=10)
        )
        st.plotly_chart(fig_b, use_container_width=True)
    else:
        st.warning("No data for selected variance category.")


# ═══════════════════════════════════════════════════════
# BONUS INSIGHTS
# ═══════════════════════════════════════════════════════
with tab3:

    st.markdown('<div class="sec-head">Additional Business Insights</div>', unsafe_allow_html=True)
    st.caption("Extra analytics gathered from the data beyond assignment requirements.")

    b1, b2 = st.columns(2)

    with b1:
        st.markdown("**EBITDA +ve vs -ve Stores by Month**")
        et = df.groupby(["MONTH","EBITDA CATEGORY"], observed=True)["STORE"].count().reset_index()
        fig_e = px.bar(et, x="MONTH", y="STORE", color="EBITDA CATEGORY", barmode="group",
                       color_discrete_map={"EBITDA +ve":"#2ECC71","EBITDA -ve":"#E74C3C"},
                       labels={"STORE":"Store Count","MONTH":""})
        fig_e.update_layout(plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
                            legend=dict(orientation="h", y=-0.3), margin=dict(t=10,b=10))
        st.plotly_chart(fig_e, use_container_width=True)

    with b2:
        st.markdown("**Discount% vs GM% by City**")
        dc = df.groupby("CITY")[["DISCOUNT%","GM%"]].mean().reset_index()
        fig_d = px.scatter(dc, x="DISCOUNT%", y="GM%", text="CITY",
                           size=[28]*len(dc), color="CITY",
                           color_discrete_sequence=px.colors.qualitative.Set2,
                           labels={"DISCOUNT%":"Avg Discount %","GM%":"Avg GM%"})
        fig_d.update_traces(textposition="top center")
        fig_d.update_layout(plot_bgcolor="#111", paper_bgcolor="#111",
                            font_color="white", showlegend=False, margin=dict(t=10,b=10))
        st.plotly_chart(fig_d, use_container_width=True)

    b3, b4 = st.columns(2)

    with b3:
        st.markdown("**Top 10 Stores by Avg EBITDA%**")
        ts = df.groupby("STORE")["EBITDA%"].mean().nlargest(10).reset_index()
        fig_t = px.bar(ts, x="EBITDA%", y="STORE", orientation="h",
                       color_discrete_sequence=["#2ECC71"],
                       labels={"STORE":"","EBITDA%":"Avg EBITDA%"})
        fig_t.update_layout(plot_bgcolor="#111", paper_bgcolor="#111",
                            font_color="white", margin=dict(t=10,b=10))
        st.plotly_chart(fig_t, use_container_width=True)

    with b4:
        st.markdown("**Food Wastage Trend by Zone**")
        vz = df.groupby(["MONTH","ZONE MAPPING"], observed=True)["VARIANCE%"].mean().reset_index()
        fig_v = px.line(vz, x="MONTH", y="VARIANCE%", color="ZONE MAPPING", markers=True,
                        color_discrete_sequence=px.colors.qualitative.Set2,
                        labels={"VARIANCE%":"Avg Variance %","MONTH":""})
        fig_v.update_layout(plot_bgcolor="#111", paper_bgcolor="#111", font_color="white",
                            legend=dict(orientation="h", y=-0.3), margin=dict(t=10,b=10))
        st.plotly_chart(fig_v, use_container_width=True)

    st.markdown("<br>")
    st.markdown("**Key Findings**")
    findings = pd.DataFrame({
        "Finding": [
            "Best city by avg EBITDA%",
            "Most common revenue cohort",
            "Food wastage is well controlled",
            "EBITDA -ve stores need attention",
            "Discount does not significantly hurt GM%",
        ],
        "Detail": [
            "Bangalore leads with highest avg EBITDA%",
            "'More than 40 lacs' — majority of stores are high revenue kitchens",
            "All variance values below 2% — strong operational cost control",
            "Some stores consistently EBITDA negative across months — review needed",
            "No strong inverse relationship seen between discount% and GM% at city level",
        ]
    })
    st.dataframe(findings, use_container_width=True, hide_index=True)


st.divider()
st.caption(
    "Cloud-Kitchen-PNL-Dashboard | Data Analyst Assignment — Uttam Kumar | "
    "Python 3.11.9 | Streamlit 1.35 | Plotly 5.22 | Pandas 2.2 | Matplotlib 3.9"
)
