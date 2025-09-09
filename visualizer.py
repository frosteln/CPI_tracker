import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List
from theme import PALETTE, get_city_color, colors_for_contributions

# --- Internal plotting functions that create themed figures ---

def _create_cpi_trends_fig(df: pd.DataFrame, cities: list) -> go.Figure:
    """Creates the main CPI index trend figure with the custom theme."""
    fig = go.Figure()
    city_colors = {'Hanoi': get_city_color('hanoi'), 'HCMC': get_city_color('hcmc')}
    for city in cities:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df[f'cpi_{city.lower()}'],
            mode='lines+markers',
            name=f'{city} CPI',
            line=dict(color=city_colors[city], width=2.5),
            marker=dict(color=city_colors[city], size=7)
        ))
    fig.update_layout(
        title_text='<b>CPI Trend Comparison</b> (Base Period = 100)',
        xaxis_title='Date',
        yaxis_title='CPI Value',
        legend_title='City',
        paper_bgcolor=PALETTE['background'],
        plot_bgcolor=PALETTE['background'],
        font=dict(color=PALETTE['text']),
        xaxis=dict(gridcolor=PALETTE['grid'], zeroline=False),
        yaxis=dict(gridcolor=PALETTE['grid'], zeroline=False),
        margin=dict(l=40, r=20, t=50, b=40)
    )
    return fig

