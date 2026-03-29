import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import json

API_URL = "http://localhost:8000"

# ─── Page Config ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Netflix Intelligence Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── Netflix Dark Theme CSS ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* Main app */
.stApp {
    background-color: #141414 !important;
    color: #e5e5e5 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Hide default Streamlit branding */
#MainMenu, footer, header {visibility: hidden;}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #1a1a1a !important;
    border-right: 1px solid #333 !important;
}

/* Headings */
h1, h2, h3, h4, h5, h6, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #1a1a1a;
    border-radius: 12px;
    padding: 6px;
    border: 1px solid #333;
}
.stTabs [data-baseweb="tab"] {
    background-color: transparent !important;
    color: #999 !important;
    border-radius: 8px !important;
    padding: 10px 20px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background-color: #E50914 !important;
    color: #ffffff !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #fff !important;
    background-color: #333 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #E50914, #b20710) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(229,9,20,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 25px rgba(229,9,20,0.5) !important;
    background: linear-gradient(135deg, #ff1a25, #E50914) !important;
}

/* Input fields */
.stTextInput input, .stNumberInput input, .stSelectbox select {
    background-color: #2b2b2b !important;
    color: #e5e5e5 !important;
    border: 1px solid #444 !important;
    border-radius: 8px !important;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #E50914 !important;
    box-shadow: 0 0 0 2px rgba(229,9,20,0.2) !important;
}

/* Selectbox dropdown */
div[data-baseweb="select"] {
    background-color: #2b2b2b !important;
}
div[data-baseweb="select"] > div {
    background-color: #2b2b2b !important;
    color: #e5e5e5 !important;
    border: 1px solid #444 !important;
    border-radius: 8px !important;
}

/* Data frames */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* Metric styling */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e1e1e, #2a2a2a) !important;
    border: 1px solid #333 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
}
div[data-testid="stMetric"] label {
    color: #999 !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #E50914 !important;
    font-weight: 700 !important;
}

