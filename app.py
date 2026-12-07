from __future__ import annotations

import json
from copy import deepcopy
from typing import Any

import streamlit as st

import blackjack_engine as bj


APP_TITLE = "Blackjack Lab"
STORE_KEY = "blackjack-lab.session.v1"
EMPTY_SENTINEL = "__BLACKJACK_LAB_EMPTY__"
DEFAULT_STARTING_BALANCE = 2500


def default_rules() -> dict[str, Any]:
    return {
        "name": "Classic six-deck · S17",
        "decks": 6,
        "blackjack_payout": "3:2",
        "dealer_soft_17": "Stand soft 17",
        "double_rule": "Any first two cards",
        "double_after_split": True,
        "splitting": True,
        "split_match": "Exact rank",
        "max_split_hands": 4,
        "split_aces_one_card": True,
        "resplit_aces": False,
        "surrender": True,
        "insurance": True,
        "dealer_mode": bj.HOLE_PEEK,
        "reshuffle_mode": "Penetration auto",
        "penetration": 0.75,
    }


PRESETS: dict[str, dict[str, Any]] = {
    "Classic six-deck · S17": {
        **default_rules(),
        "name": "Classic six-deck · S17",
    },
    "Atlantic City · 8 decks": {
        **default_rules(),
        "name": "Atlantic City · 8 decks",
        "decks": 8,
        "surrender": True,
        "dealer_mode": bj.HOLE_PEEK,
        "penetration": 0.75,
    },
    "Vegas · H17": {
        **default_rules(),
        "name": "Vegas · H17",
        "dealer_soft_17": "Hit soft 17",
        "surrender": False,
    },
    "Single-deck · 3:2": {
        **default_rules(),
        "name": "Single-deck · 3:2",
        "decks": 1,
        "double_rule": "Hard 9–11 only",
        "double_after_split": False,
        "penetration": 0.70,
    },
    "European · no hole card": {
        **default_rules(),
        "name": "European · no hole card",
        "dealer_soft_17": "Hit soft 17",
        "dealer_mode": bj.NO_HOLE,
        "surrender": False,
    },
}

RULE_FORM_KEYS = [
    "decks",
    "blackjack_payout",
    "dealer_soft_17",
    "double_rule",
    "double_after_split",
    "splitting",
    "split_match",
    "max_split_hands",
    "split_aces_one_card",
    "resplit_aces",
    "surrender",
    "insurance",
    "dealer_mode",
    "reshuffle_mode",
    "penetration",
]


def rule_widget_key(rule_key: str) -> str:
    return "rule_penetration_pct" if rule_key == "penetration" else f"rule_{rule_key}"


def make_game_data() -> dict[str, Any]:
    rules = default_rules()
    return {
        "version": 1,
        "starting_balance": DEFAULT_STARTING_BALANCE,
        "balance": DEFAULT_STARTING_BALANCE,
        "rules": deepcopy(rules),
        "draft_rules": deepcopy(rules),
        "shoe": bj.new_shoe(rules),
        "round": None,
        "history": [],
        "show_hand_math": False,
    }


@st.cache_resource
def local_storage_bridge():
    return st.components.v2.component(
        name="blackjack_lab_local_storage",
        html='<span id="storage-bridge" aria-hidden="true"></span>',
        css="#storage-bridge { display: none; }",
        js=f"""
        export default function({{ data, setStateValue }}) {{
          const storeKey = {json.dumps(STORE_KEY)};
          try {{
            if (!data || data.ready !== true) {{
              const saved = window.localStorage.getItem(storeKey);
              setStateValue("loaded", saved === null ? {json.dumps(EMPTY_SENTINEL)} : saved);
              setStateValue("storage_error", null);
              return;
            }}
            if (data.clear === true) {{
              window.localStorage.removeItem(storeKey);
              setStateValue("storage_error", null);
              return;
            }}
            const encoded = JSON.stringify(data.payload);
            if (window.localStorage.getItem(storeKey) !== encoded) {{
              window.localStorage.setItem(storeKey, encoded);
            }}
            setStateValue("storage_error", null);
          }} catch (error) {{
            setStateValue("storage_error", String(error && error.message ? error.message : error));
          }}
        }}
        """,
    )


def mount_storage_bridge(
    *,
    ready: bool,
    payload: dict[str, Any] | None = None,
    clear: bool = False,
    component_key: str = "blackjack_browser_storage",
) -> None:
    bridge = local_storage_bridge()
    bridge(
        data={"ready": ready, "payload": payload, "clear": clear},
        default={"loaded": None, "storage_error": None},
        on_loaded_change=lambda: None,
        on_storage_error_change=lambda: None,
        key=component_key,
        width="content",
        height=1,
    )


def component_value(name: str, default=None):
    result = st.session_state.get("blackjack_browser_storage")
    if result is None:
        return default
    try:
        return getattr(result, name, default)
    except Exception:
        return default


def hydrate_game() -> bool:
    if st.session_state.get("_game_hydrated"):
        return True
    loaded = component_value("loaded")
    if loaded is None:
        return False
    if loaded == EMPTY_SENTINEL:
        data = make_game_data()
    else:
        try:
            data = json.loads(loaded)
            if not isinstance(data, dict) or data.get("version") != 1 or "shoe" not in data:
                raise ValueError("Unsupported saved session format")
        except (json.JSONDecodeError, TypeError, ValueError):
            data = make_game_data()
            st.session_state["_storage_warning"] = "The saved browser session could not be read, so a fresh shoe was started."
    # Upgrade sessions saved by earlier versions without discarding their shoe or history.
    history = data.setdefault("history", [])
    if "starting_balance" not in data or "balance" not in data:
        data.setdefault("starting_balance", DEFAULT_STARTING_BALANCE)
        recorded_net = sum(float(hand.get("total_net", 0.0)) for hand in history)
        data.setdefault("balance", float(data["starting_balance"]) + recorded_net)
    data.setdefault("show_hand_math", False)
    st.session_state.setdefault("starting_balance_input", int(data["starting_balance"]))
    saved_round = data.get("round") or {}
    if saved_round:
        remembered_bet = float(saved_round.get("initial_wager", 0.0))
    elif history:
        remembered_bet = float(history[-1].get("initial_wager", 0.0))
    else:
        remembered_bet = 0.0
    st.session_state.setdefault("wager_input", remembered_bet)
    st.session_state.setdefault("bet_stack", [remembered_bet] if remembered_bet > 0 else [])
    st.session_state.setdefault("_welcome_menu_open", True)
    st.session_state["show_hand_math"] = bool(data["show_hand_math"])
    st.session_state["game_data"] = data
    st.session_state["_game_hydrated"] = True
    return True


def get_game() -> dict[str, Any]:
    if "game_data" not in st.session_state:
        st.session_state.game_data = make_game_data()
    return st.session_state.game_data


