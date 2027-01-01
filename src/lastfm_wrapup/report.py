import calendar
import html
import math
from datetime import date, datetime, timedelta, timezone

from .artwork import album_art_url

CSS = """
:root {
  --bg: #0d0d0d; --card: #181818; --border: #2a2a2a;
  --text: #f2f2f2; --muted: #9a9a9a; --accent: #d51007;
  --g1: #d51007; --g2: #ff7a18; --g3: #ff2d78; --g4: #7a5cff;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  font-family: 'Barlow', -apple-system, 'Segoe UI', Roboto, sans-serif;
  line-height: 1.5; overflow-x: hidden;
  font-variant-numeric: tabular-nums;
}
body::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background:
    radial-gradient(ellipse at 50% -10%, rgba(213, 16, 7, .10), transparent 55%),
    radial-gradient(ellipse at 50% 110%, rgba(122, 92, 255, .08), transparent 60%);
}
body::after {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  opacity: .05;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E");
}
#progress {
  position: fixed; top: 0; left: 0; height: 3px; width: 0; z-index: 99;
  background: linear-gradient(90deg, var(--g1), var(--g2), var(--g3), var(--g4));
}
.wrap { max-width: 1120px; margin: 0 auto; padding: 48px 20px 64px; position: relative; z-index: 1; }
.hero { position: relative; overflow: hidden; text-align: center; padding: 40px 0 44px; }
.hero-inner { position: relative; z-index: 1; }
.blob {
  position: absolute; border-radius: 50%; filter: blur(90px);
  opacity: .32; z-index: 0; animation: float 14s ease-in-out infinite;
}
.blob.b1 { background: var(--g1); width: 420px; height: 420px; top: -140px; left: -100px; }
.blob.b2 { background: var(--g4); width: 360px; height: 360px; bottom: -160px; right: -80px; animation-delay: -7s; }
@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(20px, 30px) scale(1.1); }
}
.kicker {
  color: var(--accent); text-transform: uppercase; letter-spacing: .2em;
  font-size: .8rem; font-weight: 700; margin: 0 0 6px;
}
h1 {
  font-size: 3.2rem; margin: .2em 0 .1em; text-transform: uppercase;
  letter-spacing: -.02em; line-height: 1.05;
}
.gradient-text {
  background: linear-gradient(90deg, var(--g2), var(--g3), var(--g4));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.big {
  font-size: 5.2rem; font-weight: 700; margin: 0; line-height: 1.1;
  background: linear-gradient(90deg, var(--g1), var(--g2), var(--g3));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero .muted { font-size: 1.05rem; }
.muted { color: var(--muted); }
.eq { display: flex; gap: 5px; justify-content: center; align-items: flex-end; height: 36px; margin-top: 22px; }
.eq span {
  width: 6px; height: 100%; border-radius: 3px; transform-origin: bottom;
  background: linear-gradient(180deg, var(--g2), var(--g1));
  animation: eq 1.2s ease-in-out infinite;
}
.eq span:nth-child(2) { animation-delay: .2s; }
.eq span:nth-child(3) { animation-delay: .4s; }
.eq span:nth-child(4) { animation-delay: .1s; }
.eq span:nth-child(5) { animation-delay: .3s; }
@keyframes eq { 0%, 100% { transform: scaleY(.25); } 50% { transform: scaleY(1); } }
.card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 24px; margin: 16px 0;
  box-shadow: 0 12px 32px rgba(0, 0, 0, .30);
  transition: transform .3s ease, box-shadow .3s ease;
}
.kpi, .fact { box-shadow: 0 8px 24px rgba(0, 0, 0, .25); }
.card:hover { box-shadow: 0 14px 44px rgba(213, 16, 7, .14); }
.card.reveal.visible:hover { transform: translateY(-4px); }
.card h2 { margin: 0 0 16px; font-size: 1.4rem; text-transform: uppercase; letter-spacing: .01em; }
.row {
  margin: 14px 0; transition: opacity .5s ease, transform .5s ease;
  transition-delay: var(--d, 0ms);
}
.row .label { display: flex; justify-content: space-between; gap: 12px; font-size: .95rem; }
.row .name { display: flex; align-items: center; min-width: 0; }
.row .text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.row .label { align-items: center; }
.row .text.two-line { overflow: visible; white-space: normal; }
.row .text .line1, .row .text .line2 {
  display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.row .text .line2 { color: var(--muted); font-size: .8rem; margin-top: 3px; }
.art-wrap {
  position: relative; display: inline-block; width: 36px; height: 36px;
  flex: none; margin-right: 10px; background: #242424; overflow: hidden;
  vertical-align: middle;
}
.art-wrap.round { border-radius: 50%; }
.art-wrap.square { border-radius: 8px; }
.art-ph {
  position: absolute; inset: 0; display: flex; align-items: center;
  justify-content: center; color: var(--muted); font-weight: 700;
  background: linear-gradient(135deg, #2c2c2c, #1a1a1a);
}
.art { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.row .rank { color: var(--accent); font-weight: 700; margin-right: 10px; }
.row .by { color: var(--muted); }
.row .count { color: var(--muted); white-space: nowrap; }
.track { height: 8px; background: #242424; border-radius: 4px; margin-top: 6px; overflow: hidden; }
.fill {
  height: 100%; width: var(--w); border-radius: 4px;
  background: linear-gradient(90deg, var(--g1), var(--g2));
  transition: width .9s cubic-bezier(.22, 1, .36, 1);
  transition-delay: var(--d, 0ms);
}
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; }
.grid .card { margin: 0; }
.stat h3 {
  margin: 0 0 8px; font-size: .78rem; text-transform: uppercase;
  letter-spacing: .12em; color: var(--muted);
}
.stat-value { font-size: 1.5rem; font-weight: 700; margin: 0; line-height: 1.2; overflow-wrap: anywhere; }
.highlights { margin: 16px 0; }
.stat .muted { font-size: .85rem; margin: 6px 0 0; }
svg { width: 100%; height: auto; display: block; }
svg text { fill: var(--muted); font-size: 11px; font-family: inherit; }
svg text.val { fill: var(--text); font-size: 11px; }
.month-track { fill: #1a1a1a; }
.month-bar {
  fill: url(#monthGradient); transform-box: fill-box; transform-origin: left;
  transition: transform .9s cubic-bezier(.22, 1, .36, 1);
  transition-delay: var(--d, 0ms);
}
.month-label { fill: #b5b5b5; font-size: 14px; }
.month-value { fill: var(--text); font-size: 14px; }
@media (max-width: 560px) {
  .month-label, .month-value { font-size: 20px; }
}
.js .reveal {
  opacity: 0; transform: translateY(26px);
  transition: opacity .7s ease, transform .7s ease;
  transition-delay: var(--d, 0ms);
}
.js .reveal.visible { opacity: 1; transform: none; }
.js .reveal:not(.visible) .row { opacity: 0; transform: translateY(14px); }
.js .reveal:not(.visible) .fill { width: 0; }
.js .reveal:not(.visible) .month-bar { transform: scaleX(0); }
footer { text-align: center; color: var(--muted); font-size: .8rem; margin-top: 40px; }
a { color: var(--accent); }
::selection { background: rgba(213, 16, 7, .85); color: #fff; }
a:focus-visible, button:focus-visible { outline: 2px solid var(--g2); outline-offset: 3px; }
.dash { display: grid; grid-template-columns: repeat(12, 1fr); gap: 16px; margin: 16px 0; }
.dash .card { margin: 0; }
.dash .card h2 { font-size: 1.05rem; }
.span-5 { grid-column: span 5; }
.span-6 { grid-column: span 6; }
.span-7 { grid-column: span 7; }
.span-12 { grid-column: span 12; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; margin: 16px 0; }
.kpi {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 16px; text-align: center;
}
.kpi-value { font-size: 1.7rem; font-weight: 700; margin: 0; }
.kpi-label {
  margin: 4px 0 0; font-size: .72rem; text-transform: uppercase;
  letter-spacing: .12em; color: var(--muted);
}
@media (max-width: 800px) {
  .span-5, .span-6, .span-7 { grid-column: span 12; }
}
.rows-2col { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 28px; }
@media (max-width: 800px) {
  .rows-2col { grid-template-columns: minmax(0, 1fr); }
}
.artist-showcase {
  display: grid; grid-template-columns: minmax(220px, .85fr) minmax(0, 2fr);
  gap: 16px; align-items: stretch;
}
.artist-showcase.single { grid-template-columns: 1fr; }
.artist-spotlight {
  position: relative; overflow: hidden; min-height: 280px; padding: 26px 18px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; border: 1px solid rgba(255, 122, 24, .38); border-radius: 14px;
  background:
    radial-gradient(circle at 50% 22%, rgba(213, 16, 7, .30), transparent 56%),
    linear-gradient(145deg, #251313, #141414 72%);
  transition: opacity .5s ease, transform .5s ease;
  transition-delay: var(--d, 0ms);
}
.artist-spotlight .art-wrap {
  width: 136px; height: 136px; margin: 12px 0 18px;
  border: 3px solid rgba(255, 122, 24, .65);
  box-shadow: 0 12px 36px rgba(0, 0, 0, .45);
}
.artist-spotlight h3 {
  margin: 0; font-size: 1.55rem; line-height: 1.15; overflow-wrap: anywhere;
}
.artist-plays { margin: 8px 0 0; font-size: 1.05rem; font-weight: 700; }
.artist-share { display: block; margin-top: 4px; color: var(--muted); font-size: .8rem; }
.artist-rank {
  position: absolute; top: 9px; left: 11px; z-index: 1;
  color: var(--accent); font-size: .68rem; font-weight: 700; letter-spacing: .08em;
}
.artist-spotlight .artist-rank {
  top: 15px; left: 16px; font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
}
.artist-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.artist-card {
  position: relative; min-width: 0; padding: 16px 10px 13px; text-align: center;
  border: 1px solid var(--border); border-radius: 12px; background: #141414;
  transition: opacity .5s ease, transform .5s ease, border-color .25s ease, background .25s ease;
  transition-delay: var(--d, 0ms);
}
.artist-card:hover {
  transform: translateY(-3px); border-color: rgba(255, 122, 24, .55); background: #1b1b1b;
}
.artist-card .art-wrap {
  width: 64px; height: 64px; margin: 0 auto 10px; border: 2px solid #333;
  transition: transform .25s ease;
}
.artist-card:hover .art-wrap { transform: scale(1.06); }
.artist-card h3 {
  margin: 0; min-height: 2.5em; font-size: .88rem; line-height: 1.25;
  overflow-wrap: anywhere;
}
.artist-card p { margin: 5px 0 0; color: var(--muted); font-size: .75rem; }
.js .reveal:not(.visible) .artist-spotlight,
.js .reveal:not(.visible) .artist-card { opacity: 0; transform: translateY(14px); }
@media (max-width: 800px) {
  .artist-showcase { grid-template-columns: 1fr; }
  .artist-spotlight { min-height: 0; padding: 22px 18px; }
  .artist-spotlight .art-wrap { width: 110px; height: 110px; }
}
@media (max-width: 560px) {
  .artist-grid { gap: 8px; }
  .artist-card { padding: 14px 6px 10px; }
  .artist-card .art-wrap { width: 52px; height: 52px; }
  .artist-card h3 { font-size: .8rem; }
}
.facts { display: grid; grid-template-columns: repeat(var(--facts-cols, 4), 1fr); gap: 14px; }
@media (max-width: 1000px) {
  .facts { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 560px) {
  .facts { grid-template-columns: 1fr; }
}
.fact { background: #141414; border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
.fact-label {
  margin: 0; font-size: .72rem; text-transform: uppercase;
  letter-spacing: .14em; color: var(--accent); font-weight: 700;
}
.fact-text { margin: 8px 0 6px; font-size: 1.05rem; font-weight: 600; line-height: 1.4; }
.fact-sub { margin: 0; color: var(--muted); font-size: .85rem; }
.ay-card { background: linear-gradient(120deg, rgba(213, 16, 7, .10), rgba(122, 92, 255, .08)); }
.ay-artists {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 12px; margin-top: 18px;
}
.ay-artist {
  display: grid; grid-template-columns: auto minmax(0, 1fr); column-gap: 12px;
  align-items: center; padding: 10px 12px; border-radius: 12px;
  background: rgba(0, 0, 0, .25); border: 1px solid var(--border);
}
.ay-artist .art-wrap { width: 48px; height: 48px; margin-right: 0; grid-row: span 2; }
.ay-name { font-weight: 600; font-size: .92rem; line-height: 1.3; overflow-wrap: anywhere; align-self: end; }
.ay-count { color: var(--muted); font-size: .78rem; align-self: start; }
.personality {
  display: flex; gap: 22px; align-items: center;
  background: linear-gradient(120deg, rgba(213, 16, 7, .16), rgba(122, 92, 255, .12));
  border: 1px solid var(--border); border-radius: 14px;
  padding: 26px; margin: 16px 0;
}
.personality-emoji { font-size: 3rem; line-height: 1; }
.personality h2 {
  margin: 0 0 8px; font-size: 1.9rem;
  text-transform: uppercase; letter-spacing: -.01em;
}
.personality p { margin: 0; color: var(--muted); }
.personality .kicker { margin-bottom: 6px; }
.clock-track { fill: #1a1a1a; }
.clock-seg { transition: opacity .5s ease; transition-delay: var(--d, 0ms); }
.js .reveal:not(.visible) .clock-seg { opacity: 0; }
.clock-hour { fill: #b5b5b5; font-size: 14px; }
@media (max-width: 560px) {
  .clock-hour { font-size: 18px; }
}
.slide .clock-track { fill: rgba(255, 255, 255, .14); }
.slide .clock-seg { fill: rgba(255, 255, 255, .92); }
.slide .clock-hour { fill: rgba(255, 255, 255, .8); font-size: 16px; }
.clock-peak { fill: var(--text); font-size: 36px; font-weight: 700; }
.clock-peak-label { fill: var(--muted); font-size: 10px; letter-spacing: .18em; }
.chart-note { font-size: .8rem; margin: 10px 0 0; text-align: center; }
.hm.l0 { fill: #222; }
.hm.l1 { fill: #6e2a12; }
.hm.l2 { fill: #a8321a; }
.hm.l3 { fill: #e2501f; }
.hm.l4 { fill: #ffa040; }
.hm-label { fill: #b5b5b5; font-size: 11px; }
.hm-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
@media (max-width: 700px) {
  .hm-scroll svg { min-width: 700px; }
}
.js-only { display: none !important; }
.js .js-only { display: inline-block !important; }
.story-button {
  margin-top: 22px; padding: 12px 28px; font: inherit; font-weight: 700;
  font-size: 1rem; color: #fff; border: 0; border-radius: 999px; cursor: pointer;
  letter-spacing: .04em; background: linear-gradient(90deg, var(--g1), var(--g3));
  transition: transform .2s ease, box-shadow .2s ease;
}
.story-button:hover { transform: scale(1.05); box-shadow: 0 8px 30px rgba(213, 16, 7, .4); }
.story-fab {
  position: fixed; bottom: 18px; right: 18px; z-index: 50;
  width: 52px; height: 52px; border-radius: 50%; border: 0; cursor: pointer;
  color: #fff; font-size: 1.1rem; background: linear-gradient(135deg, var(--g1), var(--g4));
  box-shadow: 0 6px 24px rgba(0, 0, 0, .5);
}
.story { position: fixed; inset: 0; z-index: 200; display: none; background: #000; }
.story.open { display: block; }
.slide {
  position: absolute; inset: 0; display: flex; flex-direction: column;
  justify-content: center; align-items: center; text-align: center;
  padding: 80px 28px; opacity: 0; visibility: hidden; transform: translateX(60px);
  transition: opacity .45s ease, transform .45s ease, visibility .45s;
}
.slide.active { opacity: 1; visibility: visible; transform: none; z-index: 2; }
.slide .content { max-width: 780px; }
.slide .kicker { color: rgba(255, 255, 255, .85); }
.slide h2 {
  color: #fff; font-size: clamp(2rem, 6vw, 4rem); text-transform: uppercase;
  line-height: 1.05; margin: .2em 0; letter-spacing: -.02em;
}
.slide .big-stat {
  color: #fff; font-size: clamp(3.5rem, 12vw, 7rem); font-weight: 700;
  line-height: 1; margin: .05em 0;
}
.slide .sub { color: rgba(255, 255, 255, .85); font-size: 1.15rem; }
.slide .anim { opacity: 0; }
.slide.active .anim {
  animation: slideUp .7s cubic-bezier(.22, 1, .36, 1) forwards;
  animation-delay: var(--d, 0ms);
}
@keyframes slideUp {
  from { opacity: 0; transform: translateY(34px); }
  to { opacity: 1; transform: none; }
}
.slide-emoji { font-size: clamp(4rem, 14vw, 7rem); line-height: 1; margin-bottom: 22px; }
.slide-art {
  position: relative; margin: 0 auto 26px; overflow: hidden;
  background: rgba(255, 255, 255, .12);
  box-shadow: 0 18px 60px rgba(0, 0, 0, .45);
}
.slide-art.round {
  width: clamp(150px, 32vw, 230px); height: clamp(150px, 32vw, 230px);
  border-radius: 50%; border: 4px solid rgba(255, 255, 255, .35);
}
.slide-art.square {
  width: clamp(160px, 36vw, 260px); height: clamp(160px, 36vw, 260px);
  border-radius: 18px;
}
.slide-art img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.slide-art-ph {
  position: absolute; inset: 0; display: flex; align-items: center;
  justify-content: center; font-size: 3rem; font-weight: 700;
  color: rgba(255, 255, 255, .8);
}
.slide-avatars { display: flex; justify-content: center; margin: 0 auto 26px; }
.slide-avatars .slide-art {
  width: clamp(74px, 16vw, 110px); height: clamp(74px, 16vw, 110px);
  border-radius: 50%; border: 3px solid rgba(255, 255, 255, .35);
  margin: 0 -8px; box-shadow: 0 10px 30px rgba(0, 0, 0, .4);
}
.slide-avatars .slide-art-ph { font-size: 1.6rem; }
.slide-covers { display: flex; gap: 18px; justify-content: center; flex-wrap: wrap; margin-bottom: 26px; }
.slide-covers figure { margin: 0; text-align: center; }
.slide-covers .slide-art { width: clamp(110px, 26vw, 168px); height: clamp(110px, 26vw, 168px); margin: 0 auto 10px; }
.slide-covers figcaption { font-size: .75rem; letter-spacing: .12em; text-transform: uppercase; color: rgba(255, 255, 255, .75); }
.slide-collage { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; width: min(74vw, 340px); margin: 0 auto 26px; }
.slide-collage .slide-art { width: 100%; height: auto; aspect-ratio: 1; margin: 0; border-radius: 10px; }
.slide-chart { width: min(78vw, 360px); margin: 0 auto 18px; }
.slide-chart svg { width: 100%; height: auto; display: block; }
.mini-bars { display: flex; align-items: flex-end; gap: 5px; height: 92px; justify-content: center; margin-bottom: 24px; }
.mini-bars .mb { flex: 1; max-width: 22px; background: rgba(255, 255, 255, .18); border-radius: 3px 3px 0 0; }
.mini-bars .mb.hot { background: linear-gradient(180deg, #ff7a18, #d51007); }
.week-strip { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; margin-bottom: 24px; }
.week-day { width: 62px; padding: 10px 4px; border-radius: 10px; background: rgba(255, 255, 255, .08); text-align: center; }
.week-day .wd { font-size: .68rem; text-transform: uppercase; color: rgba(255, 255, 255, .6); }
.week-day .dn { font-size: 1.05rem; font-weight: 700; color: #fff; }
.week-day .dc { font-size: .68rem; color: rgba(255, 255, 255, .6); }
.week-day.hot { background: linear-gradient(160deg, #ff7a18, #d51007); }
.week-day.hot .wd, .week-day.hot .dc { color: rgba(255, 255, 255, .85); }
.streak-wrap { width: min(78vw, 340px); margin: 0 auto 24px; }
.streak-dots { width: 100%; height: auto; display: block; }
.slide-list {
  list-style: none; margin: 0 auto 22px; padding: 0; width: min(86vw, 420px);
  display: grid; gap: 10px; text-align: left;
}
.slide-list li {
  display: grid; grid-template-columns: 22px 48px minmax(0, 1fr) auto;
  align-items: center; gap: 12px; padding: 8px 12px 8px 10px;
  background: rgba(0, 0, 0, .22); border-radius: 12px;
}
.slide-list .sl-rank { font-weight: 700; font-size: 1.1rem; color: rgba(255, 255, 255, .7); text-align: center; }
.slide-list .slide-art {
  width: 48px; height: 48px; margin: 0; font-size: 1.1rem;
  border-radius: 8px; box-shadow: 0 4px 12px rgba(0, 0, 0, .3);
}
.slide-list .sl-name, .slide-list .sl-artist {
  display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.slide-list .sl-name { font-weight: 700; color: #fff; }
.slide-list .sl-artist { font-size: .82rem; color: rgba(255, 255, 255, .75); }
.slide-list .sl-count { font-weight: 700; color: #fff; font-size: .9rem; white-space: nowrap; }
.half-bars {
  width: min(84vw, 380px); margin: 0 auto 26px; display: grid; gap: 14px;
  padding: 18px 18px; border-radius: 16px; background: rgba(0, 0, 0, .28);
}
.half-row {
  display: grid; grid-template-columns: 70px 1fr 56px; align-items: center; gap: 12px;
  font-size: .9rem; font-weight: 700; letter-spacing: .06em; color: rgba(255, 255, 255, .75);
}
.half-track { height: 22px; background: rgba(255, 255, 255, .14); border-radius: 11px; overflow: hidden; }
.half-fill { height: 100%; border-radius: 11px; background: rgba(255, 255, 255, .45); }
.half-row.hot { color: #fff; }
.half-row.hot .half-fill { background: #fff; }
.half-row .hv { text-align: right; color: #fff; }
.slide-eq { margin-bottom: 24px; }
.g1 { background: linear-gradient(160deg, #d51007, #7a1030 60%, #120608); }
.g2 { background: linear-gradient(160deg, #ff7a18, #d51007 55%, #1a0605); }
.g3 { background: linear-gradient(160deg, #ff2d78, #7a5cff 65%, #0d0616); }
.g4 { background: linear-gradient(160deg, #7a5cff, #2b1a78 60%, #08061a); }
.g5 { background: linear-gradient(160deg, #0f7a5c, #0d3b2e 60%, #04120d); }
.g6 { background: linear-gradient(160deg, #b8860b, #7a1030 65%, #120608); }
.segments {
  position: absolute; top: 14px; left: 14px; right: 14px;
  display: flex; gap: 6px; z-index: 5;
}
.segments span { flex: 1; height: 3px; border-radius: 2px; background: rgba(255, 255, 255, .28); overflow: hidden; }
.segments .seg-fill { display: block; height: 100%; width: 0; background: #fff; border-radius: 2px; }
.segments span.done .seg-fill { width: 100%; background: rgba(255, 255, 255, .65); }
.story-toggle {
  position: absolute; top: 26px; right: 64px; z-index: 6;
  background: rgba(0, 0, 0, .35); color: #fff; border: 0; border-radius: 50%;
  width: 38px; height: 38px; font-size: .8rem; cursor: pointer;
}
.story-close {
  position: absolute; top: 26px; right: 16px; z-index: 6;
  background: rgba(0, 0, 0, .35); color: #fff; border: 0; border-radius: 50%;
  width: 38px; height: 38px; font-size: 1.2rem; cursor: pointer;
}
.story-counter {
  position: absolute; top: 30px; left: 18px; z-index: 6;
  color: rgba(255, 255, 255, .85); font-size: .85rem; letter-spacing: .1em;
}
.nav {
  position: absolute; top: 0; bottom: 0; width: 32%;
  background: transparent; border: 0; cursor: pointer; z-index: 4;
}
.nav:focus, .nav:focus-visible { outline: none; }
.nav.prev { left: 0; }
.nav.next { right: 0; }
.story-hint {
  position: absolute; bottom: 22px; left: 0; right: 0; text-align: center;
  color: rgba(255, 255, 255, .6); font-size: .8rem; z-index: 5;
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
  html { scroll-behavior: auto; }
  .js .reveal { opacity: 1; transform: none; }
  .js .reveal:not(.visible) .row { opacity: 1; transform: none; }
  .js .reveal:not(.visible) .artist-spotlight,
  .js .reveal:not(.visible) .artist-card { opacity: 1; transform: none; }
  .js .reveal:not(.visible) .fill { width: var(--w); }
  .js .reveal:not(.visible) .month-bar { transform: none; }
  .js .reveal:not(.visible) .clock-seg { opacity: 1; }
  .slide .anim { opacity: 1; }
}
@page { margin: 12mm; }
@media print {
  :root { --bg: #fff; --card: #fff; --border: #ddd; --text: #111; --muted: #555; }
  body { background: #fff; color: #111; }
  body::before, body::after { display: none; }
  #progress, .story-fab, .story-open, .story, .eq, .blob { display: none !important; }
  .wrap { max-width: 100%; padding: 0; }
  .card, .kpi, .fact, .personality, .ay-card, .artist-spotlight, .artist-card {
    background: #fff !important; border: 1px solid #ddd;
    box-shadow: none !important; break-inside: avoid;
  }
  .js .reveal { opacity: 1 !important; transform: none !important; }
  .js .reveal:not(.visible) .row { opacity: 1 !important; transform: none !important; }
  .js .reveal:not(.visible) .artist-spotlight,
  .js .reveal:not(.visible) .artist-card { opacity: 1 !important; transform: none !important; }
  .fill { width: var(--w) !important; }
  .month-bar, .clock-seg { transform: none !important; opacity: 1 !important; }
  .gradient-text, .big {
    background: none !important; color: #b00 !important;
    -webkit-text-fill-color: #b00 !important;
  }
  .hero { padding: 12px 0 20px; }
  .big { font-size: 3rem; }
  .hm.l0, .clock-track, .month-track { fill: #eee; }
  .art-ph { background: #eee; color: #555; }
  .chart-note, footer { color: #555; }
  a { color: inherit; text-decoration: none; }
  section, .card, .kpi, .fact { break-inside: avoid; }
}
"""

