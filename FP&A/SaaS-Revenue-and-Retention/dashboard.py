# Author and portfolio owner - Divya Pradip Patil
"""Render an offline, script-free management report with segment filters."""
from html import escape
from pathlib import Path
from datetime import date

CLOSE = '2026-09-01'


def total(rows, key):
    return sum(r[key] for r in rows)


def usd(n):
    return ('-' if n < 0 else '') + f'${abs(n):,.0f}'


def millions(n):
    return ('-' if n < 0 else '') + f'${abs(n)/1e6:.2f}M'


def trend(actual, plan):
    months = sorted({i['month'] for i in plan})
    traces = []
    for data in (plan, actual):
        traces.append([12 * sum(x['ending'] for x in data if x['month'] == m)
                       for m in months if m <= CLOSE])
    lo = min(map(min, traces))
    hi = max(map(max, traces))
    pad = max(50000, (hi-lo)*.13)
    lo, hi = lo-pad, hi+pad
    x = lambda i: 67 + i*53
    y = lambda n: 161 - 142*(n-lo)/(hi-lo)
    parts = ['<svg viewBox="0 0 516 199" role="img" aria-label="Monthly ARR against budget in 2026">']
    for i in range(4):
        v = lo+(hi-lo)*i/3
        parts += [f'<path d="M62 {y(v)} H497" stroke="#dde5e7"/>',
                  f'<text x="54" y="{y(v)+4}" text-anchor="end">{millions(v)}</text>']
    for i, m in enumerate(months[:9]):
        parts.append(f'<text x="{x(i)}" y="187" text-anchor="middle">{date.fromisoformat(m):%b}</text>')
    for data, color, dash in zip(traces, ['#b7762d', '#006c6b'], ['6 5','none']):
        points = ' '.join(f'{x(i)},{y(v)}' for i,v in enumerate(data))
        parts += [f'<polyline fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" points="{points}"/>',
                  f'<circle cx="{x(8)}" cy="{y(data[-1])}" r="4" fill="{color}"/>']
    return ''.join(parts) + '</svg>'


def bridge(rows):
    labels = {'new_sales':'New business', 'expansion':'Expansion',
              'contraction':'Contraction', 'churn':'Churn'}
    scale = max(abs(total(rows, k)) for k in labels) or 1
    parts = []
    for k, label in labels.items():
        n = total(rows, k)
        side = 'pos' if n >= 0 else 'neg'
        parts.append(f'<div class="driver"><span>{label}</span><div class="track">'
                     f'<i class="{side}" style="width:{49*abs(n)/scale:.2f}%"></i></div>'
                     f'<b class="{side}">{usd(n)}</b></div>')
    return ''.join(parts)


def account_rows(rows):
    out = []
    for r in rows:
        due = date.fromisoformat(r['due_month']).strftime('%b')
        customer, segment = escape(r['customer_id']), escape(r['segment'])
        out.append(f"""<tr><td>{customer}</td><td>{segment}</td><td>{due}</td>
            <td>{r['utilization_pct']}%</td><td>{usd(r['due_arr'])}</td>
            <td>{r['loss_rate_pct']:.2f}%</td><td>{usd(r['exposure_arr'])}</td></tr>""")
    return ''.join(out)


