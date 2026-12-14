import streamlit as st
from typing import List, Dict, Optional, Tuple, Any
import json
import os
import html
import base64
import hashlib

st.set_page_config(page_title="Fedora Feud", page_icon="❓", layout="wide")

# --------- Styles (Glass look) ---------
CUSTOM_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;800&display=swap');

  /* Force dark UI even if OS/browser is light */
  :root { color-scheme: dark !important; }
  html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], [data-testid="stAppViewContainer"] > .main {
    background: rgb(1 24 51) !important;
    color-scheme: dark !important;
    color: rgba(255,255,255,0.92) !important;
    overflow-x: hidden !important;
    overflow-anchor: none;
  }
  [data-baseweb="popover"], [data-baseweb="menu"] { color-scheme: dark !important; }

  .stMainBlockContainer { padding-top: 0 }
  h3 { font-size: 3.75rem !important; }

  .ff-card {
    backdrop-filter: blur(10px);
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    box-shadow: 0 10px 30px rgba(0,0,0,.35);
    padding: 1rem 1.2rem;
  }
  .ff-success {
    background: linear-gradient(180deg, rgb(247 182 18), rgb(255 174 10 / 54%));
    border-color: rgb(255 192 0 / 35%);
  }
  .ff-title { font-weight: 800; letter-spacing: .5px; }
  .ff-center { text-align:center; }
  .ff-big { font-size: 2rem; font-weight: 800; }
  .ff-num { font-size: 1.8rem; font-weight: 800; opacity:.95 }

  .stButton>button,
  [data-testid="stBaseButton-secondary"] {
    border-radius: 12px !important;
    padding: .42rem .7rem;
    font-weight: 700;
    font-size: .86rem;
    border: 1px solid rgba(255,255,255,0.2) !important;
    background: linear-gradient(180deg, rgba(255,255,255,0.12), rgba(255,255,255,0.04)) !important;
    color: rgba(255,255,255,0.94) !important;
    box-shadow: none !important;
    backdrop-filter: blur(8px);
    transition: transform .06s ease, border-color .15s ease, background .15s ease;
    min-width: 30px;
  }
  .stButton>button:hover,
  [data-testid="stBaseButton-secondary"]:hover {
    filter: none;
    background: linear-gradient(180deg, rgba(255,255,255,0.18), rgba(255,255,255,0.07)) !important;
    border-color: rgba(255,255,255,0.38) !important;
  }
  .stButton>button:active,
  [data-testid="stBaseButton-secondary"]:active { transform: translateY(1px) }
  .stButton>button:disabled,
  [data-testid="stBaseButton-secondary"]:disabled {
    opacity: 0.4 !important;
    filter: grayscale(0.2);
    cursor: not-allowed !important;
  }

  /* Sales Assistant chip (primary button only) */
  .stButton>button[kind="primary"],
  [data-testid="stBaseButton-primary"] {
    border-radius: 999px !important;
    padding: 8px 14px 8px 12px !important;
    min-width: unset !important;
    height: auto !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: .2px;
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(247, 182, 18, 0.55) !important;
    color: rgba(255,255,255,0.96) !important;
    box-shadow: none !important;
    backdrop-filter: blur(6px);
  }
  .stButton>button[kind="primary"]:hover,
  [data-testid="stBaseButton-primary"]:hover {
    background: rgba(247, 182, 18, 0.22) !important;
    border-color: rgba(247, 182, 18, 0.85) !important;
    filter: none;
  }

  .ff-toolbar { display:flex; gap:10px; align-items:center; white-space:nowrap; overflow-x:auto; padding:.25rem .25rem; }
  .ff-pill { display:inline-flex; align-items:center; gap:8px; backdrop-filter:blur(6px); background: rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.15); border-radius:999px; padding:6px 10px; }
  .ff-pill .lbl { font-weight:700 }
  .ff-pill .val { font-weight:800 }

  #MainMenu, [data-testid="stHeader"], footer {visibility: hidden;}

  /* Compact selectbox styling */
  [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.05) !important;
    border-color: rgba(255,255,255,0.25) !important;
    color: white !important;
    font-weight: 600 !important;
  }

  /* Keep Streamlit errors readable on the navy background */
  [data-testid="stException"], [data-testid="stAlert"] {
    color: #fff !important;
  }

  .ff-standings {
    margin: 0 auto 1.7rem;
    padding: 1rem 1.2rem 1.15rem;
    max-width: 920px;
    border: 1px solid rgba(247, 182, 18, 0.28);
    border-radius: 18px;
    background: rgba(247, 182, 18, 0.06);
  }
  .ff-standings-label {
    text-align: center;
    font-weight: 800;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    font-size: 0.82rem;
    color: rgb(247, 182, 18);
    margin-bottom: 0.25rem;
  }
  .ff-standings-sub {
    text-align: center;
    opacity: 0.72;
    font-size: 0.92rem;
    margin-bottom: 0.85rem;
  }
  .ff-team-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    justify-content: center;
    margin: 0;
  }
  .ff-team-chip {
    flex: 1 1 140px;
    max-width: 220px;
    text-align: center;
    padding: 0.85rem 1rem;
  }
  .ff-team-chip .pos {
    font-weight: 800;
    opacity: 0.9;
    margin-right: 0.35rem;
  }
  .ff-round-card {
    backdrop-filter: blur(10px);
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    box-shadow: 0 10px 30px rgba(0,0,0,.35);
    padding: 1.1rem 1.2rem 1.15rem;
    min-height: 148px;
    margin-bottom: 0.85rem;
    transition: border-color .15s ease, filter .15s ease, transform .12s ease;
  }
  .ff-round-card.ff-clickable { cursor: pointer; }
  .ff-round-card .ff-round-title {
    font-weight: 800;
    font-size: 1.28rem;
    letter-spacing: .2px;
    margin-bottom: 0.45rem;
  }
  .ff-round-card .ff-round-desc {
    opacity: .82;
    font-size: 0.98rem;
    line-height: 1.4;
  }
  .ff-round-card.ff-end {
    background: rgba(180, 36, 48, 0.16);
    border: 1px solid rgba(255, 92, 104, 0.55);
  }
  .ff-round-card.ff-played {
    background: rgba(0, 0, 0, 0.28);
    border: 1px solid rgba(255,255,255,0.08);
    opacity: 0.78;
    cursor: default;
    box-shadow: none;
  }
  .ff-tick {
    color: rgba(255,255,255,0.72);
    margin-right: 0.35rem;
  }
  .ff-played-badge {
    margin-top: 0.7rem;
    font-weight: 700;
    font-size: 0.9rem;
    color: rgba(255,255,255,0.5);
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }

  /* Invisible hit-area so the card itself is the control */
  div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    position: relative;
  }
  [class*="st-key-play_round_"],
  .st-key-end_game_btn {
    position: absolute !important;
    inset: 0 0 auto 0;
    height: 100% !important;
    z-index: 2;
    margin: 0 !important;
  }
  [class*="st-key-play_round_"] button,
  .st-key-end_game_btn button,
  [class*="st-key-play_round_"] [data-testid="stBaseButton-secondary"],
  .st-key-end_game_btn [data-testid="stBaseButton-secondary"] {
    width: 100% !important;
    height: 100% !important;
    min-height: 148px !important;
    opacity: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: transparent !important;
    cursor: pointer !important;
  }
  div[data-testid="stColumn"]:has([class*="st-key-play_round_"]):hover .ff-round-card:not(.ff-played) {
    filter: brightness(1.1);
    transform: translateY(-1px);
    border-color: rgba(255,255,255,0.35);
  }
  div[data-testid="stColumn"]:has(.st-key-end_game_btn):hover .ff-round-card.ff-end {
    filter: brightness(1.12);
    transform: translateY(-1px);
    border-color: rgba(255, 130, 140, 0.8);
  }

  .ff-edition {
    text-align: center;
    margin: -0.4rem 0 1.8rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    font-size: clamp(0.82rem, 1.7vw, 1.12rem);
    background: linear-gradient(180deg, #ffe7a3 0%, #f7b612 70%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 2px 10px rgba(247, 182, 18, 0.28));
  }

  .ff-vs {
    display: flex;
    align-items: stretch;
    justify-content: center;
    gap: 14px;
    margin: 0 auto 1.5rem;
    max-width: 860px;
  }
  .ff-side {
    flex: 1 1 0;
    text-align: center;
    padding: 1rem 1.1rem 1.05rem;
    border-radius: 18px;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(10px);
    box-shadow: none;
  }
  .ff-side-rh {
    border: 1px solid rgba(90, 220, 150, 0.42);
    background: linear-gradient(180deg, rgba(36, 160, 100, 0.22), rgba(20, 60, 50, 0.25));
  }
  .ff-side-sa {
    border: 1px solid rgba(176, 120, 255, 0.45);
    background: linear-gradient(180deg, rgba(110, 60, 190, 0.28), rgba(40, 24, 70, 0.28));
  }
  .ff-side-kicker, .ff-side-name, .ff-side-pts, .ff-side-unit {
    position: relative;
    z-index: 1;
  }
  .ff-side-kicker {
    font-size: 0.72rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    opacity: 0.75;
    font-weight: 700;
  }
  .ff-side-name {
    font-weight: 800;
    font-size: 1.15rem;
    margin: 0.2rem 0 0.35rem;
  }
  .ff-side-pts {
    font-weight: 800;
    font-size: 2.35rem;
    line-height: 1;
  }
  .ff-side-unit { opacity: 0.7; font-weight: 700; font-size: 0.85rem; margin-top: 0.15rem; }
  .ff-vs-mid {
    align-self: center;
    font-weight: 800;
    letter-spacing: 0.12em;
    opacity: 0.8;
    font-size: 1.05rem;
  }
  .ff-vs-compact .ff-side { padding: 0.7rem 0.9rem; }
  .ff-vs-compact .ff-side-name { font-size: 1rem; }
  .ff-vs-compact .ff-side-pts { font-size: 1.7rem; }
  .ff-vs-lg .ff-side { padding: 1.4rem 1.2rem 1.3rem; }
  .ff-vs-lg .ff-side-name { font-size: 1.45rem; }
  .ff-vs-lg .ff-side-pts { font-size: 3.2rem; }
  .ff-side-lead { box-shadow: none; }
  .ff-winner {
    text-align: center;
    font-weight: 800;
    font-size: 2rem;
    margin: 1.2rem 0 0.4rem;
    letter-spacing: 0.04em;
  }
  .ff-winner.rh { color: rgb(120, 230, 170); }
  .ff-winner.sa { color: rgb(196, 150, 255); }
  .ff-winner.tie { color: rgba(255,255,255,0.88); }

  .ff-result-bar {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    min-height: clamp(220px, 38vh, 340px);
    margin: 1.2rem auto 0;
    max-width: 980px;
    border: 1px solid rgba(255,255,255,0.12);
    background: rgba(255,255,255,0.04);
    box-shadow: 0 16px 48px rgba(0,0,0,.35);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .ff-result-bar .ff-fill-h,
  .ff-result-bar .ff-fill-sa {
    position: absolute;
    top: 0; bottom: 0;
    width: 0;
  }
  .ff-result-bar .ff-fill-h {
    left: 0;
    animation: ffResultLtr 1.35s cubic-bezier(.2,.8,.2,1) forwards;
  }
  .ff-result-bar .ff-fill-sa {
    right: 0;
    animation: ffResultRtl 1.35s cubic-bezier(.2,.8,.2,1) forwards;
  }
  @keyframes ffResultLtr { from { width: 0; } to { width: var(--w); } }
  @keyframes ffResultRtl { from { width: 0; } to { width: var(--w); } }
  .ff-result-body {
    position: relative;
    z-index: 1;
    text-align: center;
    width: 100%;
    padding: 1.4rem 1.2rem;
  }
  .ff-result-scores {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 1rem;
    padding: 0 8%;
    font-weight: 800;
    font-size: clamp(2.4rem, 6vw, 4.2rem);
    line-height: 1;
  }
  .ff-result-scores .rh { color: rgb(150, 245, 190); }
  .ff-result-scores .sa { color: rgb(214, 180, 255); }
  .ff-result-labels {
    display: flex;
    justify-content: space-between;
    padding: 0.55rem 8% 0;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    font-size: 0.85rem;
    opacity: 0.9;
  }

  .ff-answer {
    position: relative;
    overflow: hidden;
    border-radius: 18px;
    min-height: 92px;
    margin: 0 0 0.7rem;
    border: 1px solid rgba(255,255,255,0.1);
    background: rgba(255,255,255,0.05);
    box-shadow: 0 10px 30px rgba(0,0,0,.28);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .ff-answer-hidden { cursor: pointer; }
  .ff-answer:not(.ff-answer-hidden)::after {
    content: "";
    position: absolute;
    top: 12%;
    bottom: 12%;
    left: 50%;
    width: 1px;
    background: rgba(255,255,255,0.18);
    z-index: 2;
    pointer-events: none;
  }
  .ff-fill-h, .ff-fill-sa {
    position: absolute;
    top: 0; bottom: 0;
    width: 0;
    pointer-events: none;
    z-index: 0;
    box-shadow: none;
  }
  .ff-fill-h {
    left: 0;
    background: linear-gradient(90deg, rgba(36, 170, 105, 0.42), rgba(70, 220, 140, 0.58));
  }
  .ff-fill-sa {
    right: 0;
    background: linear-gradient(270deg, rgba(110, 55, 200, 0.42), rgba(176, 120, 255, 0.6));
  }
  .ff-answer-body {
    position: relative;
    z-index: 1;
    text-align: center;
    padding: 0.9rem 1.1rem;
    width: 100%;
  }
  .ff-answer-pts { opacity: 0.85; font-weight: 700; margin-top: 0.15rem; }

  /* Each team keeps its own half: RH left, SA right */
  .ff-mode-hatters.ff-anim .ff-fill-h,
  .ff-mode-split.ff-anim .ff-fill-h { animation: ffFillLtrHalf 0.9s ease forwards; }
  .ff-mode-ai.ff-anim .ff-fill-sa,
  .ff-mode-split.ff-anim .ff-fill-sa { animation: ffFillRtlHalf 0.9s ease forwards; }
  .ff-mode-hatters.ff-static .ff-fill-h,
  .ff-mode-split.ff-static .ff-fill-h { width: 50%; }
  .ff-mode-ai.ff-static .ff-fill-sa,
  .ff-mode-split.ff-static .ff-fill-sa { width: 50%; }
  @keyframes ffFillLtrHalf { from { width: 0; } to { width: 50%; } }
  @keyframes ffFillRtlHalf { from { width: 0; } to { width: 50%; } }
  .ff-mode-plain.ff-anim .ff-answer-body { animation: ffFadeIn 0.45s ease; }
  @keyframes ffFadeIn { from { opacity: 0; } to { opacity: 1; } }

  [class*="st-key-reveal_ans_"] {
    position: absolute !important;
    inset: 0;
    z-index: 2;
    margin: 0 !important;
  }
  [class*="st-key-reveal_ans_"] button,
  [class*="st-key-reveal_ans_"] [data-testid="stBaseButton-secondary"] {
    width: 100% !important;
    height: 100% !important;
    min-height: 92px !important;
    opacity: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: transparent !important;
    cursor: pointer !important;
  }
  div[data-testid="stColumn"]:has([class*="st-key-reveal_ans_"]):hover .ff-answer-hidden {
    filter: brightness(1.1);
    border-color: rgba(247, 182, 18, 0.45);
  }

  /* Collapse the helper iframe; do not use display:none or its script may not run */
  .stElementContainer:has(iframe[height="0"]),
  div[data-testid="stIFrame"]:has(iframe[height="0"]) {
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
  }

  .ff-timer-slot { height: 52px; }

  [class*="st-key-open_timer_"] {
    display: flex !important;
    justify-content: flex-end;
    margin: 0 !important;
  }
  [class*="st-key-open_timer_"] button,
  [class*="st-key-open_timer_"] [data-testid="stBaseButton-secondary"] {
    width: 52px !important;
    height: 52px !important;
    min-width: 52px !important;
    max-width: 52px !important;
    border-radius: 50% !important;
    padding: 0 !important;
    gap: 0 !important;
    overflow: hidden !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    border: 1px solid rgba(247, 182, 18, 0.55) !important;
    background: rgba(255,255,255,0.10) !important;
    color: rgb(247, 182, 18) !important;
    box-shadow: 0 8px 22px rgba(0,0,0,.28) !important;
  }
  [class*="st-key-open_timer_"] button:hover,
  [class*="st-key-open_timer_"] [data-testid="stBaseButton-secondary"]:hover {
    background: rgba(247, 182, 18, 0.22) !important;
    border-color: rgba(247, 182, 18, 0.9) !important;
    color: #ffe7a3 !important;
    filter: none;
  }
  [class*="st-key-open_timer_"] button p,
  [class*="st-key-open_timer_"] button [data-testid="stMarkdownContainer"] {
    display: none !important;
  }
  [class*="st-key-open_timer_"] button [data-testid="stIconMaterial"],
  [class*="st-key-open_timer_"] button span {
    font-size: 1.55rem !important;
    color: rgb(247, 182, 18) !important;
  }

  .ff-slot {
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
    line-height: 0 !important;
  }
  .stElementContainer:has(.ff-slot) {
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
  }
  [class*="st-key-ff_strike_btn_"] {
    display: flex !important;
    justify-content: center;
    margin: 0 !important;
    height: 44px !important;
  }
  [class*="st-key-ff_strike_btn_"] button,
  [class*="st-key-ff_strike_btn_"] [data-testid="stBaseButton-secondary"] {
    width: 44px !important;
    height: 44px !important;
    min-width: 44px !important;
    max-width: 44px !important;
    min-height: 44px !important;
    max-height: 44px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    font-weight: 800 !important;
    font-size: 1.7rem !important;
    line-height: 1 !important;
    cursor: pointer !important;
    letter-spacing: 0 !important;
    box-shadow: none !important;
    filter: none !important;
    transform-origin: center center;
  }
  div[data-testid="stColumn"]:has(.ff-slot-0.is-off) .st-key-ff_strike_btn_0 button,
  div[data-testid="stColumn"]:has(.ff-slot-1.is-off) .st-key-ff_strike_btn_1 button,
  div[data-testid="stColumn"]:has(.ff-slot-2.is-off) .st-key-ff_strike_btn_2 button {
    border: 1.5px solid rgba(255,255,255,0.14) !important;
    background: rgba(255,255,255,0.04) !important;
    color: rgba(255,255,255,0.18) !important;
  }
  div[data-testid="stColumn"]:has(.ff-slot-0.is-off) .st-key-ff_strike_btn_0 button:hover,
  div[data-testid="stColumn"]:has(.ff-slot-1.is-off) .st-key-ff_strike_btn_1 button:hover,
  div[data-testid="stColumn"]:has(.ff-slot-2.is-off) .st-key-ff_strike_btn_2 button:hover {
    border-color: rgba(255,255,255,0.32) !important;
    color: rgba(255,255,255,0.45) !important;
    background: rgba(255,255,255,0.08) !important;
  }
  div[data-testid="stColumn"]:has(.ff-slot-0.is-on) .st-key-ff_strike_btn_0 button,
  div[data-testid="stColumn"]:has(.ff-slot-1.is-on) .st-key-ff_strike_btn_1 button,
  div[data-testid="stColumn"]:has(.ff-slot-2.is-on) .st-key-ff_strike_btn_2 button {
    border: 1.5px solid rgba(255, 80, 95, 0.95) !important;
    background: radial-gradient(circle at 50% 38%, rgba(255, 90, 105, 0.42), rgba(140, 12, 32, 0.22)) !important;
    color: #ff4d5d !important;
    text-shadow: 0 0 12px rgba(255, 77, 93, 0.65);
  }
  div[data-testid="stColumn"]:has(.ff-slot-0.is-slam) .st-key-ff_strike_btn_0 button,
  div[data-testid="stColumn"]:has(.ff-slot-1.is-slam) .st-key-ff_strike_btn_1 button,
  div[data-testid="stColumn"]:has(.ff-slot-2.is-slam) .st-key-ff_strike_btn_2 button {
    animation: ffStrikeSlam .38s cubic-bezier(.15,1.4,.3,1);
  }
  @keyframes ffStrikeSlam {
    0% { transform: scale(1.22) rotate(-8deg); opacity: .45; }
    60% { transform: scale(0.96) rotate(3deg); opacity: 1; }
    100% { transform: scale(1) rotate(0); }
  }
  .st-key-ff_q_toolbar {
    position: relative !important;
    min-height: 48px;
  }
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-sales_assist_"]),
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-reveal_rest_"]) {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) 180px minmax(0, 1fr) !important;
    align-items: center !important;
    gap: 10px !important;
  }
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-sales_assist_"]) > div:first-child,
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-reveal_rest_"]) > div:first-child {
    justify-self: start;
  }
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-sales_assist_"]) > div:nth-child(2),
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-reveal_rest_"]) > div:nth-child(2) {
    width: 180px !important;
    max-width: 180px !important;
    justify-self: center;
  }
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-sales_assist_"]) > div:last-child,
  .st-key-ff_q_toolbar [data-testid="stHorizontalBlock"]:has([class*="st-key-reveal_rest_"]) > div:last-child {
    justify-self: end;
    display: flex !important;
    justify-content: flex-end !important;
    align-items: center !important;
  }
  [class*="st-key-reveal_rest_"] {
    display: flex !important;
    justify-content: flex-end !important;
    width: 100% !important;
    margin: 0 !important;
  }
  [class*="st-key-reveal_rest_"] button,
  [class*="st-key-reveal_rest_"] [data-testid="stBaseButton-secondary"] {
    height: auto !important;
    min-height: 0 !important;
    width: auto !important;
    min-width: 0 !important;
    max-width: 220px !important;
    margin-left: auto !important;
    padding: .38rem .8rem !important;
    font-size: .82rem !important;
  }
  #ff-strike-burst {
    position: fixed;
    inset: 0;
    z-index: 25000;
    pointer-events: none;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  #ff-strike-burst::before {
    content: "";
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 42%, rgba(255, 32, 48, .28), transparent 58%);
    animation: ffBurstFlash .7s ease forwards;
  }
  .ff-strike-burst-x {
    font-family: Poppins, sans-serif;
    font-weight: 800;
    font-size: min(46vw, 15rem);
    line-height: .75;
    color: #ff2030;
    text-shadow: 0 0 34px rgba(255, 40, 55, .95), 0 10px 42px rgba(0,0,0,.5);
    animation: ffBurstX .78s cubic-bezier(.13,1.45,.28,1) forwards;
    transform-origin: center;
  }
  @keyframes ffBurstX {
    0% { transform: scale(.12) rotate(-28deg); opacity: 0; }
    16% { transform: scale(1.22) rotate(10deg); opacity: 1; }
    48% { transform: scale(1) rotate(-4deg); opacity: 1; }
    100% { transform: scale(.28) rotate(0); opacity: 0; }
  }
  @keyframes ffBurstFlash {
    0% { opacity: 0; }
    12% { opacity: 1; }
    100% { opacity: 0; }
  }
  .st-key-ff_strike_add,
  [class*="st-key-ff_strike_add"] {
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
  }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------