def _create_inflation_rates_fig(df: pd.DataFrame, cities: list) -> go.Figure:
    """Creates the MoM and YoY inflation rates figure with the custom theme."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.15)
    
    city_colors = {'Hanoi': get_city_color('hanoi'), 'HCMC': get_city_color('hcmc')}
    
    for city in cities:
        fig.add_trace(go.Bar(
            name=f'{city} MoM', 
            x=df.index, 
            y=df[f'mom_inflation_{city.lower()}_%'],
            marker_color=city_colors[city]
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            name=f'{city} YoY', 
            x=df.index, 
            y=df[f'yoy_inflation_{city.lower()}_%'], 
            mode='lines+markers',
            line=dict(color=city_colors[city], width=2.5)
        ), row=2, col=1)

    fig.update_layout(
        title_text='<b>Inflation Rate Analysis</b>', 
        legend_title='Metric',
        paper_bgcolor=PALETTE['background'],
        plot_bgcolor=PALETTE['background'],
        font=dict(color=PALETTE['text']),
        bargap=0.3,
        margin=dict(l=40, r=20, t=50, b=40)
    )
    fig.update_yaxes(title_text="MoM Inflation %", row=1, col=1, gridcolor=PALETTE['grid'])
    fig.update_yaxes(title_text="YoY Inflation %", row=2, col=1, gridcolor=PALETTE['grid'])
    fig.update_xaxes(gridcolor=PALETTE['grid'])
    return fig

def _create_wow_bars_fig(df: pd.DataFrame, cities: list) -> go.Figure:
    """Creates a simple WoW (weekly-over-weekly) inflation bars figure."""
    fig = go.Figure()
    city_colors = {'Hanoi': get_city_color('hanoi'), 'HCMC': get_city_color('hcmc')}
    for city in cities:
        fig.add_trace(go.Bar(
            name=f'{city} WoW',
            x=df.index,
            y=df.get(f'mom_inflation_{city.lower()}_%', pd.Series(index=df.index)),
            marker_color=city_colors[city]
        ))

    fig.update_layout(
        title_text='<b>Weekly Inflation (WoW)</b>',
        xaxis_title='Week',
        yaxis_title='WoW Inflation %',
        paper_bgcolor=PALETTE['background'],
        plot_bgcolor=PALETTE['background'],
        font=dict(color=PALETTE['text']),
        bargap=0.3,
        margin=dict(l=40, r=20, t=50, b=40)
    )
    fig.update_xaxes(gridcolor=PALETTE['grid'])
    fig.update_yaxes(gridcolor=PALETTE['grid'])
    return fig

def _create_contribution_pie_fig(contribution_series: pd.Series, city: str) -> go.Figure:
    """Creates a themed donut chart for inflation contributions."""
    # Filter out zero or negligible contributions for a cleaner chart
    plot_series = contribution_series[abs(contribution_series) > 0.01]
    colors = colors_for_contributions(plot_series)
    fig = go.Figure(data=[go.Pie(
        labels=plot_series.index,
        values=plot_series.values,
        hole=.45,
        marker=dict(colors=colors),
        hovertemplate="<b>%{label}</b><br>Contribution: %{value:.2f}%<extra></extra>"
    )])

    fig.update_traces(textposition='inside', textinfo='percent+label', textfont_size=12)
    fig.update_layout(
        title_text=f"<b>Inflation Drivers for {city}</b>",
        paper_bgcolor=PALETTE['background'],
        font=dict(color=PALETTE['text']),
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    return fig

# --- KPI Cards Helpers ---

def _kpi_cards_html(df: pd.DataFrame, cities: List[str]) -> str:
    latest = df.index.max()
    prev = df.index.sort_values()[-2] if len(df) >= 2 else None

    def kpi_block(city: str) -> str:
        cl = city.lower()
        cpi = df.loc[latest, f"cpi_{cl}"]
        mom = df.loc[latest, f"mom_inflation_{cl}_%"] if prev is not None else float("nan")
        yoy = df.loc[latest, f"yoy_inflation_{cl}_%"] if len(df) >= 13 else float("nan")
        mom_class = "pos" if pd.notna(mom) and mom > 0 else "neg"
        yoy_class = "pos" if pd.notna(yoy) and yoy > 0 else "neg"
        return f"""
        <div class="kpi-card">
            <div class="kpi-title">{city}</div>
            <div class="kpi-value">CPI {cpi:.2f}</div>
            <div class="kpi-sub {mom_class}">MoM {'' if pd.isna(mom) else f'{mom:.2f}%'}
            </div>
            <div class="kpi-sub {yoy_class}">YoY {'' if pd.isna(yoy) else f'{yoy:.2f}%'}
            </div>
        </div>
        """

    return "".join(kpi_block(c) for c in cities)

def _kpi_cards_html_weekly(df: pd.DataFrame, cities: List[str]) -> str:
    latest = df.index.max()
    prev = df.index.sort_values()[-2] if len(df) >= 2 else None

    def kpi_block(city: str) -> str:
        cl = city.lower()
        cpi = df.loc[latest, f"cpi_{cl}"]
        wow = df.loc[latest, f"mom_inflation_{cl}_%"] if prev is not None else float("nan")
        wow_class = "pos" if pd.notna(wow) and wow > 0 else "neg"
        return f"""
        <div class=\"kpi-card\">
            <div class=\"kpi-title\">{city}</div>
            <div class=\"kpi-value\">CPI {cpi:.2f}</div>
            <div class=\"kpi-sub {wow_class}\">WoW {'' if pd.isna(wow) else f'{wow:.2f}%'}
            </div>
        </div>
        """

    return "".join(kpi_block(c) for c in cities)


def _humanize_table(df: pd.DataFrame, cities: List[str]) -> pd.DataFrame:
    cols = [c for c in df.columns if 'cat_cpi' not in c]
    mapping = {}
    for city in cities:
        cl = city.lower()
        mapping[f"cpi_{cl}"] = f"CPI ({city})"
        mapping[f"mom_inflation_{cl}_%"] = f"MoM {city} %"
        mapping[f"yoy_inflation_{cl}_%"] = f"YoY {city} %"
    out = df[cols].rename(columns=mapping).reset_index()
    if 'date' in out.columns:
        out = out.rename(columns={'date': 'Date'})
    elif 'index' in out.columns:
        out = out.rename(columns={'index': 'Date'})
    if 'Date' in out.columns:
        out['Date'] = pd.to_datetime(out['Date']).dt.strftime('%Y-%m-%d')
    cols_order = ['Date'] + [c for c in out.columns if c != 'Date']
    return out[cols_order]


def _latest_prices_html(latest_prices: Dict[str, pd.DataFrame], cities: List[str]) -> str:
    def fmt_price(v: float) -> str:
        try:
            return f"₫{int(v):,}".replace(",", ".")
        except Exception:
            return str(v)

    blocks: list[str] = []
    for city in cities:
        df = latest_prices.get(city)
        if df is None or len(df) == 0:
            continue
        # Ensure datetime for display
        if 'date' in df.columns:
            latest_dt = pd.to_datetime(df['date'].max())
            date_label = latest_dt.strftime('%b %Y')
        else:
            date_label = ''

        # Determine city color dot
        city_key = city.lower()
        dot_color = get_city_color(city_key)

        # Sort categories for stable display
        sdf = df.sort_values(['category', 'item']).reset_index(drop=True)

        cards = []
        for _, row in sdf.iterrows():
            cat = row['category']
            item = row['item']
            price = row['price']
            cards.append(
                f"""
                <div class=\"price-card\">
                    <div class=\"cat\">{cat}</div>
                    <div class=\"item\">{item}</div>
                    <div class=\"val\">{fmt_price(price)}</div>
                </div>
                """
            )

        block = f"""
        <div class=\"city-block\">\n            <div class=\"city-title\">\n                <div><span class=\"dot\" style=\"background:{dot_color}\"></span>{city}</div>\n                <div style=\"opacity:0.8; font-size:0.9em;\">{date_label}</div>\n            </div>\n            <div class=\"price-grid\">{''.join(cards)}</div>\n        </div>
        """
        blocks.append(block)

    return "".join(blocks)


def _recommendations_html(results_df: pd.DataFrame, contribution_data: Dict[str, pd.Series], cities: List[str]) -> str:
    latest = results_df.index.max()

    def risk_badge(mom: float) -> str:
        if pd.isna(mom):
            return '<span class="badge neutral">No MoM data</span>'
        if mom > 1.0:
            return '<span class="badge elevated">Elevated</span>'
        if mom >= 0.2:
            return '<span class="badge stable">Moderate</span>'
        if mom >= 0:
            return '<span class="badge stable">Low</span>'
        return '<span class="badge cooling">Cooling</span>'

    cards = []
    for city in cities:
        cl = city.lower()
        mom = results_df.loc[latest, f"mom_inflation_{cl}_%"] if f"mom_inflation_{cl}_%" in results_df.columns else float('nan')
        contrib = contribution_data.get(city, pd.Series(dtype=float))
        pos_top = contrib[contrib > 0].head(2)
        neg_top = contrib[contrib < 0].head(1)

        actions = []
        if pd.notna(mom):
            if mom > 1.0:
                actions.append("Consider targeted measures on key drivers.")
            elif mom >= 0.2:
                actions.append("Monitor sensitive categories; plan supply smoothing.")
            elif mom < 0:
                actions.append("Leverage cooling to rebuild inventories.")

        if len(pos_top) > 0:
            drivers = ", ".join([f"{k} (+{v:.2f}pp)" for k, v in pos_top.items()])
            actions.append(f"Top pressure: {drivers}.")
        if len(neg_top) > 0:
            k, v = neg_top.index[0], neg_top.iloc[0]
            actions.append(f"Offsetting relief: {k} ({v:.2f}pp).")

        items_html = "".join([f"<li>{a}</li>" for a in actions])
        card_html = f"""
        <div class=\"rec-card\">
            <div class=\"rec-title\">{city} {risk_badge(mom)}</div>
            <ul class=\"rec-list\">{items_html}</ul>
        </div>
        """
        cards.append(card_html)

    return "".join(cards)


def _recommendations2_html(results_df: pd.DataFrame, contribution_data: Dict[str, pd.Series], cities: List[str]) -> str:
    latest = results_df.index.max()
    idx = results_df.index

    def risk_badge(mom: float, yoy: float | float) -> str:
        if pd.isna(mom):
            return '<span class="badge neutral">No MoM data</span>'
        if mom > 1.0 or (pd.notna(yoy) and yoy > 3.0):
            return '<span class="badge elevated">Elevated</span>'
        if mom >= 0.2:
            return '<span class="badge stable">Moderate</span>'
        if mom >= 0:
            return '<span class="badge stable">Low</span>'
        return '<span class="badge cooling">Cooling</span>'

    def momentum_label(moms: pd.Series) -> str:
        if len(moms) < 3 or moms.tail(3).isna().any():
            return '<span class="chip">Momentum: n/a</span>'
        a, b, c = moms.tail(3).values
        if c > b > a:
            return '<span class="chip up">Uptrend</span>'
        if c < b < a:
            return '<span class="chip down">Downtrend</span>'
        return '<span class="chip flat">Sideways</span>'

    def volatility_label(moms: pd.Series) -> str:
        s = moms.tail(3).dropna()
        if len(s) < 2:
            return '<span class="chip">Vol: n/a</span>'
        v = float(s.std())
        if v >= 1.0:
            return f'<span class="chip vol-high">Vol: {v:.2f}</span>'
        if v >= 0.3:
            return f'<span class="chip vol-med">Vol: {v:.2f}</span>'
        return f'<span class="chip vol-low">Vol: {v:.2f}</span>'

    cards: list[str] = []
    for city in cities:
        cl = city.lower()
        mom_col = f"mom_inflation_{cl}_%"
        yoy_col = f"yoy_inflation_{cl}_%"
        mom_series = results_df[mom_col] if mom_col in results_df.columns else pd.Series(dtype=float)
        yoy_series = results_df[yoy_col] if yoy_col in results_df.columns else pd.Series(dtype=float)
        mom = mom_series.loc[latest] if mom_col in results_df.columns else float('nan')
        yoy = yoy_series.loc[latest] if yoy_col in results_df.columns else float('nan')

        contrib = contribution_data.get(city, pd.Series(dtype=float))
        pos_top = contrib[contrib > 0].sort_values(ascending=False).head(3)
        neg_top = contrib[contrib < 0].sort_values().head(2)

        cat_prefix = f"cat_cpi_{cl}_"
        cat_cols = [c for c in results_df.columns if c.startswith(cat_prefix)]
        accel_names: set[str] = set()
        if len(cat_cols) and len(idx) >= 3:
            for col in cat_cols:
                series = results_df[col]
                cat_mom = series.pct_change() * 100
                if cat_mom.isna().tail(2).any():
                    continue
                latest_m = float(cat_mom.loc[latest])
                prev_m = float(cat_mom.iloc[-2])
                if latest_m - prev_m > 0.2:
                    disp = col[len(cat_prefix):].replace('_', ' ').title()
                    accel_names.add(disp)

        actions: list[str] = []
        if pd.notna(mom):
            if mom > 1.0:
                actions.append("Elevated MoM: prioritize top pressure categories.")
            elif mom >= 0.2:
                actions.append("Moderate MoM: monitor and coordinate with suppliers.")
            elif mom < 0:
                actions.append("Cooling: consider inventory rebuild or price reviews.")
        if pd.notna(yoy) and yoy > 3.0:
            actions.append("YoY is high: consider medium-term stabilization measures.")

        if len(pos_top) > 0:
            drivers = []
            for k, v in pos_top.items():
                tag = " <span class=\"tag acc\">accelerating</span>" if k in accel_names else ""
                drivers.append(f"{k} (+{v:.2f}pp){tag}")
            actions.append("Top pressure: " + ", ".join(drivers) + ".")
        if len(neg_top) > 0:
            offs = []
            for k, v in neg_top.items():
                offs.append(f"{k} ({v:.2f}pp)")
            actions.append("Offsetting relief: " + ", ".join(offs) + ".")

        items_html = "".join([f"<li>{a}</li>" for a in actions])
        card_html = f"""
        <div class=\"rec-card\">\n            <div class=\"rec-title\">{city} {risk_badge(mom, yoy)}</div>\n            <div class=\"rec-meta\">{momentum_label(mom_series)} {volatility_label(mom_series)}</div>\n            <ul class=\"rec-list\">{items_html}</ul>\n        </div>\n        """
        cards.append(card_html)

    return "".join(cards)


