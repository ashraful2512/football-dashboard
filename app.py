import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="Football Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        color: #1f77b4 !important;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .section-header {
        font-size: 1.8rem !important;
        font-weight: 600 !important;
        color: #2ecc71 !important;
        margin: 1.5rem 0 1rem 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .dataframe-container {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .chart-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .sidebar-section {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("data/players.csv")
    except FileNotFoundError:
        import subprocess
        subprocess.run(["python", "fetch_data.py"], capture_output=True)
        try:
            df = pd.read_csv("data/players.csv")
        except FileNotFoundError:
            subprocess.run(["python", "generate_data.py"], capture_output=True)
            df = pd.read_csv("data/players.csv")
    df["Goals per 90"] = (df["Goals"] / df["Minutes Played"] * 90).round(2)
    df["Assists per 90"] = (df["Assists"] / df["Minutes Played"] * 90).round(2)
    df["Goal Contributions"] = df["Goals"] + df["Assists"]
    df["Value for Money"] = ((df["Goals"] + df["Assists"]) / (df["Salary"] / 1e6)).round(3)
    df["Shot Accuracy"] = (df["Goals"] / df["Shots"].replace(0, 1) * 100).round(1)
    df["Market Value (M)"] = (df["Market Value"] / 1e6).round(2)
    df["Salary (K/wk)"] = (df["Salary"] / 52000).round(1)
    
    # Add goalkeeper-specific metrics
    import numpy as np
    import random
    
    # For goalkeepers, generate realistic keeper stats
    keeper_mask = df["Position"] == "Goalkeeper"
    np.random.seed(42)  # For consistent results
    
    # Clean Sheets: Based on matches played and pass accuracy (better keepers = more clean sheets)
    df.loc[keeper_mask, "Clean Sheets"] = np.random.randint(
        (df.loc[keeper_mask, "Matches"] * 0.2).astype(int), 
        (df.loc[keeper_mask, "Matches"] * 0.6).astype(int) + 1
    )
    
    # Saves per game: Higher for better keepers (correlated with pass accuracy)
    df.loc[keeper_mask, "Saves per Game"] = (
        df.loc[keeper_mask, "Pass Accuracy"] / 100 * np.random.uniform(2.5, 4.5, keeper_mask.sum())
    ).round(1)
    
    # Total Saves: Saves per game * matches played
    df.loc[keeper_mask, "Total Saves"] = (
        df.loc[keeper_mask, "Saves per Game"] * df.loc[keeper_mask, "Matches"]
    ).astype(int)
    
    # Save Percentage: Based on pass accuracy and some randomness
    df.loc[keeper_mask, "Save Percentage"] = (
        df.loc[keeper_mask, "Pass Accuracy"] * np.random.uniform(0.85, 1.05, keeper_mask.sum())
    ).clip(60, 90).round(1)
    
    # For non-goalkeepers, set keeper stats to 0 or NaN
    df.loc[~keeper_mask, "Clean Sheets"] = 0
    df.loc[~keeper_mask, "Saves per Game"] = 0
    df.loc[~keeper_mask, "Total Saves"] = 0
    df.loc[~keeper_mask, "Save Percentage"] = 0
    return df

df = load_data()

BLUE = "#1f77b4"
GREEN = "#2ecc71"
RED = "#e74c3c"
GOLD = "#f39c12"
PURPLE = "#9b59b6"

def format_value(val):
    if val >= 1e8:
        return f"€{val/1e6:.0f}M"
    elif val >= 1e6:
        return f"€{val/1e6:.1f}M"
    else:
        return f"€{val/1e3:.0f}K"

def radar_chart(players_data, categories, title=""):
    fig = go.Figure()
    for _, row in players_data.iterrows():
        values = [row[c] for c in categories]
        max_vals = [df[c].max() for c in categories]
        norm = [v/m*100 if m > 0 else 0 for v, m in zip(values, max_vals)]
        norm.append(norm[0])
        cats = categories + [categories[0]]
        fig.add_trace(go.Scatterpolar(
            r=norm,
            theta=cats,
            fill='toself',
            name=row["Player Name"],
            opacity=0.7
        ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title=title,
        height=450,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white")
    )
    return fig

with st.sidebar:
    st.markdown("## ⚽ Football Analytics")
    st.markdown("---")
    
    # Navigation section with enhanced styling
    st.markdown("### 📍 Navigation")
    page = st.selectbox(
        "Navigate",
        [
            "Home Dashboard",
            "Player Analytics",
            "Compare Players",
            "Top Players",
            "Club Analytics",
            "Position Analytics",
            "Value for Money",
            "Age vs Performance",
            "Nationality Analytics",
            "Advanced Insights"
        ],
        label_visibility="collapsed"
    )
    st.markdown("---")
    
    # Filters section with enhanced styling
    st.markdown("### 🔍 Filters")
    
    # League filter
    leagues = ["All"] + sorted(df["League"].unique().tolist())
    sel_league = st.selectbox("🏆 League", leagues)
    if sel_league != "All":
        fdf = df[df["League"] == sel_league]
    else:
        fdf = df.copy()
    
    # Club filter
    clubs_list = ["All"] + sorted(fdf["Club"].unique().tolist())
    sel_club = st.selectbox("⚽ Club", clubs_list)
    if sel_club != "All":
        fdf = fdf[fdf["Club"] == sel_club]
    
    # Position filter
    positions_list = ["All"] + sorted(fdf["Position"].unique().tolist())
    sel_pos = st.selectbox("👤 Position", positions_list)
    if sel_pos != "All":
        fdf = fdf[fdf["Position"] == sel_pos]
    
    # Age range filter
    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    age_range = st.slider("🎂 Age Range", age_min, age_max, (age_min, age_max))
    fdf = fdf[(fdf["Age"] >= age_range[0]) & (fdf["Age"] <= age_range[1])]
    
    # Market value filter
    mv_min, mv_max = float(df["Market Value (M)"].min()), float(df["Market Value (M)"].max())
    mv_range = st.slider("💰 Market Value (M€)", mv_min, mv_max, (mv_min, mv_max))
    fdf = fdf[(fdf["Market Value (M)"] >= mv_range[0]) & (fdf["Market Value (M)"] <= mv_range[1])]
    
    # Filter summary with enhanced styling
    st.markdown("---")
    st.markdown("### 📊 Results")
    st.markdown(f"**{len(fdf)} players** match current filters")
    
    # Quick stats section
    if len(fdf) > 0:
        st.markdown("### 📈 Quick Stats")
        st.metric("Avg Age", f"{fdf['Age'].mean():.1f}")
        st.metric("Avg Value", f"€{fdf['Market Value (M)'].mean():.1f}M")
        st.metric("Total Goals", int(fdf["Goals"].sum()))

if page == "Home Dashboard":
    # === HEADER SECTION ===
    st.markdown('<div class="main-header">🏆 Football Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown("*Comprehensive analysis of player and club performance across top European leagues*")
    st.markdown("---")
    
    # === KEY METRICS SECTION ===
    with st.container():
        st.markdown('<div class="section-header">📊 Key Metrics</div>', unsafe_allow_html=True)
        
        # Enhanced metrics display
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown("""
            <div class="metric-card">
                <div style="font-size: 1.2rem; font-weight: bold;">👥 Players</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{}</div>
            </div>
            """.format(len(fdf)), unsafe_allow_html=True)
        with c2:
            st.markdown("""
            <div class="metric-card">
                <div style="font-size: 1.2rem; font-weight: bold;">🏢 Clubs</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{}</div>
            </div>
            """.format(fdf["Club"].nunique()), unsafe_allow_html=True)
        with c3:
            total_val = fdf["Market Value"].sum()
            st.markdown("""
            <div class="metric-card">
                <div style="font-size: 1.2rem; font-weight: bold;">💰 Market Value</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{}</div>
            </div>
            """.format(format_value(total_val)), unsafe_allow_html=True)
        with c4:
            st.markdown("""
            <div class="metric-card">
                <div style="font-size: 1.2rem; font-weight: bold;">🎂 Age</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{}</div>
            </div>
            """.format(f"{fdf['Age'].mean():.1f}"), unsafe_allow_html=True)
        with c5:
            st.markdown("""
            <div class="metric-card">
                <div style="font-size: 1.2rem; font-weight: bold;">⚽ Goals</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{}</div>
            </div>
            """.format(int(fdf["Goals"].sum())), unsafe_allow_html=True)
    st.markdown("---")
    
    # === FILTERED PLAYERS SECTION ===
    with st.container():
        st.markdown('<div class="section-header">📋 Player Database</div>', unsafe_allow_html=True)
        
        if len(fdf) > 0:
            # Enhanced filter summary
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 1rem; border-radius: 10px; margin: 1rem 0; color: white; text-align: center;">
                <div style="font-size: 1.2rem; font-weight: bold;">📊 Filter Results</div>
                <div style="font-size: 1.5rem; font-weight: 700;">{len(fdf)} Players</div>
                <div style="font-size: 0.9rem; opacity: 0.9;">Matching your criteria</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Prepare player data for display
            display_columns = [
                "Player Name", "Club", "League", "Position", "Age", 
                "Goals", "Assists", "Market Value (M)", "Salary (K/wk)"
            ]
            
            # Sort by market value (descending) for better visibility
            display_df = fdf[display_columns].sort_values("Market Value (M)", ascending=False)
            
            # Rename columns for better display
            display_df = display_df.rename(columns={
                "Player Name": "Player",
                "Market Value (M)": "Value (M€)",
                "Salary (K/wk)": "Salary (K/week)"
            })
            
            # Enhanced dataframe display
            st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400,
                column_config={
                    "Player": st.column_config.TextColumn(
                        "👤 Player", 
                        width="large",
                        help="Player name"
                    ),
                    "Club": st.column_config.TextColumn(
                        "🏢 Club", 
                        width="medium",
                        help="Current club"
                    ),
                    "League": st.column_config.TextColumn(
                        "🏆 League", 
                        width="medium",
                        help="League competition"
                    ),
                    "Position": st.column_config.TextColumn(
                        "📍 Position", 
                        width="small",
                        help="Playing position"
                    ),
                    "Age": st.column_config.NumberColumn(
                        "🎂 Age", 
                        format="%d",
                        help="Player age"
                    ),
                    "Goals": st.column_config.NumberColumn(
                        "⚽ Goals", 
                        format="%d",
                        help="Total goals scored"
                    ),
                    "Assists": st.column_config.NumberColumn(
                        "🎯 Assists", 
                        format="%d",
                        help="Total assists made"
                    ),
                    "Value (M€)": st.column_config.NumberColumn(
                        "💰 Value (M€)", 
                        format="%.1f",
                        help="Market value in millions"
                    ),
                    "Salary (K/week)": st.column_config.NumberColumn(
                        "💵 Salary (K/week)", 
                        format="%.1f",
                        help="Weekly salary in thousands"
                    )
                }
            )
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); 
                        padding: 1rem; border-radius: 10px; margin: 1rem 0; color: white; text-align: center;">
                <div style="font-size: 1.2rem; font-weight: bold;">⚠️ No Results</div>
                <div style="font-size: 1rem;">No players match the current filters. Try adjusting your filter criteria.</div>
            </div>
            """, unsafe_allow_html=True)
    
    # === ANALYTICS CHARTS SECTION ===
    st.markdown('<div class="section-header">📈 Analytics & Insights</div>', unsafe_allow_html=True)
    
    # Row 1: League and Position Analysis
    col1, col2 = st.columns(2)
    with col1:
        with st.container():
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown("### ⚽ Goals by League")
            league_goals = fdf.groupby("League")["Goals"].sum().sort_values(ascending=False).reset_index()
            fig = px.bar(league_goals, x="League", y="Goals", color="Goals",
                         color_continuous_scale="Blues", text="Goals",
                         title="Total Goals by League")
            fig.update_traces(textposition="outside")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        with st.container():
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown("### 👥 Position Distribution")
            pos_dist = fdf["Position"].value_counts()
            fig = px.pie(pos_dist, names=pos_dist.index, values=pos_dist.values,
                         color_discrete_sequence=px.colors.qualitative.Set2, 
                         hole=0.4,
                         title="Players by Position")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                font=dict(color="white"),
                showlegend=True,
                height=400,
                legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.01)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Row 2: Club and Age Analysis
    col3, col4 = st.columns(2)
    with col3:
        with st.container():
            st.markdown("### 💰 Top 10 Clubs by Market Value")
            club_val = df.groupby("Club")["Market Value"].sum().sort_values(ascending=False).head(10).reset_index()
            club_val["Market Value (M)"] = (club_val["Market Value"] / 1e6).round(1)
            fig = px.bar(club_val, x="Market Value (M)", y="Club", orientation="h",
                         color="Market Value (M)", color_continuous_scale="Viridis",
                         text="Market Value (M)",
                         title="Club Market Value Rankings")
            fig.update_traces(texttemplate="%{text}M", textposition="outside")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        with st.container():
            st.markdown("### 🎂 Player Distribution by Age")
            age_bins = [18, 23, 28, 33, 38, 50]
            age_labels = ["18-22", "23-27", "28-32", "33-37", "38-49"]
            fdf["Age Group"] = pd.cut(fdf["Age"], bins=age_bins, labels=age_labels, right=False)
            age_dist = fdf["Age Group"].value_counts().sort_index()
            fig = px.bar(age_dist, x=age_dist.values, y=age_dist.index,
                         orientation="h", color_discrete_sequence=px.colors.qualitative.Set3,
                         title="Age Group Distribution")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

elif page == "Player Analytics":
    # === PAGE HEADER ===
    st.markdown("# 👤 Player Analytics")
    st.markdown("*Detailed player analysis and performance metrics*")
    st.markdown("---")
    
    # === PLAYER SEARCH SECTION ===
    with st.container():
        st.markdown("## 🔍 Player Search")
        player_list = sorted(fdf["Player Name"].unique().tolist())
        selected_player = st.selectbox(
            "Select a player to analyze:", 
            player_list, 
            key="player_search",
            help="Choose a player to view detailed statistics and performance metrics"
        )
    
    if selected_player:
        p = fdf[fdf["Player Name"] == selected_player].iloc[0]
        
        # === PLAYER PROFILE SECTION ===
        st.markdown("---")
        with st.container():
            st.markdown("## 📋 Player Profile")
            
            # Player Basic Info
            col1, col2, col3 = st.columns([1, 2, 2])
            with col1:
                st.markdown("### 👤 Basic Info")
                st.markdown(f"**{p['Player Name']}**")
                st.markdown(f"🏢 {p['Club']}")
                st.markdown(f"🏆 {p['League']}")
                st.markdown(f"🌍 {p['Nationality']}")
                st.markdown(f"� {p['Position']}")
                st.markdown(f"🎂 {p['Age']} years")
                
            with col2:
                st.markdown("### 💰 Financial")
                st.metric("Market Value", format_value(p['Market Value']))
                st.metric("Weekly Salary", format_value(p['Salary']))
                
            with col3:
                st.markdown("### ⚽ Playing Time")
                st.metric("Matches", int(p['Matches']))
                st.metric("Minutes", int(p['Minutes Played']))
                st.metric("Minutes/Match", f"{int(p['Minutes Played']/p['Matches']) if p['Matches'] > 0 else 0}")
        with col2:
            if p["Position"] == "Goalkeeper":
                st.markdown("### Goalkeeper Stats")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Clean Sheets", int(p["Clean Sheets"]))
                    st.metric("Save %", f"{p['Save Percentage']}%")
                    st.metric("Total Saves", int(p["Total Saves"]))
                with c2:
                    st.metric("Saves / Game", p["Saves per Game"])
                    st.metric("Pass Acc%", f"{p['Pass Accuracy']}%")
                    st.metric("Matches", int(p["Matches"]))
                with c3:
                    st.metric("Minutes", int(p["Minutes Played"]))
                    st.metric("Interceptions", int(p["Interceptions"]))
                    st.metric("Tackles", int(p["Tackles"]))
            else:
                st.markdown("### Performance Stats")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Goals", int(p["Goals"]))
                    st.metric("Assists", int(p["Assists"]))
                    st.metric("Shots", int(p["Shots"]))
                with c2:
                    st.metric("Goals / 90", p["Goals per 90"])
                    st.metric("Assists / 90", p["Assists per 90"])
                    st.metric("Shot Acc%", f"{p['Shot Accuracy']}%")
                with c3:
                    st.metric("Pass Acc%", f"{p['Pass Accuracy']}%")
                    st.metric("Matches", int(p["Matches"]))
                    st.metric("Minutes", int(p["Minutes Played"]))
                st.markdown("### Defensive Stats")
                c4, c5, c6 = st.columns(3)
                with c4:
                    st.metric("Tackles", int(p["Tackles"]))
                with c5:
                    st.metric("Interceptions", int(p["Interceptions"]))
                with c6:
                    st.metric("Dribbles", int(p["Dribbles"]))
        with col3:
            st.markdown("### Radar Chart")
            # Position-specific radar chart categories
            if p["Position"] == "Striker":
                radar_cats = ["Goals", "Assists", "Shots", "Dribbles", "Shot Accuracy", "Goals per 90"]
            elif p["Position"] == "Midfielder":
                radar_cats = ["Goals", "Assists", "Pass Accuracy", "Dribbles", "Tackles", "Goals per 90"]
            elif p["Position"] == "Defender":
                radar_cats = ["Tackles", "Interceptions", "Pass Accuracy", "Goals", "Assists", "Dribbles"]
            else:  # Goalkeeper
                radar_cats = ["Clean Sheets", "Save Percentage", "Total Saves", "Saves per Game", "Pass Accuracy", "Interceptions"]
            fig = radar_chart(pd.DataFrame([p]), radar_cats, title=f"{p['Player Name']} Profile")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("---")
        st.subheader(f"How {p['Player Name']} ranks in their position")
        pos_players = fdf[fdf["Position"] == p["Position"]]
        
        # Position-specific metrics for ranking
        if p["Position"] == "Striker":
            metrics = ["Goals", "Assists", "Shots", "Goals per 90", "Shot Accuracy"]
        elif p["Position"] == "Midfielder":
            metrics = ["Goals", "Assists", "Pass Accuracy", "Dribbles", "Goals per 90"]
        elif p["Position"] == "Defender":
            metrics = ["Tackles", "Interceptions", "Pass Accuracy", "Goals", "Assists"]
        else:  # Goalkeeper
            metrics = ["Clean Sheets", "Save Percentage", "Total Saves", "Saves per Game", "Pass Accuracy"]
        
        # Create individual gauge charts for each metric
        cols = st.columns(len(metrics))
        for i, m in enumerate(metrics):
            rank = (pos_players[m] > p[m]).sum() + 1
            total = len(pos_players)
            percentile = round((1 - rank / total) * 100, 1)
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=percentile,
                title={'text': f"{m}<br><span style='font-size:0.8em'>Rank {rank}/{total}</span>"},
                gauge=dict(
                    axis=dict(range=[0, 100]),
                    bar=dict(color=GREEN),
                    steps=[
                        dict(range=[0, 50], color="#2c3e50"),
                        dict(range=[50, 75], color="#34495e"),
                        dict(range=[75, 100], color="#1a252f")
                    ],
                    threshold=dict(line=dict(color="red", width=4), thickness=0.75, value=90)
                ),
                number=dict(suffix="%", font=dict(size=16, color="white")),
            ))
            fig.update_layout(
                height=250,
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            with cols[i]:
                st.plotly_chart(fig, use_container_width=True)

elif page == "Compare Players":
    st.title("Compare Players")
    player_list = sorted(fdf["Player Name"].unique().tolist())
    col1, col2 = st.columns(2)
    with col1:
        p1_name = st.selectbox("Player 1", player_list, index=0)
    with col2:
        p2_name = st.selectbox("Player 2", player_list, index=min(1, len(player_list)-1))
    if p1_name and p2_name and p1_name != p2_name:
        p1 = fdf[fdf["Player Name"] == p1_name].iloc[0]
        p2 = fdf[fdf["Player Name"] == p2_name].iloc[0]
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"### {p1['Player Name']}")
            st.markdown(f"{p1['Club']} | {p1['League']} | {p1['Position']} | Age {p1['Age']}")
            st.markdown(f"Market Value: **{format_value(p1['Market Value'])}**")
        with col2:
            st.markdown(f"### {p2['Player Name']}")
            st.markdown(f"{p2['Club']} | {p2['League']} | {p2['Position']} | Age {p2['Age']}")
            st.markdown(f"Market Value: **{format_value(p2['Market Value'])}**")
        compare_metrics = ["Goals", "Assists", "Pass Accuracy", "Dribbles", "Tackles", "Market Value (M)"]
        p1_vals = [p1[m] if m != "Market Value (M)" else p1["Market Value (M)"] for m in compare_metrics]
        p2_vals = [p2[m] if m != "Market Value (M)" else p2["Market Value (M)"] for m in compare_metrics]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name=p1_name, x=compare_metrics, y=p1_vals,
            marker_color=BLUE, opacity=0.85
        ))
        fig.add_trace(go.Bar(
            name=p2_name, x=compare_metrics, y=p2_vals,
            marker_color=RED, opacity=0.85
        ))
        fig.update_layout(
            barmode="group",
            title="Head-to-Head Comparison",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
        col3, col4 = st.columns(2)
        with col3:
            radar_cats = ["Goals", "Assists", "Dribbles", "Tackles", "Interceptions", "Pass Accuracy"]
            fig = radar_chart(pd.DataFrame([p1, p2]), radar_cats, "Radar Comparison")
            st.plotly_chart(fig, use_container_width=True)
        with col4:
            st.markdown("### Stats Breakdown")
            comparison_data = []
            for m in ["Goals", "Assists", "Shots", "Pass Accuracy", "Dribbles",
                       "Tackles", "Interceptions", "Yellow Cards", "Goals per 90", "Assists per 90"]:
                v1 = round(float(p1[m]), 2)
                v2 = round(float(p2[m]), 2)
                winner = p1_name if v1 > v2 else (p2_name if v2 > v1 else "Draw")
                comparison_data.append({"Metric": m, p1_name: v1, p2_name: v2, "Better": winner})
            comp_df = pd.DataFrame(comparison_data)
            st.dataframe(comp_df.set_index("Metric"), use_container_width=True)

elif page == "Top Players":
    st.title("Top Players Dashboard")
    tabs = st.tabs(["Goal Scorers", "Assisters", "Passers", "Defenders", "Goalkeepers", "Young Talents"])
    with tabs[0]:
        st.subheader("Top 10 Goal Scorers")
        top_scorers = fdf.nlargest(10, "Goals")[["Player Name", "Club", "League", "Goals", "Assists", "Matches", "Goals per 90"]].reset_index(drop=True)
        top_scorers.index += 1
        fig = px.bar(top_scorers, x="Goals", y="Player Name", orientation="h",
                     color="Goals", color_continuous_scale="Reds",
                     text="Goals", hover_data=["Club", "League"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_scorers, use_container_width=True)
    with tabs[1]:
        st.subheader("Top 10 Assisters")
        top_assists = fdf.nlargest(10, "Assists")[["Player Name", "Club", "League", "Assists", "Goals", "Matches", "Assists per 90"]].reset_index(drop=True)
        top_assists.index += 1
        fig = px.bar(top_assists, x="Assists", y="Player Name", orientation="h",
                     color="Assists", color_continuous_scale="Blues",
                     text="Assists", hover_data=["Club", "League"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_assists, use_container_width=True)
    with tabs[2]:
        st.subheader("Top 10 Passers")
        top_passers = fdf.nlargest(10, "Pass Accuracy")[["Player Name", "Club", "Position", "Pass Accuracy", "Matches", "Goals", "Assists"]].reset_index(drop=True)
        top_passers.index += 1
        fig = px.bar(top_passers, x="Pass Accuracy", y="Player Name", orientation="h",
                     color="Pass Accuracy", color_continuous_scale="Greens",
                     text="Pass Accuracy", hover_data=["Club", "Position"])
        fig.update_traces(texttemplate="%{text}%")
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False,
                          xaxis=dict(range=[80, 100]))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_passers, use_container_width=True)
    with tabs[3]:
        st.subheader("Top 10 Defenders")
        defenders = fdf[fdf["Position"] == "Defender"].copy()
        defenders["Defensive Score"] = defenders["Tackles"] + defenders["Interceptions"]
        top_def = defenders.nlargest(10, "Defensive Score")[["Player Name", "Club", "League", "Tackles", "Interceptions", "Defensive Score", "Pass Accuracy"]].reset_index(drop=True)
        top_def.index += 1
        fig = px.bar(top_def, x="Defensive Score", y="Player Name", orientation="h",
                     color="Defensive Score", color_continuous_scale="Purples",
                     text="Defensive Score", hover_data=["Club", "League"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_def, use_container_width=True)
    with tabs[4]:
        st.subheader("Top 10 Goalkeepers")
        goalkeepers = fdf[fdf["Position"] == "Goalkeeper"].copy()
        goalkeepers["Keeper Score"] = (
            goalkeepers["Clean Sheets"] * 2 + 
            goalkeepers["Save Percentage"] / 10 + 
            goalkeepers["Total Saves"] / 20
        )
        top_gk = goalkeepers.nlargest(10, "Keeper Score")[
            ["Player Name", "Club", "League", "Clean Sheets", "Save Percentage", "Total Saves", "Saves per Game", "Keeper Score"]
        ].reset_index(drop=True)
        top_gk.index += 1
        fig = px.bar(top_gk, x="Keeper Score", y="Player Name", orientation="h",
                     color="Keeper Score", color_continuous_scale="Greens",
                     text="Keeper Score", hover_data=["Club", "League", "Clean Sheets", "Save Percentage"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_gk, use_container_width=True)
    with tabs[5]:
        st.subheader("Young Talents (Under 23)")
        young = fdf[fdf["Age"] < 23].copy()
        young["Performance Score"] = young["Goals"] + young["Assists"] * 0.8
        top_young = young.nlargest(10, "Performance Score")[["Player Name", "Club", "Age", "Position", "Goals", "Assists", "Market Value (M)", "Performance Score"]].reset_index(drop=True)
        top_young.index += 1
        fig = px.scatter(young, x="Age", y="Performance Score", size="Market Value (M)",
                         color="Position", hover_name="Player Name",
                         hover_data=["Club", "Goals", "Assists"],
                         title="Young Talent Map",
                         color_discrete_sequence=px.colors.qualitative.Set1)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_young, use_container_width=True)

elif page == "Club Analytics":
    st.title("Club Analytics")
    clubs_list = sorted(fdf["Club"].unique().tolist())
    sel = st.selectbox("Select Club", clubs_list)
    club_data = fdf[fdf["Club"] == sel]
    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Squad Size", len(club_data))
    with c2:
        total_val = club_data["Market Value"].sum()
        st.metric("Total Squad Value", format_value(total_val))
    with c3:
        st.metric("Avg Squad Age", f"{club_data['Age'].mean():.1f}")
    with c4:
        st.metric("Total Goals", int(club_data["Goals"].sum()))
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Position Distribution")
        fig = px.pie(club_data, names="Position",
                     color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Top 5 Players by Market Value")
        top5 = club_data.nlargest(5, "Market Value")[["Player Name", "Position", "Market Value (M)", "Goals", "Assists"]]
        fig = px.bar(top5, x="Market Value (M)", y="Player Name", orientation="h",
                     color="Position", text="Market Value (M)",
                     color_discrete_sequence=px.colors.qualitative.Set1)
        fig.update_traces(texttemplate="€%{text}M")
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader(f"Full Squad — {sel}")
    st.dataframe(
        club_data[["Player Name", "Age", "Nationality", "Position", "Matches",
                   "Goals", "Assists", "Pass Accuracy", "Market Value (M)", "Salary (K/wk)"]].sort_values("Market Value (M)", ascending=False).reset_index(drop=True),
        use_container_width=True
    )

elif page == "Position Analytics":
    st.title("Position Analytics")
    pos = st.radio("Select Position", ["Striker", "Midfielder", "Defender", "Goalkeeper"], horizontal=True)
    pos_data = fdf[fdf["Position"] == pos]
    st.markdown(f"**{len(pos_data)} {pos}s** in current filter")
    st.markdown("---")
    if pos == "Striker":
        metrics = ["Goals", "Assists", "Shots", "Goals per 90", "Shot Accuracy"]
    elif pos == "Midfielder":
        metrics = ["Goals", "Assists", "Pass Accuracy", "Dribbles", "Goals per 90", "Assists per 90"]
    elif pos == "Defender":
        metrics = ["Tackles", "Interceptions", "Pass Accuracy", "Goals", "Assists"]
    else:  # Goalkeeper
        metrics = ["Clean Sheets", "Save Percentage", "Total Saves", "Saves per Game", "Pass Accuracy"]
    col1, col2 = st.columns(2)
    with col1:
        primary_metric = metrics[0]
        st.subheader(f"Top 10 {pos}s by {primary_metric}")
        top_pos = pos_data.nlargest(10, primary_metric)[["Player Name", "Club", "League"] + metrics].reset_index(drop=True)
        top_pos.index += 1
        fig = px.bar(top_pos, x=primary_metric, y="Player Name", orientation="h",
                     color=primary_metric, color_continuous_scale="Oranges",
                     text=primary_metric, hover_data=["Club", "League"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader(f"Distribution — {metrics[0]}")
        fig = px.histogram(pos_data, x=metrics[0], nbins=25,
                           color_discrete_sequence=[GOLD])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader(f"Stats Heatmap — Top 20 {pos}s")
    top20 = pos_data.nlargest(20, metrics[0])
    heat_data = top20[["Player Name"] + metrics].set_index("Player Name")
    normalized = (heat_data - heat_data.min()) / (heat_data.max() - heat_data.min())
    fig = px.imshow(normalized.T, text_auto=".2f",
                    color_continuous_scale="RdYlGn",
                    aspect="auto")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="white"), height=350)
    st.plotly_chart(fig, use_container_width=True)

elif page == "Value for Money":
    st.title("Value for Money Analytics")
    st.markdown("*Find undervalued players using efficiency metrics*")
    vdf = fdf[fdf["Salary"] > 0].copy()
    vdf["Efficiency Score"] = ((vdf["Goals"] + vdf["Assists"]) / (vdf["Salary"] / 1e6)).round(3)
    vdf["Rating/Value"] = (vdf["Goal Contributions"] / vdf["Market Value (M)"]).round(4)
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 15 Most Efficient Players")
        top_vfm = vdf[vdf["Goals"] + vdf["Assists"] > 2].nlargest(15, "Efficiency Score")[
            ["Player Name", "Club", "Position", "Goals", "Assists", "Salary (K/wk)", "Market Value (M)", "Efficiency Score"]
        ].reset_index(drop=True)
        top_vfm.index += 1
        fig = px.bar(top_vfm, x="Efficiency Score", y="Player Name", orientation="h",
                     color="Efficiency Score", color_continuous_scale="YlGn",
                     text="Efficiency Score", hover_data=["Club", "Goals", "Assists"])
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Market Value vs Goals + Assists")
        bubble = vdf[vdf["Goal Contributions"] > 0]
        fig = px.scatter(bubble, x="Market Value (M)", y="Goal Contributions",
                         color="Position", size="Efficiency Score",
                         hover_name="Player Name",
                         hover_data=["Club", "Salary (K/wk)"],
                         color_discrete_sequence=px.colors.qualitative.Set1)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Undervalued Players by Position")
    pos_tabs = st.tabs(["Strikers", "Midfielders", "Defenders", "Goalkeepers"])
    for tab, pos in zip(pos_tabs, ["Striker", "Midfielder", "Defender", "Goalkeeper"]):
        with tab:
            if pos == "Goalkeeper":
                # Goalkeeper-specific analysis using keeper metrics
                gkeepers = vdf[vdf["Position"] == "Goalkeeper"].copy()
                gkeepers["Keeper Efficiency"] = (
                    gkeepers["Clean Sheets"] * 3 + 
                    gkeepers["Save Percentage"] / 5 + 
                    gkeepers["Total Saves"] / 50
                ).round(3)
                pdata = gkeepers.nlargest(10, "Keeper Efficiency")
                fig = px.scatter(pdata, x="Salary (K/wk)", y="Clean Sheets",
                                 size="Save Percentage", color="Keeper Efficiency",
                                 hover_name="Player Name",
                                 color_continuous_scale="RdYlGn",
                                 title=f"Salary vs Clean Sheets — {pos}s")
            else:
                # Field player analysis
                pdata = vdf[(vdf["Position"] == pos) & (vdf["Goal Contributions"] > 0)].nlargest(10, "Efficiency Score")
                fig = px.scatter(pdata, x="Salary (K/wk)", y="Goal Contributions",
                                 size="Market Value (M)", color="Efficiency Score",
                                 hover_name="Player Name",
                                 color_continuous_scale="RdYlGn",
                                 title=f"Salary vs Output — {pos}s")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font=dict(color="white"))
            st.plotly_chart(fig, use_container_width=True)

elif page == "Age vs Performance":
    st.title("Age vs Performance Analysis")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Age vs Goals")
        fig = px.scatter(fdf, x="Age", y="Goals", color="Position",
                         size="Market Value (M)", hover_name="Player Name",
                         trendline="lowess",
                         color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Age vs Assists")
        fig = px.scatter(fdf, x="Age", y="Assists", color="Position",
                         size="Market Value (M)", hover_name="Player Name",
                         trendline="lowess",
                         color_discrete_sequence=px.colors.qualitative.Set1)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Age vs Market Value")
        fig = px.scatter(fdf, x="Age", y="Market Value (M)", color="Position",
                         hover_name="Player Name",
                         trendline="lowess",
                         color_discrete_sequence=px.colors.qualitative.Vivid)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        st.subheader("Avg Goals by Age Group")
        fdf["Age Group"] = pd.cut(fdf["Age"], bins=[15, 20, 23, 27, 30, 33, 40],
                                   labels=["U21", "21-23", "23-27", "27-30", "30-33", "33+"])
        age_perf = fdf.groupby("Age Group", observed=True)[["Goals", "Assists", "Market Value (M)"]].mean().round(2).reset_index()
        fig = px.bar(age_perf, x="Age Group", y=["Goals", "Assists"],
                     barmode="group",
                     color_discrete_sequence=[RED, BLUE],
                     title="Avg Goals & Assists by Age Group")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Performance Correlation Matrix")
    corr_cols = ["Age", "Goals", "Assists", "Pass Accuracy", "Dribbles", "Tackles", "Market Value (M)", "Salary (K/wk)"]
    corr = fdf[corr_cols].corr().round(2)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu",
                    zmin=-1, zmax=1, aspect="auto")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"), height=450)
    st.plotly_chart(fig, use_container_width=True)

elif page == "Nationality Analytics":
    st.title("Nationality Analytics")
    nat_stats = fdf.groupby("Nationality").agg(
        Players=("Player Name", "count"),
        Goals=("Goals", "sum"),
        Assists=("Assists", "sum"),
        Avg_Market_Value=("Market Value (M)", "mean"),
        Total_Market_Value=("Market Value (M)", "sum")
    ).reset_index().sort_values("Players", ascending=False)
    nat_stats.columns = ["Nationality", "Players", "Goals", "Assists", "Avg Market Value (M)", "Total Market Value (M)"]
    nat_stats = nat_stats.round(2)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top Countries by Players")
        top_nat = nat_stats.head(15)
        fig = px.bar(top_nat, x="Players", y="Nationality", orientation="h",
                     color="Players", color_continuous_scale="Blues",
                     text="Players")
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Goals by Nationality")
        top_goal_nat = nat_stats.head(15)
        fig = px.bar(top_goal_nat, x="Goals", y="Nationality", orientation="h",
                     color="Goals", color_continuous_scale="Reds",
                     text="Goals")
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Total Market Value by Nation")
        top_mv = nat_stats.nlargest(12, "Total Market Value (M)")
        fig = px.pie(top_mv, names="Nationality", values="Total Market Value (M)",
                     color_discrete_sequence=px.colors.qualitative.Set3,
                     hole=0.35)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        st.subheader("Avg Market Value per Player by Nation")
        top_avg = nat_stats[nat_stats["Players"] >= 3].nlargest(12, "Avg Market Value (M)")
        fig = px.bar(top_avg, x="Avg Market Value (M)", y="Nationality", orientation="h",
                     color="Avg Market Value (M)", color_continuous_scale="YlOrRd",
                     text="Avg Market Value (M)")
        fig.update_traces(texttemplate="€%{text}M")
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="white"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Nationality Stats Table")
    st.dataframe(nat_stats.reset_index(drop=True), use_container_width=True)

elif page == "Advanced Insights":
    st.title("Advanced Insights & Recommendations")
    st.markdown("---")
    strikers = fdf[fdf["Position"] == "Striker"]
    best_striker = strikers.loc[strikers["Goals per 90"].idxmax()] if len(strikers) > 0 else None
    mids = fdf[fdf["Position"] == "Midfielder"]
    mids_w_goals = mids[mids["Goal Contributions"] > 0].copy()
    if len(mids_w_goals) > 0:
        mids_w_goals["VFM"] = (mids_w_goals["Goal Contributions"] / mids_w_goals["Market Value (M)"]).round(4)
        underval_mid = mids_w_goals.loc[mids_w_goals["VFM"].idxmax()]
    else:
        underval_mid = None
    defenders = fdf[fdf["Position"] == "Defender"]
    best_def_passer = defenders.loc[defenders["Pass Accuracy"].idxmax()] if len(defenders) > 0 else None
    goalkeepers = fdf[fdf["Position"] == "Goalkeeper"]
    best_gk = goalkeepers.loc[goalkeepers["Clean Sheets"].idxmax()] if len(goalkeepers) > 0 else None
    young = fdf[fdf["Age"] < 23]
    most_expensive_young = young.loc[young["Market Value (M)"].idxmax()] if len(young) > 0 else None
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("### Best Striker by Efficiency")
            if best_striker is not None:
                st.markdown(f"**{best_striker['Player Name']}** ({best_striker['Club']})")
                st.markdown(f"Goals per 90 minutes: **{best_striker['Goals per 90']}**")
                st.markdown(f"Goals: {int(best_striker['Goals'])} | Matches: {int(best_striker['Matches'])}")
                st.markdown(f"Market Value: {format_value(best_striker['Market Value'])}")
            else:
                st.markdown("No strikers found in current filter")
        with st.container(border=True):
            st.markdown("### Most Undervalued Midfielder")
            if underval_mid is not None:
                st.markdown(f"**{underval_mid['Player Name']}** ({underval_mid['Club']})")
                st.markdown(f"Goal Contributions: **{int(underval_mid['Goal Contributions'])}** | Value: {format_value(underval_mid['Market Value'])}")
                st.markdown(f"Efficiency (Contributions/€M): **{underval_mid['VFM']}**")
            else:
                st.markdown("No undervalued midfielders found in current filter")
    with col2:
        with st.container(border=True):
            st.markdown("### Highest Pass Accuracy Defender")
            if best_def_passer is not None:
                st.markdown(f"**{best_def_passer['Player Name']}** ({best_def_passer['Club']})")
                st.markdown(f"Pass Accuracy: **{best_def_passer['Pass Accuracy']}%**")
            else:
                st.markdown("No defenders found in current filter")
            if best_def_passer is not None:
                st.markdown(f"Tackles: {int(best_def_passer['Tackles'])} | Interceptions: {int(best_def_passer['Interceptions'])}")
        with st.container(border=True):
            st.markdown("### Best Goalkeeper by Clean Sheets")
            if best_gk is not None:
                st.markdown(f"**{best_gk['Player Name']}** ({best_gk['Club']})")
                st.markdown(f"Clean Sheets: **{int(best_gk['Clean Sheets'])}**")
                st.markdown(f"Save Percentage: **{best_gk['Save Percentage']}%** | Total Saves: {int(best_gk['Total Saves'])}")
                st.markdown(f"Market Value: {format_value(best_gk['Market Value'])}")
            else:
                st.markdown("No goalkeepers found in current filter")
        with st.container(border=True):
            st.markdown("### Most Expensive Young Player (U23)")
            if most_expensive_young is not None:
                st.markdown(f"**{most_expensive_young['Player Name']}** ({most_expensive_young['Club']})")
                st.markdown(f"Market Value: {format_value(most_expensive_young['Market Value'])}")
                st.markdown(f"Age: {most_expensive_young['Age']} | Position: {most_expensive_young['Position']}")
            else:
                st.markdown("No young players found in current filter")

elif page == "Team Management":
    # === PAGE HEADER ===
    st.markdown("# 🏢 Team Management")
    st.markdown("*Build and analyze your dream team, tactical formations, and transfer strategies*")
    st.markdown("---")
    
    # === SQUAD BUILDER SECTION ===
    with st.container():
        st.markdown("## 👥 Squad Builder")
        st.markdown("*Create your dream team from available players*")
        
        # Position selection for squad building
        squad_positions = ["Goalkeeper", "Defender", "Defender", "Defender", "Midfielder", "Midfielder", "Midfielder", "Midfielder", "Striker", "Striker"]
        formation_type = st.selectbox(
            "Choose Formation",
            ["4-3-3 (Classic)", "4-4-2 (Diamond)", "3-5-2 (Wing-back)", "5-3-2 (Modern)", "3-4-3 (Flexible)"],
            key="formation_type"
        )
        
        # Squad selection interface
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Available Players")
            position_filter = st.selectbox(
                "Filter by Position",
                ["All"] + list(df["Position"].unique()),
                key="squad_position_filter"
            )
            
            # Filter players for squad building
            squad_players = df if position_filter == "All" else df[df["Position"] == position_filter]
            
            # Display available players for selection
            selected_players = st.multiselect(
                "Select Players for Squad",
                squad_players["Player Name"].tolist(),
                key="squad_players"
            )
            
            # Display selected squad
            if selected_players:
                squad_df = squad_players[squad_players["Player Name"].isin(selected_players)]
                st.dataframe(
                    squad_df[["Player Name", "Club", "Position", "Age", "Market Value (M)"]],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Player Name": st.column_config.TextColumn("Player", width="large"),
                        "Club": st.column_config.TextColumn("Club", width="medium"),
                        "Position": st.column_config.TextColumn("Position", width="small"),
                        "Age": st.column_config.NumberColumn("Age", format="%d"),
                        "Market Value (M)": st.column_config.NumberColumn("Value (M€)", format="%.1f")
                    }
                )
                
                # Squad statistics
                with st.container():
                    st.markdown("### 📊 Squad Statistics")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Players", len(selected_players))
                    with col2:
                        total_value = squad_df[squad_df["Player Name"].isin(selected_players)]["Market Value"].sum()
                        st.metric("Total Value", format_value(total_value))
                    with col3:
                        avg_age = squad_df[squad_df["Player Name"].isin(selected_players)]["Age"].mean()
                        st.metric("Average Age", f"{avg_age:.1f}")
                    with col4:
                        positions_count = squad_df[squad_df["Player Name"].isin(selected_players)]["Position"].value_counts()
                        most_common_pos = positions_count.index[0] if len(positions_count) > 0 else "N/A"
                        st.metric("Most Common", most_common_pos)
        
        with col2:
            st.markdown("### 📋 Formation Display")
            if selected_players:
                # Display formation visualization
                formation_display = {
                    "4-3-3 (Classic)": ["GK", "LB", "CB", "CB", "RB", "LM", "CM", "CM", "RM", "LW", "ST", "RW"],
                    "4-4-2 (Diamond)": ["GK", "LB", "CDM", "CDM", "RB", "LM", "CAM", "RAM", "RM", "LW", "ST"],
                    "3-5-2 (Wing-back)": ["GK", "LWB", "CB", "CB", "RWB", "LM", "CM", "CM", "RM", "LW", "ST", "RW"],
                    "5-3-2 (Modern)": ["GK", "CB", "CB", "CB", "CB", "LM", "CM", "CM", "RM", "LW", "ST", "RW"],
                    "3-4-3 (Flexible)": ["GK", "LB", "CB", "CB", "RB", "LM", "CM", "RM", "LW", "ST", "RW"]
                }
                
                # Create formation grid
                formation_grid = formation_display.get(formation_type, formation_display["4-3-3 (Classic)"])
                
                # Display formation
                st.markdown(f"**Current Formation: {formation_type}**")
                
                # Create visual formation display
                formation_rows = []
                for i in range(0, len(formation_grid), 4):
                    row = formation_grid[i:i+4]
                    formation_rows.append(row)
                
                # Display formation in proper match layout
                st.markdown("### Formation Display")
                
                # Create formation grid with better positioning
                formation_grid_display = []
                
                for i, row in enumerate(formation_grid):
                    row_players = []
                    row_positions = []
                    
                    for pos in row:
                        # Find player for this position
                        position_players = squad_df[squad_df["Player Name"].isin(selected_players)]
                        pos_players_list = position_players[position_players["Position"] == pos]["Player Name"].tolist()
                        
                        if pos_players_list:
                            player_name = pos_players_list[0]
                            row_players.append(player_name)
                            row_positions.append(pos)
                        else:
                            row_players.append("Empty")
                            row_positions.append(pos)
                    
                    formation_grid_display.append((row_players, row_positions))
                
                # Display formation as visual grid
                st.markdown(f"**Current Formation: {formation_type}**")
                
                # Display formation with simplified layout
                st.markdown("### Formation Grid")
                for row_idx, (row_players, row_positions) in enumerate(formation_grid_display):
                    # Display row as simple text
                    row_text = []
                    for player_name, position in zip(row_players, row_positions):
                        if player_name != "Empty":
                            row_text.append(f"{position}: {player_name}")
                        else:
                            row_text.append(f"{position}: Empty")
                    
                    # Display row with proper formatting
                    st.markdown(" | ".join(row_text))
            else:
                st.info("👆 Select players from the left panel to build your squad")
    st.markdown("---")
    
    # === TACTICAL ANALYSIS SECTION ===
    with st.container():
        st.markdown("## 📋 Tactical Analysis")
        st.markdown("*Analyze tactical formations and player positioning*")
        
        # Formation analysis
        with st.container():
            st.markdown("### Formation Analysis")
            formation_analysis = {
                "4-3-3 (Classic)": {"Attack": "Balanced", "Midfield": "Strong", "Defense": "Solid"},
                "4-4-2 (Diamond)": {"Attack": "Central", "Midfield": "Compact", "Defense": "Wide"},
                "3-5-2 (Wing-back)": {"Attack": "Wide", "Midfield": "Flexible", "Defense": "Counter"},
                "5-3-2 (Modern)": {"Attack": "Dynamic", "Midfield": "Possession", "Defense": "High Press"}
            }
            
            if selected_players:
                current_formation = formation_type
                strengths = formation_analysis.get(current_formation, {})
                st.markdown(f"**Current Formation: {current_formation}**")
                st.markdown(f"**Attack:** {strengths.get('Attack', 'N/A')}")
                st.markdown(f"**Midfield:** {strengths.get('Midfield', 'N/A')}")
                st.markdown(f"**Defense:** {strengths.get('Defense', 'N/A')}")
                
                # Position distribution
                squad_df = squad_players[squad_players["Player Name"].isin(selected_players)]
                pos_distribution = squad_df["Position"].value_counts()
                
                st.markdown("### Squad Composition")
                fig = px.pie(
                    values=pos_distribution.values,
                    names=pos_distribution.index,
                    title="Position Distribution"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white")
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Tactical recommendations
                st.markdown("### 🎯 Tactical Recommendations")
                
                # Check formation balance
                gk_count = pos_distribution.get("Goalkeeper", 0)
                def_count = pos_distribution.get("Defender", 0) + pos_distribution.get("Defender", 0)
                mid_count = pos_distribution.get("Midfielder", 0)
                att_count = pos_distribution.get("Striker", 0)
                
                # Formation balance analysis
                if gk_count == 1 and def_count >= 4 and mid_count >= 3 and att_count >= 2:
                    st.success("✅ **Balanced Formation**: Good defensive and attacking balance")
                elif def_count < 4:
                    st.warning("⚠️ **Defensive Weakness**: Consider adding more defenders")
                elif att_count < 2:
                    st.warning("⚠️ **Attacking Options**: Consider adding more forwards")
                
                # Squad analysis
                st.markdown("### Squad Analysis")
                if len(selected_players) >= 8:
                    st.success("✅ **Full Squad**: Enough players for multiple formations")
                else:
                    st.warning("⚠️ **Squad Building**: Need more players for tactical options")
    
        
    # === TRANSFER BUDGET PLANNER SECTION ===
    with st.container():
        st.markdown("## 💰 Transfer Budget Planner")
        st.markdown("*Plan your club's transfer budget and strategy*")
        
            
    # === YOUTH ACADEMY SECTION ===
    with st.container():
        st.markdown("## 🌱 Youth Academy")
        st.markdown("*Track and develop young talent for the future*")
        
        # Youth player analysis
        youth_players = df[df["Age"] <= 21].copy()
        
        if len(youth_players) > 0:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### Youth Squad Overview")
                st.metric("Young Players", len(youth_players))
                st.metric("Avg Age", f"{youth_players['Age'].mean():.1f}")
                st.metric("Total Value", format_value(youth_players["Market Value"].sum()))
                
            with col2:
                st.markdown("### Position Distribution")
                youth_positions = youth_players["Position"].value_counts()
                fig = px.pie(
                    values=youth_positions.values,
                    names=youth_positions.index,
                    title="Youth Squad Positions"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white")
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Top youth prospects
            st.markdown("### 🌟 Top Youth Prospects")
            youth_players["Potential"] = (
                youth_players["Goal Contributions"] * 1.5 +
                youth_players["Pass Accuracy"] / 20 +
                (22 - youth_players["Age"]) * 1.5
            )
            
            top_youth = youth_players.nlargest(5, "Potential")[
                ["Player Name", "Age", "Club", "Position", "Market Value (M)", "Potential"]
            ]
            
            st.dataframe(top_youth, use_container_width=True)
            
            # Development recommendations
            st.markdown("### 📈 Development Recommendations")
            
            # Find players with high potential
            high_potential = youth_players[youth_players["Potential"] > youth_players["Potential"].quantile(0.75)]
            
            if len(high_potential) > 0:
                st.success(f"**{len(high_potential)} players** show high development potential")
                st.markdown("Focus on these players for maximum return on investment")
                
                # Display high potential players
                development_df = high_potential[["Player Name", "Age", "Position", "Market Value (M)", "Potential"]]
                st.dataframe(development_df, use_container_width=True)
            else:
                st.info("🔍 No high-potential youth players found in current dataset")
        else:
            st.warning("⚠️ No youth players (21 or under) found in current dataset")
    
    st.markdown("---")
    st.subheader("Player Similarity Engine")
    st.markdown("Find players similar to a target player based on performance metrics")
    target = st.selectbox("Find similar players to", sorted(fdf["Player Name"].unique()))
    if target:
        from sklearn.preprocessing import StandardScaler
        from sklearn.metrics.pairwise import cosine_similarity
        feat_cols = ["Goals", "Assists", "Pass Accuracy", "Dribbles", "Tackles", "Interceptions", "Minutes Played"]
        sim_df = fdf[["Player Name", "Club", "Position"] + feat_cols].dropna()
        scaler = StandardScaler()
        features = scaler.fit_transform(sim_df[feat_cols])
        if target in sim_df["Player Name"].values:
            idx = sim_df[sim_df["Player Name"] == target].index[0]
            local_idx = sim_df.index.get_loc(idx)
            sims = cosine_similarity([features[local_idx]], features)[0]
            sim_df = sim_df.copy()
            sim_df["Similarity"] = sims
            similar = sim_df[sim_df["Player Name"] != target].nlargest(8, "Similarity")[
                ["Player Name", "Club", "Position", "Goals", "Assists", "Pass Accuracy", "Similarity"]
            ].reset_index(drop=True)
            similar.index += 1
            similar["Similarity"] = (similar["Similarity"] * 100).round(1).astype(str) + "%"
            st.dataframe(similar, use_container_width=True)