# Data loading (with rounds)
# ---------------------------
Question = Dict[str, Any]
Round = Dict[str, Any]

DEFAULT_QUESTIONS: List[Question] = [
    {
        "prompt": "Name something people double-check before leaving home",
        "answers": [
            {"text": "Keys", "points": 32, "ai": True},
            {"text": "Phone", "points": 27, "ai": False},
            {"text": "Wallet", "points": 18, "ai": True},
            {"text": "Lights off", "points": 9, "ai": False},
            {"text": "Door locked", "points": 8, "ai": False},
            {"text": "Stove/Gas", "points": 6, "ai": False},
        ],
    }
]

def _clean_questions(raw_questions: Any, max_answers: int = 15) -> List[Question]:
    if not isinstance(raw_questions, list):
        return []
    cleaned: List[Question] = []
    for q in raw_questions:
        if not isinstance(q, dict):
            continue
        prompt = q.get("prompt")
        answers = q.get("answers", [])
        if isinstance(prompt, str) and isinstance(answers, list) and 1 <= len(answers) <= max_answers:
            item: Question = {
                "prompt": prompt,
                "answers": [
                    {
                        "text": str(a.get("text", "")),
                        "points": int(a.get("points", 0)),
                        "ai": bool(a.get("ai", False)),
                    }
                    for a in answers if isinstance(a, dict)
                ],
            }
            if "sales_assistance" in q:
                item["sales_assistance"] = q.get("sales_assistance")
            cleaned.append(item)
    return cleaned