# --- Main HTML Generation Function ---

def generate_html_report(
    results_df: pd.DataFrame,
    contribution_data: Dict[str, pd.Series],
    cities: List[str],
    filename: str | None = None,
    latest_prices: Dict[str, pd.DataFrame] | None = None,
    weekly_results_df: pd.DataFrame | None = None,
    weekly_contribution_data: Dict[str, pd.Series] | None = None,
    weekly_latest_prices: Dict[str, pd.DataFrame] | None = None,
):
    """
    Generates a single, self-contained, and beautifully designed HTML report.
    """
    # --- 1. Generate all plot figures ---
    fig_trends = _create_cpi_trends_fig(results_df, cities)
    fig_inflation = _create_inflation_rates_fig(results_df, cities)
    
    # Create a pie chart for each city
    contribution_figs = {city: _create_contribution_pie_fig(data, city) for city, data in contribution_data.items()}

    # --- 2. Convert plots and data to HTML components ---
    trends_html = fig_trends.to_html(full_html=False, include_plotlyjs=False)
    inflation_html = fig_inflation.to_html(full_html=False, include_plotlyjs=False)
    contribution_htmls = {city: fig.to_html(full_html=False, include_plotlyjs=False) for city, fig in contribution_figs.items()}
    
    # Generate contribution divs for the grid
    contribution_grid_html = "".join([f'<div class="chart-container">{html}</div>' for html in contribution_htmls.values()])

    summary_df = _humanize_table(results_df, cities).tail()
    summary_table_html = summary_df.to_html(classes='styled-table', float_format='{:.2f}'.format, border=0, index=False)

    # Recommendations / What Next
    recs_html = _recommendations2_html(results_df, contribution_data, cities)

    # KPIs
    kpis_html = _kpi_cards_html(results_df, cities)

    # Optional weekly section components
    weekly_sections = {
        'tabs_nav': '',
        'weekly_block': ''
    }

    if weekly_results_df is not None and weekly_contribution_data is not None:
        fig_trends_w = _create_cpi_trends_fig(weekly_results_df, cities)
        fig_wow = _create_wow_bars_fig(weekly_results_df, cities)
        contribution_figs_w = {city: _create_contribution_pie_fig(data, city) for city, data in weekly_contribution_data.items()}
        trends_html_w = fig_trends_w.to_html(full_html=False, include_plotlyjs=False)
        wow_html = fig_wow.to_html(full_html=False, include_plotlyjs=False)
        contribution_htmls_w = {city: fig.to_html(full_html=False, include_plotlyjs=False) for city, fig in contribution_figs_w.items()}
        contribution_grid_html_w = "".join([f'<div class="chart-container">{html}</div>' for html in contribution_htmls_w.values()])
        summary_df_w = _humanize_table(weekly_results_df, cities).tail()
        summary_table_html_w = summary_df_w.to_html(classes='styled-table', float_format='{:.2f}'.format, border=0, index=False)
        recs_html_w = _recommendations2_html(weekly_results_df, weekly_contribution_data, cities)
        kpis_html_w = _kpi_cards_html_weekly(weekly_results_df, cities)
        latest_prices_html_w = _latest_prices_html(weekly_latest_prices or {}, cities)

        weekly_sections['tabs_nav'] = """
        <div class="tabs">
            <button class="tab-button active" data-tab="monthly">Monthly</button>
            <button class="tab-button" data-tab="weekly">Weekly</button>
        </div>
        """

        weekly_sections['weekly_block'] = f"""
        <section id=\"tab-weekly\" class=\"tab-pane\" style=\"display:none;\">
            <h2 class=\"section-title\">Key Metrics Overview (Weekly)</h2>
            <div class=\"kpi-row\">{kpis_html_w}</div>
            <div class=\"chart-container full-width\">{summary_table_html_w}</div>

            <h2 class=\"section-title\">Current Basket Prices</h2>
            <div class=\"latest-grid\">{latest_prices_html_w}</div>

            <h2 class=\"section-title\">Recommendations</h2>
            <div class=\"rec-grid\">{recs_html_w}</div>

            <h2 class=\"section-title\">Visual Analysis</h2>
            <div class=\"grid-container\">
                <div class=\"chart-container full-width\">{trends_html_w}</div>
                <div class=\"chart-container full-width\">{wow_html}</div>
                {contribution_grid_html_w}
            </div>
        </section>
        """

    # Latest prices by category (optional)
    latest_prices_html = ""
    if latest_prices:
        latest_prices_html = _latest_prices_html(latest_prices, cities)

    # --- 3. Assemble the final HTML file with advanced CSS ---
    html_template = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Vietnam Urban CPI Analysis Report</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap" rel="stylesheet">
        <style>
            :root {{
                --header-bg: {PALETTE['header_bg']};
                --header-text: {PALETTE['header_text']};
                --table-header-bg: {PALETTE['table_header_bg']};
                --bg-color: #f6f6f7;
                --card-bg: #ffffff;
                --text-color: {PALETTE['text']};
                --shadow: 0 4px 12px rgba(0,0,0,0.08);
                --pos: #9e2a2b;   /* red tone */
                --neg: #6b705c;   /* grey/olive */
            }}
            body {{
                font-family: 'Poppins', sans-serif;
                margin: 0;
                background-color: var(--bg-color);
                color: var(--text-color);
            }}
            .header {{
                background-color: var(--header-bg);
                color: var(--header-text);
                padding: 20px 40px;
                text-align: center;
            }}
            .header h1 {{ margin: 0; font-weight: 600; }}
            .container {{
                max-width: 1400px;
                margin: 30px auto;
                padding: 0 20px;
            }}
            .badge {{
                display: inline-block;
                padding: 2px 8px;
                border-radius: 999px;
                font-size: 0.8em;
                margin-left: 8px;
                border: 1px solid #ddd;
                background: #fafafa;
            }}
            .badge.elevated {{ background:#ffe5e5; color:#9e2a2b; border-color:#f0b3b3; }}
            .badge.stable {{ background:#f1f5f3; color:#6b705c; border-color:#cfd5cf; }}
            .badge.cooling {{ background:#eef7ff; color:#3f3f3f; border-color:#d0e6ff; }}
            .badge.neutral {{ background:#f8f8f8; color:#666; }}
            .kpi-row {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 16px;
                margin-bottom: 18px;
            }}
            .kpi-card {{
                background: linear-gradient(180deg, #ffffff, #fbfbfb);
                border: 1px solid #eee;
                border-radius: 12px;
                padding: 16px 18px;
                box-shadow: var(--shadow);
            }}
            .kpi-title {{ font-weight: 600; color: var(--header-bg); margin-bottom: 6px; }}
            .kpi-value {{ font-size: 1.4em; font-weight: 600; margin-bottom: 6px; }}
            .kpi-sub {{ font-size: 0.95em; opacity: 0.9; }}
            .kpi-sub.pos {{ color: var(--pos); }}
            .kpi-sub.neg {{ color: var(--neg); }}
            .section-title {{
                font-size: 1.8em;
                font-weight: 600;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 3px solid var(--table-header-bg);
                color: var(--header-bg);
            }}
            .rec-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
                gap: 16px;
                margin-bottom: 12px;
            }}
            .rec-card {{
                background: var(--card-bg);
                border: 1px solid #eee;
                border-radius: 12px;
                padding: 14px 16px;
                box-shadow: var(--shadow);
            }}
            .rec-title {{ font-weight: 600; color: var(--header-bg); margin-bottom: 8px; }}
            .rec-meta {{ margin-bottom: 6px; }}
            .rec-list {{ margin: 0; padding-left: 20px; }}
            .rec-list li {{ margin: 4px 0; }}
            .chip {{ display:inline-block; padding:2px 8px; border-radius:8px; font-size:0.8em; background:#f3f3f3; border:1px solid #e5e5e5; margin-right:6px; }}
            .chip.up {{ background:#ffe5e5; color:#9e2a2b; border-color:#f0b3b3; }}
            .chip.down {{ background:#eef7ff; color:#3f3f3f; border-color:#d0e6ff; }}
            .chip.flat {{ background:#f8f8f8; color:#666; }}
            .chip.vol-high {{ background:#ffe5e5; color:#9e2a2b; border-color:#f0b3b3; }}
            .chip.vol-med {{ background:#fff6e5; color:#9e6c2a; border-color:#f3deb3; }}
            .chip.vol-low {{ background:#f1f5f3; color:#6b705c; border-color:#cfd5cf; }}
            .tag {{ display:inline-block; padding:1px 6px; font-size:0.75em; border-radius:6px; margin-left:4px; border:1px solid #eee; }}
            .tag.acc {{ background:#fff6f6; color:#9e2a2b; border-color:#f0b3b3; }}
            .grid-container {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                gap: 25px;
            }}
            /* Latest prices section */
            .latest-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
                gap: 18px;
                margin-bottom: 16px;
            }}
            .city-block {{
                background: var(--card-bg);
                border: 1px solid #eee;
                border-radius: 12px;
                box-shadow: var(--shadow);
                padding: 14px 16px;
            }}
            .city-title {{
                font-weight: 600;
                color: var(--header-bg);
                margin-bottom: 10px;
                display:flex; align-items:center; justify-content:space-between;
            }}
            .price-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 10px;
            }}
            .price-card {{
                border: 1px solid #eee;
                border-radius: 10px;
                padding: 10px 12px;
                background: #fff;
            }}
            .price-card .cat {{ font-size: 0.9em; color:#666; margin-bottom: 4px; }}
            .price-card .item {{ font-weight:600; color:#333; margin-bottom: 2px; }}
            .price-card .val {{ font-variant-numeric: tabular-nums; color:#111; }}
            .dot {{ width:8px; height:8px; border-radius:50%; display:inline-block; margin-right:6px; }}
            .chart-container {{
                background: var(--card-bg);
                padding: 20px;
                border-radius: 12px;
                box-shadow: var(--shadow);
                transition: transform 0.2s ease-in-out;
            }}
            .chart-container:hover {{ transform: translateY(-5px); }}
            .full-width {{ grid-column: 1 / -1; }}
            .tabs {{ display:flex; gap:8px; margin-bottom: 12px; }}
            .tab-button {{
                padding: 16px 32px;
                border: 1px solid #eee;
                background: #fff;
                border-radius: 8px;
                cursor: pointer;
            }}
            .tab-button.active {{
                background: var(--table-header-bg);
                color: #fff;
                border-color: var(--table-header-bg);
            }}
            .styled-table {{
                border-collapse: collapse;
                width: 100%;
                box-shadow: var(--shadow);
                border-radius: 12px;
                overflow: hidden;
            }}
            .styled-table thead tr {{
                background-color: var(--table-header-bg);
                color: #ffffff;
                text-align: left;
                font-weight: 600;
            }}
            .styled-table th, .styled-table td {{ padding: 15px 20px; }}
            .styled-table tbody tr {{ border-bottom: 1px solid #dddddd; }}
            .styled-table tbody tr:nth-of-type(even) {{ background-color: {PALETTE['table_row_light']}; }}
            .styled-table tbody tr:last-of-type {{ border-bottom: 2px solid var(--table-header-bg); }}
            .footer {{
                text-align: center;
                margin-top: 40px;
                padding: 20px;
                font-size: 0.9em;
                color: #777;
            }}
        </style>
    </head>
    <body>
        <header class="header">
            <h1>Vietnam Urban CPI Analysis Report</h1>
        </header>
        
        <main class="container">
            {weekly_sections['tabs_nav']}
            
            <section id="tab-monthly" class="tab-pane">
            <h2 class="section-title">Key Metrics Overview</h2>
            <div class="kpi-row">{kpis_html}</div>
            <div class="chart-container full-width">
                {summary_table_html}
            </div>

            <h2 class="section-title">Current Basket Prices</h2>
            <div class="latest-grid">{latest_prices_html}</div>

            <h2 class="section-title">Recommendations</h2>
            <div class="rec-grid">{recs_html}</div>
            
            <h2 class="section-title">Visual Analysis</h2>
            <div class="grid-container">
                <div class="chart-container full-width">
                    {trends_html}
                </div>
                <div class="chart-container full-width">
                    {inflation_html}
                </div>
                {contribution_grid_html}
            </div>
            </section>

            {weekly_sections['weekly_block']}
        </main>

        <footer class="footer">
            Report generated on {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
        </footer>
        <script>
            (function() {{
                const buttons = document.querySelectorAll('.tab-button');
                const monthlyPane = document.getElementById('tab-monthly');
                const weeklyPane = document.getElementById('tab-weekly');
                buttons.forEach(btn => {{
                    btn.addEventListener('click', () => {{
                        buttons.forEach(b => b.classList.remove('active'));
                        btn.classList.add('active');
                        const tab = btn.getAttribute('data-tab');
                        if (tab === 'weekly') {{
                            if (weeklyPane) weeklyPane.style.display = '';
                            monthlyPane.style.display = 'none';
                        }} else {{
                            monthlyPane.style.display = '';
                            if (weeklyPane) weeklyPane.style.display = 'none';
                        }}
                    }});
                }});
            }})();
        </script>
    </body>
    </html>
    """

    # --- 4. Write to file ---
    if filename is None:
        ts = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        filename = f"report/cpi_report_{ts}.html"
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_template)
        print(f"\nSuccessfully generated beautiful report: '{filename}'")
    except IOError as e:
        print(f"\nError writing to file: {e}")