HEAD_SCRIPT = '<script>document.documentElement.classList.add("js");</script>'

BODY_SCRIPT = """
<script>
var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if (reduced) {
  document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('visible'); });
} else {
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });

  document.querySelectorAll('.countup').forEach(function (el) {
    var target = parseInt(el.getAttribute('data-target'), 10);
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        observer.disconnect();
        var start = null;
        function step(timestamp) {
          if (!start) { start = timestamp; }
          var progress = Math.min((timestamp - start) / 1400, 1);
          var eased = 1 - Math.pow(1 - progress, 3);
          el.textContent = Math.round(target * eased).toLocaleString('en-GB');
          if (progress < 1) { requestAnimationFrame(step); }
        }
        requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    observer.observe(el);
  });
}
var bar = document.getElementById('progress');
window.addEventListener('scroll', function () {
  var doc = document.documentElement;
  var max = doc.scrollHeight - doc.clientHeight;
  bar.style.width = (max > 0 ? (doc.scrollTop / max) * 100 : 0) + '%';
}, { passive: true });
</script>
"""

STORY_SCRIPT = """
<script>
(function () {
  var overlay = document.getElementById('story');
  if (!overlay) { return; }
  var slides = Array.prototype.slice.call(overlay.querySelectorAll('.slide'));
  var segments = Array.prototype.slice.call(overlay.querySelectorAll('.segments > span'));
  var fills = segments.map(function (seg) { return seg.querySelector('.seg-fill'); });
  var counter = overlay.querySelector('.story-counter');
  var toggle = document.getElementById('story-toggle');
  var index = 0;
  var playing = !reduced;
  var resumeOnVisible = false;
  var elapsed = 0;
  var lastTs = null;
  var rafId = null;

  function currentDuration() {
    return parseInt(slides[index].getAttribute('data-duration'), 10) || 6000;
  }
  function stopFrame() {
    if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
    lastTs = null;
  }
  function updateToggle() {
    toggle.textContent = playing ? '❚❚' : '▶';
    toggle.setAttribute('aria-label', playing ? 'Pause story' : 'Play story');
  }
  function frame(ts) {
    if (lastTs === null) { lastTs = ts; }
    elapsed += ts - lastTs;
    lastTs = ts;
    var p = Math.min(elapsed / currentDuration(), 1);
    fills[index].style.width = (p * 100) + '%';
    if (p >= 1) {
      if (index < slides.length - 1) { show(index + 1); return; }
      playing = false;
      stopFrame();
      updateToggle();
      return;
    }
    rafId = requestAnimationFrame(frame);
  }
  function startFrame() {
    stopFrame();
    if (playing && overlay.classList.contains('open')) {
      rafId = requestAnimationFrame(frame);
    }
    updateToggle();
  }
  function show(i) {
    index = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (slide, n) { slide.classList.toggle('active', n === index); });
    segments.forEach(function (seg, n) {
      seg.classList.toggle('active', n === index);
      seg.classList.toggle('done', n < index);
      fills[n].style.width = n < index ? '100%' : '0%';
    });
    counter.textContent = (index + 1) + ' / ' + slides.length;
    elapsed = 0;
    startFrame();
  }
  function open() {
    overlay.classList.add('open');
    overlay.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    playing = !reduced;
    resumeOnVisible = false;
    show(0);
  }
  function close() {
    stopFrame();
    overlay.classList.remove('open');
    overlay.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }
  function next() {
    if (index >= slides.length - 1) { close(); } else { show(index + 1); }
  }
  function prev() { show(index - 1); }
  document.querySelectorAll('.story-open').forEach(function (btn) {
    btn.addEventListener('click', open);
  });
  document.getElementById('story-close').addEventListener('click', close);
  overlay.querySelector('.nav.next').addEventListener('click', next);
  overlay.querySelector('.nav.prev').addEventListener('click', prev);
  toggle.addEventListener('click', function () {
    playing = !playing;
    resumeOnVisible = false;
    if (playing && index === slides.length - 1 && elapsed >= currentDuration()) {
      elapsed = 0;
      fills[index].style.width = '0%';
    }
    startFrame();
  });
  document.addEventListener('keydown', function (event) {
    if (!overlay.classList.contains('open')) { return; }
    if (event.key === 'Escape') { close(); }
    if (event.key === 'ArrowRight' || event.key === ' ') { event.preventDefault(); next(); }
    if (event.key === 'ArrowLeft') { prev(); }
  });
  var touchX = null;
  overlay.addEventListener('touchstart', function (event) {
    touchX = event.changedTouches[0].clientX;
  }, { passive: true });
  overlay.addEventListener('touchend', function (event) {
    if (touchX === null) { return; }
    var dx = event.changedTouches[0].clientX - touchX;
    if (dx < -50) { next(); }
    if (dx > 50) { prev(); }
    touchX = null;
  }, { passive: true });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
      if (playing) {
        resumeOnVisible = true;
        playing = false;
        stopFrame();
        updateToggle();
      }
    } else if (resumeOnVisible) {
      resumeOnVisible = false;
      playing = true;
      startFrame();
    }
  });
  updateToggle();
})();
</script>
"""