def panel(data, segment, index):
    def rows(key, month=None):
        return [r for r in data[key] if (not index or r['segment'] == segment)
                and (month is None or r['month'] == month)]

    b = rows('arr_bridge')
    sep, gap = total(b,'sep_actual'), total(b,'variance')
    c = rows('retention',CLOSE)
    nrr = total(c,'retained_mrr')/total(c,'cohort_mrr')
    grr = total(c,'gross_retained_mrr')/total(c,'cohort_mrr')
    gl = rows('ledger_reconciliation',CLOSE)
    queue = rows('renewal_queue')
    risk = total(queue[:15],'exposure_arr')
    forecast = [r for r in rows('quarterly_outlook') if r['origin']==CLOSE]
    base, driver, plan = [total(forecast,k) for k in ('benchmark_arr','driver_arr','planned_arr')]
    hist = rows('backtest')
    wape = lambda k: total(hist,k)/total(hist,'actual_arr')
    style = 'pos' if gap>=0 else 'neg'
    chart = trend(rows('monthly_mrr'), rows('plan_mrr'))
    history = data['screening_test']
    loss = total(history,'churn_arr')
    note = ''
    if index == 0 and loss:
        note = (f'<p><b>Historical check</b> &nbsp; With 15 reviews each quarter, the exposure ranking '
                f"flagged {total(history,'risk_top15_arr')/loss:.1%} of subsequently lost ARR across Q1-Q3. "
                f"Ranking by size flagged {total(history,'size_top15_arr')/loss:.1%}. "
                'These figures measure identification only.</p>')
    return f"""
    <section class="panel p{index}" aria-label="{segment}">
    <div class="metrics">
      <div>September ARR<strong>{millions(sep)}</strong><small>Budget {millions(total(b,'sep_plan'))}</small></div>
      <div>Variance to budget<strong class="{style}">{usd(gap)}</strong><small>{gap/total(b,'sep_plan'):+.1%} vs. plan</small></div>
      <div>Net retention<strong>{nrr:.1%}</strong><small>Gross retention {grr:.1%} | 12 months</small></div>
      <div>December outlook<strong>{millions(base)}</strong><small>{millions(base-plan)} vs. year-end plan</small></div>
    </div>
    <div class="pair">
      <article><h2>Annual recurring revenue</h2>
       <p class="legend"><b>- Actual</b> &nbsp;&nbsp; <em>- - Budget</em> &nbsp; | &nbsp; Month-end, USD</p>{chart}</article>
      <article><h2>What explains the September gap?</h2><p>January-September movements, annualized</p>
       {bridge(b)}<div class="sum"><span>Net impact on ARR</span><b class="{style}">{usd(gap)}</b></div>
      </article>
    </div>
    <div class="pair">
     <article><h2>From contracts to revenue</h2>
      <p>September close | monthly dollars</p>
      <div class="line">Recurring subscription revenue <b>{usd(total(gl,'recurring_gl'))}</b></div>
      <div class="line">Service credits <b>{usd(total(gl,'credits'))}</b></div>
      <div class="line">Implementation services <b>{usd(total(gl,'services'))}</b></div>
      <div class="sum">Reported revenue <b>{usd(total(gl,'reported_revenue'))}</b></div>
      <small>Contract MRR less recurring GL &nbsp; {usd(total(gl,'residual'))}</small>
     </article>
     <article><h2>Which forecast should guide Q4?</h2>
      <p>December exit ARR | prior three quarters tested</p>
      <div class="line">Approved plan <b>{usd(plan)}</b></div>
      <div class="line">Renewal model | WAPE {wape('driver_error'):.2%} <b>{usd(driver)}</b></div>
      <div class="line">Prior-quarter trend | WAPE {wape('benchmark_error'):.2%} <b>{usd(base)}</b></div>
      <div class="sum">Planning case vs. plan <b>{usd(base-plan)}</b></div>
      <small>The portfolio uses the prior-quarter trend across all segments.</small>
     </article>
    </div>
    <article class="queue"><h2>Q4 renewal priorities <span>{len(queue)} accounts</span></h2>
     <p>Top 15 in this view represent {usd(risk)} of estimated churn exposure, or
        {risk/total(queue,'exposure_arr'):.1%} of the total. Actual losses and recoveries remain uncertain.</p>
     <div class="scroll"><table><thead><tr><th>Account</th><th>Segment</th><th>Due</th>
     <th>Usage</th><th>ARR due</th><th>Loss rate</th><th>Exposure</th></tr></thead>
     <tbody>{account_rows(queue[:5])}</tbody></table>
     <details><summary>Show the remaining 10 priority accounts</summary><table>
     <thead><tr><th>Account</th><th>Segment</th><th>Due</th><th>Usage</th><th>ARR due</th><th>Loss rate</th><th>Exposure</th></tr></thead>
     <tbody>{account_rows(queue[5:15])}</tbody></table></details></div>
     {note}
     <small>Loss rates combine past results by segment and usage with an allowance for small samples.
     Full ranking in renewal_queue.csv.</small>
    </article>
    </section>"""


def render(data):
    segments = ['Portfolio', 'Enterprise', 'Mid-market', 'Small business']
    controls, labels, panels, styles = [], [], [], []
    for i, segment in enumerate(segments):
        checked = 'checked' if i == 0 else ''
        controls.append(f'<input type="radio" name="view" id="s{i}" {checked}>')
        labels.append(f'<label for="s{i}">{segment}</label>')
        panels.append(panel(data,segment,i))
        styles.append(f'#s{i}:checked ~ .p{i} {{display:block}}'
                      f'#s{i}:checked ~ nav label[for=s{i}] {{background:#12334a;color:white}}'
                      f'#s{i}:focus-visible ~ nav label[for=s{i}] {{outline:3px solid #b7762d}}')
    css = (Path(__file__).parent / 'style.css').read_text(encoding='utf-8')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="author" content="Divya Pradip Patil"><meta name="owner" content="Divya Pradip Patil">
    <title>Pineworth Cloud | September revenue review</title>
    <style>{css}{''.join(styles)}</style></head><body>
    <main><header><div>PINEWORTH CLOUD &nbsp; / &nbsp; FINANCIAL PLANNING &amp; ANALYSIS</div>
    <span>SEPTEMBER 2026 &nbsp; | &nbsp; SIMULATED DATA</span></header>
    <h1>Revenue and retention review</h1>{''.join(controls)}
    <nav aria-label="Select segment">{''.join(labels)}</nav>{''.join(panels)}
    <footer>Divya Pradip Patil &nbsp; / &nbsp; FP&amp;A portfolio &nbsp; | &nbsp; ARR equals 12 times closing subscription MRR.
    WAPE is the sum of absolute segment forecast errors divided by total actual ARR across the test windows.</footer>
    </main></body></html>"""