def load_rounds_from_file(path: str) -> List[Round]:
    # Supports:
    #  - New format: {"rounds":[{"title":"Round 1","questions":[...]}]}
    #  - Old format: [ {prompt, answers}, ... ]  -> becomes one round "Round 1"
    if not os.path.exists(path):
        return [{"title": "Round 1", "questions": DEFAULT_QUESTIONS}]

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict) and isinstance(data.get("rounds"), list):
            rounds: List[Round] = []
            for r in data["rounds"]:
                if not isinstance(r, dict):
                    continue
                title = r.get("title", "Round")
                description = r.get("description", "")
                if not isinstance(description, str):
                    description = ""
                questions = _clean_questions(r.get("questions", []))
                if isinstance(title, str) and questions:
                    rounds.append({
                        "title": title,
                        "description": description.strip(),
                        "questions": questions,
                    })
            return rounds or [{"title": "Round 1", "questions": DEFAULT_QUESTIONS}]

        if isinstance(data, list):
            questions = _clean_questions(data)
            return [{"title": "Round 1", "questions": questions or DEFAULT_QUESTIONS}]

        return [{"title": "Round 1", "questions": DEFAULT_QUESTIONS}]
    except Exception:
        return [{"title": "Round 1", "questions": DEFAULT_QUESTIONS}]

QUESTIONS_PATH = "files/questions.json"

def _questions_fingerprint(path: str) -> str:
    try:
        with open(path, "rb") as fh:
            return hashlib.md5(fh.read()).hexdigest()
    except OSError:
        return ""

ROUNDS: List[Round] = load_rounds_from_file(QUESTIONS_PATH)
QUESTIONS_FP = _questions_fingerprint(QUESTIONS_PATH)

HAS_LOGO = os.path.exists("fedora_feud.png")

