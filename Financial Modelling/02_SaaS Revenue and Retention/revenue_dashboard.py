# Portfolio - Divya Pradip Patil
# Create a simple HTML report from the SQL results
from html import escape
from pathlib import Path
from datetime import date

CLOSE = '2026-09-01'


def total(rows, column):
    return sum(row[column] for row in rows)


def usd(value):
    return ('-' if value < 0 else '') + f'${abs(value):,.0f}'


def table(headers, rows):
    # Use the same table format for all the sections
    heading = ''.join(f'<th>{escape(str(h))}</th>' for h in headers)
    body = ''
    for row in rows:
        body += '<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in row) + '</tr>'
    return f'<table><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table>'


def panel(data, segment, index):
    # Filter the rows for the selected segment, or keep all for the portfolio
    def rows(name):
        return [r for r in data[name] if index == 0 or r['segment'] == segment]

    b = rows('arr_bridge')
    actual = total(b, 'sep_actual')
    budget = total(b, 'sep_plan')
    retention = [r for r in rows('retention') if r['month'] == CLOSE]
    opening = total(retention, 'cohort_mrr')
    nrr = total(retention, 'retained_mrr') / opening
    grr = total(retention, 'gross_retained_mrr') / opening
    summary = table(['Measure', 'September 2026'], [
        ['Actual ARR', usd(actual)],
        ['Budget ARR', usd(budget)],
        ['ARR variance', usd(actual - budget)],
        ['Net revenue retention (NRR)', f'{nrr:.2%}'],
        ['Gross revenue retention (GRR)', f'{grr:.2%}']
    ])

    # Compare closing ARR for each month of the current year
    months = sorted({r['month'] for r in rows('plan_mrr') if r['month'] <= CLOSE})
    monthly_rows = []
    for month in months:
        plan = 12 * total([r for r in rows('plan_mrr') if r['month'] == month], 'ending')
        latest = 12 * total([r for r in rows('monthly_mrr') if r['month'] == month], 'ending')
        monthly_rows.append([date.fromisoformat(month).strftime('%b'), usd(plan), usd(latest), usd(latest - plan)])
    monthly = table(['Month', 'Budget ARR', 'Actual ARR', 'Variance'], monthly_rows)

    # The four drivers explain the full September variance
    bridge_rows = []
    for label, key in [('New customers', 'new_sales'), ('Expansion', 'expansion'),
                       ('Contraction', 'contraction'), ('Churn', 'churn')]:
        bridge_rows.append([label, usd(total(b, key))])
    bridge_rows.append(['Total variance', usd(actual - budget)])
    bridge = table(['ARR driver', 'Actual less budget'], bridge_rows)

    # MRR excludes one-time revenue and service credits
    gl = [r for r in rows('ledger_reconciliation') if r['month'] == CLOSE]
    reconciliation = table(['September revenue (USD)', 'USD'], [
        ['Recurring subscriptions (MRR)', usd(total(gl, 'recurring_gl'))],
        ['Service credits', usd(total(gl, 'credits'))],
        ['Implementation services', usd(total(gl, 'services'))],
        ['Total reported revenue', usd(total(gl, 'reported_revenue'))],
        ['Contract MRR less recurring GL', usd(total(gl, 'residual'))]
    ])

    # WAPE = total absolute forecast error divided by total actual ARR
    forecast = [r for r in rows('quarterly_outlook') if r['origin'] == CLOSE]
    history = rows('backtest')
    history_actual = total(history, 'actual_arr')
    trend_error = total(history, 'benchmark_error') / history_actual
    renewal_error = total(history, 'driver_error') / history_actual
    trend = total(forecast, 'benchmark_arr')
    renewal = total(forecast, 'driver_arr')
    plan = total(forecast, 'planned_arr')
    outlook = table(['Year-end ARR', 'Forecast', 'Backtest WAPE'], [
        ['Budget', usd(plan), '-'],
        ['Prior-quarter trend (planning case)', usd(trend), f'{trend_error:.2%}'],
        ['Renewal-based forecast', usd(renewal), f'{renewal_error:.2%}'],
        ['Planning case vs budget', usd(trend - plan), '-']
    ])

    # Rank customers by estimated ARR at risk and show the first 15
    queue = rows('renewal_queue')
    top = queue[:15]
    exposure = total(top, 'exposure_arr')
    share = exposure / total(queue, 'exposure_arr')
    accounts = table(['Account', 'Segment', 'Due', 'Usage', 'ARR due', 'Loss rate', 'Exposure'], [
        [r['customer_id'], r['segment'], date.fromisoformat(r['due_month']).strftime('%b'),
         f"{r['utilization_pct']}%", usd(r['due_arr']), f"{r['loss_rate_pct']:.2f}%",
         usd(r['exposure_arr'])] for r in top
    ])

    return f"""
    <section class="panel p{index}">
      <h2>{escape(segment)} - September close</h2>{summary}
      <h2>2026 monthly ARR vs budget</h2>{monthly}
      <h2>ARR variance by driver</h2>{bridge}
      <p>Expansion means higher subscription revenue, contraction means lower revenue and churn means lost subscriptions.</p>
      <h2>Revenue reconciliation</h2>{reconciliation}
      <h2>December 2026 outlook</h2>{outlook}
      <p>WAPE measures total absolute forecast error divided by total actual ARR. The portfolio uses the trend forecast for all segments.</p>
      <h2>Q4 renewal priorities</h2>
      <p>{len(queue)} renewals due. The top 15 accounts in this view represent {usd(exposure)}
         ({share:.1%}) of estimated churn exposure in this view.</p>
      {accounts}
      <p>Exposure = ARR due × estimated historical loss rate.
         It is not guaranteed churn or savings. See renewal_queue.csv for the complete ranking.</p>
    </section>"""


def render(data):
    # Radio buttons switch between the portfolio and the three segments
    segments = ['Portfolio', 'Enterprise', 'Mid-market', 'Small business']
    buttons, panels, rules = [], [], []
    for i, segment in enumerate(segments):
        checked = 'checked' if i == 0 else ''
        buttons.append(f'<input type="radio" name="view" id="s{i}" {checked}>'
                       f'<label for="s{i}">{segment}</label>')
        panels.append(panel(data, segment, i))
        rules.append(f'#s{i}:checked ~ .p{i} {{display:block}}')

    css = (Path(__file__).parent / 'style.css').read_text(encoding='utf-8')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Divya Pradip Patil">
<title>Revenue and retention review</title>
<style>{css}{''.join(rules)}</style></head>
<body><main>
<h1>Pineworth Cloud - Revenue and retention</h1>
<p>September 2026 | Simulated company | USD | Divya Pradip Patil</p>
<p>ARR = monthly recurring revenue (MRR) × 12. NRR includes expansion; GRR excludes it. Both use the same starting customers.</p>
<p>Select Portfolio for all customers or a segment to view its results:</p>
{''.join(buttons)}
{''.join(panels)}
</main></body></html>"""