/* Expander */
.streamlit-expanderHeader {
    background-color: #1e1e1e !important;
    color: #e5e5e5 !important;
    border-radius: 8px !important;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #E50914 !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #1a1a1a; }
::-webkit-scrollbar-thumb { background: #444; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #E50914; }

/* Card styling */
.show-card {
    background: linear-gradient(145deg, #1e1e1e, #252525);
    border: 1px solid #333;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}
.show-card:hover {
    border-color: #E50914;
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(229,9,20,0.15);
}
.show-card .title {
    color: #ffffff;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 6px;
}
.show-card .meta {
    color: #E50914;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 8px;
}
.show-card .genres {
    color: #999;
    font-size: 12px;
    margin-bottom: 8px;
}
.show-card .genre-tag {
    display: inline-block;
    background: rgba(229,9,20,0.15);
    color: #E50914;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 500;
    margin: 2px 4px 2px 0;
}
.show-card .desc {
    color: #aaa;
    font-size: 13px;
    line-height: 1.5;
    margin-top: 8px;
}
.show-card .detail-row {
    color: #777;
    font-size: 12px;
    margin-top: 4px;
}
.show-card .detail-row strong {
    color: #bbb;
}

/* Mood button */
.mood-btn {
    background: linear-gradient(145deg, #1e1e1e, #2a2a2a);
    border: 2px solid #333;
    border-radius: 16px;
    padding: 24px 16px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s ease;
}
.mood-btn:hover {
    border-color: #E50914;
    box-shadow: 0 0 20px rgba(229,9,20,0.2);
}
.mood-btn .emoji {
    font-size: 40px;
    margin-bottom: 8px;
}
.mood-btn .label {
    color: #e5e5e5;
    font-weight: 600;
    font-size: 15px;
}

/* Hero header */
.hero-header {
    background: linear-gradient(135deg, #E50914 0%, #831010 50%, #141414 100%);
    padding: 40px 40px 30px 40px;
    border-radius: 16px;
    margin-bottom: 30px;
    box-shadow: 0 8px 40px rgba(229,9,20,0.2);
}
.hero-header h1 {
    font-size: 36px !important;
    font-weight: 900 !important;
    letter-spacing: -1px !important;
    margin: 0 !important;
}
.hero-header .subtitle {
    color: rgba(255,255,255,0.7);
    font-size: 16px;
    margin-top: 6px;
}

/* Stat card */
.stat-card {
    background: linear-gradient(145deg, #1e1e1e, #252525);
    border: 1px solid #333;
    border-radius: 14px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
.stat-card .number {
    font-size: 32px;
    font-weight: 800;
    color: #E50914;
}
.stat-card .label {
    color: #888;
    font-size: 13px;
    font-weight: 500;
    margin-top: 4px;
}

/* Section header */
.section-header {
    color: #fff;
    font-size: 22px;
    font-weight: 700;
    margin: 30px 0 16px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid #E50914;
    display: inline-block;
}

/* Info box */
.info-box {
    background: rgba(229,9,20,0.08);
    border: 1px solid rgba(229,9,20,0.2);
    border-radius: 10px;
    padding: 16px 20px;
    color: #ccc;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

# ─── Plotly Theme ───────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(color='#e5e5e5', family='Inter'),
    margin=dict(l=40, r=40, t=50, b=40),
    title_font=dict(size=18, color='#fff'),
)
NETFLIX_COLORS = ['#E50914', '#B20710', '#FF6B6B', '#f5c518', '#46D369',
                  '#6B5CE7', '#FF8C42', '#36A2EB', '#FF6384', '#9966FF',
                  '#4BC0C0', '#FF9F40', '#C9CBCF', '#E7E9ED', '#7C4DFF']


# ─── Helper Functions ───────────────────────────────────────────────
def api_get(endpoint, params=None):
    """Safe API call with error handling."""
    try:
        r = requests.get(f"{API_URL}{endpoint}", params=params, timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"API error {r.status_code}: {r.text}"
    except Exception as e:
        return None, f"Connection failed: {e}"


def render_show_card(show, show_description=True):
    """Render a Netflix-style show card."""
    title = str(show.get('title', 'Unknown')).title()
    show_type = str(show.get('type', '')).title()
    year = show.get('release_year', '')
    rating = show.get('rating', '')
    duration = show.get('duration', '')
    genres = str(show.get('listed_in', '')).title()
    director = str(show.get('director', 'Not Available')).title()
    cast_val = str(show.get('cast', 'Not Available')).title()
    description = str(show.get('description', ''))
    country = str(show.get('country', '')).title()
    imdb = show.get('imdb_rating', '')

    # Build genre tags
    genre_tags = ""
    if genres and genres.lower() != 'nan':
        for g in genres.split(', '):
            g = g.strip()
            if g:
                genre_tags += f'<span class="genre-tag">{g}</span>'

    desc_html = ""
    if show_description and description and description.lower() != 'nan':
        desc_html = f'<div class="desc">{description[:200]}{"..." if len(description) > 200 else ""}</div>'
        
    imdb_html = f" &nbsp;•&nbsp; <span style='color:#f5c518'>⭐ {imdb}/10</span>" if imdb else ""

    card_html = f"""<div class="show-card">
<div class="title">{title}</div>
<div class="meta">{show_type} &nbsp;•&nbsp; {year} &nbsp;•&nbsp; {rating} &nbsp;•&nbsp; {duration}{imdb_html}</div>
<div class="genres">{genre_tags}</div>
<div class="detail-row"><strong>Director:</strong> {director}</div>
<div class="detail-row"><strong>Cast:</strong> {cast_val[:120]}{'...' if len(cast_val) > 120 else ''}</div>
{"<div class='detail-row'><strong>Country:</strong> " + country + "</div>" if country and country.lower() not in ['nan', 'not available'] else ""}
{desc_html}
</div>"""
    st.markdown(card_html, unsafe_allow_html=True)


def render_show_grid(shows, cols=3, show_description=True):
    """Render shows in a grid layout."""
    if not shows:
        st.markdown('<div class="info-box">No results found.</div>', unsafe_allow_html=True)
        return
    columns = st.columns(cols)
    for i, show in enumerate(shows):
        with columns[i % cols]:
            render_show_card(show, show_description)


# ─── Hero Header ────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <h1>🎬 NETFLIX INTELLIGENCE</h1>
    <div class="subtitle">Discover, explore, and get AI-powered recommendations from 8,800+ titles</div>
</div>
""", unsafe_allow_html=True)


# ─── Main Tabs ──────────────────────────────────────────────────────
tab_search, tab_genre, tab_mood, tab_clusters, tab_recs, tab_analytics = st.tabs([
    "🔍 Search", "🎭 Genres", "🎯 Mood Picks", "📊 Clusters", "🎬 For You", "📈 Analytics"
])


# ═══════════════════════════════════════════════════════════════════
# TAB 1: SEARCH
# ═══════════════════════════════════════════════════════════════════
with tab_search:
    st.markdown('<div class="section-header">Search Netflix Titles</div>', unsafe_allow_html=True)

    col_search, col_btn = st.columns([4, 1])
    with col_search:
        query = st.text_input("", placeholder="Search for a movie or TV show...", key="search_input", label_visibility="collapsed")
    with col_btn:
        search_clicked = st.button("🔍 Search", key="search_btn", use_container_width=True)

    if query and (search_clicked or query):
        with st.spinner("Searching..."):
            data, err = api_get("/search", {"q": query, "limit": 24})
            if err:
                st.error(err)
            elif data:
                st.markdown(f'<div class="info-box">Found <strong>{data["count"]}</strong> result(s) for "<strong>{data["query"]}</strong>"</div>', unsafe_allow_html=True)
                st.markdown("")
                render_show_grid(data["results"], cols=3)
    else:
        st.markdown("""
        <div class="info-box">
            Type a title name above to search across all Netflix movies and TV shows. Try searching for <strong>"stranger"</strong>, <strong>"queen"</strong>, or <strong>"love"</strong>.
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 2: GENRE BROWSING
# ═══════════════════════════════════════════════════════════════════
with tab_genre:
    st.markdown('<div class="section-header">Browse by Genre</div>', unsafe_allow_html=True)

    genres_data, err = api_get("/genres")
    if err:
        st.error(err)
    elif genres_data:
        genre_options = [g["name"] for g in genres_data["genres"]]
        genre_keys = {g["name"]: g["key"] for g in genres_data["genres"]}

        col_sel, col_chart = st.columns([1, 2])

        with col_sel:
            selected_genre = st.selectbox("Select a Genre", genre_options, key="genre_select")

            # Genre stats
            st.markdown("")
            for g in genres_data["genres"][:10]:
                pct = g["count"] / sum(x["count"] for x in genres_data["genres"]) * 100
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 0;border-bottom:1px solid #222;">
                    <span style="color:#ccc;font-size:13px;">{g['name']}</span>
                    <span style="color:#E50914;font-weight:600;font-size:13px;">{g['count']}</span>
                </div>
                """, unsafe_allow_html=True)

        with col_chart:
            top_genres = genres_data["genres"][:12]
            fig = px.bar(
                x=[g["name"] for g in top_genres],
                y=[g["count"] for g in top_genres],
                color=[g["count"] for g in top_genres],
                color_continuous_scale=["#831010", "#E50914", "#FF6B6B"],
                title="Top Genres Distribution"
            )
            fig.update_layout(**PLOTLY_LAYOUT, showlegend=False, coloraxis_showscale=False)
            fig.update_traces(marker_line_width=0)
            fig.update_xaxes(tickangle=45, title="", gridcolor="#222")
            fig.update_yaxes(title="Count", gridcolor="#222")
            st.plotly_chart(fig, use_container_width=True)

        # Show results for selected genre
        if selected_genre:
            st.markdown(f'<div class="section-header">Showing: {selected_genre}</div>', unsafe_allow_html=True)
            with st.spinner(f"Loading {selected_genre} titles..."):
                data, err = api_get(f"/genres/{genre_keys[selected_genre]}", {"limit": 30})
                if err:
                    st.error(err)
                elif data:
                    st.markdown(f'<div class="info-box"><strong>{data["count"]}</strong> titles found in <strong>{selected_genre}</strong></div>', unsafe_allow_html=True)
                    st.markdown("")
                    render_show_grid(data["results"], cols=3)


# ═══════════════════════════════════════════════════════════════════
# TAB 3: MOOD PICKS
# ═══════════════════════════════════════════════════════════════════
with tab_mood:
    st.markdown('<div class="section-header">What\'s Your Mood?</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">Pick a mood and we\'ll find the perfect titles for you.</div>', unsafe_allow_html=True)
    st.markdown("")

    moods_data, err = api_get("/moods")
    if err:
        st.error(err)
    elif moods_data:
        mood_cols = st.columns(len(moods_data["moods"]))
        selected_mood = None

        for i, mood in enumerate(moods_data["moods"]):
            with mood_cols[i]:
                st.markdown(f"""
                <div class="mood-btn">
                    <div class="emoji">{mood['emoji']}</div>
                    <div class="label">{mood['label']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"{mood['emoji']} {mood['label']}", key=f"mood_{mood['key']}", use_container_width=True):
                    selected_mood = mood['key']

        # Store mood in session
        if selected_mood:
            st.session_state['active_mood'] = selected_mood

        active_mood = st.session_state.get('active_mood', None)
        if active_mood:
            st.markdown(f'<div class="section-header">{active_mood.replace("-"," ").title()} Picks</div>', unsafe_allow_html=True)
            with st.spinner("Finding titles..."):
                data, err = api_get(f"/moods/{active_mood}", {"limit": 24})
                if err:
                    st.error(err)
                elif data:
                    st.markdown(f'<div class="info-box">Found <strong>{data["count"]}</strong> titles matching genres: {", ".join(data["matching_genres"])}</div>', unsafe_allow_html=True)
                    st.markdown("")
                    render_show_grid(data["results"], cols=3)


# ═══════════════════════════════════════════════════════════════════
# TAB 4: CLUSTERS
# ═══════════════════════════════════════════════════════════════════
with tab_clusters:
    st.markdown('<div class="section-header">Content Clusters</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">AI-generated content clusters using KMeans on TF-IDF features. Each cluster groups similar content together.</div>', unsafe_allow_html=True)
    st.markdown("")

    stats_data, err = api_get("/cluster/stats")
    if err:
        st.error(err)
    elif stats_data:
        clusters = stats_data["clusters"]

        # Cluster distribution bar chart
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=[f"Cluster {c['cluster_id']}" for c in clusters],
            y=[c['count'] for c in clusters],
            marker=dict(
                color=[c['count'] for c in clusters],
                colorscale=[[0, '#831010'], [0.5, '#E50914'], [1, '#FF6B6B']],
                line_width=0
            ),
            text=[c['count'] for c in clusters],
            textposition='outside',
            textfont=dict(color='#e5e5e5', size=11),
            hovertext=[f"Cluster {c['cluster_id']}<br>Count: {c['count']}<br>Top: {c['top_genres']}" for c in clusters],
            hoverinfo='text'
        ))
        fig.update_layout(
            **PLOTLY_LAYOUT,
            title="Content Distribution Across Clusters",
            xaxis_title="", yaxis_title="Number of Titles",
            xaxis=dict(gridcolor='#222'), yaxis=dict(gridcolor='#222'),
            height=420
        )
        st.plotly_chart(fig, use_container_width=True)

        # Cluster top genres table
        st.markdown('<div class="section-header">Cluster Details</div>', unsafe_allow_html=True)
        for c in clusters:
            with st.expander(f"📁 Cluster {c['cluster_id']} — {c['count']} titles — Top: {c['top_genres'][:80]}"):
                with st.spinner("Loading cluster..."):
                    cdata, cerr = api_get(f"/cluster/{c['cluster_id']}", {"limit": 12})
                    if cerr:
                        st.error(cerr)
                    elif cdata:
                        render_show_grid(cdata["items"], cols=3, show_description=False)


# ═══════════════════════════════════════════════════════════════════
# TAB 5: RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════════════
with tab_recs:
    st.markdown('<div class="section-header">Personalized Recommendations</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">Powered by collaborative filtering — enter your User ID to get AI-curated picks based on similar users\' preferences.</div>', unsafe_allow_html=True)
    st.markdown("")

    col_uid, col_go = st.columns([2, 1])
    with col_uid:
        user_id = st.number_input("User ID", min_value=1, max_value=500, value=1, key="rec_user_id")
    with col_go:
        st.markdown("<br>", unsafe_allow_html=True)
        get_recs = st.button("🎬 Get Recommendations", key="rec_btn", use_container_width=True)

    if get_recs:
        with st.spinner("Finding the best picks for you..."):
            data, err = api_get(f"/recommendations/{user_id}")
            if err:
                st.error(err)
            elif data:
                if data["recommendation_count"] == 0:
                    st.markdown('<div class="info-box">No recommendations found for this user. Try a different User ID.</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="section-header">Top {data["recommendation_count"]} Picks for User {user_id}</div>', unsafe_allow_html=True)
                    st.markdown("")
                    render_show_grid(data["recommendations"], cols=3)


# ═══════════════════════════════════════════════════════════════════
# TAB 6: ANALYTICS
# ═══════════════════════════════════════════════════════════════════
with tab_analytics:
    st.markdown('<div class="section-header">Netflix Content Analytics</div>', unsafe_allow_html=True)

    analytics_data, err = api_get("/analytics")
    if err:
        st.error(err)
    elif analytics_data:
        # Stat cards
        stat_cols = st.columns(4)
        total = analytics_data["total_titles"]
        movies = analytics_data["type_distribution"].get("Movie", 0)
        shows = analytics_data["type_distribution"].get("TV Show", 0)
        genres_count = len(analytics_data["top_genres"])

        stats = [
            ("Total Titles", f"{total:,}"),
            ("Movies", f"{movies:,}"),
            ("TV Shows", f"{shows:,}"),
            ("Genres", str(genres_count)),
        ]
        for i, (label, val) in enumerate(stats):
            with stat_cols[i]:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="number">{val}</div>
                    <div class="label">{label}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("")

        # Charts row 1
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            # Content type pie
            type_data = analytics_data["type_distribution"]
            fig = px.pie(
                names=list(type_data.keys()),
                values=list(type_data.values()),
                title="Content Type Split",
                color_discrete_sequence=['#E50914', '#46D369'],
                hole=0.55
            )
            fig.update_layout(**PLOTLY_LAYOUT, height=380)
            fig.update_traces(textfont_size=14, textinfo='label+percent')
            st.plotly_chart(fig, use_container_width=True)

        with chart_col2:
            # Top genres bar chart
            genres = analytics_data["top_genres"]
            fig = px.bar(
                x=list(genres.values()),
                y=list(genres.keys()),
                orientation='h',
                title="Top 15 Genres",
                color=list(genres.values()),
                color_continuous_scale=["#831010", "#E50914", "#FF6B6B"],
            )
            fig.update_layout(**PLOTLY_LAYOUT, height=380, showlegend=False, coloraxis_showscale=False)
            fig.update_xaxes(title="Count", gridcolor="#222")
            fig.update_yaxes(title="", gridcolor="#222")
            st.plotly_chart(fig, use_container_width=True)

        # Charts row 2
        chart_col3, chart_col4 = st.columns(2)

        with chart_col3:
            # Release year trend
            years = analytics_data["year_trends"]
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(years.keys()),
                y=list(years.values()),
                mode='lines+markers',
                line=dict(color='#E50914', width=3),
                marker=dict(size=6, color='#E50914'),
                fill='tozeroy',
                fillcolor='rgba(229,9,20,0.1)'
            ))
            fig.update_layout(**PLOTLY_LAYOUT, title="Content Added by Year", height=380)
            fig.update_xaxes(title="Year", gridcolor="#222")
            fig.update_yaxes(title="Titles", gridcolor="#222")
            st.plotly_chart(fig, use_container_width=True)

        with chart_col4:
            # Rating distribution
            ratings = analytics_data["rating_distribution"]
            sorted_ratings = dict(sorted(ratings.items(), key=lambda x: x[1], reverse=True))
            fig = px.bar(
                x=list(sorted_ratings.keys()),
                y=list(sorted_ratings.values()),
                title="Content Ratings",
                color=list(sorted_ratings.values()),
                color_continuous_scale=["#831010", "#E50914", "#FF6B6B"],
            )
            fig.update_layout(**PLOTLY_LAYOUT, height=380, showlegend=False, coloraxis_showscale=False)
            fig.update_xaxes(title="Rating", gridcolor="#222")
            fig.update_yaxes(title="Count", gridcolor="#222")
            st.plotly_chart(fig, use_container_width=True)

        # Top countries
        st.markdown('<div class="section-header">Top Producing Countries</div>', unsafe_allow_html=True)
        countries = analytics_data["top_countries"]
        fig = px.bar(
            x=list(countries.keys()),
            y=list(countries.values()),
            title="",
            color=list(countries.values()),
            color_continuous_scale=["#831010", "#E50914", "#FF6B6B"],
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False, coloraxis_showscale=False)
        fig.update_xaxes(title="", gridcolor="#222", tickangle=45)
        fig.update_yaxes(title="Titles", gridcolor="#222")
        st.plotly_chart(fig, use_container_width=True)