def _esc(value):
    return html.escape(str(value))


def _override_key(kind, item):
    if kind == "artist":
        return f"artist:{item['name']}"
    return f"{kind}:{item.get('artist', '')}::{item['name']}"


def _art(item, kind, artist_images, overrides=None):
    if kind == "artist":
        url = (artist_images or {}).get(item["name"])
        shape = "round"
    else:
        url = album_art_url(item.get("release_mbid"))
        shape = "square"
    url = (overrides or {}).get(_override_key(kind, item)) or url
    initial = _esc((item["name"] or "?")[0].upper())
    image = (
        f'<img class="art" src="{_esc(url)}" alt="" loading="lazy" '
        'onerror="this.remove()">'
        if url
        else ""
    )
    return (
        f'<span class="art-wrap {shape}">'
        f'<span class="art-ph">{initial}</span>{image}</span>'
    )


def _artist_row(details, artist_images, overrides):
    chips = []
    for item in details:
        chips.append(
            '<div class="ay-artist">'
            f'{_art(item, "artist", artist_images, overrides)}'
            f'<span class="ay-name">{_esc(item["name"])}</span>'
            f'<span class="ay-count">{item["count"]:,} plays</span>'
            "</div>"
        )
    return f'<div class="ay-artists">{"".join(chips)}</div>'