# ---------------------------------
# Game state
# ---------------------------------
defaults = {
    "started": False,
    "finished": False,

    # rounds
    "screen": "home",        # home | round_menu | question | results_wait | final
    "round_index": 0,
    "q_in_round": 0,
    "played_rounds": [],

    "rh_score": 0,
    "sa_score": 0,

    # per-question maps (keyed by (round_index, q_in_round))
    "revealed_map": {},
    "award_map": {},
    "just_revealed": {},
    "undo": None,
    "sa_launch": 0,
    "timer_launch": 0,
    "timer_seconds": 180,
    "strikes": [False, False, False],
    "strikes_rid": None,
    "just_strike": None,
    "strike_burst": 0,
    "confirm_end": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------------------
# Helpers
# ---------------------------
def clamp(n, mn, mx): return max(mn, min(n, mx))

def standings_html(size: str = "") -> str:
    rh = int(st.session_state.get("rh_score") or 0)
    sa = int(st.session_state.get("sa_score") or 0)
    size_cls = f" {size}" if size else ""
    rh_lead = " ff-side-lead" if rh > sa else ""
    sa_lead = " ff-side-lead" if sa > rh else ""
    return (
        f"<div class='ff-vs{size_cls}'>"
        f"<div class='ff-side ff-side-rh{rh_lead}'>"
        f"<div class='ff-side-kicker'>The humans</div>"
        f"<div class='ff-side-name'>Red Hatters</div>"
        f"<div class='ff-side-pts'>{rh}</div>"
        f"<div class='ff-side-unit'>pts</div>"
        f"</div>"
        f"<div class='ff-vs-mid'>VS</div>"
        f"<div class='ff-side ff-side-sa{sa_lead}'>"
        f"<div class='ff-side-kicker'>The AI</div>"
        f"<div class='ff-side-name'>Sales Assistant</div>"
        f"<div class='ff-side-pts'>{sa}</div>"
        f"<div class='ff-side-unit'>pts</div>"
        f"</div>"
        f"</div>"
    )

def results_fill_html() -> str:
    rh = int(st.session_state.get("rh_score") or 0)
    sa = int(st.session_state.get("sa_score") or 0)
    total = rh + sa
    if total <= 0:
        rh_pct = sa_pct = 50.0
    else:
        rh_pct = 100.0 * rh / total
        sa_pct = 100.0 * sa / total
    if rh > sa:
        winner, wclass = "Red Hatters win", "rh"
    elif sa > rh:
        winner, wclass = "Sales Assistant wins", "sa"
    else:
        winner, wclass = "It's a tie", "tie"
    return (
        f"<div class='ff-result-bar'>"
        f"<div class='ff-fill-h' style='--w:{rh_pct:.2f}%'></div>"
        f"<div class='ff-fill-sa' style='--w:{sa_pct:.2f}%'></div>"
        f"<div class='ff-result-body'>"
        f"<div class='ff-result-scores'><span class='rh'>{rh}</span><span class='sa'>{sa}</span></div>"
        f"<div class='ff-result-labels'><span>Red Hatters</span><span>Sales Assistant</span></div>"
        f"</div></div>"
        f"<div class='ff-winner {wclass}'>{html.escape(winner)}</div>"
    )

def answer_card_html(ans: Dict[str, Any], idx: int, revealed: bool, mode: Optional[str], animate: bool) -> str:
    if not revealed:
        return (
            "<div class='ff-answer ff-answer-hidden ff-clickable'>"
            f"<div class='ff-num'>#{idx + 1}</div>"
            "</div>"
        )
    pts = int(ans.get("points", 0))
    text = html.escape(str(ans.get("text", "")))
    scored = mode in ("hatters", "split", "ai")
    mode_cls = f" ff-mode-{mode}" if scored else " ff-mode-plain"
    motion = " ff-anim" if animate else " ff-static"
    return (
        f"<div class='ff-answer{mode_cls}{motion}'>"
        "<div class='ff-fill-h'></div><div class='ff-fill-sa'></div>"
        "<div class='ff-answer-body'>"
        f"<div class='ff-big'>{text}</div>"
        f"<div class='ff-answer-pts'>{pts} pts</div>"
        "</div></div>"
    )

def has_sales_assistance(q: Question) -> bool:
    val = q.get("sales_assistance")
    if val in (None, False, "", 0):
        return False
    if isinstance(val, str) and not val.strip():
        return False
    return True

def load_sales_assistance_markdown(ref: Any) -> str:
    if not isinstance(ref, str):
        return ""
    rel = ref.strip().lstrip("/")
    if not rel:
        return ""
    qdir = os.path.dirname(QUESTIONS_PATH) or "files"
    name = os.path.basename(rel)
    candidates = [
        os.path.join("files", rel),
        rel,
        os.path.join(qdir, rel),
        os.path.join("files", "sales_assistance", name),
        os.path.join(qdir, "sales_assistance", name),
        os.path.join("bundled_sales_assistance", name),
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    return fh.read()
            except OSError:
                continue
    return ""

def _json_for_script(value: str) -> str:
    return json.dumps(value).replace("<", "\\u003c").replace(">", "\\u003e")

def _sales_assistant_html(prompt: str, answer_md: str = "", launch: int = 0) -> str:
    return (
        _SALES_ASSISTANT_HTML
        .replace("__PROMPT_JSON__", _json_for_script(prompt))
        .replace("__ANSWER_JSON__", _json_for_script(answer_md))
        .replace("__LAUNCH_JSON__", json.dumps(int(launch)))
    )

def mount_sales_assistant_helper(prompt: str, answer_md: str = "", launch: int = 0) -> None:
    st.components.v1.html(_sales_assistant_html(prompt, answer_md, launch), height=0)

def launch_sales_assistant() -> None:
    st.session_state.sa_launch = int(st.session_state.get("sa_launch") or 0) + 1

TIMER_ROUND_SECONDS = 180
TIMER_QUESTION_SECONDS = 30

def open_countdown(seconds: int) -> None:
    st.session_state.timer_seconds = max(0, int(seconds))
    st.session_state.timer_launch = int(st.session_state.get("timer_launch") or 0) + 1

def mount_timer_helper(seconds: int, launch: int) -> None:
    st.components.v1.html(
        _TIMER_HTML
        .replace("__SECONDS_JSON__", json.dumps(int(seconds)))
        .replace("__LAUNCH_JSON__", json.dumps(int(launch))),
        height=0,
    )

def ensure_strikes(rid: Tuple[int, int]) -> None:
    if st.session_state.get("strikes_rid") != rid:
        st.session_state.strikes = [False, False, False]
        st.session_state.strikes_rid = rid
        st.session_state.just_strike = None

def toggle_strike(idx: int) -> None:
    rid = (st.session_state.round_index, st.session_state.q_in_round)
    ensure_strikes(rid)
    strikes = list(st.session_state.strikes)
    i = int(idx)
    if not 0 <= i < 3:
        return
    strikes[i] = not strikes[i]
    st.session_state.strikes = strikes
    st.session_state.just_strike = i if strikes[i] else None
    if strikes[i]:
        st.session_state.strike_burst = int(st.session_state.get("strike_burst") or 0) + 1

def mark_next_strike() -> None:
    rid = (st.session_state.round_index, st.session_state.q_in_round)
    ensure_strikes(rid)
    strikes = list(st.session_state.strikes)
    for i, on in enumerate(strikes):
        if not on:
            strikes[i] = True
            st.session_state.strikes = strikes
            st.session_state.just_strike = i
            st.session_state.strike_burst = int(st.session_state.get("strike_burst") or 0) + 1
            return

def render_strikes(rid: Tuple[int, int]) -> None:
    ensure_strikes(rid)
    marked = list(st.session_state.get("strikes") or [False, False, False])
    just = st.session_state.pop("just_strike", None)
    x1, x2, x3 = st.columns(3, gap="small")
    for col, i in zip((x1, x2, x3), range(3)):
        with col:
            state = "is-on" if marked[i] else "is-off"
            slam = " is-slam" if just == i else ""
            st.markdown(
                f"<div class='ff-slot ff-slot-{i} {state}{slam}'></div>",
                unsafe_allow_html=True,
            )
            st.button(
                "×",
                key=f"ff_strike_btn_{i}",
                on_click=toggle_strike,
                args=(i,),
            )
    st.button("Add strike", key="ff_strike_add", on_click=mark_next_strike)

def mount_strike_helper(burst: int = 0) -> None:
    st.components.v1.html(
        _STRIKE_KEY_HTML.replace("__BURST__", json.dumps(int(burst))),
        height=0,
    )

_STRIKE_KEY_HTML = r"""
<script type="application/json" id="ff-strike-burst-n">__BURST__</script>
<script>
(function () {
  try {
    const parentWin = window.top || window.parent;
    const doc = parentWin.document;
    const burst = JSON.parse(document.getElementById("ff-strike-burst-n").textContent);
    function onStrikeKey(evt) {
      if (evt.key !== "x" && evt.key !== "X") return;
      if (evt.altKey || evt.ctrlKey || evt.metaKey) return;
      if (doc.getElementById("ff-timer-overlay")) return;
      if (doc.getElementById("ff-sa-overlay")) return;
      const tag = (evt.target && evt.target.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      evt.preventDefault();
      if (typeof evt.stopPropagation === "function") evt.stopPropagation();
      const btn = doc.querySelector("[class*='st-key-ff_strike_add'] button");
      if (btn) btn.click();
    }
    function showStrikeBurst() {
      const old = doc.getElementById("ff-strike-burst");
      if (old) old.remove();
      const el = doc.createElement("div");
      el.id = "ff-strike-burst";
      el.innerHTML = '<div class="ff-strike-burst-x">×</div>';
      doc.body.appendChild(el);
      parentWin.setTimeout(function () {
        if (el.parentNode) el.parentNode.removeChild(el);
      }, 820);
    }
    if (parentWin.__ffStrikeOnKey) {
      parentWin.removeEventListener("keydown", parentWin.__ffStrikeOnKey, true);
    }
    parentWin.__ffStrikeOnKey = onStrikeKey;
    parentWin.addEventListener("keydown", onStrikeKey, true);
    if (parentWin.__ffStrikeBurst === undefined) {
      parentWin.__ffStrikeBurst = burst;
    } else if (burst && burst !== parentWin.__ffStrikeBurst) {
      parentWin.__ffStrikeBurst = burst;
      showStrikeBurst();
    }
  } catch (err) {
    console.error("Fedora Feud strikes helper failed", err);
  }
})();
</script>
"""

def render_timer_button(key: str, seconds: int) -> None:
    st.button(
        "Timer",
        icon=":material/timer:",
        key=key,
        on_click=open_countdown,
        args=(int(seconds),),
    )

_SALES_ASSISTANT_HTML = r"""
<style id="sa-css">
  #ff-sa-overlay {
    position: fixed; inset: 0; z-index: 20000;
    background: rgba(8, 16, 32, .55);
    display: flex; align-items: center; justify-content: center;
    font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
    color: #161616;
    color-scheme: light;
  }
  #ff-sa-overlay * { box-sizing: border-box; }
  .ff-sa-window {
    width: min(1120px, 94vw);
    height: min(740px, calc(100vh - 24px));
    background: #fff !important;
    color: #161616 !important;
    border-radius: 10px;
    box-shadow: 0 24px 80px rgba(0,0,0,.35);
    overflow: hidden;
    display: flex; flex-direction: column;
    position: relative;
  }
  .ff-sa-top {
    height: 48px; flex: 0 0 48px;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 14px 0 16px;
    background: #f7f7f8;
    border-bottom: 2px solid #0f62fe;
    color: #161616;
    font-size: 14px; font-weight: 500;
  }
  .ff-sa-top-left, .ff-sa-top-right { display: flex; align-items: center; gap: 8px; }
  .ff-sa-iconbtn {
    width: 28px; height: 28px; border: 0; background: transparent;
    color: #525252; cursor: pointer; border-radius: 6px;
    display: inline-flex; align-items: center; justify-content: center;
  }
  .ff-sa-iconbtn:hover { background: #e8e8e8; color: #161616; }
  .ff-sa-body { flex: 1; min-height: 0; display: flex; background: #fff; }
  .ff-sa-rail {
    width: 56px; flex: 0 0 56px;
    background: #f4f4f4;
    border-right: 1px solid #e0e0e0;
    display: flex; flex-direction: column; align-items: center;
    padding: 12px 0 10px;
  }
  .ff-sa-rail-top { display: flex; flex-direction: column; align-items: center; gap: 6px; flex: 1; }
  .ff-sa-rail-btn {
    width: 36px; height: 36px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    color: #6f6f6f;
  }
  .ff-sa-rail-btn.active { background: #e6e6e6; color: #161616; }
  .ff-sa-rail-btn.red { color: #da1e28; }
  .ff-sa-avatar {
    width: 28px; height: 28px; border-radius: 50%;
    background: #c6c6c6; color: #161616;
    font-size: 10px; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
  }
  .ff-sa-main {
    flex: 1; min-width: 0; min-height: 0;
    display: flex; flex-direction: column;
    position: relative;
    background: #fff;
  }
  .ff-sa-help {
    position: absolute; top: 16px; right: 22px;
    display: flex; align-items: center; gap: 6px;
    color: #6f6f6f; font-size: 14px;
  }
  .ff-sa-hero {
    flex: 1; min-height: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 28px 48px 10px;
    overflow-y: auto;
  }
  .ff-sa-hello {
    margin: 0 0 8px !important;
    padding: 0 !important;
    font-size: clamp(28px, 5vh, 42px) !important;
    font-weight: 600 !important;
    letter-spacing: -.03em;
    color: #161616 !important;
    text-align: center;
    line-height: 1.15 !important;
  }
  .ff-sa-sub {
    margin: 0 0 18px; max-width: 460px;
    font-size: 16px; line-height: 1.45; color: #6f6f6f; text-align: center;
  }
  .ff-sa-chips {
    width: min(720px, 100%);
    display: flex; flex-wrap: wrap; gap: 10px;
    margin-bottom: 20px;
  }
  .ff-sa-chip {
    background: #f4f4f4; border: 1px solid #ececec; border-radius: 18px;
    padding: 12px 16px; font-size: 14.5px; color: #161616;
  }
  .ff-sa-skills-head {
    width: min(720px, 100%);
    display: flex; justify-content: space-between; align-items: center;
    color: #6f6f6f; font-size: 14px; margin-bottom: 14px;
  }
  .ff-sa-see { display: inline-flex; align-items: center; gap: 6px; }
  .ff-sa-skills {
    width: min(720px, 100%);
    display: flex; flex-wrap: wrap; gap: 10px; justify-content: center;
  }
  .ff-sa-skill {
    display: inline-flex; align-items: center; gap: 8px;
    background: #fff; border: 1px solid #e0e0e0; border-radius: 999px;
    padding: 8px 14px; font-size: 13.5px; color: #161616;
  }
  .ff-sa-footer { padding: 8px 28px 18px; }
  .ff-sa-composer {
    border: 1px solid #e0e0e0; border-radius: 16px;
    min-height: 118px; padding: 16px 16px 12px;
    display: flex; flex-direction: column; gap: 18px;
    background: #fff;
  }
  .ff-sa-typed-wrap {
    min-height: 44px; font-size: 15.5px; line-height: 1.5; color: #161616;
    pointer-events: none; user-select: none;
  }
  .ff-sa-placeholder { color: #8d8d8d; }
  .ff-sa-caret {
    display: none; width: 1.5px; height: 1.05em;
    background: #161616; margin-left: 1px; vertical-align: -3px;
    animation: ffSaBlink 1s step-end infinite;
  }
  .ff-sa-caret.on { display: inline-block; }
  @keyframes ffSaBlink { 50% { opacity: 0; } }
  .ff-sa-tools { display: flex; align-items: center; gap: 8px; }
  .ff-sa-tools span {
    width: 28px; height: 28px; color: #6f6f6f;
    display: inline-flex; align-items: center; justify-content: center;
  }
  .ff-sa-send {
    margin-left: auto; width: 36px; height: 36px; border: 0; border-radius: 50%;
    background: #0f62fe; color: #fff;
    display: inline-flex; align-items: center; justify-content: center;
    pointer-events: none;
  }
  .ff-sa-disclaimer { margin: 8px 2px 0; font-size: 12px; color: #8d8d8d; }
  .ff-sa-feedback {
    position: absolute; right: 0; top: 46%;
    background: #161616; color: #fff; font-size: 12px; letter-spacing: .04em;
    padding: 10px 6px; border-radius: 6px 0 0 6px;
    writing-mode: vertical-rl; transform: rotate(180deg);
  }
  .ff-sa-chat {
    display: none;
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 36px 52px 40px;
  }
  .ff-sa-main.is-chat .ff-sa-hero,
  .ff-sa-main.is-chat .ff-sa-footer { display: none !important; }
  .ff-sa-main.is-chat .ff-sa-chat { display: block; }
  .ff-sa-user-bubble {
    max-width: 680px;
    margin: 8px auto 28px;
    background: #f4f4f4;
    border-radius: 18px;
    padding: 14px 20px;
    font-size: 15.5px;
    line-height: 1.45;
    color: #161616;
  }
  .ff-sa-thinking {
    display: none;
    align-items: center;
    gap: 8px;
    color: #6f6f6f;
    font-size: 14.5px;
    margin: 4px 0 18px;
  }
  .ff-sa-thinking.on { display: flex; }
  .ff-sa-thinking-icon { animation: ffSaPulse 1.1s ease-in-out infinite; }
  @keyframes ffSaPulse {
    0%, 100% { opacity: .4; }
    50% { opacity: 1; }
  }
  .ff-sa-thinking-caret { opacity: .7; font-size: 11px; }
  .ff-sa-answer {
    max-width: 760px;
    color: #161616 !important;
    font-size: 15.5px;
    line-height: 1.55;
  }
  .ff-sa-answer h1, .ff-sa-answer h2, .ff-sa-answer h3 {
    color: #161616 !important;
    font-weight: 600 !important;
    margin: 1.35em 0 .55em;
    line-height: 1.3 !important;
    font-size: 1.15rem !important;
  }
  .ff-sa-answer h2 { font-size: 1.22rem !important; }
  .ff-sa-answer p { margin: 0 0 .85em; }
  .ff-sa-answer ul { margin: 0 0 1em; padding-left: 1.25em; }
  .ff-sa-answer li { margin: .28em 0; }
  .ff-sa-answer li.nested { margin-left: 1.1em; }
  .ff-sa-answer strong { font-weight: 600; }
  .ff-sa-answer em { font-style: italic; }
  .ff-sa-answer a { color: #0f62fe; text-decoration: none; }
  .ff-sa-answer .ff-sa-green { color: #198038; font-weight: 600; }
  .ff-sa-answer hr { border: 0; border-top: 1px solid #e0e0e0; margin: 1.4em 0; }
</style>
<template id="sa-html">
  <div class="ff-sa-window" role="dialog" aria-label="Sales Assistant">
    <div class="ff-sa-top">
      <div class="ff-sa-top-left">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <rect x="1.5" y="1.5" width="13" height="13" rx="2.5" stroke="#161616" stroke-width="1.4"/>
          <path d="M8 5v6M5 8h6" stroke="#161616" stroke-width="1.4" stroke-linecap="round"/>
        </svg>
        Sales Assistant
      </div>
      <div class="ff-sa-top-right">
        <span class="ff-sa-iconbtn" aria-hidden="true">
          <svg width="15" height="15" viewBox="0 0 16 16" fill="none">
            <path d="M6 3H3.5A1.5 1.5 0 0 0 2 4.5v8A1.5 1.5 0 0 0 3.5 14h8a1.5 1.5 0 0 0 1.5-1.5V10" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            <path d="M9 2h5v5M14 2 8 8" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </span>
        <button type="button" class="ff-sa-iconbtn ff-sa-close" aria-label="Close">
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <path d="M2 2l10 10M12 2 2 12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
          </svg>
        </button>
      </div>
    </div>
    <div class="ff-sa-body">
      <aside class="ff-sa-rail">
        <div class="ff-sa-rail-top">
          <div class="ff-sa-rail-btn red">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="#da1e28"><path d="M2 8.2 9 2.5 16 8.2V16H11v-5H7v5H2V8.2z"/></svg>
          </div>
          <div class="ff-sa-rail-btn active">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
              <path d="M3 4.5A1.5 1.5 0 0 1 4.5 3h9A1.5 1.5 0 0 1 15 4.5v7A1.5 1.5 0 0 1 13.5 13H7l-3.5 2.5V4.5z" stroke="currentColor" stroke-width="1.4"/>
            </svg>
          </div>
          <div class="ff-sa-rail-btn">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
              <rect x="2.5" y="3" width="5" height="5" rx="1" stroke="currentColor" stroke-width="1.4"/>
              <rect x="10.5" y="3" width="5" height="5" rx="1" stroke="currentColor" stroke-width="1.4"/>
              <rect x="2.5" y="10.5" width="5" height="5" rx="1" stroke="currentColor" stroke-width="1.4"/>
              <rect x="10.5" y="10.5" width="5" height="5" rx="1" stroke="currentColor" stroke-width="1.4"/>
            </svg>
          </div>
          <div class="ff-sa-rail-btn">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
              <path d="M9 2.5l1.6 3.6 4 .4-3 2.8.9 3.9L9 11.4 5.5 13.2l.9-3.9-3-2.8 4-.4L9 2.5z" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="ff-sa-rail-btn">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
              <circle cx="8" cy="8" r="5.2" stroke="currentColor" stroke-width="1.4"/>
              <path d="m12 12 3.2 3.2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            </svg>
          </div>
        </div>
        <div class="ff-sa-avatar">FF</div>
      </aside>
      <section class="ff-sa-main">
        <div class="ff-sa-help">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <circle cx="8" cy="8" r="6.2" stroke="currentColor" stroke-width="1.3"/>
            <path d="M6.4 6.2a1.7 1.7 0 1 1 2.4 1.55c-.5.3-.8.7-.8 1.25V9.4" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
            <circle cx="8" cy="11.4" r=".7" fill="currentColor"/>
          </svg>
          Help
        </div>
        <div class="ff-sa-hero">
          <div class="ff-sa-hello">Hey Fedora Feud! 👋</div>
          <div class="ff-sa-sub">Sales Assistant is ready to help. What would you like to explore today?</div>
          <div class="ff-sa-chips">
            <div class="ff-sa-chip">How do I create a private offer?</div>
            <div class="ff-sa-chip">Help me prepare for my next meeting</div>
            <div class="ff-sa-chip">What's new in the latest sales play?</div>
          </div>
          <div class="ff-sa-skills-head">
            <span>Or try a skill from the library</span>
            <span class="ff-sa-see">
              <svg width="14" height="14" viewBox="0 0 16 16" fill="none">
                <rect x="2" y="2" width="5" height="5" rx="1" stroke="currentColor"/>
                <rect x="9" y="2" width="5" height="5" rx="1" stroke="currentColor"/>
                <rect x="2" y="9" width="5" height="5" rx="1" stroke="currentColor"/>
                <rect x="9" y="9" width="5" height="5" rx="1" stroke="currentColor"/>
              </svg>
              See all skills
            </span>
          </div>
          <div class="ff-sa-skills">
            <div class="ff-sa-skill"><span style="color:#0f62fe">📅</span> Meeting Prep</div>
            <div class="ff-sa-skill"><span style="color:#c43e1c">⚠️</span> Deal Risk</div>
            <div class="ff-sa-skill"><span style="color:#b28600">📄</span> Create Quote</div>
            <div class="ff-sa-skill"><span style="color:#0e7c7b">🔄</span> Renewal</div>
            <div class="ff-sa-skill"><span style="color:#4589ff">🗂️</span> Value Brief</div>
          </div>
        </div>
        <div class="ff-sa-chat" id="saChat">
          <div class="ff-sa-user-bubble" id="saUserBubble"></div>
          <div class="ff-sa-thinking" id="saThinking">
            <svg class="ff-sa-thinking-icon" width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
              <path d="M8 1.2 8.9 6.1 14 7.2 8.9 8.3 8 13.2 7.1 8.3 2 7.2 7.1 6.1z"/>
            </svg>
            Thinking...
            <span class="ff-sa-thinking-caret">⌃</span>
          </div>
          <div class="ff-sa-answer" id="saAnswer"></div>
        </div>
        <div class="ff-sa-footer">
          <div class="ff-sa-composer">
            <div class="ff-sa-typed-wrap">
              <span class="ff-sa-placeholder" id="saPlaceholder">Ask anything about your accounts, products, or plans ( / for skills and prompts, @ for accounts )</span>
              <span id="saTyped"></span><span class="ff-sa-caret" id="saCaret"></span>
            </div>
            <div class="ff-sa-tools">
              <span>
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                </svg>
              </span>
              <span>
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M8 2.2 9.5 6l4 .4-3 2.7.9 3.9L8 10.9 4.6 13l.9-3.9-3-2.7 4-.4L8 2.2z" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>
                </svg>
              </span>
              <div class="ff-sa-send" aria-hidden="true">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M4 12 12 4M6.5 4H12v5.5" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </div>
            </div>
          </div>
          <div class="ff-sa-disclaimer">AI can be wrong. Verify critical information before acting.</div>
        </div>
        <div class="ff-sa-feedback">Feedback</div>
      </section>
    </div>
  </div>
</template>
<script type="application/json" id="sa-prompt">__PROMPT_JSON__</script>
<script type="application/json" id="sa-answer">__ANSWER_JSON__</script>
<script type="application/json" id="sa-launch">__LAUNCH_JSON__</script>
<script>
(function () {
  try {
  const parentWin = window.parent;
  const doc = parentWin.document;
  const prompt = JSON.parse(document.getElementById("sa-prompt").textContent);
  const answerMd = JSON.parse(document.getElementById("sa-answer").textContent);
  const launch = JSON.parse(document.getElementById("sa-launch").textContent);
  const css = document.getElementById("sa-css").textContent;
  const html = document.getElementById("sa-html").innerHTML;

  parentWin.__ffSaPrompt = prompt;
  parentWin.__ffSaAnswer = answerMd;
  parentWin.__ffSaCss = css;
  parentWin.__ffSaHtml = html;
  parentWin.__ffSaTimers = parentWin.__ffSaTimers || [];

  function later(fn, ms) {
    const id = parentWin.setTimeout(function () {
      if (!doc.getElementById("ff-sa-overlay")) return;
      fn();
    }, ms);
    parentWin.__ffSaTimers.push(id);
    return id;
  }

  function clearSaTimers() {
    (parentWin.__ffSaTimers || []).forEach(function (id) { parentWin.clearTimeout(id); });
    parentWin.__ffSaTimers = [];
  }

  function ensureFont() {
    if (doc.getElementById("ff-sa-font")) return;
    const font = doc.createElement("link");
    font.id = "ff-sa-font";
    font.rel = "stylesheet";
    font.href = "https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap";
    doc.head.appendChild(font);
  }

  function closeOverlay() {
    clearSaTimers();
    const wrap = doc.getElementById("ff-sa-overlay");
    if (wrap) wrap.remove();
    const style = doc.getElementById("ff-sa-style");
    if (style) style.remove();
    doc.removeEventListener("keydown", onEscape, true);
  }

  function onEscape(evt) {
    if (evt.key === "Escape") closeOverlay();
  }

  function fmtInlineBits(text) {
    let t = String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
    t = t.replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    t = t.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    t = t.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    return t;
  }

  function inlineFmt(text) {
    const src = String(text);
    const re = /<green>([\s\S]*?)(<\/green>|$)/gi;
    let out = "";
    let last = 0;
    let m;
    while ((m = re.exec(src))) {
      out += fmtInlineBits(src.slice(last, m.index));
      out += '<span class="ff-sa-green">' + fmtInlineBits(m[1]) + "</span>";
      last = m.index + m[0].length;
    }
    out += fmtInlineBits(src.slice(last));
    return out;
  }

  function renderMarkdown(md) {
    const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
    let out = "";
    let inList = false;
    function closeList() {
      if (inList) { out += "</ul>"; inList = false; }
    }
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      if (/^\s*$/.test(line)) { closeList(); continue; }
      const heading = line.match(/^(#{1,3})\s+(.*)$/);
      if (heading) {
        closeList();
        const n = heading[1].length;
        out += "<h" + n + ">" + inlineFmt(heading[2]) + "</h" + n + ">";
        continue;
      }
      if (/^\s*---+\s*$/.test(line)) { closeList(); out += "<hr>"; continue; }
      const li = line.match(/^(\s*)[-*]\s+(.*)$/);
      if (li) {
        if (!inList) { out += "<ul>"; inList = true; }
        const nested = li[1].length >= 2 ? ' class="nested"' : "";
        out += "<li" + nested + ">" + inlineFmt(li[2]) + "</li>";
        continue;
      }
      closeList();
      out += "<p>" + inlineFmt(line) + "</p>";
    }
    closeList();
    return out;
  }

  function streamAnswer(wrap, md) {
    const el = wrap.querySelector("#saAnswer");
    const chat = wrap.querySelector("#saChat");
    if (!el || !md) return;
    const tokens = md.split(/(\s+)/);
    let n = 0;
    const step = function () {
      n += 3;
      if (n > tokens.length) n = tokens.length;
      el.innerHTML = renderMarkdown(tokens.slice(0, n).join(""));
      if (chat) chat.scrollTop = chat.scrollHeight;
      if (n < tokens.length) later(step, 24);
    };
    step();
  }

  function enterChat(wrap, question) {
    const main = wrap.querySelector(".ff-sa-main");
    const bubble = wrap.querySelector("#saUserBubble");
    const thinking = wrap.querySelector("#saThinking");
    if (bubble) bubble.textContent = question;
    if (main) main.classList.add("is-chat");
    if (thinking) thinking.classList.add("on");
    later(function () {
      if (thinking) thinking.classList.remove("on");
      streamAnswer(wrap, parentWin.__ffSaAnswer || "");
    }, 2000);
  }

  function startTypewriter(wrap, text) {
    const typed = wrap.querySelector("#saTyped");
    const placeholder = wrap.querySelector("#saPlaceholder");
    const caret = wrap.querySelector("#saCaret");
    if (!typed || !text) return;
    let i = 0;
    const tick = function () {
      if (placeholder) placeholder.style.display = "none";
      if (caret) caret.classList.add("on");
      typed.textContent = text.slice(0, i);
      i += 1;
      if (i <= text.length) {
        later(tick, 34);
      } else if (parentWin.__ffSaAnswer) {
        later(function () { enterChat(wrap, text); }, 400);
      }
    };
    later(tick, 650);
  }

  function openSalesAssistant(text) {
    const promptText = text || parentWin.__ffSaPrompt || "";
    closeOverlay();
    ensureFont();

    let style = doc.getElementById("ff-sa-style");
    if (!style) {
      style = doc.createElement("style");
      style.id = "ff-sa-style";
      doc.head.appendChild(style);
    }
    style.textContent = parentWin.__ffSaCss || css;

    const wrap = doc.createElement("div");
    wrap.id = "ff-sa-overlay";
    wrap.innerHTML = parentWin.__ffSaHtml || html;
    doc.body.appendChild(wrap);

    doc.addEventListener("keydown", onEscape, true);
    wrap.addEventListener("click", function (evt) {
      if (evt.target === wrap) closeOverlay();
    });
    const closeBtn = wrap.querySelector(".ff-sa-close");
    if (closeBtn) closeBtn.addEventListener("click", closeOverlay);

    startTypewriter(wrap, promptText);
  }

  parentWin.__ffOpenSalesAssistant = openSalesAssistant;
  parentWin.__ffCloseSalesAssistant = closeOverlay;

  if (parentWin.__ffSaLastLaunch === undefined) {
    parentWin.__ffSaLastLaunch = launch;
  } else if (launch !== parentWin.__ffSaLastLaunch) {
    parentWin.__ffSaLastLaunch = launch;
    if (launch) openSalesAssistant(prompt);
  }
  } catch (err) {
    console.error("Fedora Feud Sales Assistant failed to mount", err);
  }
})();
</script>
"""

_TIMER_HTML = r"""
<style id="ff-timer-css">
  #ff-timer-overlay {
    position: fixed; inset: 0; z-index: 19900;
    background: rgba(1, 16, 36, .74);
    backdrop-filter: blur(12px);
    display: flex; align-items: center; justify-content: center;
    font-family: Poppins, "Segoe UI", sans-serif;
    color: rgba(255,255,255,0.94);
  }
  #ff-timer-overlay:focus { outline: none; }
  #ff-timer-overlay * { box-sizing: border-box; }
  .ff-timer-modal {
    position: relative;
    width: min(560px, 94vw);
    padding: 1.55rem 1.4rem 1.45rem;
    border-radius: 24px;
    border: 1px solid rgba(247, 182, 18, 0.38);
    background: linear-gradient(180deg, rgba(255,255,255,0.11), rgba(1,24,51,0.55));
    box-shadow: 0 24px 70px rgba(0,0,0,.5);
    text-align: center;
  }
  .ff-timer-close {
    position: absolute; top: 14px; right: 14px;
    width: 42px; height: 42px; border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.22);
    background: rgba(255,255,255,0.08);
    color: rgba(255,255,255,0.92);
    cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
  }
  .ff-timer-close:hover {
    background: rgba(255,255,255,0.16);
    border-color: rgba(255,255,255,0.4);
  }
  .ff-timer-kicker {
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    font-size: 0.82rem;
    color: rgb(247, 182, 18);
    margin-bottom: 0.35rem;
  }
  .ff-timer-ring {
    margin: 0.35rem auto 1rem;
    width: min(420px, 78vw);
    aspect-ratio: 1;
    max-height: min(420px, 58vh);
    border-radius: 50%;
    border: 3px solid rgba(247, 182, 18, 0.5);
    box-shadow: 0 0 0 12px rgba(247, 182, 18, 0.08), 0 18px 44px rgba(0,0,0,.32);
    background: radial-gradient(circle at 50% 38%, rgba(255,255,255,0.10), rgba(1,24,51,0.42));
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    transition: border-color .2s ease, box-shadow .2s ease;
  }
  .ff-timer-ring.zero {
    border-color: rgba(255, 80, 95, 0.9);
    box-shadow: 0 0 0 12px rgba(255, 80, 95, 0.12), 0 18px 44px rgba(0,0,0,.32);
  }
  .ff-timer-time {
    font-weight: 800;
    font-size: clamp(4.6rem, 14vw, 7.4rem);
    line-height: 0.95;
    letter-spacing: 0.03em;
    font-variant-numeric: tabular-nums lining-nums;
    color: #fff;
    text-shadow: 0 6px 28px rgba(0,0,0,.45);
    user-select: none;
  }
  .ff-timer-time .colon {
    color: rgb(247, 182, 18);
    margin: 0 0.02em;
  }
  .ff-timer-time.zero {
    color: #ff4d5d;
    animation: ffTimerPulse 0.9s ease-in-out infinite;
  }
  .ff-timer-time.zero .colon { color: #ff4d5d; }
  @keyframes ffTimerPulse {
    0%, 100% { opacity: 1; filter: drop-shadow(0 0 8px rgba(255,77,93,.35)); }
    50% { opacity: 0.84; filter: drop-shadow(0 0 20px rgba(255,77,93,.8)); }
  }
  .ff-timer-status {
    margin-top: 0.55rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-size: 0.92rem;
    opacity: 0.78;
  }
  .ff-timer-status.zero { color: #ff4d5d; opacity: 1; }
  .ff-timer-hints {
    display: flex; flex-wrap: wrap; justify-content: center; gap: 8px;
  }
  .ff-timer-chip {
    display: inline-flex; align-items: center; gap: 6px;
    border-radius: 999px;
    padding: 7px 12px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    font-weight: 700;
    font-size: 0.88rem;
    color: rgba(255,255,255,0.9);
  }
  .ff-timer-chip .k {
    font-weight: 800;
    color: rgb(247, 182, 18);
    margin-right: 2px;
  }
</style>
<template id="ff-timer-html">
  <div class="ff-timer-modal" role="dialog" aria-label="Countdown timer" aria-modal="true">
    <button type="button" class="ff-timer-close" id="ffTimerClose" aria-label="Close">
      <svg width="16" height="16" viewBox="0 0 14 14" fill="none" aria-hidden="true">
        <path d="M2 2l10 10M12 2 2 12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
      </svg>
    </button>
    <div class="ff-timer-kicker">Countdown</div>
    <div class="ff-timer-ring" id="ffTimerRing">
      <div class="ff-timer-time" id="ffTimerTime"></div>
      <div class="ff-timer-status" id="ffTimerStatus">Ready</div>
    </div>
    <div class="ff-timer-hints">
      <span class="ff-timer-chip"><span class="k">↑</span> +10s</span>
      <span class="ff-timer-chip"><span class="k">↓</span> −10s</span>
      <span class="ff-timer-chip"><span class="k">Space</span> start</span>
    </div>
  </div>
</template>
<script type="application/json" id="ff-timer-seconds">__SECONDS_JSON__</script>
<script type="application/json" id="ff-timer-launch">__LAUNCH_JSON__</script>
<script>
(function () {
  try {
  const parentWin = window.top || window.parent;
  const doc = parentWin.document;
  const seconds = JSON.parse(document.getElementById("ff-timer-seconds").textContent);
  const launch = JSON.parse(document.getElementById("ff-timer-launch").textContent);
  parentWin.__ffTimerCss = document.getElementById("ff-timer-css").textContent;
  parentWin.__ffTimerHtml = document.getElementById("ff-timer-html").innerHTML;

  const MAX = 99 * 60 + 59;
  const state = parentWin.__ffTimerState || { remaining: 0, running: false, endTime: 0, tickId: null };
  parentWin.__ffTimerState = state;

  function currentRemaining() {
    if (state.running && state.endTime) {
      return Math.max(0, (state.endTime - Date.now()) / 1000);
    }
    return Math.max(0, state.remaining);
  }

  function formatParts(sec) {
    const total = Math.max(0, Math.ceil(sec - 1e-9));
    const m = Math.floor(total / 60);
    const s = total % 60;
    return { m: String(m), s: String(s).padStart(2, "0"), total: total };
  }

  function render() {
    const wrap = doc.getElementById("ff-timer-overlay");
    if (!wrap) return;
    const timeEl = wrap.querySelector("#ffTimerTime");
    const statusEl = wrap.querySelector("#ffTimerStatus");
    const ring = wrap.querySelector("#ffTimerRing");
    const parts = formatParts(currentRemaining());
    const zero = parts.total <= 0;
    if (timeEl) {
      timeEl.classList.toggle("zero", zero);
      timeEl.innerHTML = '<span class="m">' + parts.m + '</span><span class="colon">:</span><span class="s">' + parts.s + "</span>";
    }
    if (ring) ring.classList.toggle("zero", zero);
    if (statusEl) {
      statusEl.classList.toggle("zero", zero);
      if (zero) statusEl.textContent = "Time's up";
      else if (state.running) statusEl.textContent = "Counting down";
      else statusEl.textContent = "Ready";
    }
  }

  function clearTick() {
    if (state.tickId) {
      parentWin.clearTimeout(state.tickId);
      state.tickId = null;
    }
  }

  function tick() {
    if (currentRemaining() <= 0) {
      state.remaining = 0;
      state.running = false;
      state.endTime = 0;
      clearTick();
      render();
      return;
    }
    render();
    state.tickId = parentWin.setTimeout(tick, 150);
  }

  function adjust(delta) {
    let cur = currentRemaining();
    cur = Math.max(0, Math.min(MAX, cur + delta));
    state.remaining = cur;
    if (state.running) {
      if (cur <= 0) {
        state.running = false;
        state.endTime = 0;
        clearTick();
      } else {
        state.endTime = Date.now() + cur * 1000;
      }
    }
    render();
  }

  function toggleRun() {
    const cur = currentRemaining();
    if (cur <= 0) return;
    if (state.running) {
      state.remaining = cur;
      state.running = false;
      state.endTime = 0;
      clearTick();
      render();
      return;
    }
    state.running = true;
    state.endTime = Date.now() + cur * 1000;
    tick();
  }

  function onTimerKey(evt) {
    if (!doc.getElementById("ff-timer-overlay")) return;
    if (doc.getElementById("ff-sa-overlay")) return;
    const key = evt.key;
    const code = evt.code;
    const up = key === "ArrowUp" || code === "ArrowUp";
    const down = key === "ArrowDown" || code === "ArrowDown";
    const space = key === " " || key === "Spacebar" || code === "Space";
    const esc = key === "Escape" || code === "Escape";
    if (!up && !down && !space && !esc) return;
    evt.preventDefault();
    if (typeof evt.stopPropagation === "function") evt.stopPropagation();
    if (typeof evt.stopImmediatePropagation === "function") evt.stopImmediatePropagation();
    if (esc) { closeTimer(); return; }
    if (up) { adjust(10); return; }
    if (down) { adjust(-10); return; }
    if (evt.repeat) return;
    toggleRun();
  }

  function unbindKeys() {
    if (parentWin.__ffTimerOnKey) {
      parentWin.removeEventListener("keydown", parentWin.__ffTimerOnKey, true);
      parentWin.__ffTimerOnKey = null;
    }
  }

  function bindKeys() {
    unbindKeys();
    parentWin.__ffTimerOnKey = onTimerKey;
    parentWin.addEventListener("keydown", onTimerKey, true);
  }

  function closeTimer() {
    clearTick();
    state.running = false;
    state.endTime = 0;
    unbindKeys();
    const wrap = doc.getElementById("ff-timer-overlay");
    if (wrap) wrap.remove();
    const style = doc.getElementById("ff-timer-style");
    if (style) style.remove();
  }

  function openTimer(startSeconds) {
    closeTimer();
    let style = doc.getElementById("ff-timer-style");
    if (!style) {
      style = doc.createElement("style");
      style.id = "ff-timer-style";
      doc.head.appendChild(style);
    }
    style.textContent = parentWin.__ffTimerCss || "";

    const wrap = doc.createElement("div");
    wrap.id = "ff-timer-overlay";
    wrap.tabIndex = -1;
    wrap.innerHTML = parentWin.__ffTimerHtml || "";
    doc.body.appendChild(wrap);

    state.remaining = Math.max(0, Math.min(MAX, Number(startSeconds) || 0));
    state.running = false;
    state.endTime = 0;
    render();

    const closeBtn = wrap.querySelector("#ffTimerClose");
    if (closeBtn) closeBtn.addEventListener("click", closeTimer);
    bindKeys();
    if (doc.activeElement && doc.activeElement.blur) doc.activeElement.blur();
    wrap.focus();
  }

  parentWin.__ffOpenTimer = openTimer;
  parentWin.__ffCloseTimer = closeTimer;
  if (doc.getElementById("ff-timer-overlay")) bindKeys();

  if (parentWin.__ffTimerLastLaunch === undefined) {
    parentWin.__ffTimerLastLaunch = launch;
  } else if (launch !== parentWin.__ffTimerLastLaunch) {
    parentWin.__ffTimerLastLaunch = launch;
    if (launch) openTimer(seconds);
  }
  } catch (err) {
    console.error("Fedora Feud timer failed to mount", err);
  }
})();
</script>
"""

def current_round() -> Round:
    n = len(ROUNDS)
    idx = int(st.session_state.get("round_index", 0) or 0)
    if n and not 0 <= idx < n:
        idx = 0
        st.session_state.round_index = 0
        st.session_state.q_in_round = 0
    return ROUNDS[idx]

def round_questions() -> List[Question]:
    return current_round().get("questions", [])

def current_question() -> Question:
    qs = round_questions()
    idx = int(st.session_state.get("q_in_round", 0) or 0)
    if qs and not 0 <= idx < len(qs):
        idx = 0
        st.session_state.q_in_round = 0
    return qs[idx]

QKey = Tuple[int, int]

def ensure_state_for_current_question() -> QKey:
    rid: QKey = (st.session_state.round_index, st.session_state.q_in_round)
    q = current_question()
    n_answers = clamp(len(q.get("answers", [])), 1, 15)

    if rid not in st.session_state.revealed_map:
        st.session_state.revealed_map[rid] = [False] * n_answers
    else:
        cur = st.session_state.revealed_map[rid]
        if len(cur) != n_answers:
            st.session_state.revealed_map[rid] = (cur + [False] * n_answers)[:n_answers]

    if rid not in st.session_state.award_map:
        st.session_state.award_map[rid] = [None] * n_answers
    else:
        cur2 = st.session_state.award_map[rid]
        if len(cur2) != n_answers:
            st.session_state.award_map[rid] = (cur2 + [None] * n_answers)[:n_answers]

    return rid

def start_game():
    st.session_state.rh_score = 0
    st.session_state.sa_score = 0
    st.session_state.round_index = 0
    st.session_state.q_in_round = 0
    st.session_state.played_rounds = []
    st.session_state.revealed_map = {}
    st.session_state.award_map = {}
    st.session_state.just_revealed = {}
    st.session_state.undo = None
    st.session_state.strikes = [False, False, False]
    st.session_state.strikes_rid = None
    st.session_state.just_strike = None
    st.session_state.strike_burst = 0
    st.session_state.confirm_end = False
    st.session_state.finished = False
    st.session_state.started = True
    st.session_state.screen = "round_menu"

def play_round(idx: int):
    st.session_state.round_index = int(idx)
    st.session_state.q_in_round = 0
    st.session_state.screen = "question"

def end_game():
    st.session_state.confirm_end = False
    st.session_state.finished = True
    st.session_state.screen = "final"

def request_end_game():
    st.session_state.confirm_end = True

def cancel_end_game():
    st.session_state.confirm_end = False

def finish_current_round():
    played = list(st.session_state.get("played_rounds") or [])
    idx = int(st.session_state.round_index)
    if idx not in played:
        played.append(idx)
    st.session_state.played_rounds = played
    st.session_state.screen = "round_menu"

def go_prev():
    if st.session_state.screen != "question":
        return
    if st.session_state.q_in_round > 0:
        st.session_state.q_in_round -= 1

def go_next():
    if st.session_state.screen != "question":
        return

    if st.session_state.q_in_round < len(round_questions()) - 1:
        st.session_state.q_in_round += 1
        return

    finish_current_round()

def go_home():
    for k, v in defaults.items():
        st.session_state[k] = v

if st.session_state.get("_questions_fp") != QUESTIONS_FP:
    if st.session_state.get("started") or st.session_state.get("finished"):
        go_home()
    st.session_state["_questions_fp"] = QUESTIONS_FP

def snapshot_for_undo(rid: QKey) -> None:
    st.session_state.undo = {
        "rid": rid,
        "rh_score": int(st.session_state.rh_score or 0),
        "sa_score": int(st.session_state.sa_score or 0),
        "revealed": list(st.session_state.revealed_map[rid]),
        "awarded": list(st.session_state.award_map[rid]),
    }

def undo_last() -> None:
    u = st.session_state.get("undo")
    if not u:
        return
    rid = tuple(u["rid"])
    st.session_state.rh_score = int(u["rh_score"])
    st.session_state.sa_score = int(u["sa_score"])
    st.session_state.revealed_map[rid] = list(u["revealed"])
    st.session_state.award_map[rid] = list(u["awarded"])
    st.session_state.just_revealed = {}
    st.session_state.undo = None

def reveal_answer(ans_idx: int):
    rid = ensure_state_for_current_question()
    if st.session_state.revealed_map[rid][ans_idx]:
        return
    snapshot_for_undo(rid)
    ans = current_question()["answers"][ans_idx]
    pts = int(ans.get("points", 0))
    if bool(ans.get("ai")):
        mode = "split"
        st.session_state.rh_score += pts
        st.session_state.sa_score += pts
    else:
        mode = "hatters"
        st.session_state.rh_score += pts
    st.session_state.revealed_map[rid][ans_idx] = True
    st.session_state.award_map[rid][ans_idx] = mode
    st.session_state.just_revealed = {"rid": rid, "idxs": [ans_idx]}

def reveal_remaining():
    rid = ensure_state_for_current_question()
    if all(st.session_state.revealed_map[rid]):
        return
    snapshot_for_undo(rid)
    newly: List[int] = []
    for i, ans in enumerate(current_question()["answers"]):
        if st.session_state.revealed_map[rid][i]:
            continue
        if bool(ans.get("ai")):
            st.session_state.sa_score += int(ans.get("points", 0))
            st.session_state.award_map[rid][i] = "ai"
        else:
            st.session_state.award_map[rid][i] = "plain"
        st.session_state.revealed_map[rid][i] = True
        newly.append(i)
    if newly:
        st.session_state.just_revealed = {"rid": rid, "idxs": newly}

# ---------------------------
# Home
# ---------------------------
if not st.session_state.started and not st.session_state.finished:
    c1, c2, c3 = st.columns([1,2,1])
    with c2:
        if HAS_LOGO:
            with open("fedora_feud.png","rb") as fh:
                b64 = base64.b64encode(fh.read()).decode()
            st.markdown(
                f"<div style='display:flex;justify-content:center;'><img src='data:image/png;base64,{b64}' style='width:80%;height:auto;'></div>",
                unsafe_allow_html=True
            )
        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
        st.button("Let's begin", use_container_width=True, on_click=start_game)
    st.stop()

# ---------------------------
# Final results
# ---------------------------
if st.session_state.screen == "results_wait":
    st.session_state.screen = "final"

if st.session_state.screen == "final":
    st.markdown(
        """
        <div class="ff-center" style="padding:1.6rem 0 0.2rem;">
            <h1 class="ff-title" style="font-size:2.8rem; margin:0;">Final score</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(results_fill_html(), unsafe_allow_html=True)
    st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.button("Play again", on_click=go_home, use_container_width=True)
    st.stop()


# ---------------------------
# Round menu screen
# ---------------------------
if st.session_state.screen == "round_intro":
    st.session_state.screen = "round_menu"

if st.session_state.started and st.session_state.screen == "round_menu":
    played = set(st.session_state.get("played_rounds") or [])

    st.markdown("<div style='height:1.15rem'></div>", unsafe_allow_html=True)
    hdr_l, hdr_c, hdr_r = st.columns([1, 6, 1], vertical_alignment="center")
    with hdr_l:
        st.markdown("<div class='ff-timer-slot'></div>", unsafe_allow_html=True)
    with hdr_c:
        st.markdown(
            """
            <div class="ff-center">
                <h1 class="ff-title" style="font-size:2.6rem; margin:0;">Choose a round</h1>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hdr_r:
        render_timer_button("open_timer_menu", TIMER_ROUND_SECONDS)
    mount_timer_helper(
        int(st.session_state.get("timer_seconds") or TIMER_ROUND_SECONDS),
        int(st.session_state.get("timer_launch") or 0),
    )
    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    st.markdown(standings_html(), unsafe_allow_html=True)

    if st.session_state.get("confirm_end"):
        st.markdown(
            """
            <div class="ff-center" style="padding:1.6rem 0 1.1rem;">
                <div class="ff-card" style="max-width:28rem; margin:0 auto; padding:1.35rem 1.4rem 1.2rem;">
                    <h1 class="ff-title" style="font-size:2rem; margin:0;">End this game?</h1>
                    <p style="opacity:.78; margin:.7rem auto 0;">
                        You'll go to the final standings and won't be able to play more rounds.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _sp_l, cancel_col, ok_col, _sp_r = st.columns([1.4, 1.1, 1.1, 1.4])
        with cancel_col:
            st.button("Cancel", use_container_width=True, key="cancel_end_game", on_click=cancel_end_game)
        with ok_col:
            st.button("Yes, finish", use_container_width=True, key="confirm_end_game", on_click=end_game)
        st.stop()

    def render_end_card():
        st.markdown(
            """
            <div class="ff-round-card ff-end ff-clickable">
                <div class="ff-round-title">End game</div>
                <div class="ff-round-desc">Wrap up and see the final standings.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "End game",
            key="end_game_btn",
            use_container_width=True,
            on_click=request_end_game,
        )

    def render_round_card(idx: int):
        rnd = ROUNDS[idx]
        title = html.escape(str(rnd.get("title", f"Round {idx + 1}")))
        desc = html.escape(str(rnd.get("description") or "Play this round."))
        done = idx in played
        extra = " ff-played" if done else " ff-clickable"
        tick = "<span class='ff-tick'>✓</span>" if done else ""
        badge = "<div class='ff-played-badge'>Played</div>" if done else ""
        st.markdown(
            f"""
            <div class="ff-round-card{extra}">
                <div class="ff-round-title">{tick}{title}</div>
                <div class="ff-round-desc">{desc}</div>
                {badge}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not done:
            st.button(
                f"Play {rnd.get('title', 'round')}",
                key=f"play_round_{idx}",
                use_container_width=True,
                on_click=play_round,
                args=(idx,),
            )

    cards: List[Any] = list(range(len(ROUNDS))) + ["end"]
    for row_start in range(0, len(cards), 3):
        cols = st.columns(3)
        for col, item in zip(cols, cards[row_start:row_start + 3]):
            with col:
                if item == "end":
                    render_end_card()
                else:
                    render_round_card(int(item))
        st.write("")

    st.stop()

# ---------------------------
# Question screen
# ---------------------------
if st.session_state.screen != "question":
    st.stop()

q = current_question()
rid = ensure_state_for_current_question()
revealed = st.session_state.revealed_map[rid]
awarded = st.session_state.award_map[rid]
just = st.session_state.get("just_revealed") or {}
just_idxs = just.get("idxs") if just.get("rid") == rid else []

head_left, timer_col = st.columns([12, 0.9], vertical_alignment="top")
with head_left:
    st.markdown(f"### ❓ {q['prompt']}")
    rtitle = current_round().get("title", f"Round {st.session_state.round_index + 1}")
    st.caption(f"{rtitle} - Q {st.session_state.q_in_round + 1} / {len(round_questions())}")
with timer_col:
    render_timer_button("open_timer_q", TIMER_QUESTION_SECONDS)
mount_timer_helper(
    int(st.session_state.get("timer_seconds") or TIMER_QUESTION_SECONDS),
    int(st.session_state.get("timer_launch") or 0),
)

st.divider()

hidden_left = any(not x for x in revealed)
with st.container(key="ff_q_toolbar"):
    sa_col, strike_col, rev_col = st.columns([1, 1, 1], vertical_alignment="center")
    with sa_col:
        if has_sales_assistance(q):
            st.button(
                "Sales Assistant ↗",
                icon=":material/add_box:",
                type="primary",
                key=f"sales_assist_{rid[0]}_{rid[1]}",
                on_click=launch_sales_assistant,
            )
    with strike_col:
        render_strikes(rid)
    with rev_col:
        if hidden_left:
            st.button("Reveal remaining", key=f"reveal_rest_{rid[0]}_{rid[1]}", on_click=reveal_remaining)

mount_strike_helper(int(st.session_state.get("strike_burst") or 0))

if has_sales_assistance(q):
    mount_sales_assistant_helper(
        q["prompt"],
        load_sales_assistance_markdown(q.get("sales_assistance")),
        launch=int(st.session_state.get("sa_launch") or 0),
    )

for i, a in enumerate(q["answers"]):
    wrap = st.columns(1)[0]
    with wrap:
        if revealed[i]:
            st.markdown(
                answer_card_html(a, i, True, awarded[i], i in (just_idxs or [])),
                unsafe_allow_html=True,
            )
        else:
            st.markdown(answer_card_html(a, i, False, None, False), unsafe_allow_html=True)
            st.button(
                f"Reveal answer {i + 1}",
                key=f"reveal_ans_{rid[0]}_{rid[1]}_{i}",
                use_container_width=True,
                on_click=reveal_answer,
                args=(i,),
            )

st.divider()
st.markdown(standings_html("ff-vs-compact"), unsafe_allow_html=True)
st.divider()

nav1, nav_mid, nav3 = st.columns([1, 2, 1])
with nav1:
    if st.session_state.q_in_round > 0:
        st.button("⬅️ Previous", use_container_width=True, on_click=go_prev)
with nav_mid:
    undo = st.session_state.get("undo")
    can_undo = bool(undo) and tuple(undo.get("rid") or ()) == rid
    if can_undo:
        _sp_l, undo_col, _sp_r = st.columns([1, 2, 1])
        with undo_col:
            st.button("Undo last", use_container_width=True, on_click=undo_last, key=f"undo_last_{rid[0]}_{rid[1]}")
with nav3:
    last_q = st.session_state.q_in_round >= len(round_questions()) - 1
    next_label = "Finish round ➡️" if last_q else "Next ➡️"
    st.button(next_label, use_container_width=True, on_click=go_next)