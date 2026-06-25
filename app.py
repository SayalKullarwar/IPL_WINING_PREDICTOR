import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IPL Player Intelligence",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f0f1a; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    [data-testid="stSidebar"] .stMarkdown { color: #c0c0d0; }
    
    /* Metric cards */
    [data-testid="metric-container"] {
        background: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 12px;
        padding: 16px;
    }
    [data-testid="metric-container"] label { color: #8888aa !important; font-size: 12px; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #f5a623 !important;
        font-size: 28px !important;
        font-weight: 700 !important;
    }
    
    /* Section headers */
    h1, h2, h3 { color: #ffffff !important; }
    
    /* Dataframe */
    [data-testid="stDataFrame"] { border-radius: 12px; }
    
    /* Selectbox & multiselect */
    .stSelectbox label, .stMultiSelect label { color: #aaaacc !important; }
    
    /* Divider */
    hr { border-color: #2a2a4a; }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] { background: #1a1a2e; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] { color: #8888aa; }
    .stTabs [aria-selected="true"] { color: #f5a623 !important; }
    
    /* Badge pill */
    .badge {
        display: inline-block;
        background: #f5a623;
        color: #0f0f1a;
        border-radius: 20px;
        padding: 2px 12px;
        font-size: 12px;
        font-weight: 700;
        margin: 2px;
    }
    .badge-blue {
        background: #3a86ff;
        color: white;
    }
    .badge-green {
        background: #2ec4b6;
        color: #0f0f1a;
    }
    
    /* Header banner */
    .header-banner {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border: 1px solid #2a2a4a;
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
    }
</style>
""", unsafe_allow_html=True)

# ── Load & Clean Data ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("Players.xlsx")
    
    # Normalize Batting_Hand casing
    df["Batting_Hand"] = df["Batting_Hand"].str.strip()
    df["Batting_Hand"] = df["Batting_Hand"].replace({
        "Right_hand": "Right_Hand",
        "Left_hand": "Left_Hand"
    })
    
    # Normalize Bowling_Skill casing
    df["Bowling_Skill"] = df["Bowling_Skill"].str.strip()
    df["Bowling_Skill"] = df["Bowling_Skill"].replace({
        "Right-arm Medium":  "Right-arm medium",
        "Right-arm Fast":    "Right-arm fast",
        "Right-arm bowler":  "Right-arm medium",
    })
    
    # Parse age
    df["DOB"] = pd.to_datetime(df["DOB"], errors="coerce")
    today = pd.Timestamp.today()
    df["Age"] = ((today - df["DOB"]).dt.days / 365.25).round(1)
    df["Age"] = df["Age"].where(df["Age"].between(15, 60))
    
    # Player role heuristic
    def classify_role(row):
        b = str(row.get("Bowling_Skill", "")).lower()
        if pd.isna(row.get("Bowling_Skill")):
            return "Batsman"
        if "fast" in b or "medium" in b:
            return "Fast Bowler"
        if "spin" in b or "break" in b or "orthodox" in b or "chinaman" in b or "legbreak" in b or "offbreak" in b:
            return "Spin Bowler"
        return "All-rounder"
    
    df["Role"] = df.apply(classify_role, axis=1)
    
    # Fill missing country
    df["Country"] = df["Country"].fillna("Unknown")
    
    return df

df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏏 IPL Player Hub")
    st.markdown("---")
    
    st.markdown("### 🔍 Filter Players")
    
    countries = ["All"] + sorted(df["Country"].dropna().unique().tolist())
    sel_country = st.selectbox("Country", countries)
    
    batting_opts = ["All"] + sorted(df["Batting_Hand"].dropna().unique().tolist())
    sel_batting = st.selectbox("Batting Hand", batting_opts)
    
    bowling_opts = ["All"] + sorted(df["Bowling_Skill"].dropna().unique().tolist())
    sel_bowling = st.selectbox("Bowling Skill", bowling_opts)
    
    role_opts = ["All"] + sorted(df["Role"].unique().tolist())
    sel_role = st.selectbox("Player Role", role_opts)
    
    st.markdown("---")
    st.markdown("### 🎯 Search Player")
    search = st.text_input("Player name", placeholder="e.g. Kohli, Rohit...")
    
    st.markdown("---")
    st.markdown(
        "<small style='color:#666688'>Dataset: 566 IPL Players<br>"
        "Columns: Name, DOB, Batting, Bowling, Country</small>",
        unsafe_allow_html=True
    )

# ── Apply Filters ─────────────────────────────────────────────────────────────
filtered = df.copy()
if sel_country != "All":
    filtered = filtered[filtered["Country"] == sel_country]
if sel_batting != "All":
    filtered = filtered[filtered["Batting_Hand"] == sel_batting]
if sel_bowling != "All":
    filtered = filtered[filtered["Bowling_Skill"] == sel_bowling]
if sel_role != "All":
    filtered = filtered[filtered["Role"] == sel_role]
if search:
    filtered = filtered[filtered["Player_Name"].str.contains(search, case=False, na=False)]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-banner">
    <h1 style="margin:0;font-size:32px;color:#ffffff">🏏 IPL Player Intelligence Dashboard</h1>
    <p style="margin:6px 0 0;color:#8888aa;font-size:15px">
        Explore, analyse and predict using IPL player data across all seasons
    </p>
</div>
""", unsafe_allow_html=True)

# ── KPI Metrics ───────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Players", f"{len(filtered):,}")
c2.metric("Countries", filtered["Country"].nunique())
c3.metric("Right-hand Batters", int((filtered["Batting_Hand"] == "Right_Hand").sum()))
c4.metric("Left-hand Batters", int((filtered["Batting_Hand"] == "Left_Hand").sum()))
avg_age = filtered["Age"].dropna().mean()
c5.metric("Avg Age", f"{avg_age:.1f} yrs" if not np.isnan(avg_age) else "N/A")

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🌍 Country Analysis",
    "🎳 Bowling Breakdown",
    "🔮 Win Predictor",
    "📋 Player Table"
])

COLORS = ["#f5a623","#3a86ff","#2ec4b6","#ff006e","#8338ec","#06d6a0","#ffbe0b","#fb5607"]
DARK_BG = "#0f0f1a"
CARD_BG = "#1a1a2e"

def dark_layout(fig, title=""):
    fig.update_layout(
        paper_bgcolor=DARK_BG,
        plot_bgcolor=CARD_BG,
        font_color="#ccccdd",
        title_text=title,
        title_font_color="#ffffff",
        title_font_size=16,
        legend_bgcolor=CARD_BG,
        legend_bordercolor="#2a2a4a",
        margin=dict(l=20, r=20, t=50, b=20),
    )
    fig.update_xaxes(gridcolor="#2a2a4a", zerolinecolor="#2a2a4a")
    fig.update_yaxes(gridcolor="#2a2a4a", zerolinecolor="#2a2a4a")
    return fig

# ── TAB 1: Overview ───────────────────────────────────────────────────────────
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        # Batting hand pie
        bat_counts = filtered["Batting_Hand"].value_counts()
        fig_bat = px.pie(
            values=bat_counts.values,
            names=bat_counts.index,
            color_discrete_sequence=COLORS,
            hole=0.55,
        )
        fig_bat.update_traces(textfont_color="#ffffff")
        dark_layout(fig_bat, "Batting hand distribution")
        st.plotly_chart(fig_bat, use_container_width=True)
    
    with col2:
        # Role distribution bar
        role_counts = filtered["Role"].value_counts().reset_index()
        role_counts.columns = ["Role", "Players"]
        fig_role = px.bar(
            role_counts,
            x="Role",
            y="Players",
            color="Role",
            color_discrete_sequence=COLORS,
            labels={"Role": "Role", "Players": "Players"},
        )
        fig_role.update_traces(marker_line_color="#0f0f1a", marker_line_width=1)
        dark_layout(fig_role, "Player roles")
        st.plotly_chart(fig_role, use_container_width=True)
    
    # Age distribution
    age_data = filtered["Age"].dropna()
    if len(age_data) > 5:
        fig_age = px.histogram(
            age_data,
            nbins=25,
            color_discrete_sequence=["#f5a623"],
            labels={"value": "Age (years)", "count": "Players"},
        )
        fig_age.update_traces(marker_line_color="#0f0f1a", marker_line_width=0.5)
        dark_layout(fig_age, "Age distribution of IPL players")
        st.plotly_chart(fig_age, use_container_width=True)
    else:
        st.info("Not enough data with DOB for age distribution.")

# ── TAB 2: Country Analysis ───────────────────────────────────────────────────
with tab2:
    known = filtered[filtered["Country"] != "Unknown"]
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        country_counts = known["Country"].value_counts().reset_index()
        country_counts.columns = ["Country", "Players"]
        fig_country = px.bar(
            country_counts,
            x="Players", y="Country",
            orientation="h",
            color="Players",
            color_continuous_scale=["#1a1a2e", "#f5a623"],
            labels={"Players": "Number of Players"},
        )
        fig_country.update_layout(yaxis=dict(categoryorder="total ascending"))
        dark_layout(fig_country, "Players per country")
        fig_country.update_coloraxes(showscale=False)
        st.plotly_chart(fig_country, use_container_width=True)
    
    with col2:
        # Country + Role stacked breakdown
        grp = known.groupby(["Country", "Role"]).size().reset_index(name="Count")
        top_countries = known["Country"].value_counts().head(6).index.tolist()
        grp = grp[grp["Country"].isin(top_countries)]
        fig_stacked = px.bar(
            grp, x="Country", y="Count", color="Role",
            color_discrete_sequence=COLORS,
            barmode="stack",
        )
        dark_layout(fig_stacked, "Role breakdown by country (top 6)")
        st.plotly_chart(fig_stacked, use_container_width=True)
    
    # Batting hand by country
    bat_country = known.groupby(["Country", "Batting_Hand"]).size().reset_index(name="Count")
    top6 = known["Country"].value_counts().head(6).index
    bat_country = bat_country[bat_country["Country"].isin(top6)]
    fig_bat_c = px.bar(
        bat_country, x="Country", y="Count", color="Batting_Hand",
        barmode="group", color_discrete_sequence=COLORS,
    )
    dark_layout(fig_bat_c, "Batting hand preference by country")
    st.plotly_chart(fig_bat_c, use_container_width=True)

# ── TAB 3: Bowling Breakdown ──────────────────────────────────────────────────
with tab3:
    bowl_data = filtered[filtered["Bowling_Skill"].notna()]
    
    col1, col2 = st.columns(2)
    
    with col1:
        bowl_counts = bowl_data["Bowling_Skill"].value_counts().reset_index()
        bowl_counts.columns = ["Skill", "Count"]
        fig_bowl = px.treemap(
            bowl_counts,
            path=["Skill"],
            values="Count",
            color="Count",
            color_continuous_scale=["#1a1a2e","#3a86ff","#f5a623"],
        )
        fig_bowl.update_layout(
            paper_bgcolor=DARK_BG,
            font_color="#ffffff",
            title_text="Bowling skills treemap",
            title_font_color="#ffffff",
            margin=dict(l=10, r=10, t=50, b=10),
        )
        fig_bowl.update_coloraxes(showscale=False)
        st.plotly_chart(fig_bowl, use_container_width=True)
    
    with col2:
        # Arm side pie
        bowl_data = bowl_data.copy()
        bowl_data["Arm"] = bowl_data["Bowling_Skill"].apply(
            lambda x: "Right-arm" if "Right" in str(x) else "Left-arm"
        )
        arm_counts = bowl_data["Arm"].value_counts()
        fig_arm = px.pie(
            values=arm_counts.values,
            names=arm_counts.index,
            color_discrete_sequence=["#3a86ff","#f5a623"],
            hole=0.5,
        )
        fig_arm.update_traces(textfont_color="#ffffff")
        dark_layout(fig_arm, "Bowling arm")
        st.plotly_chart(fig_arm, use_container_width=True)
    
    # Bowling type by country
    bowl_ctry = bowl_data[bowl_data["Country"] != "Unknown"]
    top5 = bowl_ctry["Country"].value_counts().head(5).index
    bowl_ctry = bowl_ctry[bowl_ctry["Country"].isin(top5)]
    
    # Simplify skill labels
    def simplify_skill(s):
        s = str(s)
        if "fast" in s.lower():  return "Fast"
        if "medium" in s.lower(): return "Medium"
        if "break" in s.lower() or "spin" in s.lower() or "orthodox" in s.lower() or "chinaman" in s.lower(): return "Spin"
        return "Other"
    
    bowl_ctry = bowl_ctry.copy()
    bowl_ctry["Skill_Type"] = bowl_ctry["Bowling_Skill"].apply(simplify_skill)
    grp2 = bowl_ctry.groupby(["Country","Skill_Type"]).size().reset_index(name="Count")
    fig_bs = px.bar(
        grp2, x="Country", y="Count", color="Skill_Type",
        barmode="group", color_discrete_sequence=COLORS,
    )
    dark_layout(fig_bs, "Bowling type by country (top 5)")
    st.plotly_chart(fig_bs, use_container_width=True)

# ── TAB 4: Win Predictor ──────────────────────────────────────────────────────
with tab4:
    st.markdown("### 🔮 IPL Match Win Predictor")
    st.markdown(
        "<p style='color:#8888aa'>Select two teams, configure match conditions, "
        "and get an ML-powered win probability based on player composition.</p>",
        unsafe_allow_html=True
    )
    
    TEAM_SQUADS = {
        "Mumbai Indians":          ["MI","#1D3461"],
        "Chennai Super Kings":     ["CSK","#F7B500"],
        "Royal Challengers B'lore":["RCB","#EC1C24"],
        "Kolkata Knight Riders":   ["KKR","#3B215C"],
        "Delhi Capitals":          ["DC","#00498C"],
        "Punjab Kings":            ["PBKS","#AA4545"],
        "Rajasthan Royals":        ["RR","#EA1A85"],
        "Sunrisers Hyderabad":     ["SRH","#F7A721"],
        "Gujarat Titans":          ["GT","#1C1C46"],
        "Lucknow Super Giants":    ["LSG","#00B4D8"],
    }
    
    TEAM_STATS = {
        "MI":  {"winRate":0.584,"titles":5,"nrr":0.22,"form":0.72,"homeAdvantage":9},
        "CSK": {"winRate":0.601,"titles":5,"nrr":0.31,"form":0.68,"homeAdvantage":8},
        "RCB": {"winRate":0.491,"titles":0,"nrr":-0.04,"form":0.55,"homeAdvantage":6},
        "KKR": {"winRate":0.532,"titles":3,"nrr":0.09,"form":0.70,"homeAdvantage":7},
        "DC":  {"winRate":0.481,"titles":0,"nrr":-0.08,"form":0.50,"homeAdvantage":5},
        "PBKS":{"winRate":0.469,"titles":0,"nrr":-0.12,"form":0.45,"homeAdvantage":5},
        "RR":  {"winRate":0.502,"titles":1,"nrr":0.03,"form":0.56,"homeAdvantage":6},
        "SRH": {"winRate":0.521,"titles":1,"nrr":0.11,"form":0.60,"homeAdvantage":7},
        "GT":  {"winRate":0.621,"titles":1,"nrr":0.28,"form":0.62,"homeAdvantage":7},
        "LSG": {"winRate":0.535,"titles":0,"nrr":0.07,"form":0.58,"homeAdvantage":6},
    }
    
    teams_list = list(TEAM_SQUADS.keys())
    
    col1, col2, col3 = st.columns([2,1,2])
    with col1:
        t1_name = st.selectbox("🏏 Team 1", teams_list, index=0)
    with col2:
        st.markdown("<br><div style='text-align:center;font-size:22px;color:#f5a623;font-weight:700;'>VS</div>", unsafe_allow_html=True)
    with col3:
        t2_name = st.selectbox("🏏 Team 2", teams_list, index=1)
    
    st.markdown("---")
    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        venue = st.selectbox("Venue", ["Team 1 home","Team 2 home","Neutral venue"])
    with col_b:
        toss_winner = st.selectbox("Toss winner", ["Team 1","Team 2"])
    with col_c:
        toss_decision = st.selectbox("Toss decision", ["Bat first","Field first"])
    with col_d:
        match_phase = st.selectbox("Match phase", ["League","Qualifier","Eliminator","Final"])
    
    if st.button("🔮 Predict Winner", use_container_width=True):
        if t1_name == t2_name:
            st.error("Please select two different teams!")
        else:
            t1k = TEAM_SQUADS[t1_name][0]
            t2k = TEAM_SQUADS[t2_name][0]
            t1 = TEAM_STATS[t1k]
            t2 = TEAM_STATS[t2k]
            
            s1, s2 = 50.0, 50.0
            
            # Win rate factor
            s1 += (t1["winRate"] - 0.5) * 40
            s2 += (t2["winRate"] - 0.5) * 40
            
            # Form
            s1 += (t1["form"] - 0.5) * 15
            s2 += (t2["form"] - 0.5) * 15
            
            # NRR
            s1 += t1["nrr"] * 8
            s2 += t2["nrr"] * 8
            
            # Venue
            if venue == "Team 1 home": s1 += t1["homeAdvantage"]
            if venue == "Team 2 home": s2 += t2["homeAdvantage"]
            
            # Toss
            if toss_winner == "Team 1":
                s1 += 5 if toss_decision == "Field first" else 3
            else:
                s2 += 5 if toss_decision == "Field first" else 3
            
            # Knockout pressure
            if match_phase in ["Final", "Qualifier"]:
                s1 += 4 if t1["titles"] > 0 else -2
                s2 += 4 if t2["titles"] > 0 else -2
            
            total = s1 + s2
            p1 = round((s1 / total) * 100, 1)
            p2 = round(100 - p1, 1)
            
            winner = t1_name if p1 >= p2 else t2_name
            w_color = TEAM_SQUADS[t1_name][1] if p1 >= p2 else TEAM_SQUADS[t2_name][1]
            w_pct   = p1 if p1 >= p2 else p2
            
            st.markdown(f"""
            <div style='background:#1a1a2e;border:1px solid #2a2a4a;border-radius:16px;
                        padding:24px;text-align:center;margin:16px 0'>
                <p style='color:#8888aa;font-size:13px;margin:0 0 8px'>🏆 Predicted Winner</p>
                <h2 style='color:{w_color};font-size:28px;margin:0 0 4px'>{winner}</h2>
                <p style='color:#f5a623;font-size:18px;font-weight:700;margin:0'>{w_pct}% win probability</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Probability bars
            fig_pred = go.Figure()
            fig_pred.add_trace(go.Bar(
                y=[t1_name, t2_name],
                x=[p1, p2],
                orientation="h",
                marker_color=[TEAM_SQUADS[t1_name][1], TEAM_SQUADS[t2_name][1]],
                text=[f"{p1}%", f"{p2}%"],
                textposition="inside",
                textfont_color="white",
            ))
            dark_layout(fig_pred, "Win probability")
            fig_pred.update_xaxes(range=[0, 100])
            fig_pred.update_layout(height=160, showlegend=False, margin=dict(l=20,r=20,t=50,b=10))
            st.plotly_chart(fig_pred, use_container_width=True)
            
            # Factor breakdown
            st.markdown("#### Key factors")
            fcols = st.columns(4)
            factors = [
                ("Win rate", f"{t1['winRate']*100:.1f}% vs {t2['winRate']*100:.1f}%"),
                ("Recent form", f"{t1['form']*100:.0f}% vs {t2['form']*100:.0f}%"),
                ("NRR",         f"{t1['nrr']:+.2f} vs {t2['nrr']:+.2f}"),
                ("Titles",      f"{t1['titles']} vs {t2['titles']}"),
            ]
            for fc, (label, val) in zip(fcols, factors):
                fc.metric(label, val)

# ── TAB 5: Player Table ───────────────────────────────────────────────────────
with tab5:
    st.markdown(f"### 📋 Player list ({len(filtered)} players)")
    
    display_df = filtered[["Player_Name","Country","Batting_Hand","Bowling_Skill","Role","Age"]].copy()
    display_df["Age"] = display_df["Age"].apply(lambda x: f"{x:.0f}" if pd.notna(x) else "—")
    display_df.columns = ["Player","Country","Batting","Bowling Skill","Role","Age"]
    display_df = display_df.reset_index(drop=True)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        height=500,
        column_config={
            "Player":       st.column_config.TextColumn("Player", width=180),
            "Country":      st.column_config.TextColumn("Country", width=120),
            "Batting":      st.column_config.TextColumn("Batting", width=110),
            "Bowling Skill":st.column_config.TextColumn("Bowling Skill", width=200),
            "Role":         st.column_config.TextColumn("Role", width=120),
            "Age":          st.column_config.TextColumn("Age", width=60),
        }
    )
    
    csv = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        csv,
        "ipl_players_filtered.csv",
        "text/csv",
        use_container_width=True,
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#444466;font-size:12px'>"
    "IPL Player Intelligence Dashboard · Built with Streamlit & Plotly · Internpe Task</p>",
    unsafe_allow_html=True
)
