"""
HTML Report Generator for Ponder.

Generates self-contained HTML reports with embedded CSS and JavaScript.
Uses Chart.js for visualizations.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Any


def generate_html_report(profile_data: dict, output_path: str | Path = None) -> str:
    """
    Generate an HTML report from profile data.
    
    Args:
        profile_data: Dict from JSON profile export
        output_path: If provided, write HTML to this path
        
    Returns:
        HTML string
    """
    player = profile_data.get("player", "Unknown")
    summary = profile_data.get("summary", {})
    insights = profile_data.get("insights", [])
    games = profile_data.get("games", [])
    dimensions = summary.get("dimensions", {})
    
    # Prepare dimension data for charts
    dim_names = list(dimensions.keys())
    dim_means = [dimensions[d].get("mean", 0) or 0 for d in dim_names]
    dim_stds = [dimensions[d].get("std", 0) or 0 for d in dim_names]
    
    # Short names for radar chart
    short_names = {
        "Material Preference": "Material",
        "Mobility Preference": "Mobility",
        "Tension Preference": "Tension",
        "Risk Preference": "Risk",
        "Initiative Preference": "Initiative",
        "Hope/Deception Preference": "Practical",
        "Structural Soundness": "Structure",
    }
    dim_labels = [short_names.get(d, d) for d in dim_names]
    
    # Group insights by category
    archetype_insights = [i for i in insights if i.get("category") == "archetype"]
    dimension_insights = [i for i in insights if i.get("category") == "dimension"]
    pattern_insights = [i for i in insights if i.get("category") == "cross_dimension"]
    suggestion_insights = [i for i in insights if i.get("category") == "suggestion"]
    
    # Get archetype info
    archetype_title = ""
    archetype_desc = ""
    if archetype_insights:
        archetype_title = archetype_insights[0].get("title", "").replace("Player Type: ", "")
        archetype_desc = archetype_insights[0].get("description", "")
    
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ponder Profile: {player}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-primary: #0d1117;
            --bg-secondary: #161b22;
            --bg-tertiary: #21262d;
            --text-primary: #e6edf3;
            --text-secondary: #8b949e;
            --accent-blue: #58a6ff;
            --accent-green: #3fb950;
            --accent-purple: #a371f7;
            --accent-orange: #d29922;
            --accent-red: #f85149;
            --border-color: #30363d;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}
        
        header {{
            text-align: center;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border-color);
        }}
        
        h1 {{
            font-size: 2.5rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        .subtitle {{
            color: var(--text-secondary);
            font-size: 1.1rem;
        }}
        
        .stats-row {{
            display: flex;
            justify-content: center;
            gap: 2rem;
            margin-top: 1.5rem;
        }}
        
        .stat {{
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--accent-blue);
        }}
        
        .stat-label {{
            font-size: 0.85rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        .archetype-badge {{
            display: inline-block;
            margin-top: 1.5rem;
            padding: 0.75rem 1.5rem;
            background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
            border-radius: 2rem;
            font-weight: 600;
            font-size: 1.1rem;
        }}
        
        .archetype-desc {{
            margin-top: 0.75rem;
            color: var(--text-secondary);
            font-style: italic;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-bottom: 2rem;
        }}
        
        @media (max-width: 900px) {{
            .grid {{
                grid-template-columns: 1fr;
            }}
        }}
        
        .card {{
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.5rem;
        }}
        
        .card-title {{
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: var(--text-primary);
        }}
        
        .chart-container {{
            position: relative;
            height: 350px;
        }}
        
        .dimension-list {{
            list-style: none;
        }}
        
        .dimension-item {{
            padding: 0.75rem 0;
            border-bottom: 1px solid var(--border-color);
        }}
        
        .dimension-item:last-child {{
            border-bottom: none;
        }}
        
        .dimension-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }}
        
        .dimension-name {{
            font-weight: 500;
        }}
        
        .dimension-value {{
            font-family: 'SF Mono', 'Consolas', monospace;
            font-weight: 600;
        }}
        
        .dimension-value.positive {{
            color: var(--accent-green);
        }}
        
        .dimension-value.negative {{
            color: var(--accent-red);
        }}
        
        .dimension-value.neutral {{
            color: var(--text-secondary);
        }}
        
        .dimension-bar {{
            height: 6px;
            background: var(--bg-tertiary);
            border-radius: 3px;
            overflow: hidden;
        }}
        
        .dimension-bar-fill {{
            height: 100%;
            border-radius: 3px;
            transition: width 0.3s ease;
        }}
        
        .insight-card {{
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
        }}
        
        .insight-title {{
            font-weight: 600;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        .insight-title::before {{
            content: '';
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
        }}
        
        .insight-card.characteristic .insight-title::before {{
            background: var(--accent-blue);
        }}
        
        .insight-card.pattern .insight-title::before {{
            background: var(--accent-purple);
        }}
        
        .insight-card.suggestion .insight-title::before {{
            background: var(--accent-orange);
        }}
        
        .insight-description {{
            color: var(--text-secondary);
        }}
        
        section {{
            margin-bottom: 3rem;
        }}
        
        section > h2 {{
            font-size: 1.5rem;
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--accent-blue);
            display: inline-block;
        }}
        
        footer {{
            text-align: center;
            padding: 2rem;
            color: var(--text-secondary);
            font-size: 0.85rem;
            border-top: 1px solid var(--border-color);
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{player}</h1>
            <p class="subtitle">Cognitive Profile Analysis</p>
            <div class="stats-row">
                <div class="stat">
                    <div class="stat-value">{summary.get("games_analyzed", 0)}</div>
                    <div class="stat-label">Games Analyzed</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{summary.get("total_moves", 0)}</div>
                    <div class="stat-label">Moves Studied</div>
                </div>
            </div>
            {f'<div class="archetype-badge">{archetype_title}</div>' if archetype_title else ''}
            {f'<p class="archetype-desc">{archetype_desc}</p>' if archetype_desc else ''}
        </header>
        
        <div class="grid">
            <div class="card">
                <h3 class="card-title">Cognitive Dimensions</h3>
                <div class="chart-container">
                    <canvas id="radarChart"></canvas>
                </div>
            </div>
            
            <div class="card">
                <h3 class="card-title">Dimension Breakdown</h3>
                <ul class="dimension-list">
                    {generate_dimension_list(dimensions)}
                </ul>
            </div>
        </div>
        
        {generate_insights_section(dimension_insights, "Key Characteristics", "characteristic")}
        
        {generate_insights_section(pattern_insights, "Pattern Insights", "pattern")}
        
        {generate_insights_section(suggestion_insights, "Suggestions for Improvement", "suggestion")}
        
        <footer>
            <p>Generated on {datetime.now().strftime("%B %d, %Y at %H:%M")}</p>
            <p>Ponder - Cognitive profiling through chess</p>
        </footer>
    </div>
    
    <script>
        // Radar Chart
        const ctx = document.getElementById('radarChart').getContext('2d');
        new Chart(ctx, {{
            type: 'radar',
            data: {{
                labels: {json.dumps(dim_labels)},
                datasets: [{{
                    label: '{player}',
                    data: {json.dumps(dim_means)},
                    fill: true,
                    backgroundColor: 'rgba(88, 166, 255, 0.2)',
                    borderColor: 'rgba(88, 166, 255, 1)',
                    pointBackgroundColor: 'rgba(88, 166, 255, 1)',
                    pointBorderColor: '#fff',
                    pointHoverBackgroundColor: '#fff',
                    pointHoverBorderColor: 'rgba(88, 166, 255, 1)'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    r: {{
                        beginAtZero: false,
                        min: -1.5,
                        max: 1.5,
                        ticks: {{
                            stepSize: 0.5,
                            color: '#8b949e',
                            backdropColor: 'transparent'
                        }},
                        grid: {{
                            color: 'rgba(48, 54, 61, 0.8)'
                        }},
                        angleLines: {{
                            color: 'rgba(48, 54, 61, 0.8)'
                        }},
                        pointLabels: {{
                            color: '#e6edf3',
                            font: {{
                                size: 12,
                                weight: '500'
                            }}
                        }}
                    }}
                }},
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>'''
    
    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
    
    return html


def generate_dimension_list(dimensions: dict) -> str:
    """Generate HTML for the dimension list."""
    items = []
    
    interpretations = {
        "Material Preference": ("Materialistic", "Sacrificial"),
        "Mobility Preference": ("Flexible", "Committal"),
        "Tension Preference": ("Complex", "Simplifying"),
        "Risk Preference": ("Risk-seeking", "Risk-averse"),
        "Initiative Preference": ("Forcing", "Patient"),
        "Hope/Deception Preference": ("Practical/Tricky", "Objective"),
        "Structural Soundness": ("Positional", "Dynamic"),
    }
    
    for name, data in dimensions.items():
        mean = data.get("mean", 0) or 0
        std = data.get("std", 0) or 0
        
        # Determine color class
        if mean > 0.3:
            value_class = "positive"
        elif mean < -0.3:
            value_class = "negative"
        else:
            value_class = "neutral"
        
        # Get interpretation
        interp = interpretations.get(name, ("High", "Low"))
        if mean > 0.3:
            label = interp[0]
        elif mean < -0.3:
            label = interp[1]
        else:
            label = "Balanced"
        
        # Calculate bar position (center at 50%, range -1.5 to 1.5)
        bar_percent = ((mean + 1.5) / 3.0) * 100
        bar_percent = max(5, min(95, bar_percent))
        
        # Bar color
        if mean > 0:
            bar_color = "var(--accent-green)"
        elif mean < 0:
            bar_color = "var(--accent-red)"
        else:
            bar_color = "var(--text-secondary)"
        
        items.append(f'''
            <li class="dimension-item">
                <div class="dimension-header">
                    <span class="dimension-name">{name.replace(" Preference", "").replace(" Soundness", "")}</span>
                    <span class="dimension-value {value_class}">{mean:+.2f} ({label})</span>
                </div>
                <div class="dimension-bar">
                    <div class="dimension-bar-fill" style="width: {bar_percent}%; background: {bar_color};"></div>
                </div>
            </li>
        ''')
    
    return '\n'.join(items)


def generate_insights_section(insights: list, title: str, css_class: str) -> str:
    """Generate HTML for an insights section."""
    if not insights:
        return ""
    
    cards = []
    for insight in insights:
        cards.append(f'''
            <div class="insight-card {css_class}">
                <div class="insight-title">{insight.get("title", "")}</div>
                <p class="insight-description">{insight.get("description", "")}</p>
            </div>
        ''')
    
    return f'''
        <section>
            <h2>{title}</h2>
            {''.join(cards)}
        </section>
    '''


def generate_report_from_file(json_path: str | Path, output_path: str | Path = None) -> Path:
    """
    Generate HTML report from a JSON profile file.
    
    Args:
        json_path: Path to JSON profile
        output_path: Output path for HTML (default: same location with .html extension)
        
    Returns:
        Path to generated HTML file
    """
    json_path = Path(json_path)
    
    with open(json_path, 'r', encoding='utf-8') as f:
        profile_data = json.load(f)
    
    if output_path is None:
        output_path = json_path.with_suffix('.html')
    
    generate_html_report(profile_data, output_path)
    
    return Path(output_path)
