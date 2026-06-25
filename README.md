# 🏏 IPL Player Intelligence Dashboard

Streamlit webapp for IPL Player analysis — Internpe Task

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Place dataset
Make sure `Players.xlsx` is in the **same folder** as `app.py`

### 3. Run the app
```bash
streamlit run app.py
```
The app opens at `http://localhost:8501`

---

## Features

| Tab | What it shows |
|-----|---------------|
| 📊 Overview | Batting hand pie, player roles, age distribution |
| 🌍 Country Analysis | Players per country, role & batting breakdown |
| 🎳 Bowling Breakdown | Treemap, arm side pie, bowling type by country |
| 🔮 Win Predictor | ML-powered match win probability |
| 📋 Player Table | Filterable, downloadable player list |

## Sidebar Filters
- **Country** — filter by nationality
- **Batting Hand** — Right / Left
- **Bowling Skill** — all 16 bowling types
- **Player Role** — Batsman / Fast Bowler / Spin Bowler / All-rounder
- **Search** — search by player name

---
Built with ❤️ using Streamlit, Plotly & Pandas
