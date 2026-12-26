"""Colors and small HTML pieces shared by both pages of the app."""

PAGE_STYLE = """
<style>
.block-container { max-width: 1120px; padding-top: 2.5rem; }
.card { background: #141B2D; border: 1px solid #2A3550; border-radius: 14px;
  padding: 18px 20px; height: 100%; box-sizing: border-box; color: #E8ECF5; }
.card h4 { margin: 0; padding: 0; font-size: 1.05rem; font-weight: 600; }
.muted { color: #A9B4CC; font-size: 0.88rem; line-height: 1.45; }
.cards { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(225px, 1fr)); }
.top { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; margin-bottom: 14px; }
.chip { font-size: 0.78rem; font-weight: 600; padding: 3px 10px; border-radius: 99px; white-space: nowrap; }
.chip.good { background: #12372F; color: #7FE3CF; }
.chip.bad { background: #43202A; color: #FFA9B4; }
.row { display: flex; justify-content: space-between; font-size: 0.9rem; margin: 10px 0 5px; }
.row b { font-variant-numeric: tabular-nums; }
.track { background: #2A3550; border-radius: 99px; height: 8px; overflow: hidden; }
.track i { display: block; height: 100%; background: #5B9BF5; border-radius: 99px; }
.call { border-radius: 10px; padding: 10px 14px; font-weight: 700; margin-bottom: 14px; }
.call.yes { background: #F2B035; color: #231800; }
.call.no { background: #2BB39E; color: #04211C; }
.big { font-size: 3.4rem; font-weight: 700; line-height: 1; margin: 4px 0 12px; }
.push { display: grid; grid-template-columns: 46% 1fr 1fr; align-items: center;
  font-size: 0.86rem; line-height: 1.25; margin: 8px 0; }
.push .left { display: flex; justify-content: flex-end; border-right: 1px solid #6B7894; min-height: 12px; }
.push i { display: block; height: 10px; }
.push .down { background: #1FA38F; border-radius: 4px 0 0 4px; }
.push .up { background: #D9822B; border-radius: 0 4px 4px 0; }
.push .key { color: #A9B4CC; font-size: 0.78rem; padding: 0 6px; }
</style>
"""


def meter(label, share):
    """Return a labelled bar that fills from 0% to 100%."""
    return (
        f'<div class="row"><span>{label}</span><b>{share:.0%}</b></div>'
        f'<div class="track"><i style="width:{share:.0%}"></i></div>'
    )
