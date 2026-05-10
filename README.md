# Football Player Stats Analytics Dashboard

[![Deployed on Render](https://img.shields.io/badge/Deployed%20on-Render-blue?style=for-the-badge&logo=render)](https://football-analytics-60l4.onrender.com)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-View%20Now-green?style=for-the-badge&logo=streamlit)](https://football-analytics-60l4.onrender.com)

A professional football analytics dashboard powered by **real live data** from [football-data.org](https://football-data.org), built with Python and Streamlit.

## 🚀 Live Demo

**Check out the live dashboard**: [https://football-analytics-60l4.onrender.com](https://football-analytics-60l4.onrender.com)

## Features

- **10 interactive pages**: Home, Player Analytics, Compare Players, Top Players, Club Analytics, Position Analytics, Value for Money, Age vs Performance, Nationality Analytics, Advanced Insights
- **Real data** from 5 top leagues: Premier League, La Liga, Serie A, Bundesliga, Ligue 1
- **Player Similarity Engine** (machine learning — scikit-learn)
- **Transfer Target Recommendations**
- Fully interactive filters: League, Club, Position, Age Range, Market Value

## Project Structure

```
football-dashboard/
├── app.py                  # Main Streamlit dashboard
├── fetch_data.py           # Fetches real data from football-data.org API
├── generate_data.py        # Fallback: generates synthetic data
├── requirements.txt        # Python dependencies
├── data/
│   └── players.csv         # Player dataset (auto-generated)
└── .streamlit/
    └── config.toml         # Streamlit server config
```

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Fetch real data (requires API key)
```bash
python fetch_data.py
```

Or generate synthetic data (no API key needed):
```bash
python generate_data.py
```

### 3. Run the dashboard
```bash
streamlit run app.py
```

Open your browser at: `http://localhost:8501`

## API Key

Data is fetched from [football-data.org](https://www.football-data.org/client/register).

- Free tier: 10 requests/min, 5 top leagues included
- Set your key in `fetch_data.py` (line: `API_KEY = "..."`)
- Or set environment variable: `FOOTBALL_API_KEY=your_key`

## Dashboard Pages

| Page | Description |
|---|---|
| Home Dashboard | KPIs, league breakdowns, goal/assist distributions |
| Player Analytics | Per-player stats, radar chart, percentile vs peers |
| Compare Players | Head-to-head bar + radar chart comparison |
| Top Players | Top 10 scorers, assisters, passers, defenders, U23 talents |
| Club Analytics | Squad value, age, best players per club |
| Position Analytics | Position-specific rankings and heatmaps |
| Value for Money | Efficiency scores, undervalued player finder |
| Age vs Performance | Scatter plots with trend lines, correlation matrix |
| Nationality Analytics | Country stats and market value analysis |
| Advanced Insights | Smart recommendations, transfer targets, similarity engine |

## 🚀 Deployment

### Live Deployment
The dashboard is currently live on Render: [https://football-analytics-60l4.onrender.com](https://football-analytics-60l4.onrender.com)

### Deploy to Render
1. **Push to GitHub** (already done):
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Deploy to Render**:
   - Go to [render.com](https://render.com)
   - Connect your GitHub repository
   - Use the provided `render.yaml` configuration
   - Click "Deploy"

### Quick Deploy to Streamlit Cloud
1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/yourusername/football-dashboard.git
   git push -u origin main
   ```

2. **Deploy to Streamlit**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub repository
   - Select `app_deploy.py` as the main file
   - Click "Deploy"

### Alternative: Heroku Deployment
1. **Create `Procfile`**:
   ```
   web: streamlit run app_deploy.py --server.port $PORT
   ```

2. **Deploy**:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

### Production Notes
- ✅ **Error handling**: Robust data loading with fallbacks
- ✅ **Caching**: Optimized performance with `@st.cache_data`
- ✅ **Timeouts**: Prevents hanging on data fetching
- ✅ **Main guard**: Proper `if __name__ == "__main__":` structure
- ✅ **Dependencies**: All packages pinned in `requirements.txt`

## Tech Stack

- **Python 3.x**
- **Streamlit** — interactive dashboard
- **Pandas / NumPy** — data processing
- **Plotly** — interactive charts
- **Scikit-learn** — player similarity (cosine similarity)
- **football-data.org API** — real player stats

## Data Source

All stats fetched live from the **football-data.org** free API:
- Goals, assists, matches played per player
- Team, league, nationality, position
- Market value and salary are estimated from performance metrics
