"""Layout and small HTML pieces shared by the app's pages. theme.py sets the colors."""

PAGE_STYLE = """
.block-container { max-width: 1120px; padding-top: 4.5rem; }  /* Clears Streamlit's top bar on the live app. */
.block-container > [data-testid="stVerticalBlock"] { position: relative; }
/* The moon sits on the same line as the tabs, at the right edge. */
[data-testid="stLayoutWrapper"]:has(> .st-key-theme-button) { position: absolute; top: 0; right: 0; width: auto; z-index: 10; }
.st-key-theme-button, .st-key-theme-button div { width: auto; }
.stApp .st-key-theme-button button { border: 0 !important; background: none !important; width: 40px; height: 40px;
  min-height: 0; padding: 0; justify-content: center; gap: 0; border-radius: 10px; }
.stApp .st-key-theme-button button:hover { background: var(--line) !important; }
.st-key-theme-button button :is(div, span) { margin: 0; gap: 0; }
/* Show only the moon, but keep the label for screen readers. */
.st-key-theme-button button [data-testid="stMarkdownContainer"] { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
h1 { font-size: clamp(1.8rem, 5vw, 2.35rem) !important; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 18px 20px; height: 100%; box-sizing: border-box; color: var(--text); }
.card h4 { margin: 0; padding: 0; font-size: 1.05rem; font-weight: 600; }
.muted { color: var(--muted); font-size: 0.88rem; line-height: 1.45; }
.cards { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(225px, 1fr)); }
.findings { grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); }
.top { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; margin-bottom: 14px; }
.chip { font-size: 0.78rem; font-weight: 600; padding: 3px 10px; border-radius: 99px; white-space: nowrap; }
.chip.good { background: var(--good-bg); color: var(--good); }
.chip.bad { background: var(--bad-bg); color: var(--bad); }
.row { display: flex; justify-content: space-between; font-size: 0.9rem; margin: 10px 0 5px; }
.row b { font-variant-numeric: tabular-nums; }
.card h4 + p.muted { margin: 8px 0 0; }
.card p.muted + p.muted { margin: 6px 0 0; }
.muted b { color: var(--text); }
.rounds { display: grid; grid-template-columns: auto repeat(4, minmax(0, 1fr)); gap: 8px;
  align-items: center; text-align: center; font-size: 0.86rem; }
.rounds b { font-weight: 600; font-size: 0.8rem; line-height: 1.2; }
.rounds span { background: var(--tile); color: var(--tile-text); border-radius: 8px; padding: 9px 2px; }
.rounds .test { background: #F0475B; color: #1A0508; font-weight: 700; }
.steps { display: grid; gap: 10px; }
.step { display: flex; gap: 16px; align-items: flex-start; padding: 14px 18px; }
.step .number { flex: none; width: 30px; height: 30px; border-radius: 50%; background: #F0475B;
  color: #1A0508; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.step p.muted, .step h4 + p.muted { margin: 3px 0 0; }
.patient { text-align: center; padding-top: 34px; }
.patient img { width: 352px; max-width: 100%; }
.patient .float { animation: float 3.2s ease-in-out infinite; }
.patient .jump { animation: jump 0.8s ease-out 1; transform-origin: 50% 100%; }
.patient .shadow { width: 92px; height: 12px; margin: 6px auto 0; border-radius: 50%;
  background: var(--shadow); opacity: 0.45; animation: shadow 3.2s ease-in-out infinite; }
@keyframes float { 50% { transform: translateY(-10px); } }
@keyframes shadow { 50% { transform: scaleX(0.8); opacity: 0.3; } }
@keyframes jump {
  15% { transform: scale(1.1, 0.86); }
  45% { transform: translateY(-34px) scale(0.95, 1.07) rotate(-3deg); }
  75% { transform: scale(1.07, 0.92); }
  100% { transform: none; }
}
@media (prefers-reduced-motion: reduce) {
  .patient .float, .patient .jump, .patient .shadow { animation: none; }
}
.track { background: var(--line); border-radius: 99px; height: 8px; overflow: hidden; }
.track i { display: block; height: 100%; background: var(--bar); border-radius: 99px; }
.card .range { color: var(--muted); font-size: 0.8rem; margin: 5px 0 0; }
.call { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 2px 12px; border-radius: 10px; padding: 10px 14px; font-weight: 700; margin-bottom: 14px; }
.call.yes { background: #F2B035; color: #231800; }
.call.no { background: #2BB39E; color: #04211C; }
.scale { position: relative; height: 10px; border-radius: 99px;
  background: linear-gradient(to right, #1FA38F, var(--line) 50%, #D9822B); }
.scale::before { content: ""; position: absolute; left: 50%; top: -4px; width: 2px; height: 18px; background: var(--muted); }
.scale i { position: absolute; top: 50%; width: 20px; height: 20px; border-radius: 50%;
  transform: translate(-50%, -50%); background: #FFFFFF; border: 3px solid var(--knob); box-sizing: border-box; }
.push { display: grid; grid-template-columns: 46% 1fr 1fr; align-items: center;
  font-size: 0.86rem; line-height: 1.25; margin: 8px 0; }
.push .left { display: flex; justify-content: flex-end; border-right: 1px solid var(--axis); min-height: 12px; }
.push i { display: block; height: 10px; }
.push .down { background: #1FA38F; border-radius: 4px 0 0 4px; }
.push .up { background: #D9822B; border-radius: 0 4px 4px 0; }
.push .key { color: var(--muted); font-size: 0.78rem; padding: 0 6px; }
"""


def meter(label, share, low, high):
    """Return a labelled bar that fills from 0% to 100%, with its likely range below."""
    return (
        f'<div class="row"><span>{label}</span><b>{share:.0%}</b></div>'
        f'<div class="track"><i style="width:{share:.0%}"></i></div>'
        f'<p class="range">Likely {low:.0%} to {high:.0%}</p>'
    )