def _bar_rows(items, kind="artist", artist_images=None, overrides=None,
              offset=0, top=None):
    if not items:
        return '<p class="muted">No data.</p>'
    top = top or items[0]["count"] or 1
    rows = []
    for index, item in enumerate(items, 1):
        rank = offset + index
        if kind == "artist":
            full = item["name"]
            text_html = (f'<span class="text" title="{_esc(full)}">'
                         f'{_esc(item["name"])}</span>')
        else:
            artist = item.get("artist", "")
            full = f'{item["name"]} · {artist}' if artist else item["name"]
            text_html = (
                f'<span class="text two-line" title="{_esc(full)}">'
                f'<span class="line1">{_esc(item["name"])}</span>'
                f'<span class="line2">{_esc(artist)}</span></span>'
            )
        pct = item["count"] / top * 100
        rows.append(
            f'<div class="row" style="--d:{rank * 70}ms">'
            f'<div class="label"><span class="name">'
            f'{_art(item, kind, artist_images, overrides)}'
            f'<span class="rank">{rank}</span>'
            f'{text_html}</span>'
            f'<span class="count">{item["count"]:,}</span></div>'
            f'<div class="track"><div class="fill" style="--w:{pct:.1f}%"></div></div>'
            "</div>"
        )
    return "".join(rows)


