"""Keyed CSS for the Blackjack Lab table and supporting Streamlit views."""

import streamlit as st


def style_app() -> None:
    st.markdown(
        """
        <style>
        :root {
          color-scheme: dark;
          --felt: #176c43;
          --felt-deep: #082c1e;
          --gold: #e1bd62;
          --cream: #f4f0e2;
          --panel: #10251e;
        }
        .stApp {
          min-height: 100dvh;
          overflow-x: clip;
          color: #f4f5ef;
          background: radial-gradient(ellipse at 50% 16%, #144532 0%, #071f18 68%, #04130f 100%);
          font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
        }
        [data-testid="stHeader"] { height: 1rem; background: transparent; }
        #MainMenu, footer { visibility: hidden; height: 0; }
        .block-container {
          box-sizing: border-box;
          width: min(100% - 2rem, 96rem);
          max-width: 96rem;
          padding: .35rem 0 .5rem;
          margin-inline: auto;
        }
        [data-testid="stSidebar"] { background: #101b17; border-right: 1px solid #e1bd6230; }
        [data-testid="stSidebar"] * { color: #e7ede8; }
        h2, h3, h4, p, label, .stMarkdown { font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }
        h2, h3 { color: #f5eccd; letter-spacing: -.02em; }

        .st-key-app_header {
          min-height: 2.5rem;
          display: flex !important;
          align-items: center;
          justify-content: space-between;
          gap: 1rem;
          margin: 0 0 .15rem;
        }
        .st-key-app_brand { flex: 1 1 auto; min-width: 0; }
        .st-key-app_brand p { margin: 0; }
        .brand { color: #f0d888; font: 800 .88rem/1.2 Inter, ui-sans-serif, system-ui, sans-serif; letter-spacing: .08em; text-transform: uppercase; }
        .st-key-header_new_game { flex: 0 0 auto; }
        .st-key-header_new_game button { min-height: 2.25rem; border-radius: 999px; }
        div[data-baseweb="tab-list"] { flex-wrap: nowrap; gap: .2rem; border-bottom: 1px solid #ecd98938; }
        button[data-baseweb="tab"] { min-height: 2.25rem; padding: .4rem .85rem; color: #d5e1d8; }
        button[data-baseweb="tab"][aria-selected="true"] { color: #ffe28a; }
        div[data-baseweb="tab-panel"] { padding: .35rem 0 0; }

        .st-key-play_layout { width: 100%; min-width: 0; }
        .st-key-play_layout_math {
          display: flex !important;
          align-items: flex-start;
          gap: clamp(.75rem, 1.5vw, 1.35rem);
          width: 100%;
          min-width: 0;
        }
        .st-key-felt_column { flex: 62 1 0%; min-width: 0; width: 62%; }
        .st-key-math_panel {
          box-sizing: border-box;
          flex: 38 1 0%;
          width: 38%;
          min-width: 0;
          position: sticky;
          top: .5rem;
          max-height: calc(100dvh - 1rem);
          overflow: auto;
          overscroll-behavior: contain;
          padding: clamp(.75rem, 1.4vw, 1.1rem);
          border: 1px solid #f0e2b333;
          border-radius: 1rem;
          background: linear-gradient(145deg, #0d251d, #081912);
          box-shadow: 0 .6rem 1.8rem #0003;
        }
        .st-key-play_layout .st-key-felt_column { width: 100%; max-width: 84rem; margin-inline: auto; }
        .st-key-felt_table {
          box-sizing: border-box;
          position: relative;
          display: flex;
          flex-direction: column;
          gap: .35rem;
          width: 100%;
          height: clamp(30rem, calc(100dvh - 9.25rem), 55rem);
          min-height: clamp(30rem, calc(100dvh - 9.25rem), 55rem);
          padding: clamp(1rem, 2.1vw, 1.8rem);
          overflow: visible;
          border: .42rem solid #654a30;
          border-radius: 1.8rem;
          background: radial-gradient(ellipse at 50% 28%, #2a8556 0%, #1c7047 42%, #0a422d 100%);
          box-shadow: inset 0 0 0 .14rem #d6b257, inset 0 0 3.5rem #001b1280, 0 1rem 2rem #0005;
        }
        .st-key-felt_table::before {
          content: "";
          position: absolute;
          inset: .5rem;
          border: 1px solid #f1dda23b;
          border-radius: 1.25rem;
          pointer-events: none;
        }
        .st-key-table_scene { flex: 1 1 auto; min-height: 0; }
        .st-key-table_scene > div { height: 100%; min-height: 0; }
        .table-scene {
          position: relative;
          display: grid;
          grid-template-rows: minmax(7rem, .9fr) auto minmax(9rem, 1.15fr);
          align-items: center;
          gap: clamp(.3rem, .8vh, .7rem);
          width: 100%;
          height: 100%;
          min-height: 0;
          text-align: center;
        }
        .table-seat { min-width: 0; width: 100%; text-align: center; }
        .seat-heading { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .12rem; margin-bottom: .25rem; }
        .table-label {
          margin: .1rem 0 .25rem;
          color: #e3f1e7;
          text-shadow: 0 1px 3px #00180f;
          font: 700 .62rem/1.25 ui-monospace, SFMono-Regular, Consolas, monospace;
          letter-spacing: .1em;
          text-transform: uppercase;
        }
        .seat-total, .hand-total { color: #fffdf2; text-shadow: 0 1px 5px #00160e; font-weight: 750; font-size: clamp(.95rem, 1.6vw, 1.25rem); }
        .seat-total { padding: .1rem .55rem; border-radius: 999px; background: #062a1f9c; }
        .cards { display: flex; justify-content: center; align-items: center; flex-wrap: wrap; min-height: clamp(4rem, 8vh, 6rem); padding: .15rem .4rem; }
        .playing-card {
          position: relative;
          flex: 0 0 auto;
          display: flex;
          align-items: flex-start;
          justify-content: flex-start;
          box-sizing: border-box;
          width: clamp(3.15rem, 4.2vw, 4.1rem);
          height: clamp(4.45rem, 6.2vw, 5.85rem);
          margin-inline-start: -.55rem;
          padding: .28rem .32rem;
          border: 1px solid #d8d5cc;
          border-radius: .48rem;
          background: linear-gradient(145deg, #fffefa, #e8e4d7);
          color: #202b27;
          box-shadow: 0 .35rem .7rem #00140e66;
          font: 800 .88rem/1 Inter, ui-sans-serif, system-ui, sans-serif;
          text-align: left;
          animation: deal-in .2s ease-out both;
        }
        .cards .playing-card:first-child { margin-inline-start: 0; }
        .cards .playing-card:nth-child(odd) { rotate: -3deg; }
        .cards .playing-card:nth-child(even) { rotate: 3deg; }
        .playing-card.red { color: #bd3039; }
        .card-rank { position: relative; z-index: 1; }
        .playing-card .suit {
          position: absolute;
          inset: 0;
          display: grid;
          place-items: center;
          font: 1.9rem/1 Georgia, serif;
        }
        .playing-card.back {
          align-items: center;
          justify-content: center;
          border: 2px solid #f5e5b8;
          background: repeating-linear-gradient(45deg, #123b72, #123b72 .32rem, #1f5b96 .32rem, #1f5b96 .64rem);
          color: #f5e5b8;
          font-size: .62rem;
        }
        .playing-card.back .suit { position: static; display: block; font: inherit; }
        @keyframes deal-in { from { opacity: 0; translate: 0 -.55rem; scale: .96; } to { opacity: 1; translate: 0 0; scale: 1; } }
        .player-hands { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr)); align-items: center; gap: .55rem; width: min(100%, 58rem); margin-inline: auto; }
        .player-hand { min-width: 0; padding: .3rem .25rem; border: 1px solid transparent; border-radius: .9rem; transition: border-color .18s, box-shadow .18s, background .18s; }
        .player-hand.is-active { border-color: #f2d779; background: #03251957; box-shadow: 0 0 0 .12rem #f1d47530, 0 0 1.5rem #f4d77229; }
        .hand-total { display: inline-flex; align-items: center; gap: .35rem; margin: .1rem 0 .15rem; padding: .14rem .5rem; border: 1px solid #ffffff3a; border-radius: 999px; background: #082b20c9; font-size: .82rem; }
        .hand-status { color: #f1dfaa; font-size: .63rem; font-weight: 600; }
        .hand-math-chip { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: .18rem .45rem; max-width: 100%; margin: .12rem auto 0; padding: .2rem .48rem; border: 1px solid #f1d77e66; border-radius: 999px; background: #082d22df; color: #fff3ce; font-size: .62rem; line-height: 1.3; }
        .table-center { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: .45rem 1rem; min-height: 2.5rem; text-align: center; }
        .table-prompt { color: #fffbea; font-size: clamp(1.05rem, 2.4vw, 1.7rem); font-weight: 800; text-shadow: 0 2px 5px #00170f; }
        .table-result { padding: .32rem .8rem; border: 1px solid #f1d47695; border-radius: 999px; background: #071e17e8; color: #ffe27c; font-size: clamp(.95rem, 1.8vw, 1.35rem); font-weight: 850; letter-spacing: .02em; text-shadow: 0 2px 4px #000; box-shadow: 0 .3rem 1rem #00190e55; }
        .table-result.lose { color: #ffad9a; border-color: #ff9b8480; }
        .table-result.push { color: #e3ebea; border-color: #d7e5e480; }
        .bet-spot { display: inline-flex; align-items: center; gap: .35rem; color: #fff6d9; font-size: .72rem; font-weight: 700; }
        .bet-stack { display: inline-flex; align-items: center; min-width: 2rem; }
        .bet-marker { display: grid; place-items: center; width: 1.8rem; aspect-ratio: 1; margin-inline-start: -.3rem; border: .16rem dashed #fff9; border-radius: 50%; background: radial-gradient(circle, #f3f2e8 0 47%, #2477a3 49%); color: #09251e; font: 750 .48rem ui-monospace, SFMono-Regular, Consolas, monospace; box-shadow: 0 .2rem .35rem #0005; }
        .advice-line { max-width: min(100%, 36rem); padding: .28rem .7rem; border-left: .18rem solid var(--gold); border-radius: 0 .6rem .6rem 0; background: #dfbe6220; color: #fff0c9; font-size: .72rem; }

        .shoe-indicator { position: absolute; top: -.35rem; right: .15rem; z-index: 3; display: flex; align-items: center; gap: .45rem; color: #f7e9bd; font: 650 .62rem ui-monospace, SFMono-Regular, Consolas, monospace; }
        .shoe-track { width: clamp(3rem, 6vw, 5rem); height: .32rem; overflow: hidden; border-radius: 99px; background: #001e15a8; }
        .shoe-fill { height: 100%; border-radius: inherit; background: linear-gradient(90deg, #f0c95d, #f8e9a9); }

        .st-key-control_dock {
          display: flex;
          align-items: center;
          justify-content: center;
          height: clamp(9rem, 15dvh, 10rem);
          min-height: clamp(9rem, 15dvh, 10rem);
          padding: .35rem .2rem .1rem;
          border-top: 1px solid #f0d97833;
        }
        .st-key-bet_controls { display: flex; flex-direction: column; justify-content: center; gap: .2rem; width: 100%; }
        .st-key-chip_row, .st-key-placed_chips, .st-key-bet_actions, .st-key-insurance_row, .st-key-action_row {
          display: flex !important;
          align-items: center;
          justify-content: center;
          flex-wrap: wrap;
          gap: .35rem;
          width: 100%;
          min-width: 0;
        }
        .st-key-chip_1, .st-key-chip_10, .st-key-chip_100, .st-key-chip_500 { flex: 0 0 auto; }
        .st-key-chip_1 button, .st-key-chip_10 button, .st-key-chip_100 button, .st-key-chip_500 button {
          box-sizing: border-box;
          width: clamp(2.65rem, 3.3vw, 3.3rem);
          height: clamp(2.65rem, 3.3vw, 3.3rem);
          min-height: clamp(2.65rem, 3.3vw, 3.3rem) !important;
          padding: 0;
          border: .18rem dashed #ffffffee;
          border-radius: 50% !important;
          color: #111b16;
          font-weight: 900;
          box-shadow: inset 0 0 0 .18rem #0002, 0 .24rem .5rem #0005;
          transition: transform .14s ease, filter .14s ease, box-shadow .14s ease;
        }
        .st-key-chip_1 button { background: radial-gradient(circle, #faf6e8 0 47%, #919c94 49%); }
        .st-key-chip_10 button { background: radial-gradient(circle, #fff1f1 0 47%, #b4373e 49%); }
        .st-key-chip_100 button { background: radial-gradient(circle, #f5f8ff 0 47%, #3155a3 49%); }
        .st-key-chip_500 button { background: radial-gradient(circle, #f9efd6 0 47%, #a97822 49%); }
        .st-key-chip_1 button:hover, .st-key-chip_10 button:hover, .st-key-chip_100 button:hover, .st-key-chip_500 button:hover { transform: translateY(-.15rem); filter: brightness(1.08); }
        .st-key-placed_chips button { min-height: 2rem; padding: .25rem .5rem; border-radius: 999px; border-color: #f1e5b480; background: #17372b; color: #f7ecc8; font-size: .68rem; }
        .chip-row-spacer { display: block; width: 1rem; min-height: 1.6rem; opacity: 0; }
        .st-key-bet_actions button { min-height: 2.55rem; border-radius: .8rem; font-weight: 750; }
        .st-key-clear_bet button { color: #f5e8c5; }
        .st-key-deal_button { flex: 0 1 12rem; min-width: 8rem; }
        .st-key-deal_button button { min-height: 2.7rem; border-radius: 999px; font-weight: 850; }
        .st-key-action_row button, .st-key-insurance_row button { min-height: 2.85rem; width: 100%; border-radius: .8rem; color: #fff; font-weight: 800; }
        .st-key-action_hit button, .st-key-action_hit_best button { background: #23784e !important; border-color: #65d795 !important; color: #fff !important; }
        .st-key-action_stand button, .st-key-action_stand_best button { background: #aa443d !important; border-color: #f39482 !important; color: #fff !important; }
        .st-key-action_double button, .st-key-action_double_best button { background: #9d6d17 !important; border-color: #f4d578 !important; color: #fff !important; }
        .st-key-action_split button, .st-key-action_split_best button { background: #6947a0 !important; border-color: #b29add !important; color: #fff !important; }
        .st-key-action_surrender button, .st-key-action_surrender_best button { background: #44524b !important; border-color: #c0cdc4 !important; color: #fff !important; }
        .st-key-insurance_take button { background: #e3e8df !important; border-color: #fff !important; color: #1b2922 !important; }
        .st-key-insurance_decline button { background: #46574e !important; border-color: #b8c8bd !important; color: #fff !important; }
        .st-key-action_hit_best button, .st-key-action_stand_best button, .st-key-action_double_best button, .st-key-action_split_best button, .st-key-action_surrender_best button { outline: .18rem solid #f2d779; outline-offset: .08rem; box-shadow: 0 0 1rem #f3d66b70; }
        .st-key-action_hit_best button::after, .st-key-action_stand_best button::after, .st-key-action_double_best button::after, .st-key-action_split_best button::after, .st-key-action_surrender_best button::after { content: "  ★"; color: #fff0a6; }

        .st-key-table_status {
          display: flex !important;
          align-items: center;
          justify-content: space-between;
          gap: .7rem;
          min-height: 2.15rem;
          padding: .25rem .1rem 0;
          border-top: 1px solid #f1e2b522;
        }
        .st-key-table_status > div:first-child { flex: 1 1 auto; min-width: 0; }
        .status-values { display: flex; align-items: center; flex: 1 1 auto; flex-wrap: wrap; gap: .35rem clamp(.7rem, 2vw, 1.5rem); min-width: 0; }
        .status-item { display: flex; align-items: baseline; gap: .35rem; color: #f7eac4; font-size: .73rem; white-space: nowrap; }
        .status-label { color: #c5d8cc; font-size: .62rem; text-transform: uppercase; letter-spacing: .06em; }
        .status-value { font: 750 .82rem ui-monospace, SFMono-Regular, Consolas, monospace; }
        .st-key-toggle_math, .st-key-toggle_advice { flex: 0 0 auto; }
        .st-key-toggle_math label, .st-key-toggle_advice label { color: #fff0c6; font-weight: 750; }

        .st-key-math_panel .eyebrow { color: #f0d37e; text-transform: uppercase; letter-spacing: .1em; font: 700 .63rem/1.3 ui-monospace, SFMono-Regular, Consolas, monospace; }
        .decision-card { min-height: 5.7rem; padding: .7rem; border: 1px solid #f0d97b40; border-radius: .8rem; background: linear-gradient(145deg, #17392c, #0c211a); }
        .decision-card.recommended { border-color: #f0d578; box-shadow: 0 0 0 .12rem #e9cc6933; }
        .decision-action { color: #d9e7dc; font-size: .66rem; font-weight: 750; letter-spacing: .07em; text-transform: uppercase; }
        .decision-ev { margin: .4rem 0 .1rem; color: #f7e8bd; font: 750 1.2rem ui-monospace, SFMono-Regular, Consolas, monospace; }
        .decision-se, .subtle, .ev-rail-note { color: #c4d3ca; font-size: .72rem; line-height: 1.45; }
        .recommendation { margin: .5rem 0; padding: .65rem .75rem; border-left: .2rem solid var(--gold); border-radius: 0 .6rem .6rem 0; background: #dfbe6224; color: #fff1cc; }
        .ev-rail-title { margin: .2rem 0; color: #f1da92; font-size: .85rem; font-weight: 800; letter-spacing: .04em; }
        .ev-rail-context { margin: 0 0 .5rem; color: #c9dbd0; font-size: .72rem; }
        .ev-rail-row { display: flex; justify-content: space-between; gap: .5rem; margin: .25rem 0; padding: .4rem .5rem; border: 1px solid #ffffff24; border-radius: .55rem; background: #ffffff08; color: #edf2ed; font-size: .76rem; }
        .ev-rail-row.recommended { border-color: #f0d578b8; background: #e5c75c18; }
        .ev-rail-value { color: #f6e5ae; font: 700 .76rem ui-monospace, SFMono-Regular, Consolas, monospace; white-space: nowrap; }
        .bar-row { display: grid; grid-template-columns: 4rem minmax(2rem, 1fr) 2.8rem; align-items: center; gap: .4rem; margin: .32rem 0; color: #e0e8e2; font-size: .69rem; }
        .bar-track { height: .4rem; overflow: hidden; border-radius: 999px; background: #253a31; }
        .bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #b48b35, #f3d680); }
        .mono { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
        .rank-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(3rem, 1fr)); gap: .3rem; margin: .45rem 0; }
        .rank-cell { display: flex; justify-content: space-between; gap: .25rem; padding: .38rem; border: 1px solid #f1e2b52f; border-radius: .5rem; background: #122a20; color: #f0e8cf; font: .7rem ui-monospace, SFMono-Regular, Consolas, monospace; }
        [data-testid="stMetric"] { border: 1px solid #f1e2b52f; border-radius: .8rem; background: #10291f; }
        [data-testid="stMetricValue"] { color: #f4e2ad; font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
        .stButton button { min-height: 2.5rem; border: 1px solid #d2bb745c; border-radius: .7rem; transition: transform .14s ease, filter .14s ease, box-shadow .14s ease; }
        .stButton button:hover { transform: translateY(-1px); filter: brightness(1.1); }
        .stButton button:focus-visible, [role="switch"]:focus-visible, button:focus-visible { outline: .18rem solid #ffdf75 !important; outline-offset: .14rem; }
        .stButton button:disabled { opacity: .44; }
        .stButton button[kind="primary"] { border: 1px solid #f3db8b; background: linear-gradient(135deg, #e3c66e, #b88b31); color: #17241c; font-weight: 850; }
        [data-testid="stExpander"] { border: 1px solid #f1e2b540; border-radius: .8rem; background: #10281e9c; }
        div[data-testid="stDialog"] > div { border: 1px solid #f2dd9b; border-radius: 1.1rem; background: linear-gradient(145deg, #18372a, #0b1c16) !important; box-shadow: 0 1rem 3rem #0009; }
        .resume-chip { display: grid; place-items: center; width: 5.5rem; aspect-ratio: 1; margin: .5rem auto; border: .35rem dashed #fff9; border-radius: 50%; background: radial-gradient(circle, #f1f4f2 0 48%, #2477a3 50%); color: #14211f; font: 750 .9rem ui-monospace, SFMono-Regular, Consolas, monospace; }
        .resume-balance { color: #fff1c6; text-align: center; font-size: 1.6rem; font-weight: 850; }

        @media (max-width: 63.99rem) {
          .st-key-play_layout_math { display: flex !important; flex-direction: column; align-items: stretch; }
          .st-key-play_layout_math .st-key-felt_column, .st-key-play_layout_math .st-key-math_panel { box-sizing: border-box; flex: 0 0 auto; width: 100%; max-width: none; }
          .st-key-math_panel { position: static; max-height: none; overflow: visible; }
          .st-key-felt_table { height: clamp(31rem, calc(100dvh - 10rem), 55rem); min-height: 31rem; }
        }
        @media (max-width: 37.49rem) {
          .block-container { width: 100%; max-width: 100%; padding: .25rem .4rem .5rem; }
          .st-key-app_header { min-height: 2.1rem; gap: .4rem; }
          .brand { font-size: .76rem; }
          .st-key-header_new_game button { min-height: 2rem; padding: .25rem .65rem; font-size: .76rem; }
          div[data-baseweb="tab-list"] { overflow-x: auto; scrollbar-width: none; }
          div[data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
          button[data-baseweb="tab"] { min-height: 2rem; padding: .35rem .55rem; font-size: .76rem; }
          .st-key-felt_table { height: auto; min-height: calc(100dvh - 8.5rem); padding: 1rem .4rem .45rem; border-width: .28rem; border-radius: 1.2rem; }
          .st-key-felt_table::before { inset: .3rem; border-radius: .85rem; }
          .st-key-table_scene { flex: 1 1 auto; min-height: 23rem; }
          .table-scene { grid-template-rows: minmax(6.4rem, .82fr) auto minmax(9.2rem, 1.18fr); gap: .25rem; }
          .shoe-indicator { top: -.6rem; right: .05rem; font-size: .56rem; }
          .playing-card { width: 2.75rem; height: 3.9rem; margin-inline-start: -.44rem; padding: .24rem; font-size: .8rem; }
          .playing-card .suit { font-size: 1.55rem; }
          .player-hands { grid-template-columns: repeat(auto-fit, minmax(min(100%, 9rem), 1fr)); gap: .2rem; }
          .player-hand { padding: .24rem .08rem; }
          .hand-total { font-size: .72rem; }
          .table-label { font-size: .55rem; }
          .hand-math-chip { gap: .12rem .3rem; padding: .16rem .32rem; font-size: .56rem; }
          .table-center { gap: .25rem .45rem; }
          .table-prompt { font-size: 1.15rem; }
          .table-result { padding: .28rem .55rem; font-size: .9rem; }
          .st-key-control_dock { position: sticky; bottom: 0; z-index: 10; height: 9rem; min-height: 9rem; padding: .3rem .05rem; background: linear-gradient(180deg, #125537f2, #082d20f8); }
          .st-key-chip_row, .st-key-placed_chips, .st-key-bet_actions, .st-key-insurance_row { gap: .2rem; }
          .st-key-chip_1 button, .st-key-chip_10 button, .st-key-chip_100 button, .st-key-chip_500 button { width: 2.55rem; height: 2.55rem; min-height: 2.55rem !important; font-size: .76rem; }
          .st-key-action_row { display: grid !important; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .32rem; }
          .st-key-action_row > * { min-width: 0; width: 100%; }
          .st-key-action_row button, .st-key-insurance_row button { min-height: 2.55rem; padding: .3rem .4rem; font-size: .78rem; }
          .st-key-bet_actions button { min-height: 2.35rem; padding: .3rem .65rem; font-size: .76rem; }
          .st-key-deal_button { flex-basis: 8rem; min-width: 7rem; }
          .st-key-deal_button button { min-height: 2.4rem; font-size: .8rem; }
          .st-key-table_status { display: grid !important; grid-template-columns: minmax(0, 1fr) auto auto; align-items: center; gap: .25rem; min-height: 3.1rem; padding-top: .25rem; }
          .status-values { grid-column: 1 / -1; justify-content: space-between; gap: .25rem .4rem; }
          .status-item { gap: .22rem; font-size: .66rem; }
          .status-label { font-size: .52rem; }
          .status-value { font-size: .7rem; }
          .st-key-toggle_math label, .st-key-toggle_advice label { font-size: .68rem; }
          .st-key-math_panel { padding: .65rem; }
        }
        @media (prefers-reduced-motion: reduce) {
          *, *::before, *::after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
