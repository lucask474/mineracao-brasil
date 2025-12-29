COLOR_PALETTE = {
    "background": "#0e1117",
    "panel": "#161b22",
    "accent": "#58a6ff",
    "green": "#00ff41",
    "red": "#ff6b6b",
    "grey": "#8b949e",
    "magenta": "#ff00ff",
    "orange": "#ff9800",
    "gauge": "#58a6ff",
    "bar_good": "#2d5f3f",
    "bar_bad": "#ff4b4b",
    "bar_alt": "#7ec8e3",
}

SLIDER_PARAMS = {
    "pib_china": {"min": 0.0, "max": 8.0, "default": 4.0, "step": 0.1},
    "eficiencia": {"min": 0.5, "max": 1.5, "default": 0.8, "step": 0.05},
    "num_sim": {"min": 1000, "max": 50000, "default": 10000, "step": 1000},
    "vol_pib": {"min": 0.5, "max": 5.0, "default": 2.0, "step": 0.1},
    "corr_tfp": {"min": -1.0, "max": 1.0, "default": -0.7, "step": 0.1},
    "df_students": {"min": 2, "max": 20, "default": 5},
}

SIM_LIMITS = {
    "tfp_bounds": (0.3, 1.8),
    "mineracao_bounds": (0.5, 8.0),
}

RISK_THRESHOLDS = [
    {"max": 5, "bg": "#1a7f4f", "fill": "#2d9970", "label": "Muito Baixo"},
    {"max": 15, "bg": "#6d7f1a", "fill": "#9dc714", "label": "Baixo"},
    {"max": 30, "bg": "#7f5f1a", "fill": "#ff9800", "label": "Moderado"},
    {"max": 50, "bg": "#7f2d1a", "fill": "#ff6b35", "label": "Alto"},
    {"max": 100, "bg": "#7f0000", "fill": "#ff0000", "label": "Crítico"},
]

GAUGE_STEPS = [
    {"range": (0, 1500), "color": "rgba(0, 255, 65, 0.3)"},
    {"range": (1500, 2500), "color": "rgba(255, 255, 0, 0.3)"},
    {"range": (2500, 10000), "color": "rgba(255, 107, 107, 0.3)"},
]
GAUGE_MAX = 10000