def _top_list_rows(items, kind, artist_images, overrides):
    if len(items) < 6:
        return _bar_rows(items, kind, artist_images, overrides)
    top = items[0]["count"] or 1
    half = (len(items) + 1) // 2
    left = _bar_rows(items[:half], kind, artist_images, overrides, top=top)
    right = _bar_rows(items[half:], kind, artist_images, overrides,
                      offset=half, top=top)
    return f'<div class="rows-2col"><div>{left}</div><div>{right}</div></div>'


def _artist_gallery(items, artist_images, overrides, total=None):
    if not items:
        return '<p class="muted">No data.</p>'

    def plays(count):
        return f'{count:,} {"play" if count == 1 else "plays"}'

    first = items[0]
    share = ""
    if total:
        share = (f'<span class="artist-share">'
                 f'{100 * first["count"] / total:.1f}% of your year</span>')
    spotlight = (
        '<div class="artist-spotlight" style="--d:0ms">'
        '<span class="artist-rank">No. 1</span>'
        f'{_art(first, "artist", artist_images, overrides)}'
        f'<h3>{_esc(first["name"])}</h3>'
        f'<p class="artist-plays">{plays(first["count"])}</p>'
        f'{share}</div>'
    )
    cards = []
    for rank, item in enumerate(items[1:], 2):
        cards.append(
            f'<div class="artist-card" style="--d:{rank * 70}ms">'
            f'<span class="artist-rank">{rank:02d}</span>'
            f'{_art(item, "artist", artist_images, overrides)}'
            f'<h3 title="{_esc(item["name"])}">{_esc(item["name"])}</h3>'
            f'<p>{plays(item["count"])}</p></div>'
        )
    grid = f'<div class="artist-grid">{"".join(cards)}</div>' if cards else ""
    single = "" if cards else " single"
    return f'<div class="artist-showcase{single}">{spotlight}{grid}</div>'