def style_app() -> None:
    st.markdown(
        """
        <style>
        /* Blackjack table UI: responsive felt, cards, betting, and math panel. */
        :root { color-scheme:dark; --felt:#12583b; --felt-deep:#073323; --gold:#e1bd62; --cream:#f4f0e2; --panel:#10251e; }
        .stApp { background:radial-gradient(ellipse at 50% 18%,#0f3829 0%,#071f18 72%,#04130f 100%); color:#f4f5ef; min-height:100vh; font-family:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif; }
        [data-testid="stHeader"] { height:2rem; background:transparent; }
        #MainMenu, footer { visibility:hidden; height:0; }
        .block-container { width:min(100% - 2rem,78rem); max-width:78rem; padding:.65rem 0 2rem; margin-inline:auto; }
        [data-testid="stSidebar"] { background:#101b17; border-right:1px solid rgba(225,189,98,.18); }
        [data-testid="stSidebar"] * { color:#e7ede8; }
        .hero { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.2rem 0 .65rem; margin-bottom:.2rem; border-bottom:1px solid rgba(225,189,98,.19); }
        .hero h1 { margin:0 !important; color:#fbf4df; font:750 clamp(1.35rem,2vw,1.8rem)/1.1 Inter,ui-sans-serif,system-ui,sans-serif !important; letter-spacing:.01em; text-shadow:0 2px 8px #0008; }
        .brand { color:#f0d888; font:700 .68rem/1.3 Inter,ui-sans-serif,system-ui,sans-serif; letter-spacing:.18em; text-transform:uppercase; }
        .hero-note { color:#c0d4c8; font-size:.78rem; }
        h2,h3,h4,p,label,.stMarkdown,[data-testid="stMetricLabel"] { font-family:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif; }
        h2,h3 { color:#f5eccd; letter-spacing:-.02em; }
        .eyebrow { color:#f0d37e; text-transform:uppercase; letter-spacing:.12em; font:650 .67rem/1.3 ui-monospace,SFMono-Regular,Consolas,monospace; }
        .st-key-table_toolbar { margin:.4rem 0 .6rem; }
        .st-key-table_toolbar [data-testid="stHorizontalBlock"] { align-items:center; }
        .st-key-table_toolbar .stButton button { border-radius:999px; min-height:2.45rem; }
        .st-key-table_toolbar .stToggle { justify-content:flex-end; }
        .st-key-table_hud [data-testid="stHorizontalBlock"] { display:grid !important; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.5rem; }
        .st-key-table_hud [data-testid="column"] { width:auto !important; min-width:0 !important; }
        .st-key-table_hud [data-testid="stMetric"] { min-height:4.5rem; padding:.55rem .8rem; border:1px solid rgba(240,226,179,.2); border-radius:.9rem; background:linear-gradient(135deg,#163429,#0b2119); }
        .st-key-table_hud [data-testid="stMetricLabel"] { color:#bcd2c5; }
        .st-key-table_hud [data-testid="stMetricValue"] { color:#f6e8bb; font:700 clamp(1rem,2vw,1.4rem) ui-monospace,SFMono-Regular,Consolas,monospace; }
        .st-key-play_layout [data-testid="stHorizontalBlock"]:has(.st-key-math_panel) { display:grid !important; grid-template-columns:minmax(0,2.45fr) minmax(17rem,.95fr); align-items:start; gap:clamp(.8rem,2vw,1.4rem); }
        .st-key-play_layout [data-testid="stHorizontalBlock"]:has(.st-key-math_panel) > [data-testid="column"] { width:auto !important; min-width:0 !important; }
        .st-key-play_layout .st-key-math_panel { position:sticky; top:.75rem; max-height:calc(100vh - 2rem); overflow:auto; padding:clamp(.75rem,1.4vw,1.1rem); border:1px solid rgba(240,226,179,.2); border-radius:1rem; background:linear-gradient(145deg,rgba(13,37,29,.96),rgba(8,25,20,.96)); box-shadow:0 .6rem 1.8rem #0003; }
        .st-key-advice_toggle { position:sticky; bottom:0; z-index:5; padding:.4rem .15rem; background:linear-gradient(0deg,#0b211a 74%,transparent); }
        .felt-table { position:relative; display:grid; grid-template-rows:minmax(7.5rem,.9fr) auto minmax(10rem,1.15fr); gap:clamp(.35rem,1.2vh,.8rem); min-height:clamp(27rem,53vh,37rem); padding:clamp(1rem,2.6vw,2rem); overflow:hidden; border:.45rem solid #654a30; border-radius:2rem; background:radial-gradient(ellipse at 50% 32%,#26774f 0%,#17613d 46%,#0a3928 100%); box-shadow:inset 0 0 0 .15rem #d6b257,inset 0 0 3rem #001b1280,0 1rem 2rem #0005; }
        .felt-table:before { content:''; position:absolute; inset:.55rem; border:1px solid rgba(241,221,162,.22); border-radius:1.45rem; pointer-events:none; }
        .table-seats { display:contents; }
        .table-seat { position:relative; z-index:1; min-width:0; width:100%; text-align:center; }
        .table-seat.dealer-seat { grid-row:1; grid-column:1; align-self:center; }
        .table-seat.player-seat { grid-row:3; grid-column:1; align-self:center; }
        .seat-heading { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:.12rem; margin-bottom:.3rem; }
        .table-label { margin:.1rem 0 .3rem; color:#e3f1e7; text-shadow:0 1px 3px #00180f; font:650 .65rem ui-monospace,SFMono-Regular,Consolas,monospace; letter-spacing:.11em; text-transform:uppercase; }
        .seat-total,.hand-total { color:#fffdf2; text-shadow:0 1px 5px #00160e; font-weight:750; font-size:clamp(1rem,1.8vw,1.35rem); }
        .seat-total { padding:.12rem .6rem; border-radius:999px; background:#062a1f9c; }
        .cards { display:flex; justify-content:center; align-items:center; flex-wrap:wrap; min-height:clamp(4.6rem,9vw,6.2rem); padding:.18rem .5rem; }
        .playing-card { flex:0 0 auto; display:flex; flex-direction:column; align-items:flex-start; justify-content:space-between; width:clamp(3.2rem,4.4vw,4.2rem); height:clamp(4.5rem,6.3vw,5.9rem); box-sizing:border-box; margin-inline-start:-.58rem; padding:.35rem; border:1px solid #d8d5cc; border-radius:.48rem; background:linear-gradient(145deg,#fffefa,#e8e4d7); color:#202b27; box-shadow:0 .35rem .7rem #00140e66; font:750 1rem Inter,ui-sans-serif,system-ui,sans-serif; text-align:left; animation:deal-in .2s ease-out both; }
        .cards .playing-card:first-child { margin-inline-start:0; }
        .cards .playing-card:nth-child(odd) { rotate:-3deg; }
        .cards .playing-card:nth-child(even) { rotate:3deg; }
        .playing-card .suit { font-size:.96rem; line-height:1; }
        .playing-card.red { color:#bd3039; }
        .playing-card.back { align-items:center; justify-content:center; border:2px solid #f5e5b8; background:repeating-linear-gradient(45deg,#123b72,#123b72 5px,#1f5b96 5px,#1f5b96 10px); color:#f5e5b8; font-size:.62rem; }
        @keyframes deal-in { from { opacity:0; translate:0 -.55rem; scale:.96; } to { opacity:1; translate:0 0; scale:1; } }
        .player-hands { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr)); align-items:center; gap:.7rem; width:min(100%,58rem); margin-inline:auto; }
        .player-hand { min-width:0; padding:.4rem .35rem; border:1px solid transparent; border-radius:.9rem; transition:border-color .18s,box-shadow .18s,background .18s; }
        .player-hand.is-active { border-color:#f2d779; background:rgba(3,37,25,.34); box-shadow:0 0 0 .12rem #f1d47530,0 0 1.5rem #f4d77229; }
        .hand-total { display:inline-flex; align-items:center; gap:.35rem; margin:.12rem 0 .18rem; padding:.16rem .55rem; border:1px solid #ffffff3a; border-radius:999px; background:#082b20c9; font-size:.85rem; }
        .hand-status { color:#f1dfaa; font-size:.65rem; font-weight:550; }
        .hand-math-chip { display:inline-flex; flex-wrap:wrap; justify-content:center; gap:.25rem .55rem; max-width:100%; margin:.12rem auto 0; padding:.22rem .52rem; border:1px solid #f1d77e66; border-radius:999px; background:#082d22c9; color:#f6ebc9; font-size:.65rem; line-height:1.35; }
        .table-center { z-index:2; display:flex; grid-row:2; flex-wrap:wrap; justify-content:center; align-items:center; gap:.6rem 1.25rem; min-height:3rem; text-align:center; }
        .table-prompt { color:#fffbea; font-size:clamp(1.15rem,2.6vw,1.85rem); font-weight:750; text-shadow:0 2px 5px #00170f; }
        .table-result { padding:.35rem .85rem; border:1px solid #f1d47695; border-radius:999px; background:#071e17da; color:#ffe27c; font-size:clamp(1rem,2.2vw,1.5rem); font-weight:800; letter-spacing:.025em; text-shadow:0 2px 4px #000; box-shadow:0 .3rem 1rem #00190e55; }
        .table-result.lose { color:#ff9b84; border-color:#ff9b8466; }
        .table-result.push { color:#e3ebea; border-color:#d7e5e466; }
        .bet-spot { display:flex; align-items:center; gap:.4rem; color:#fff6d9; font-size:.75rem; font-weight:650; }
        .bet-stack { display:flex; align-items:center; min-width:2.8rem; }
        .bet-marker { display:grid; place-items:center; width:2.15rem; height:2.15rem; margin-inline-start:-.3rem; border:.2rem dashed #fff9; border-radius:50%; background:radial-gradient(circle,#f3f2e8 0 47%,#2477a3 49%); color:#09251e; font:750 .52rem ui-monospace,SFMono-Regular,Consolas,monospace; box-shadow:0 .2rem .35rem #0005; }
        .table-controls { margin:.65rem 0 .45rem; padding:.7rem .8rem; border:1px solid #f1e2b526; border-radius:1rem; background:#0d2119b8; }
        .table-controls .stButton button { min-height:2.65rem; border-radius:999px; font-weight:700; }
        .st-key-chip_1 button,.st-key-chip_10 button,.st-key-chip_100 button,.st-key-chip_500 button { min-height:3.25rem; border:3px dashed #fff9; border-radius:999px; color:#101a15; font-weight:800; box-shadow:inset 0 0 0 3px #0002,0 .25rem .55rem #0004; }
        .st-key-chip_1 button { background:radial-gradient(circle,#faf6e8 0 48%,#919c94 50%); }
        .st-key-chip_10 button { background:radial-gradient(circle,#fff1f1 0 48%,#b4373e 50%); }
        .st-key-chip_100 button { background:radial-gradient(circle,#f5f8ff 0 48%,#3155a3 50%); }
        .st-key-chip_500 button { background:radial-gradient(circle,#f9efd6 0 48%,#a97822 50%); }
        .st-key-chip_row [data-testid="stHorizontalBlock"] { display:grid !important; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.45rem; }
        .st-key-chip_row [data-testid="column"] { width:auto !important; min-width:0 !important; }
        .st-key-placed_chips [data-testid="stHorizontalBlock"] { display:flex; flex-wrap:wrap; }
        .st-key-placed_chips button { min-height:2.2rem; border-radius:999px; border-color:#f1e5b44d; background:#17372b; color:#f7ecc8; font-size:.78rem; }
        .st-key-action_controls { margin:.7rem 0; padding:.7rem .8rem; border:1px solid #ffffff27; border-radius:1rem; background:#071e17a8; }
        .st-key-action_controls .stButton button { min-height:3rem; width:100%; border-radius:.8rem; color:white; font-weight:750; }
        .st-key-action_hit button,.st-key-action_hit_best button { background:#23784e !important; border-color:#55bd83 !important; color:#fff !important; }
        .st-key-action_stand button,.st-key-action_stand_best button { background:#aa443d !important; border-color:#eb8174 !important; color:#fff !important; }
        .st-key-action_double button,.st-key-action_double_best button { background:#a3751d !important; border-color:#eed077 !important; color:#fff !important; }
        .st-key-action_split button,.st-key-action_split_best button { background:#6947a0 !important; border-color:#aa8add !important; color:#fff !important; }
        .st-key-action_surrender button,.st-key-action_surrender_best button { background:#44524b !important; border-color:#a5b4ab !important; color:#fff !important; }
        .st-key-insurance_take button { background:#d4d8cf !important; border-color:#fff !important; color:#1b2922 !important; }
        .st-key-insurance_decline button { background:#46574e !important; border-color:#a8b9ad !important; color:#fff !important; }
        .st-key-action_hit_best button,.st-key-action_stand_best button,.st-key-action_double_best button,.st-key-action_split_best button,.st-key-action_surrender_best button { outline:.18rem solid #f2d779; outline-offset:.08rem; box-shadow:0 0 1rem #f3d66b55; }
        .st-key-action_hit_best button:after,.st-key-action_stand_best button:after,.st-key-action_double_best button:after,.st-key-action_split_best button:after,.st-key-action_surrender_best button:after { content:'  ★'; color:#fff0a6; }
        .st-key-math_panel { min-width:0; }
        .decision-card { min-height:6.25rem; padding:.8rem; border:1px solid #f0d97b33; border-radius:.8rem; background:linear-gradient(145deg,#17392c,#0c211a); }
        .decision-card.recommended { border-color:#f0d578; box-shadow:0 0 0 .12rem #e9cc6933; }
        .decision-action { color:#d9e7dc; font-size:.68rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
        .decision-ev { margin:.45rem 0 .12rem; color:#f7e8bd; font:700 1.25rem ui-monospace,SFMono-Regular,Consolas,monospace; }
        .decision-se,.subtle,.ev-rail-note { color:#b5c8bd; font-size:.72rem; line-height:1.45; }
        .recommendation { margin:.55rem 0; padding:.7rem .8rem; border-left:.2rem solid var(--gold); border-radius:0 .6rem .6rem 0; background:#dfbe6220; color:#faedc8; }
        .ev-rail-title { margin:.2rem 0; color:#f1da92; font-size:.85rem; font-weight:750; letter-spacing:.04em; }
        .ev-rail-context { margin:0 0 .5rem; color:#c2d5c9; font-size:.73rem; }
        .ev-rail-row { display:flex; justify-content:space-between; gap:.5rem; margin:.28rem 0; padding:.4rem .5rem; border:1px solid #ffffff1b; border-radius:.55rem; background:#ffffff08; color:#e5ece6; font-size:.78rem; }
        .ev-rail-row.recommended { border-color:#f0d5789c; background:#e5c75c13; }
        .ev-rail-value { color:#f6e5ae; font:650 .78rem ui-monospace,SFMono-Regular,Consolas,monospace; white-space:nowrap; }
        .bar-row { display:grid; grid-template-columns:4.3rem minmax(2rem,1fr) 2.7rem; align-items:center; gap:.42rem; margin:.35rem 0; color:#d5e0d8; font-size:.7rem; }
        .bar-track { height:.4rem; overflow:hidden; border-radius:999px; background:#253a31; }
        .bar-fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#b48b35,#f3d680); }
        .mono { font-family:ui-monospace,SFMono-Regular,Consolas,monospace; }
        .rank-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(3.2rem,1fr)); gap:.35rem; margin:.5rem 0; }
        .rank-cell { display:flex; justify-content:space-between; gap:.25rem; padding:.4rem; border:1px solid #f1e2b526; border-radius:.5rem; background:#122a20; color:#f0e8cf; font:.72rem ui-monospace,SFMono-Regular,Consolas,monospace; }
        [data-testid="stMetric"] { border:1px solid #f1e2b526; border-radius:.8rem; background:#10291f; }
        [data-testid="stMetricValue"] { color:#f4e2ad; font-family:ui-monospace,SFMono-Regular,Consolas,monospace; }
        .stButton button { min-height:2.55rem; border:1px solid #d2bb745c; border-radius:.7rem; transition:transform .14s ease,filter .14s ease,box-shadow .14s ease; }
        .stButton button:hover { transform:translateY(-1px); filter:brightness(1.12); }
        .stButton button:focus-visible,[role="switch"]:focus-visible,button:focus-visible { outline:.18rem solid #ffdf75 !important; outline-offset:.15rem; }
        .stButton button:disabled { opacity:.4; }
        .stButton button[kind="primary"] { border:1px solid #f3db8b; background:linear-gradient(135deg,#e3c66e,#b88b31); color:#17241c; font-weight:800; }
        div[data-baseweb="tab-list"] { flex-wrap:wrap; gap:.25rem; border-bottom:1px solid #ecd98938; }
        button[data-baseweb="tab"] { color:#d5e1d8; }
        button[data-baseweb="tab"][aria-selected="true"] { color:#ffe28a; }
        [data-testid="stExpander"] { border:1px solid #f1e2b52e; border-radius:.8rem; background:#10281e9c; }
        div[data-testid="stDialog"] > div { border:1px solid #f2dd9b; border-radius:1.1rem; background:linear-gradient(145deg,#18372a,#0b1c16) !important; box-shadow:0 1rem 3rem #0009; }
        .resume-chip { display:grid; place-items:center; width:5.5rem; height:5.5rem; margin:.5rem auto; border:.35rem dashed #fff9; border-radius:50%; background:radial-gradient(circle,#f1f4f2 0 48%,#2477a3 50%); color:#14211f; font:750 .9rem ui-monospace,SFMono-Regular,Consolas,monospace; }
        .resume-balance { color:#fff1c6; text-align:center; font-size:1.6rem; font-weight:800; }
        @media (max-width:63.99rem) {
          .st-key-play_layout [data-testid="stHorizontalBlock"]:has(.st-key-math_panel) { grid-template-columns:minmax(0,1fr); }
          .st-key-play_layout .st-key-math_panel { position:static; max-height:none; overflow:visible; }
        }
        @media (max-width:37.49rem) {
          .block-container { width:calc(100% - 1rem); padding:.45rem 0 1.2rem; }
          .hero { align-items:flex-start; flex-direction:column; gap:.3rem; }
          .felt-table { grid-template-rows:minmax(6.8rem,.85fr) auto minmax(10.3rem,1.15fr); min-height:clamp(23rem,47vh,27rem); padding:.8rem .45rem; border-width:.3rem; border-radius:1.3rem; }
          .felt-table:before { inset:.35rem; border-radius:.9rem; }
          .playing-card { width:3.05rem; height:4.3rem; margin-inline-start:-.5rem; padding:.28rem; font-size:.9rem; }
          .playing-card .suit { font-size:.82rem; }
          .player-hands { grid-template-columns:repeat(auto-fit,minmax(min(100%,9.5rem),1fr)); gap:.35rem; }
          .player-hand { padding:.3rem .12rem; }
          .st-key-action_controls [data-testid="stHorizontalBlock"] { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.4rem; }
          .st-key-action_controls [data-testid="column"] { width:auto !important; min-width:0 !important; }
          .st-key-table_hud [data-testid="stMetric"] { padding:.4rem .45rem; }
          .st-key-table_hud [data-testid="stMetricLabel"] { font-size:.65rem; }
          .st-key-table_hud [data-testid="stMetricValue"] { font-size:.95rem; }
          .st-key-placed_chips [data-testid="stHorizontalBlock"] { display:flex; overflow-x:auto; flex-wrap:nowrap; padding-bottom:.25rem; }
          .st-key-placed_chips [data-testid="column"] { min-width:4.8rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def card_html(card: str, index: int) -> str:
    suits = ["♠", "♥", "♦", "♣"]
    suit = suits[(bj.RANK_INDEX[card] + index) % len(suits)]
    color_class = "red" if suit in {"♥", "♦"} else ""
    return f'<div class="playing-card {color_class}"><span>{card}</span><span class="suit">{suit}</span></div>'


def cards_html(cards: list[str], hidden: bool = False, hidden_count: int = 0) -> str:
    visible = "".join(card_html(card, index) for index, card in enumerate(cards))
    if hidden:
        visible += '<div class="playing-card back"><span>21</span><span>?</span></div>'
    for _ in range(hidden_count):
        visible += '<div class="playing-card back"><span>DEAL</span><span>?</span></div>'
    return f'<div class="cards">{visible}</div>'


def show_shoe_composition(game: dict[str, Any], round_state: dict[str, Any] | None) -> None:
    shoe = game["shoe"]
    with st.expander("Shoe composition by rank"):
        if round_state and round_state.get("phase") != "complete":
            composition = bj.unseen_counts(shoe, round_state)
            st.caption("Analytical unseen pool. It includes the face-down dealer card when one is in play; the card remains unknown. A negative peek is also applied as a condition in the probability model.")
        else:
            composition = list(shoe["cards"])
            st.caption("Physical cards left to draw. The completed hand's cards, including the revealed dealer cards, have been removed.")
        total_unseen = sum(composition)
        grid = "".join(
            f'<div class="rank-cell"><b>{rank}</b><span>{count}</span></div>'
            for rank, count in zip(bj.RANKS, composition)
        )
        st.markdown(f'<div class="rank-grid">{grid}</div>', unsafe_allow_html=True)
        st.caption(f"{total_unseen} cards in this composition snapshot.")


def show_shoe_snapshot(game: dict[str, Any], round_state: dict[str, Any] | None) -> None:
    """Render the compact shoe status row after the current table controls.

    Keeping this separate from ``show_table`` lets the player's legal actions
    occupy the first row beneath the felt table. The shoe information remains
    available, but is deliberately placed at the bottom of the play view so it
    does not compete with the decision controls.
    """
    shoe = game["shoe"]
    remaining = sum(shoe["cards"])
    shoe_fraction = remaining / max(1, shoe["initial_total"])
    shoe_cols = st.columns(3)
    shoe_cols[0].metric("Shoe used", f"{(1-shoe_fraction)*100:.0f}%")
    shoe_cols[1].metric("Hands in shoe", shoe["rounds"])
    shoe_cols[2].metric("Dealer rule", game["rules"]["dealer_soft_17"].replace(" soft", ""))
    show_shoe_composition(game, round_state)


def _hand_total_label(cards: list[str]) -> str:
    total, soft = bj.hand_value(cards)
    return f"{'Soft' if soft else 'Hard'} {total}"


def _format_money(value: float, *, signed: bool = False) -> str:
    amount = float(value)
    precision = 0 if amount.is_integer() else 2
    number = f"{abs(amount):,.{precision}f}"
    if signed:
        return f"{'-' if amount < 0 else '+'}${number}"
    return f"{'-' if amount < 0 else ''}${number}"


def show_table(
    game: dict[str, Any],
    analysis: dict[str, Any] | None = None,
    insurance_info: dict[str, Any] | None = None,
) -> None:
    round_state = game.get("round")
    shoe = game["shoe"]
    phase = round_state.get("phase") if round_state else None
    bet_amount = (
        float(round_state.get("initial_wager", 0.0))
        if phase in {"insurance", "player", "dealer"}
        else float(st.session_state.get("wager_input", 0.0))
    )
    bet_markup = ""
    if bet_amount > 0:
        chip_count = min(5, max(1, len(st.session_state.get("bet_stack", []))))
        stack = "".join('<span class="bet-marker">●</span>' for _ in range(chip_count))
        bet_markup = (
            f'<div class="bet-spot" aria-label="Current bet {_format_money(bet_amount)} credits">'
            f'<span>Bet {_format_money(bet_amount)}</span><span class="bet-stack">{stack}</span></div>'
        )
    st.markdown(
        f'<div class="eyebrow">Blackjack table · Shoe {shoe["id"]}</div>',
        unsafe_allow_html=True,
    )

    if not round_state:
        st.markdown(
            f'<div class="felt-table"><div class="table-seats"><section class="table-seat dealer-seat"><div class="seat-heading"><div class="table-label">Dealer</div><span class="seat-total">—</span></div><div class="cards"></div></section><div class="table-center"><span class="table-prompt">Place your bets</span>{bet_markup}</div><section class="table-seat player-seat"><div class="table-label">Your hand</div><div class="player-hands"><div class="player-hand"><div class="hand-total">Ready</div><div class="cards"></div></div></div></section></div></div>',
            unsafe_allow_html=True,
        )
    else:
        dealer_cards = round_state.get("dealer_cards", [round_state["dealer_up"]])
        show_hidden = round_state["phase"] != "complete" and round_state.get("dealer_hole") is not None and not round_state.get("hole_revealed")
        european_placeholder = round_state["rules"]["dealer_mode"] == bj.NO_HOLE and round_state["phase"] != "complete"
        if round_state.get("phase") == "complete":
            dealer_total, dealer_soft = bj.hand_value(dealer_cards)
            result = round_state.get("dealer_result", "")
            dealer_value = result.title() if result in {"bust", "blackjack"} else f"{'Soft' if dealer_soft else 'Hard'} {dealer_total}"
            dealer_note = "Final hand"
        else:
            dealer_value = "Ace · 11" if round_state["dealer_up"] == "A" else str(bj.card_value(round_state["dealer_up"]))
            dealer_note = "Second card dealt after player hands" if european_placeholder else "Hole card hidden"
        dealer_html = cards_html(dealer_cards, hidden=show_hidden, hidden_count=1 if european_placeholder else 0)
        player_html = []
        for index, hand in enumerate(round_state["hands"]):
            current = round_state.get("phase") == "player" and index == round_state.get("current_hand")
            status = "Your decision" if current else hand.get("status", "active").replace("_", " ")
            math_chip = ""
            if st.session_state.get("show_hand_math"):
                if current and analysis:
                    bust = analysis.get("bust_probability")
                    bust_text = f"Bust on hit {bust*100:.1f}%" if bust is not None else "Bust on hit —"
                    recommended = analysis["recommended"]
                    ev = analysis["evs"][recommended]["ev"]
                    math_chip = f'<div class="hand-math-chip"><span>{bust_text}</span><span>Best: {recommended.title()} {format_ev(ev)}</span></div>'
                else:
                    math_chip = f'<div class="hand-math-chip"><span>Total {_hand_total_label(hand["cards"])}</span><span>{status.title()}</span></div>'
            player_html.append(
                f'<div class="player-hand {"is-active" if current else ""}"><div class="hand-total">{_hand_total_label(hand["cards"])} <span class="hand-status">{status}</span></div><div class="table-label">Hand {index + 1} · wager {_format_money(float(hand["wager"]))}</div>{cards_html(hand["cards"])}{math_chip}</div>'
            )
        result_markup = ""
        if phase == "complete":
            net = float(round_state.get("total_net", 0.0))
            result_class = "win" if net > 0 else "lose" if net < 0 else "push"
            outcomes = [str(hand.get("outcome", "")) for hand in round_state.get("hands", [])]
            result_text = (
                "Blackjack!" if any(label.startswith("Blackjack") for label in outcomes) and net > 0
                else "You win!" if net > 0
                else "Bust" if any(label == "Bust" for label in outcomes) and net < 0
                else "Dealer wins" if net < 0
                else "Push"
            )
            result_markup = f'<div class="table-result {result_class}" role="status" aria-live="polite">{result_text} · {_format_money(net, signed=True)}</div>'
        dealer_math = ""
        if st.session_state.get("show_hand_math"):
            if analysis:
                outcomes = analysis["dealer_outcomes"]
                dealer_math = f'<div class="hand-math-chip"><span>Dealer bust {outcomes.get("bust", 0)*100:.1f}%</span><span>17 {outcomes.get("17", 0)*100:.1f}%</span></div>'
            elif phase == "insurance" and insurance_info:
                dealer_math = f'<div class="hand-math-chip"><span>Dealer blackjack {insurance_info["dealer_blackjack_probability"]*100:.2f}%</span><span>Insurance EV {insurance_info["insurance_ev_per_main_wager"]:+.3f}</span></div>'
            elif phase == "complete":
                dealer_math = f'<div class="hand-math-chip"><span>Final hand</span><span>{dealer_value}</span></div>'
        st.markdown(
            f'<div class="felt-table"><div class="table-seats"><section class="table-seat dealer-seat"><div class="seat-heading"><div class="table-label">Dealer · {dealer_note}</div><span class="seat-total">{dealer_value}</span></div>{dealer_html}{dealer_math}</section><div class="table-center">{result_markup}{bet_markup}</div><section class="table-seat player-seat"><div class="table-label">Your hand · {len(round_state["hands"])} hand(s)</div><div class="player-hands">{"".join(player_html)}</div></section></div></div>',
            unsafe_allow_html=True,
        )
def _decision_cache_key(game: dict[str, Any], hand_index: int) -> str:
    round_state = game["round"]
    hand = round_state["hands"][hand_index]
    payload = {
        "cards": hand["cards"],
        "from_split": hand["from_split"],
        "split_aces": hand["split_aces"],
        "up": round_state["dealer_up"],
        "shoe": game["shoe"]["cards"],
        "hole": round_state.get("dealer_hole"),
        "peek": round_state.get("peek_no_blackjack"),
        "rules": round_state["rules"],
        "hand_count": len(round_state["hands"]),
        "index": hand_index,
        "available": bj.available_balance(game),
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def get_analysis(game: dict[str, Any], hand_index: int) -> dict[str, Any]:
    cache = st.session_state.setdefault("_decision_cache", {})
    key = _decision_cache_key(game, hand_index)
    if key not in cache:
        cache[key] = bj.decision_analysis(
            game["round"], game["shoe"], hand_index, bj.available_balance(game)
        )
        while len(cache) > 8:
            cache.pop(next(iter(cache)))
    return cache[key]


def format_ev(value: float) -> str:
    return f"{value:+.3f}"


def show_ev_rail(analysis: dict[str, Any], context: str, *, title: str = "Action EV") -> None:
    """Keep the current decision's option values beside the table."""
    recommended = analysis["recommended"]
    st.markdown(f'<div class="ev-rail-title">{title}</div><div class="ev-rail-context">{context}</div>', unsafe_allow_html=True)
    for action in analysis["actions"]:
        estimate = analysis["evs"][action]
        marker = " · best" if action == recommended else ""
        st.markdown(
            f'<div class="ev-rail-row {"recommended" if action == recommended else ""}"><span>{action.title()}{marker}</span><span class="ev-rail-value">{format_ev(estimate["ev"])}</span></div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="ev-rail-note">Expected net return per unit wager. Estimates can be close; the full sample and uncertainty are in hand math.</div>', unsafe_allow_html=True)


def show_insurance_ev_rail(info: dict[str, Any], can_take: bool) -> None:
    st.markdown('<div class="ev-rail-title">Insurance EV</div><div class="ev-rail-context">Dealer shows an Ace</div>', unsafe_allow_html=True)
    take_note = "" if can_take else " · unavailable"
    st.markdown(
        f'<div class="ev-rail-row"><span>Take insurance{take_note}</span><span class="ev-rail-value">{format_ev(info["insurance_ev_per_main_wager"])}</span></div>'
        '<div class="ev-rail-row"><span>Decline insurance</span><span class="ev-rail-value">+0.000</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="ev-rail-note">Recommended: {info["recommended"].title()} · per unit of the main wager.</div>', unsafe_allow_html=True)


def show_idle_ev_rail() -> None:
    st.markdown(
        '<div class="ev-rail-title">Decision EV</div><div class="ev-rail-context">Option values appear here while a decision is available.</div>',
        unsafe_allow_html=True,
    )


def show_dealer_outcomes(outcomes: dict[str, float]) -> None:
    labels = [("Bust", outcomes.get("bust", 0)), ("17", outcomes.get("17", 0)), ("18", outcomes.get("18", 0)), ("19", outcomes.get("19", 0)), ("20", outcomes.get("20", 0)), ("21", outcomes.get("21", 0)), ("Blackjack", outcomes.get("blackjack", 0))]
    html = []
    for label, probability in labels:
        html.append(
            f'<div class="bar-row"><span>{label}</span><div class="bar-track"><div class="bar-fill" style="width:{probability*100:.1f}%"></div></div><span class="mono">{probability*100:.1f}%</span></div>'
        )
    st.markdown("".join(html), unsafe_allow_html=True)


def show_hand_math(game: dict[str, Any], analysis: dict[str, Any], hand_index: int) -> None:
    round_state = game["round"]
    hand = round_state["hands"][hand_index]
    total, soft = bj.hand_value(hand["cards"])
    st.markdown(f'<div class="eyebrow">Decision {hand_index + 1} · {"soft " if soft else ""}{total} vs dealer {round_state["dealer_up"]}</div>', unsafe_allow_html=True)
    st.markdown("#### Live math")
    top = st.columns([1, 1.7])
    if analysis["bust_probability"] is not None:
        top[0].metric("Bust if you hit", f"{analysis['bust_probability']*100:.1f}%", help="Exact for the next card using the unseen finite shoe composition. It does not assume a fresh deck.")
    else:
        top[0].metric("Bust if you hit", "—")
    with top[1]:
        st.markdown(f'<div class="subtle">Dealer outcomes if you stand · Monte Carlo · {1800:,} samples</div>', unsafe_allow_html=True)
        show_dealer_outcomes(analysis["dealer_outcomes"])
    st.caption(f"EV = expected net return per 1 unit of this hand's wager. Sampled from {analysis['simulation_count']:,} finite-shoe rollouts; ± values are estimated standard errors.")

    actions = analysis["actions"]
    for row_start in range(0, len(actions), 3):
        row_actions = actions[row_start : row_start + 3]
        cols = st.columns(len(row_actions))
        for index, action in enumerate(row_actions):
            estimate = analysis["evs"][action]
            recommended = action == analysis["recommended"]
            cols[index].markdown(
                f'<div class="decision-card {"recommended" if recommended else ""}"><div class="decision-action">{action}{" · recommended" if recommended else ""}</div><div class="decision-ev">{format_ev(estimate["ev"])}</div><div class="decision-se">± {estimate["se"]:.3f} SE · per unit</div></div>',
                unsafe_allow_html=True,
            )

    recommended = analysis["recommended"]
    st.markdown(
        f'<div class="recommendation"><b>Current EV leader: {recommended.title()}</b> · {format_ev(analysis["evs"][recommended]["ev"])} units per unit wager in this estimate.</div>',
        unsafe_allow_html=True,
    )
    with st.expander("Why this recommendation?", expanded=False):
        st.markdown(
            f"The shoe has **{analysis['unseen_total']} unseen cards** in the calculation, including the dealer's hidden card when that rule applies. There are **{analysis['physical_remaining']} physical cards left to draw**. The hidden card is not revealed to this analysis; when a peek ruled out blackjack, the simulated hidden-card pool is conditioned on that fact."
        )
        if analysis["bust_probability"] is not None:
            st.markdown(f"- Immediate bust chance on a hit: **{analysis['bust_probability']*100:.2f}%** (exact next-card probability).")
        st.markdown("- Dealer outcome bars estimate the distribution if you stand now. They sample the finite shoe under the active hit/stand-soft-17 and hole-card rules; the player's future hit cards are not reserved for that separate display.")
        st.markdown("- EVs are net returns from the main hand only. They include the active payout, dealer behavior, double/split limits, and shoe composition.")
        st.markdown("- After the action being compared, each rollout continues with a disclosed rule-aware basic-strategy policy. The available practice balance limits later doubles and splits; if a continuation double or split cannot be funded, that rollout hits instead (one-card split aces stand). The highest estimated EV is the recommendation; it is not an exact globally optimal strategy solution.")
        st.markdown("- EV gaps smaller than roughly **2× the combined standard error** may be statistically unclear at this sample count.")
        ev_rows = []
        for action in actions:
            item = analysis["evs"][action]
            ev_rows.append(f"| {action.title()} | {item['ev']:+.4f} | ± {item['se']:.4f} | {item['samples']:,} |")
        st.markdown("| Action | EV / unit | SE | Samples |\n|---|---:|---:|---:|\n" + "\n".join(ev_rows))


def _start_new_game(game: dict[str, Any]) -> None:
    """Start a fresh shoe and bankroll while retaining completed hand history."""
    starting_balance = int(game.get("starting_balance", DEFAULT_STARTING_BALANCE))
    game["balance"] = float(starting_balance)
    game["round"] = None
    game["shoe"] = bj.new_shoe(game["rules"])
    st.session_state["wager_input"] = 0.0
    st.session_state["bet_stack"] = []
    st.session_state["game_data"] = game
    st.session_state["_welcome_menu_open"] = False
    st.session_state.pop("_decision_cache", None)


@st.dialog("Blackjack", width="small")
def show_resume_dialog(game: dict[str, Any]) -> None:
    has_saved_game = bool(game.get("history") or game.get("round"))
    round_state = game.get("round")
    if round_state:
        last_bet = float(round_state.get("initial_wager", 0.0))
    elif game.get("history"):
        last_bet = float(game["history"][-1].get("initial_wager", 0.0))
    else:
        last_bet = float(st.session_state.get("wager_input", 0.0))
    st.markdown('<div class="eyebrow">Your table is ready</div>', unsafe_allow_html=True)
    if not has_saved_game:
        starting_balance = st.select_slider(
            "Starting chips",
            options=list(range(1000, 10001, 500)),
            format_func=lambda amount: f"${amount:,}",
            key="starting_balance_input",
        )
        game["starting_balance"] = int(starting_balance)
        game["balance"] = float(starting_balance)
    st.markdown(f'<div class="resume-chip">${last_bet:,.0f}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="resume-balance">${float(game.get("balance", DEFAULT_STARTING_BALANCE)):,.0f}</div>', unsafe_allow_html=True)
    st.caption("Resume your saved table or start a new game. Completed hand history stays saved.")
    new_col, resume_col = st.columns(2)
    if new_col.button("New Game", use_container_width=True, key="welcome_new_game"):
        _start_new_game(game)
        st.rerun()
    if resume_col.button("Resume", type="primary", use_container_width=True, key="welcome_resume", disabled=not has_saved_game):
        st.session_state["_welcome_menu_open"] = False
        st.rerun()


def _draw_round_form(game: dict[str, Any]) -> None:
    round_state = game.get("round")
    active_round = bool(round_state and round_state["phase"] != "complete")
    balance = float(game.get("balance", DEFAULT_STARTING_BALANCE))
    st.session_state.setdefault("wager_input", 0.0)
    st.session_state.setdefault("bet_stack", [])
    wager_key_value = float(round_state.get("initial_wager", 0.0)) if active_round else min(
        balance, float(st.session_state.get("wager_input", 0.0))
    )
    st.session_state["wager_input"] = wager_key_value
    if not active_round and not st.session_state["bet_stack"] and wager_key_value > 0:
        st.session_state["bet_stack"] = [wager_key_value]
    with st.container(key="table_controls"):
        st.markdown('<div class="eyebrow">Choose your chips</div>', unsafe_allow_html=True)
        with st.container(key="chip_row"):
            chip_columns = st.columns(4)
        for index, amount in enumerate((1, 10, 100, 500)):
            with chip_columns[index]:
                with st.container(key=f"chip_{amount}"):
                    if st.button(
                        f"{amount}",
                        key=f"bet_chip_{amount}",
                        help=f"Add {amount:,} credits to your bet",
                        disabled=active_round or wager_key_value >= balance,
                        use_container_width=True,
                    ):
                        placed = min(float(amount), max(0.0, balance - wager_key_value))
                        if placed:
                            st.session_state["bet_stack"].append(placed)
                            wager_key_value += placed
                            st.session_state["wager_input"] = wager_key_value
                            st.rerun(scope="fragment")
        if st.session_state["bet_stack"] and not active_round:
            with st.container(key="placed_chips"):
                st.caption("Placed chips · click one to return it")
                stack = st.session_state["bet_stack"]
                first_visible = max(0, len(stack) - 6)
                placed_columns = st.columns(min(6, len(stack)))
                for column_index, stack_index in enumerate(range(first_visible, len(stack))):
                    amount = stack[stack_index]
                    if placed_columns[column_index].button(
                        f"↶ {amount:,.0f}",
                        key=f"placed_chip_{stack_index}_{amount:g}",
                        help=f"Return this {amount:,.0f} credit chip",
                        use_container_width=True,
                    ):
                        st.session_state["bet_stack"].pop(stack_index)
                        st.session_state["wager_input"] = sum(st.session_state["bet_stack"])
                        st.rerun(scope="fragment")
                if len(stack) > 6 and st.button(
                    f"↶ Earlier chip · {stack[0]:,.0f}",
                    key="placed_chip_oldest",
                    help="Return the oldest placed chip",
                ):
                    st.session_state["bet_stack"].pop(0)
                    st.session_state["wager_input"] = sum(st.session_state["bet_stack"])
                    st.rerun(scope="fragment")
        if st.button(
            "Clear bet",
            key="clear_bet",
            disabled=active_round or wager_key_value <= 0,
        ):
            st.session_state["bet_stack"] = []
            st.session_state["wager_input"] = 0.0
            st.rerun(scope="fragment")


def _deal_from_table(game: dict[str, Any]) -> None:
    wager = float(st.session_state.get("wager_input", 0.0))
    round_state = game.get("round")
    disabled = wager < 1 or bool(round_state and round_state.get("phase") != "complete")
    label = "Next round" if round_state and round_state.get("phase") == "complete" else "Deal"
    with st.container(key="deal_button"):
        if st.button(label, type="primary", use_container_width=True, key="deal_hand", disabled=disabled):
            game["starting_balance"] = int(game.get("starting_balance", DEFAULT_STARTING_BALANCE))
            try:
                bj.deal_round(game, wager)
                bj.commit_round_to_history(game)
                st.rerun(scope="fragment")
            except ValueError as error:
                st.error(str(error))


def _action_buttons(
    game: dict[str, Any],
    actions: list[str],
    key_prefix: str,
    recommended: str | None = None,
) -> str | None:
    selected = None
    labels = {"stand": "Stand", "hit": "Hit", "double": "Double", "split": "Split", "surrender": "Surrender"}
    visible_actions = [action for action in ("hit", "stand", "double", "split", "surrender") if action in actions]
    with st.container(key="action_controls"):
        st.markdown('<div class="eyebrow">Your move · Legal actions</div>', unsafe_allow_html=True)
        button_cols = st.columns(min(5, len(visible_actions))) if visible_actions else []
        advice_on = bool(st.session_state.get("advice_enabled", False))
        for index, action in enumerate(visible_actions):
            is_best = advice_on and action == recommended
            with button_cols[index]:
                with st.container(key=f"action_{action}{'_best' if is_best else ''}"):
                    if st.button(
                        labels[action],
                        key=f"{key_prefix}_{action}",
                        type="primary" if is_best else "secondary",
                        use_container_width=True,
                    ):
                        selected = action
    return selected


def _show_insurance_math(info: dict[str, Any]) -> None:
    probability = info["dealer_blackjack_probability"]
    ev = info["insurance_ev_per_main_wager"]
    st.markdown("### Insurance math")
    st.write(
        f"Dealer blackjack chance: **{probability*100:.2f}%** from {info['unseen_total']} unseen cards. "
        f"Take insurance EV: **{ev:+.3f}** · Decline insurance EV: **+0.000** units per unit of the main wager."
    )
    st.markdown(f'<div class="recommendation"><b>Recommended:</b> {info["recommended"].title()}</div>', unsafe_allow_html=True)
    if not info.get("take_available", True):
        st.info("There are not enough available credits to take insurance, so declining is the recommended legal choice.")
    with st.expander("Why this insurance recommendation?", expanded=False):
        st.markdown(
            "The hidden dealer card remains included among the unseen cards. Insurance wins +1 unit when the dealer has blackjack and loses 0.5 units otherwise, so its break-even probability is 33.33%."
        )
        st.markdown(
            f"EV = ({probability:.4f} × +1.0) + ({1-probability:.4f} × −0.5) = **{ev:+.4f} units**. "
            f"The current calculation recommends **{info['recommended']}**."
        )


def show_table_toolbar(game: dict[str, Any]) -> None:
    with st.container(key="table_toolbar"):
        _, home_col = st.columns([8, 2], vertical_alignment="center")
        if home_col.button("New game", key="toolbar_home", help="Start a fresh shoe and bankroll"):
            st.session_state["_welcome_menu_open"] = True
            st.rerun()


def show_cash_balance(game: dict[str, Any]) -> None:
    round_state = game.get("round")
    current_bet = (
        bj.reserved_balance(game)
        if round_state and round_state.get("phase") != "complete"
        else float(st.session_state.get("wager_input", 0.0))
    )
    net = sum(float(hand.get("total_net", 0.0)) for hand in game.get("history", []))
    with st.container(key="table_hud"):
        cols = st.columns(3)
        cols[0].metric("Balance", _format_money(float(game.get("balance", DEFAULT_STARTING_BALANCE))))
        cols[1].metric("Current bet", _format_money(current_bet))
        cols[2].metric("Session net", _format_money(net, signed=True))


@st.fragment
def render_play(game: dict[str, Any]) -> None:
    current = game.get("round")
    if current and current["phase"] == "dealer":
        bj.play_dealer(game)
        bj.commit_round_to_history(game)
        current = game.get("round")

    analysis = None
    insurance_info = None
    if current and current["phase"] == "player":
        active_index = int(current["current_hand"])
        analysis = get_analysis(game, active_index)
    elif current and current["phase"] == "insurance":
        available = bj.available_balance(game)
        insurance_cost = float(current["initial_wager"]) * 0.5
        insurance_info = bj.insurance_analysis(
            current, game["shoe"], can_take=available >= insurance_cost
        )

    show_table_toolbar(game)
    show_cash_balance(game)

    completed_decisions = current.get("decisions", []) if current and current["phase"] == "complete" else []
    last_player_decision = next(
        (decision for decision in reversed(completed_decisions) if decision.get("type") == "player"),
        None,
    )
    saved_analysis = None
    if last_player_decision:
        saved_analysis = {
            "actions": list(last_player_decision["evs"]),
            "evs": last_player_decision["evs"],
            "recommended": last_player_decision["recommended"],
        }

    with st.container(key="play_layout"):
        table_column, math_column = st.columns([2.6, 1], gap="medium", vertical_alignment="top")
        with table_column:
            show_table(game, analysis, insurance_info)
            if not current or current["phase"] == "complete":
                _draw_round_form(game)
                _deal_from_table(game)
            elif current["phase"] == "insurance":
                available = bj.available_balance(game)
                insurance_cost = float(current["initial_wager"]) * 0.5
                st.markdown("### Insurance decision")
                with st.container(key="insurance_controls"):
                    st.markdown('<div class="eyebrow">Optional side bet · Dealer shows an Ace</div>', unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    with c1:
                        with st.container(key="insurance_take"):
                            take = st.button(
                                "Insure",
                                type="primary",
                                key=f"insurance_{current['id']}_True",
                                use_container_width=True,
                                disabled=available < insurance_cost,
                            )
                    with c2:
                        with st.container(key="insurance_decline"):
                            decline = st.button(
                                "Decline",
                                key=f"insurance_{current['id']}_False",
                                use_container_width=True,
                            )
                    if available < insurance_cost:
                        st.caption(f"Insurance needs {insurance_cost:,.0f} additional credits; {available:,.0f} are available.")
                if take or decline:
                    try:
                        bj.choose_insurance(game, take, insurance_info)
                        bj.commit_round_to_history(game)
                        st.rerun(scope="fragment")
                    except ValueError as error:
                        st.error(str(error))
            elif current["phase"] == "player":
                index = int(current["current_hand"])
                legal = bj.legal_actions(current, index, bj.available_balance(game))
                advice_action = analysis["recommended"] if st.session_state.get("advice_enabled") else None
                selected = _action_buttons(
                    game,
                    legal,
                    f"act_{current['id']}_{index}",
                    recommended=advice_action,
                )
                if selected:
                    bj.apply_player_action(game, selected, analysis)
                    bj.commit_round_to_history(game)
                    st.rerun(scope="fragment")
            if current:
                show_shoe_snapshot(game, current)

        with math_column:
            with st.container(key="math_panel"):
                show_math = st.toggle(
                    "Math",
                    key="show_hand_math",
                    help="Show or hide the probabilities, action EVs, and shoe counts.",
                )
                game["show_hand_math"] = bool(show_math)
                advice_on = bool(st.session_state.get("advice_enabled", False))
                if advice_on and analysis:
                    active_hand = current["hands"][int(current["current_hand"])]
                    hint = analysis["recommended"].title()
                    st.markdown(
                        f'<div class="recommendation"><b>{hint}</b> · dealer shows {current["dealer_up"]}. Estimated EV {format_ev(analysis["evs"][analysis["recommended"]]["ev"])} per unit wager.</div>',
                        unsafe_allow_html=True,
                    )
                elif advice_on and insurance_info:
                    st.markdown(
                        f'<div class="recommendation"><b>{insurance_info["recommended"].title()}</b> · dealer blackjack chance {insurance_info["dealer_blackjack_probability"]*100:.2f}%.</div>',
                        unsafe_allow_html=True,
                    )
                elif advice_on and saved_analysis:
                    st.markdown(
                        f'<div class="recommendation"><b>Last EV leader: {saved_analysis["recommended"].title()}</b> · saved with the completed hand.</div>',
                        unsafe_allow_html=True,
                    )

                if show_math:
                    if analysis:
                        active_hand = current["hands"][int(current["current_hand"])]
                        hand_label = f'Hand {int(current["current_hand"]) + 1} · {_hand_total_label(active_hand["cards"])} vs {current["dealer_up"]}'
                        show_ev_rail(analysis, hand_label)
                        show_hand_math(game, analysis, int(current["current_hand"]))
                    elif insurance_info:
                        show_insurance_ev_rail(insurance_info, insurance_info["take_available"])
                        _show_insurance_math(insurance_info)
                    elif saved_analysis:
                        cards = last_player_decision.get("cards", [])
                        hand_label = f'Last decision · Hand {last_player_decision["hand_number"]} · {_hand_total_label(cards)} vs {last_player_decision["dealer_up"]}'
                        show_ev_rail(saved_analysis, hand_label, title="Last decision EV")
                    else:
                        show_idle_ev_rail()
                with st.container(key="advice_toggle"):
                    st.toggle(
                        "Advice",
                        key="advice_enabled",
                        help="Show the current strategy hint and highlight the estimated EV leader.",
                    )
    st.caption("Play money only. No real-money gambling.")
    mount_storage_bridge(
        ready=True,
        payload=game,
        component_key="blackjack_table_storage",
    )


def _preset_changed() -> None:
    selected = st.session_state.get("preset_choice", "Custom rules")
    if selected not in PRESETS:
        return
    new_rules = deepcopy(PRESETS[selected])
    st.session_state["game_data"]["draft_rules"] = new_rules
    for key in RULE_FORM_KEYS:
        value = round(new_rules[key] * 100) if key == "penetration" else new_rules[key]
        st.session_state[rule_widget_key(key)] = value


def render_rules(game: dict[str, Any]) -> None:
    st.markdown("## Rules & shoe setup")
    st.markdown("Choose a preset, adjust the table, then start a **new shoe** to apply the rules. The active shoe always keeps its saved rules snapshot.")
    draft = game.setdefault("draft_rules", deepcopy(game["rules"]))
    if "preset_choice" not in st.session_state:
        initial = draft.get("name", "Custom rules")
        st.session_state["preset_choice"] = initial if initial in PRESETS else "Custom rules"
    for key in RULE_FORM_KEYS:
        value = round(draft[key] * 100) if key == "penetration" else draft[key]
        st.session_state.setdefault(rule_widget_key(key), value)

    st.selectbox(
        "Start from a preset",
        [*PRESETS.keys(), "Custom rules"],
        key="preset_choice",
        on_change=_preset_changed,
        help="Loading a preset fills the controls below. You can change any setting before starting the next shoe.",
    )
    if st.button("Load selected preset", key="load_selected_preset"):
        _preset_changed()
        st.rerun()

    st.markdown("### Cards, payout & dealer")
    left, right = st.columns(2)
    with left:
        st.select_slider("Number of decks", options=[1, 2, 4, 6, 8], key="rule_decks", help="A new shoe uses this many standard 52-card decks.")
        st.selectbox("Blackjack payout", ["3:2", "6:5", "1:1"], key="rule_blackjack_payout", help="Net profit for a natural blackjack, per unit wagered. A push against dealer blackjack remains a push.")
        st.selectbox("Dealer on soft 17", ["Stand soft 17", "Hit soft 17"], key="rule_dealer_soft_17", help="Changes how the dealer plays A+6 and other soft 17 hands.")
    with right:
        st.selectbox("Dealer card procedure", [bj.HOLE_PEEK, bj.HOLE_NO_PEEK, bj.NO_HOLE], key="rule_dealer_mode", help="Peek mode checks for blackjack under an Ace or ten before player decisions. No-peek modes reveal dealer blackjack after player play; extra wagers lose under the ENHC preset behavior.")
        st.checkbox("Insurance offered against dealer Ace", key="rule_insurance", help="Insurance costs half the initial wager and pays 2:1. Its EV is shown separately from the main hand.")
        st.checkbox("Late surrender available", key="rule_surrender", help="Allows surrender on an unsplit initial two-card hand. A negative peek is required where the dealer peeks; without a peek, a later dealer blackjack makes surrender lose the full wager.")

    st.markdown("### Doubling & splitting")
    left, right = st.columns(2)
    with left:
        st.selectbox("Double on", ["Any first two cards", "Hard 9–11 only", "10–11 only"], key="rule_double_rule", help="Restrictions apply to the initial decision and split hands when doubling after split is enabled.")
        st.checkbox("Double after split", key="rule_double_after_split", help="Allows doubling on the first two cards of a split hand, subject to the selected double restriction.")
        splitting = st.checkbox("Allow splitting pairs", key="rule_splitting", help="Enables pair splitting under the match rule and maximum hand count on the right.")
    with right:
        st.selectbox("What counts as a pair", ["Exact rank", "Any ten-value pair"], key="rule_split_match", disabled=not splitting, help="Exact rank treats 10, J, Q, and K as separate ranks. The alternate treats any two ten-value cards as a pair.")
        st.selectbox("Maximum split hands", [2, 3, 4], key="rule_max_split_hands", disabled=not splitting, help="Two hands allows one split and no resplit; three or four hands allow resplitting pairs until the selected cap.")
        st.checkbox("Split aces receive one card only", key="rule_split_aces_one_card", disabled=not splitting, help="If selected, each split-ace hand stands after one card unless a permitted ace resplit is available.")
        st.checkbox("Allow resplitting aces", key="rule_resplit_aces", disabled=not splitting or not st.session_state["rule_split_aces_one_card"], help="Aces may be split again when a split-ace hand receives another ace, up to the maximum split-hand count.")

    st.markdown("### Reshuffle")
    left, right = st.columns(2)
    with left:
        st.selectbox("Reshuffle condition", ["Penetration auto", "Manual only"], key="rule_reshuffle_mode", help="Automatic mode reshuffles before the next hand once the penetration setting is reached. Manual-only mode waits for you to press Reshuffle.")
    with right:
        st.slider("Penetration before shuffle", min_value=50, max_value=90, step=5, key="rule_penetration_pct", disabled=st.session_state["rule_reshuffle_mode"] != "Penetration auto", format="%d%%", help="Fraction of the shoe used before automatic reshuffle, checked between hands.")

    new_draft = {
        key: (st.session_state[rule_widget_key(key)] / 100 if key == "penetration" else st.session_state[rule_widget_key(key)])
        for key in RULE_FORM_KEYS
    }
    selected_preset = st.session_state.get("preset_choice", "Custom rules")
    preset_rules = PRESETS.get(selected_preset)
    matches_preset = bool(preset_rules) and all(new_draft[key] == preset_rules[key] for key in RULE_FORM_KEYS)
    new_draft["name"] = selected_preset if matches_preset else "Custom rules"
    game["draft_rules"] = new_draft
    st.session_state["game_data"] = game
    active = game["rules"]
    pending = any(new_draft.get(key) != active.get(key) for key in RULE_FORM_KEYS)
    if pending:
        st.warning(f"Draft rules differ from the active shoe ({active['name']}). The current shoe continues with its saved rules until a new shoe starts.")
    else:
        st.success(f"These rules match the active shoe: {active['name']}.")

    active_round = game.get("round") and game["round"].get("phase") != "complete"
    button_col, shuffle_col = st.columns(2)
    if button_col.button("Start new shoe with these rules", type="primary", disabled=bool(active_round), key="apply_rules"):
        game["rules"] = deepcopy(new_draft)
        game["shoe"] = bj.new_shoe(game["rules"])
        game["round"] = None
        st.session_state["game_data"] = game
        st.session_state.pop("_decision_cache", None)
        st.success("New shoe started. Its rules are now locked in.")
        st.rerun()
    if active_round:
        st.caption("Finish the current hand before starting a new shoe.")
    if shuffle_col.button("Reshuffle current rules", disabled=bool(active_round), key="manual_reshuffle"):
        game["shoe"] = bj.new_shoe(game["rules"])
        game["round"] = None
        st.session_state["game_data"] = game
        st.session_state.pop("_decision_cache", None)
        st.rerun()

    st.markdown("### Active shoe snapshot")
    active = game["rules"]
    facts = [
        f"**{active['decks']} decks** · blackjack **{active['blackjack_payout']}**",
        f"Dealer **{active['dealer_soft_17']}** · **{active['dealer_mode']}**",
        f"Double **{active['double_rule']}** · DAS **{'yes' if active['double_after_split'] else 'no'}**",
        f"Split **{'on' if active['splitting'] else 'off'}** · max hands **{active['max_split_hands']}** · split aces one card **{'yes' if active['split_aces_one_card'] else 'no'}** · resplit aces **{'yes' if active['resplit_aces'] else 'no'}**",
        f"Surrender **{'yes' if active['surrender'] else 'no'}** · insurance **{'yes' if active['insurance'] else 'no'}**",
        f"Reshuffle **{active['reshuffle_mode']}**" + (f" at {active['penetration']:.0%} penetration" if active["reshuffle_mode"] == "Penetration auto" else ""),
    ]
    st.markdown("\n\n".join(f"- {line}" for line in facts))


def render_history(game: dict[str, Any]) -> None:
    history = game.get("history", [])
    summary = bj.session_summary(history)
    st.markdown("## Session history")
    st.caption("Every completed hand stores its rule snapshot, shoe state, actions, result, and decision-time probabilities and EV estimates.")
    metrics = st.columns(6)
    metrics[0].metric("Rounds", summary["rounds"])
    metrics[1].metric("Player hands", summary["player_hands"])
    metrics[2].metric("Wins", summary["wins"])
    metrics[3].metric("Losses", summary["losses"])
    metrics[4].metric("Pushes", summary["pushes"])
    metrics[5].metric("Net credits", f"{summary['net']:+.2f}")
    if summary["rounds"]:
        st.metric("Player decisions matching EV recommendation", f"{summary['decision_accuracy']*100:.1f}%")

    export = {
        "app": APP_TITLE,
        "version": 1,
        "exported_at": bj._timestamp(),
        "starting_balance": game.get("starting_balance", DEFAULT_STARTING_BALANCE),
        "balance": game.get("balance", DEFAULT_STARTING_BALANCE),
        "active_rules": game["rules"],
        "draft_rules": game.get("draft_rules", game["rules"]),
        "current_shoe": {
            "shoe_id": game["shoe"]["id"],
            "remaining_counts": game["shoe"]["cards"],
            "initial_total": game["shoe"]["initial_total"],
        },
        "current_round": game.get("round"),
        "history": history,
    }
    st.download_button(
        "Download session backup (JSON)",
        data=json.dumps(export, ensure_ascii=False, indent=2),
        file_name="blackjack-lab-session.json",
        mime="application/json",
        key="download_session",
    )
    st.caption(
        f"Starting balance: {float(game.get('starting_balance', DEFAULT_STARTING_BALANCE)):,.0f} credits · "
        f"Current balance: {float(game.get('balance', DEFAULT_STARTING_BALANCE)):,.0f} credits."
    )
    if not history:
        st.info("Your first completed hand will appear here with its rule and shoe snapshots.")
        return
    for number, hand in enumerate(reversed(history), 1):
        actual_number = len(history) - number + 1
        net = float(hand.get("total_net", 0.0))
        result = "WIN" if net > 0 else "LOSS" if net < 0 else "PUSH"
        with st.expander(f"Hand {actual_number} · {result} {net:+.2f} credits · Shoe {hand.get('shoe_id', '?')} · {hand.get('completed_at', '')[:16].replace('T', ' ')}"):
            st.markdown(f"**Rules:** {hand['rules']['name']} · {hand['rules']['decks']} deck(s) · {hand['rules']['blackjack_payout']} blackjack · {hand['rules']['dealer_soft_17']} · {hand['rules']['dealer_mode']}")
            st.markdown(f"**Dealer:** {' · '.join(hand.get('dealer_cards', []))} ({hand.get('dealer_result', '')})  \n**Starting wager:** {hand['initial_wager']:g} credits  ·  **Total net:** {net:+.2f} credits  ·  **Shoe:** {hand.get('shoe_id', '?')}")
            if "balance_after" in hand:
                st.markdown(f"**Practice balance:** {float(hand.get('balance_before', 0)):,.0f} → {float(hand['balance_after']):,.0f} credits")
            shoe_state = hand.get("shoe_state", {})
            st.markdown(f"**Shoe state:** {shoe_state.get('cards_remaining_before', '?')} physical cards before the deal → {shoe_state.get('cards_remaining_after', '?')} after dealer play.")
            for hand_index, player_hand in enumerate(hand.get("hands", []), 1):
                cards = " · ".join(player_hand.get("cards", []))
                st.markdown(f"**Player hand {hand_index}:** {cards} · actions: {', '.join(player_hand.get('actions', [])) or 'natural / automatic'} · {player_hand.get('outcome', '')} · net {float(player_hand.get('net', 0)):+.2f} credits")
            if hand.get("insurance_taken"):
                st.markdown(f"**Insurance:** taken · net {float(hand.get('insurance_net', 0)):+.2f} credits")
            decisions = hand.get("decisions", [])
            if decisions:
                st.markdown("**Decision snapshots**")
                for decision in decisions:
                    if decision["type"] == "insurance":
                        probability = decision["probabilities"]["dealer_blackjack"]
                        st.markdown(f"- Insurance: chose **{decision['chosen']}**; recommended **{decision['recommended']}**. Dealer blackjack chance **{probability*100:.2f}%**; insurance EV **{decision['evs']['take insurance']:+.3f} units**.")
                        continue
                    values = decision["evs"]
                    ev_text = ", ".join(f"{action}: {entry['ev']:+.3f} ± {entry['se']:.3f}" for action, entry in values.items())
                    bust = decision["probabilities"].get("bust_on_hit")
                    bust_text = f" · bust if hit {bust*100:.1f}%" if bust is not None else ""
                    st.markdown(f"- Hand {decision['hand_number']} {', '.join(decision['cards'])} vs {decision['dealer_up']}: chose **{decision['chosen']}**, EV leader **{decision['recommended']}**{bust_text}.  \n  {ev_text}  \n  Shoe snapshot: {decision['unseen_total']} unseen cards; {decision['physical_remaining']} physical cards remaining. Method: {decision['method']}.")
                    st.caption(f"Recommendation gap at the time: {decision['recommendation_gap']:.3f} units per current hand wager.")
            st.markdown("**Complete rule snapshot**")
            st.json(hand["rules"], expanded=False)


def render_method() -> None:
    st.markdown("## How the math works")
    st.markdown(
        """
        ### One finite shoe, carried between hands

        Cards are counted by rank, with four of each rank per deck and sixteen ten-value cards per deck. Dealt cards are removed from the physical shoe. During an American hole-card hand, the hidden card stays out of sight but is added back into the *unseen* pool used by the probability model. A negative peek under an Ace or ten conditions simulated hole cards on that fact. European no-hole play draws the dealer's second card after the player hands.

        ### What an EV means here

        **Player action EV** is estimated net profit from the main hand, in units of the current hand wager. A split EV includes both hands created by the split, per one unit of the hand being considered. Insurance has a separate EV per unit of the original main wager. Each completed decision stores the then-current unknown-card composition and analysis, so later shoes or rule changes do not rewrite earlier recommendations.

        **Immediate bust chance** and **insurance probability** are calculated exactly from the current unseen card counts. Dealer outcome percentages and player action EVs are **finite-shoe Monte Carlo estimates** with standard errors shown. For each candidate action, simulations draw without replacement; after that candidate action, the rollout uses a rule-aware basic-strategy continuation to finish the player hand(s), then plays the dealer under the selected rules. The available practice bankroll limits later doubles and splits; an unfunded continuation double or split falls back to a hit, while one-card split aces stand. The recommendation is the action with the highest estimated EV under that continuation. It is not an exact globally optimal solver, and close EVs may be indistinguishable at the displayed sample count.

        ### Rule assumptions

        Surrender is late surrender. Insurance pays 2:1. American no-peek and European no-hole blackjack are revealed after player action; in either mode, split and double wagers lose to dealer blackjack, and a surrender also loses its full wager if dealer blackjack is later found. Split aces get one card when selected; resplitting aces is controlled separately. Suits do not affect blackjack outcomes and are decorative on the table.
        """
    )


def render_sidebar(game: dict[str, Any]) -> bool:
    with st.sidebar:
        st.markdown("# 🂡 Blackjack Lab")
        st.caption("Probability · expected value · practice")
        st.markdown("---")
        st.markdown(f"**Active rules**  \n{game['rules']['name']}")
        st.markdown(f"**Shoe**  `{game['shoe']['id']}`  ·  {sum(game['shoe']['cards'])} cards left")
        st.markdown(f"**Saved hands**  {len(game.get('history', []))}")
        st.markdown("---")
        with st.expander("Local saving", expanded=False):
            st.markdown("The persistent session is saved in this browser's local storage. While the app is open, Streamlit sends the current game state to its Python session for calculations; the app does not write a shared history file or account record. Saved sessions are scoped to this browser and app origin.")
        if st.session_state.get("_storage_warning"):
            st.warning(st.session_state.pop("_storage_warning"))
        storage_error = component_value("storage_error")
        if storage_error:
            st.warning(f"Browser local storage could not be updated: {storage_error}. Download a session backup from History.")
        if st.button("New game", key="open_new_game", use_container_width=True):
            st.session_state["_welcome_menu_open"] = True
            st.rerun()
        if st.button("Erase saved data", key="request_erase", use_container_width=True):
            st.session_state["_confirm_erase"] = True
        confirm = st.session_state.get("_confirm_erase", False)
        if confirm:
            st.warning("Erase this browser's saved shoe and all hand history?")
            col1, col2 = st.columns(2)
            if col1.button("Erase now", type="primary", key="confirm_erase"):
                st.session_state.game_data = make_game_data()
                st.session_state["_erase_pending"] = True
                st.session_state["_confirm_erase"] = False
                st.session_state.pop("_decision_cache", None)
                st.session_state.pop("preset_choice", None)
                st.session_state.pop("wager_input", None)
                st.session_state.pop("starting_balance_input", None)
                st.session_state.pop("show_hand_math", None)
                st.session_state.pop("advice_enabled", None)
                st.session_state.pop("bet_stack", None)
                for form_key in RULE_FORM_KEYS:
                    st.session_state.pop(rule_widget_key(form_key), None)
                return True
            if col2.button("Keep data", key="cancel_erase"):
                st.session_state["_confirm_erase"] = False
                st.rerun()
        st.markdown("---")
        st.caption("Practice credits only · no real-money play")
    return False


def main() -> None:
    st.set_page_config(page_title="Blackjack", page_icon="♠", layout="wide", initial_sidebar_state="collapsed")
    style_app()

    if not hydrate_game():
        st.markdown('<div class="brand">BLACKJACK LAB · LOCAL PRACTICE</div>', unsafe_allow_html=True)
        st.title("Setting up your table")
        st.caption("Reading this browser's saved shoe and hand history…")
        mount_storage_bridge(ready=False)
        st.stop()

    game = get_game()
    if render_sidebar(game):
        game = get_game()
    if st.session_state.get("_welcome_menu_open"):
        show_resume_dialog(game)
    st.markdown(
        '<div class="hero"><div><div class="brand">Casino table · practice credits</div><h1>Blackjack</h1><div class="hero-note">Play the shoe. See the math when you want it.</div></div><div class="eyebrow">21 · finite shoe · live EV</div></div>',
        unsafe_allow_html=True,
    )
    table_tab, rules_tab, history_tab, method_tab = st.tabs(["♣  Table", "⚙  Rules", "▤  History", "∑  Math guide"])
    with table_tab:
        render_play(game)
    with rules_tab:
        render_rules(game)
    with history_tab:
        render_history(game)
    with method_tab:
        render_method()

    clear_now = bool(st.session_state.pop("_erase_pending", False))
    mount_storage_bridge(ready=True, payload=game, clear=clear_now)


if __name__ == "__main__":
    main()