def _month_bars(months):
    row_h, top, left, right = 30, 10, 46, 56
    width = 520
    bar_max = width - left - right
    maximum = max((m["count"] for m in months), default=0) or 1
    height = top + len(months) * row_h + 6
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        'aria-label="Scrobbles by month">',
        '<defs><linearGradient id="monthGradient" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#d51007"/>'
        '<stop offset="1" stop-color="#ff7a18"/>'
        "</linearGradient></defs>",
    ]
    for i, month in enumerate(months):
        count = month["count"]
        y = top + i * row_h
        bar_y = y + 7
        noun = "scrobble" if count == 1 else "scrobbles"
        label = f"{calendar.month_name[i + 1]} · {count:,} {noun}"
        parts.append(
            f'<text class="month-label" x="0" y="{y + 21}">{month["label"]}</text>'
        )
        parts.append(
            f'<rect class="month-track" x="{left}" y="{bar_y}" width="{bar_max}" '
            f'height="16" rx="4"><title>{_esc(label)}</title></rect>'
        )
        if count:
            w = max(3.0, bar_max * count / maximum)
            parts.append(
                f'<rect class="month-bar" style="--d:{i * 60}ms" x="{left}" '
                f'y="{bar_y}" width="{w:.1f}" height="16" rx="4">'
                f"<title>{_esc(label)}</title></rect>"
            )
        parts.append(
            f'<text class="month-value" x="{width - 6}" y="{y + 21}" '
            f'text-anchor="end">{count:,}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _polar_point(cx, cy, radius, angle):
    rad = math.radians(angle - 90)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def _annular_sector(cx, cy, r1, r2, a1, a2):
    large = 1 if (a2 - a1) > 180 else 0
    x1, y1 = _polar_point(cx, cy, r2, a1)
    x2, y2 = _polar_point(cx, cy, r2, a2)
    x3, y3 = _polar_point(cx, cy, r1, a2)
    x4, y4 = _polar_point(cx, cy, r1, a1)
    return (f"M {x1:.2f} {y1:.2f} A {r2} {r2} 0 {large} 1 {x2:.2f} {y2:.2f} "
            f"L {x3:.2f} {y3:.2f} A {r1} {r1} 0 {large} 0 {x4:.2f} {y4:.2f} Z")


def _clock_chart(hours, show_center=True, gradient_id="clockGradient"):
    cx = cy = 200
    r_inner, r_outer = 62, 148
    peak = max(hours, key=lambda h: h["count"])
    maximum = peak["count"] or 1
    parts = [
        '<svg viewBox="0 0 400 400" role="img" '
        'aria-label="Listening clock by hour of day">',
        f'<defs><linearGradient id="{gradient_id}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#d51007"/>'
        '<stop offset="1" stop-color="#ff7a18"/>'
        "</linearGradient></defs>",
    ]
    for hour in hours:
        h = int(hour["label"])
        count = hour["count"]
        a1, a2 = h * 15 - 6, h * 15 + 6
        noun = "scrobble" if count == 1 else "scrobbles"
        label = f"{h:02d}:00 · {count:,} {noun}"
        track = _annular_sector(cx, cy, r_inner, r_outer, a1, a2)
        parts.append(
            f'<path class="clock-track" d="{track}">'
            f"<title>{_esc(label)}</title></path>"
        )
        if count:
            r_value = r_inner + (r_outer - r_inner) * count / maximum
            value = _annular_sector(cx, cy, r_inner, r_value, a1, a2)
            parts.append(
                f'<path class="clock-seg" style="--d:{h * 35}ms" '
                f'fill="url(#{gradient_id})" d="{value}">'
                f"<title>{_esc(label)}</title></path>"
            )

    for h in range(0, 24, 3):
        x, y = _polar_point(cx, cy, r_outer + 20, h * 15)
        parts.append(
            f'<text class="clock-hour" x="{x:.2f}" y="{y:.2f}" '
            f'text-anchor="middle" dominant-baseline="middle">{h:02d}</text>'
        )
    if show_center:
        parts.append(
            f'<text class="clock-peak" x="{cx}" y="{cy - 4}" text-anchor="middle">'
            f'{peak["label"]}:00</text>'
        )
        parts.append(
            f'<text class="clock-peak-label" x="{cx}" y="{cy + 20}" '
            'text-anchor="middle">PEAK HOUR</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _heatmap(daily, year):
    cell, gap, left, top = 12, 3, 34, 22
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    monday = start - timedelta(days=start.weekday())
    weeks = []
    while monday <= end:
        weeks.append(monday)
        monday += timedelta(days=7)

    nonzero = sorted(v for v in daily.values() if v > 0)

    def quantile(p):
        if not nonzero:
            return 0
        return nonzero[min(len(nonzero) - 1, int(p * (len(nonzero) - 1)))]

    thresholds = [quantile(0.25), quantile(0.5), quantile(0.75)]
    width = left + len(weeks) * (cell + gap) + 8
    height = top + 7 * (cell + gap) + 26
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Daily listening heatmap for {year}">'
    ]
    for w, week in enumerate(weeks):
        for row in range(7):
            day = week + timedelta(days=row)
            if day.year != year:
                continue
            count = daily.get(day.isoformat(), 0)
            level = 0
            if count:
                level = 1 + sum(count > t for t in thresholds)
            x = left + w * (cell + gap)
            y = top + row * (cell + gap)
            noun = "scrobble" if count == 1 else "scrobbles"
            label = (f"{day.day} {calendar.month_abbr[day.month]} {day.year}"
                     f" · {count:,} {noun}")
            parts.append(
                f'<rect class="hm l{level}" x="{x}" y="{y}" width="{cell}" '
                f'height="{cell}" rx="2"><title>{_esc(label)}</title></rect>'
            )

    seen_months = set()
    for w, week in enumerate(weeks):
        for row in range(7):
            day = week + timedelta(days=row)
            if day.year == year and day.day <= 7 and day.month not in seen_months:
                seen_months.add(day.month)
                x = left + w * (cell + gap)
                parts.append(
                    f'<text class="hm-label" x="{x}" y="{top - 8}">'
                    f'{calendar.month_abbr[day.month]}</text>'
                )

    for row, name in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
        y = top + row * (cell + gap) + cell - 2
        parts.append(f'<text class="hm-label" x="0" y="{y}">{name}</text>')

    legend_x = width - 5 * (cell + gap) - 66
    legend_y = height - 12
    parts.append(
        f'<text class="hm-label" x="{legend_x - 32}" y="{legend_y + cell - 2}">Less</text>'
    )
    for level in range(5):
        parts.append(
            f'<rect class="hm l{level}" x="{legend_x + level * (cell + gap)}" '
            f'y="{legend_y}" width="{cell}" height="{cell}" rx="2"/>'
        )
    parts.append(
        f'<text class="hm-label" x="{legend_x + 5 * (cell + gap) + 4}" '
        f'y="{legend_y + cell - 2}">More</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


def _section(number, title, body, span="span-12"):
    return (
        f'<section class="card reveal {span}">'
        f'<p class="kicker">{number:02d}</p>'
        f"<h2>{title}</h2>"
        f"{body}</section>"
    )


def _fact_columns(n):
    if n % 4 == 0:
        return 4
    if n % 3 == 0:
        return 3
    if n % 2 == 0:
        return 2
    return 4


def _kpis(stats):
    items = [
        ("Artists", f'{stats["artists_count"]:,}'),
        ("Tracks", f'{stats["tracks_count"]:,}'),
        ("Albums", f'{stats["albums_count"]:,}'),
        ("Days listened", f'{stats["days_listened"]:,}'),
        ("Daily average", f'{stats["avg_per_active_day"]:,}'),
        ("One-hit wonders", f'{stats["one_hit_wonders"]:,}'),
    ]
    tiles = "".join(
        f'<div class="kpi reveal" style="--d:{i * 60}ms">'
        f'<p class="kpi-value">{_esc(value)}</p>'
        f'<p class="kpi-label">{_esc(label)}</p></div>'
        for i, (label, value) in enumerate(items)
    )
    return f'<div class="kpis">{tiles}</div>'


def _stat_card(title, value, sub="", delay=0):
    sub_html = f'<p class="muted">{_esc(sub)}</p>' if sub else ""
    return (
        f'<div class="card stat reveal" style="--d:{delay}ms">'
        f"<h3>{_esc(title)}</h3>"
        f'<p class="stat-value">{_esc(value)}</p>'
        f"{sub_html}</div>"
    )


def _slide_art(url, shape, name, delay=0):
    initial = _esc((name or "?")[0].upper())
    image = (
        f'<img src="{_esc(url)}" alt="" onerror="this.remove()">' if url else ""
    )
    return (
        f'<div class="slide-art {shape} anim" style="--d:{delay}ms">'
        f'<span class="slide-art-ph">{initial}</span>{image}</div>'
    )


def _slide_avatars(names, artist_images, overrides=None):
    parts = ['<div class="slide-avatars anim" style="--d:0ms">']
    for i, name in enumerate(names):
        url = (overrides or {}).get(f"artist:{name}") or (artist_images or {}).get(name)
        initial = _esc((name or "?")[0].upper())
        image = (
            f'<img src="{_esc(url)}" alt="" onerror="this.remove()">'
            if url
            else ""
        )
        parts.append(
            f'<div class="slide-art round" style="--d:{i * 100}ms">'
            f'<span class="slide-art-ph">{initial}</span>{image}</div>'
        )
    parts.append("</div>")
    return "".join(parts)


EQ_HTML = ('<div class="eq slide-eq anim" style="--d:0ms">'
           "<span></span><span></span><span></span><span></span><span></span></div>")


def _slide_covers(covers, overrides):
    figures = []
    for i, cover in enumerate(covers):
        url = ((overrides or {}).get(_override_key("track", cover))
               or album_art_url(cover.get("mbid")))
        figures.append(
            "<figure>"
            + _slide_art(url, "square", cover["name"], delay=i * 140)
            + f'<figcaption class="anim" style="--d:{140 + i * 140}ms">'
              f'{_esc(cover["label"])}</figcaption></figure>'
        )
    return f'<div class="slide-covers">{"".join(figures)}</div>'


def _slide_collage(albums, overrides):
    thumbs = []
    for i, album in enumerate(albums[:6]):
        url = ((overrides or {}).get(_override_key("album", album))
               or album_art_url(album.get("release_mbid")))
        thumbs.append(_slide_art(url, "square", album["name"], delay=i * 80))
    return f'<div class="slide-collage">{"".join(thumbs)}</div>'


def _slide_mini_months(months, highlight):
    maximum = max((m["count"] for m in months), default=0) or 1
    bars = []
    for month in months:
        height = max(4, round(84 * month["count"] / maximum))
        hot = " hot" if month["label"] == highlight else ""
        label = _esc(f'{month["label"]} · {month["count"]:,} scrobbles')
        bars.append(
            f'<div class="mb{hot}" style="height:{height}px" title="{label}"></div>'
        )
    return f'<div class="mini-bars anim" style="--d:0ms">{"".join(bars)}</div>'


def _slide_week(daily, busiest):
    day = date.fromisoformat(busiest["iso"])
    monday = day - timedelta(days=day.weekday())
    cells = []
    for i in range(7):
        current = monday + timedelta(days=i)
        count = daily.get(current.isoformat(), 0)
        hot = " hot" if current == day else ""
        cells.append(
            f'<div class="week-day{hot}">'
            f'<div class="wd">{calendar.day_abbr[current.weekday()]}</div>'
            f'<div class="dn">{current.day}</div>'
            f'<div class="dc">{count:,} plays</div></div>'
        )
    return f'<div class="week-strip anim" style="--d:0ms">{"".join(cells)}</div>'


def _slide_streak(streak):
    days = streak["days"]
    width, gap = 340, 2
    # Long streaks wrap onto extra rows so the dots never overflow the width.
    rows = math.ceil(days / 40)
    cols = math.ceil(days / rows)
    cell = (width - gap * (cols - 1)) / cols
    height = rows * (cell + gap) + 2
    parts = [
        f'<svg viewBox="0 0 {width} {height:.1f}" class="streak-dots" '
        f'role="img" aria-label="{days} day listening streak">'
    ]
    for i in range(days):
        opacity = 0.4 + 0.6 * (i / max(days - 1, 1))
        col, row = i % cols, i // cols
        parts.append(
            f'<rect x="{col * (cell + gap):.1f}" y="{2 + row * (cell + gap):.1f}" width="{cell:.1f}" '
            f'height="{cell:.1f}" rx="2" fill="#ff7a18" '
            f'opacity="{opacity:.2f}"/>'
        )
    parts.append("</svg>")
    return f'<div class="streak-wrap anim" style="--d:0ms">{"".join(parts)}</div>'


def _slide_top_list(tracks, overrides):
    items = []
    for rank, track in enumerate(tracks, 1):
        url = ((overrides or {}).get(_override_key("track", track))
               or album_art_url(track.get("release_mbid")))
        noun = "play" if track["count"] == 1 else "plays"
        items.append(
            f'<li class="anim" style="--d:{(rank - 1) * 90}ms">'
            f'<span class="sl-rank">{rank}</span>'
            f'{_slide_art(url, "square", track["name"])}'
            f'<span><span class="sl-name">{_esc(track["name"])}</span>'
            f'<span class="sl-artist">{_esc(track["artist"])}</span></span>'
            f'<span class="sl-count">{track["count"]:,} {noun}</span></li>'
        )
    return f'<ol class="slide-list">{"".join(items)}</ol>'


def _slide_half_bars(story):
    first = story["first_half"]
    second = story["second_half"]
    maximum = max(first, second) or 1
    rows = []
    for label, value, hot in (("JAN–JUN", first, ""), ("JUL–DEC", second, " hot")):
        width = round(100 * value / maximum)
        rows.append(
            f'<div class="half-row{hot}"><span>{label}</span>'
            f'<div class="half-track"><div class="half-fill" '
            f'style="width:{width}%"></div></div>'
            f'<span class="hv">{value:,}</span></div>'
        )
    return f'<div class="half-bars anim" style="--d:0ms">{"".join(rows)}</div>'


def _fact_slide_art(story, overrides):
    kicker = story["kicker"]
    if kicker in ("Year in bookends", "Monthly anthems"):
        return _slide_covers(story.get("covers", []), overrides)
    if "first_half" in story:
        return _slide_half_bars(story)
    return ""


def _slide_duration(slide):
    words = sum(len(str(slide.get(key, "")).split()) for key in ("kicker", "title", "sub"))
    return max(slide.get("min_duration", 0),
               min(9000, max(5000, 3500 + words * 280)))


def _story_overlay(stats, user, year, tz_name, artist_images=None, overrides=None, facts=None, personality=None):
    total = stats["total"]
    slides = []

    def add(kicker, title, big, sub, art=""):
        slides.append(
            {"kicker": kicker, "title": title, "big": big, "sub": sub, "art": art}
        )

    add(
        f"{_esc(user)} · {year}",
        f"{year} in music",
        f"{total:,}",
        f'scrobbles · {stats["artists_count"]:,} artists · '
        f'{stats["tracks_count"]:,} tracks',
        art=_slide_collage(stats["top_albums"], overrides),
    )
    if personality:
        slides.insert(1, {
            "kicker": "Your listening personality",
            "title": _esc(personality["label"]),
            "big": "",
            "sub": _esc(personality["description"]),
            "art": (f'<div class="slide-emoji anim" style="--d:0ms">'
                    f'{_esc(personality["emoji"])}</div>'),
        })
    top = stats["top_artists"][0]
    share = round(100 * top["count"] / total, 1)
    add(
        "Your top artist",
        _esc(top["name"]),
        f'{top["count"]:,}',
        f"plays · {share}% of your {year}",
        art=_slide_art(
            (overrides or {}).get(_override_key("artist", top))
            or (artist_images or {}).get(top["name"]),
            "round",
            top["name"],
        ),
    )
    track = stats["top_tracks"][0]
    add(
        "Your top track",
        _esc(track["name"]),
        "",
        f'by {_esc(track["artist"])} · {track["count"]:,} plays',
        art=_slide_art(
            (overrides or {}).get(_override_key("track", track))
            or album_art_url(track.get("release_mbid")),
            "square",
            track["name"],
        ),
    )
    if len(stats["top_tracks"]) >= 3:
        top5 = stats["top_tracks"][:5]
        add(
            f"Your top {len(top5)} songs",
            f"The sound of {year}",
            "",
            f'{sum(t["count"] for t in top5):,} plays between them',
            art=_slide_top_list(top5, overrides),
        )
        slides[-1]["min_duration"] = 8000
    if stats["top_albums"]:
        album = stats["top_albums"][0]
        add(
            "Your top album",
            _esc(album["name"]),
            "",
            f'by {_esc(album["artist"])} · {album["count"]:,} plays',
            art=_slide_art(
                (overrides or {}).get(_override_key("album", album))
                or album_art_url(album.get("release_mbid")),
                "square",
                album["name"],
            ),
        )
    repeat = stats["on_repeat"]
    if repeat:
        add(
            "On repeat",
            _esc(repeat["name"]),
            "",
            f'by {_esc(repeat["artist"])} · {repeat["count"]} plays in one day · '
            f'{_esc(repeat["date"])}',
            art=_slide_art(
                (overrides or {}).get(_override_key("track", repeat))
                or album_art_url(repeat.get("release_mbid")),
                "square",
                repeat["name"],
            ),
        )
    if stats["busiest_month"]:
        month = stats["busiest_month"]
        add("Your biggest month", _esc(month["label"]), f'{month["count"]:,}', "scrobbles",
            art=_slide_mini_months(stats["months"], month["label"][:3]))
    if stats["busiest_day"]:
        day = stats["busiest_day"]
        add("Busiest day", _esc(day["date"]), f'{day["count"]:,}', "scrobbles in one day",
            art=_slide_week(stats["daily"], day))
    if stats["longest_streak"]:
        streak = stats["longest_streak"]
        add(
            "Longest streak",
            f'{streak["days"]} days',
            "",
            f'{_esc(streak["start"])} → {_esc(streak["end"])}',
            art=_slide_streak(streak),
        )
    peak = max(stats["hours"], key=lambda h: h["count"])
    clock_svg = _clock_chart(stats["hours"], show_center=False,
                             gradient_id="slideClockGradient")
    add(
        "Your listening clock",
        f'Peak hour {peak["label"]}:00',
        "",
        f"your most played hour · {_esc(tz_name)}",
        art=f'<div class="slide-chart anim" style="--d:0ms">{clock_svg}</div>',
    )
    if stats["all_year_artists"]:
        loyal = stats["all_year_artists"]
        shown = loyal[:5]
        more = f" · +{len(loyal) - 5} more" if len(loyal) > 5 else ""
        add(
            "All-year artists",
            _esc(", ".join(shown)),
            "",
            f"played in all 12 months{more}",
            art=_slide_avatars(shown, artist_images, overrides),
        )
    for fact in facts or []:
        story = fact.get("story")
        if story:
            slides.append({
                "kicker": _esc(story["kicker"]),
                "title": _esc(story["title"]),
                "big": _esc(story["big"]),
                "sub": _esc(story["sub"]),
                "art": _fact_slide_art(story, overrides),
                # white bars read poorly on the red/orange gradients
                "theme": 4 if "first_half" in story else None,
            })
    add("That's a wrap", f"See you in {year + 1}", "", "tap next to close",
        art=EQ_HTML)

    parts = [
        '<div id="story" class="story" aria-hidden="true">',
        '<div class="segments">'
        + "".join('<span><span class="seg-fill"></span></span>' for _ in slides)
        + "</div>",
        f'<div class="story-counter">1 / {len(slides)}</div>',
        '<button class="story-toggle" id="story-toggle" type="button" '
        'aria-label="Pause story">❚❚</button>',
        '<button class="story-close" id="story-close" type="button" '
        'aria-label="Close story mode">×</button>',
        # Invisible full-height tap zones: kept out of the tab order (arrow
        # keys navigate) so a focus ring never draws a line down the slide.
        '<button class="nav prev" type="button" tabindex="-1" '
        'aria-label="Previous slide"></button>',
        '<button class="nav next" type="button" tabindex="-1" '
        'aria-label="Next slide"></button>',
    ]
    for i, slide in enumerate(slides):
        active = " active" if i == 0 else ""
        offset = 120 if slide["art"] else 0
        big = (
            f'<p class="big-stat anim" style="--d:{offset + 240}ms">{slide["big"]}</p>'
            if slide["big"]
            else ""
        )
        parts.append(
            f'<section class="slide g{slide.get("theme") or i % 6 + 1}{active}" '
            f'data-duration="{_slide_duration(slide)}">'
            '<div class="content">'
            f'{slide["art"]}'
            f'<p class="kicker anim" style="--d:{offset}ms">{slide["kicker"]}</p>'
            f'<h2 class="anim" style="--d:{offset + 120}ms">{slide["title"]}</h2>'
            f"{big}"
            f'<p class="sub anim" style="--d:{offset + 360}ms">{slide["sub"]}</p>'
            "</div></section>"
        )
    parts.append(
        '<p class="story-hint">Tap the sides, use ← → keys, or swipe · Esc to close</p>'
    )
    parts.append("</div>")
    return "".join(parts)


def _highlights(stats):
    """One row of headline cards; the top artist and busiest month already
    have their own sections, so they are not repeated here."""
    cards = []

    def add(title, value, sub=""):
        cards.append(_stat_card(title, value, sub, delay=len(cards) * 80))

    repeat = stats["on_repeat"]
    if repeat:
        add("On repeat", repeat["name"],
            f'by {repeat["artist"]} · {repeat["count"]} plays on {repeat["date"]}')
    if stats["busiest_day"]:
        add("Busiest day", f'{stats["busiest_day"]["count"]:,} scrobbles',
            stats["busiest_day"]["date"])
    if stats["longest_streak"]:
        streak = stats["longest_streak"]
        add("Longest streak", f'{streak["days"]} days',
            f'{streak["start"]} → {streak["end"]}')
    if stats["busiest_weekday"]:
        add("Busiest weekday", stats["busiest_weekday"])
    if not cards:
        return ""
    return f'<div class="grid highlights">{"".join(cards)}</div>'


def build_html(stats, user, year, tz_name, artist_images=None, overrides=None, facts=None, personality=None):
    total = stats["total"]
    generated = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(user)} · {year} in music</title>",
        HEAD_SCRIPT,
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&display=swap" rel="stylesheet">',
        f"<style>{CSS}</style>",
        '</head><body><div id="progress"></div><div class="wrap">',
        '<header class="hero reveal">',
        '<div class="blob b1" aria-hidden="true"></div>',
        '<div class="blob b2" aria-hidden="true"></div>',
        '<div class="hero-inner">',
        f'<p class="kicker">{_esc(user)} · last.fm → listenbrainz</p>',
        f'<h1 class="gradient-text">{year} in music</h1>',
    ]
    if not total:
        parts.append(
            '<p class="big">0</p><p class="muted">'
            "No listens found for this year. Check the import and try --refresh.</p>"
        )
    else:
        parts.append(
            f'<p class="big"><span class="countup" data-target="{total}">{total:,}</span></p>'
            '<p class="muted">scrobbles</p>'
            '<div class="eq" aria-hidden="true">'
            "<span></span><span></span><span></span><span></span><span></span>"
            "</div>"
            '<button class="story-open story-button js-only" type="button">'
            "▶ Story mode</button>"
        )
    parts.append("</div></header>")
    if total:
        parts.append(
            '<button class="story-open story-fab js-only" type="button" '
            'aria-label="Open story mode">▶</button>'
        )

    if total:
        parts.append(_kpis(stats))
        if personality:
            parts.append(
                '<section class="personality reveal">'
                f'<div class="personality-emoji">{_esc(personality["emoji"])}</div>'
                "<div>"
                '<p class="kicker">Your listening personality</p>'
                f'<h2 class="gradient-text">{_esc(personality["label"])}</h2>'
                f'<p>{_esc(personality["description"])}</p>'
                "</div></section>"
            )
        parts.append(_highlights(stats))

        parts.append('<div class="dash">')
        parts.append(_section(
            1, "Month by month",
            _month_bars(stats["months"]), span="span-7",
        ))
        parts.append(_section(
            2,
            f'When you listened <span class="muted">({_esc(tz_name)})</span>',
            _clock_chart(stats["hours"])
            + '<p class="chart-note muted">24 hours around the dial · '
              'longer arc = more scrobbles · hover for exact counts</p>',
            span="span-5",
        ))
        parts.append("</div>")

        parts.append('<div class="dash">')
        parts.append(_section(
            3, "Year in listening",
            f'<div class="hm-scroll">{_heatmap(stats["daily"], year)}</div>',
            span="span-12",
        ))
        parts.append("</div>")

        parts.append('<div class="dash">')
        parts.append(_section(
            4, "Top artists",
            _artist_gallery(stats["top_artists"], artist_images, overrides, total),
            span="span-12",
        ))
        parts.append(_section(
            5, "Top tracks",
            _top_list_rows(stats["top_tracks"], "track", None, overrides),
            span="span-12",
        ))
        parts.append(_section(
            6, "Top albums",
            _top_list_rows(stats["top_albums"], "album", None, overrides),
            span="span-12",
        ))
        parts.append("</div>")

        if facts:
            cols = _fact_columns(len(facts))
            tiles = "".join(
                f'<div class="fact reveal" style="--d:{i * 70}ms">'
                f'<p class="fact-label">{_esc(fact["label"])}</p>'
                f'<p class="fact-text">{_esc(fact["text"])}</p>'
                f'<p class="fact-sub">{_esc(fact["sub"])}</p></div>'
                for i, fact in enumerate(facts)
            )
            parts.append('<div class="dash">')
            parts.append(
                '<section class="card reveal span-12">'
                '<p class="kicker">07</p><h2>Random facts</h2>'
                f'<div class="facts" style="--facts-cols:{cols}">{tiles}</div></section>'
            )
            parts.append("</div>")

        if stats["all_year_artist_details"]:
            parts.append(
                '<section class="card reveal ay-card">'
                '<p class="kicker">All-year artists</p>'
                "<h2>Played in all 12 months</h2>"
                f'{_artist_row(stats["all_year_artist_details"], artist_images, overrides)}'
                "</section>"
            )

    parts.append(
        "<footer>"
        f"Generated {generated} · data: ListenBrainz (Last.fm import) · "
        f"times shown in {_esc(tz_name)} · "
        f'{_esc(stats["first_listen"] or "")} – {_esc(stats["last_listen"] or "")}'
        "</footer>"
    )
    parts.append("</div>")
    if total:
        parts.append(_story_overlay(stats, user, year, tz_name, artist_images, overrides, facts, personality))
    parts.append(BODY_SCRIPT)
    parts.append(STORY_SCRIPT)
    parts.append("</body></html>")
    return "\n".join(parts)
