"""Render the case study dashboard using the checked-in synthetic sales data."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parents[1]
data = pd.read_csv(root / 'data/pharmacy_sales_clean.csv')
sales = data.loc[data['quantity'] > 0].copy()
sales['month'] = sales['sale_date'].str[:7]
monthly = sales.groupby('month')['line_total'].sum()
cat = sales.groupby('category')['line_total'].sum().nlargest(5).sort_values()
fig = plt.figure(figsize=(8, 10), facecolor='white', layout=None)
fig.text(.12, .952, 'CareWell Pharmacy', fontsize=28, weight='bold', color='#251f21')
fig.text(.12, .916, 'Sales dashboard | Jan to Dec 2026 | Synthetic data', fontsize=13, color='#585254')
for x, n, label in [(.12, f'${sales.line_total.sum():,.0f}', 'Sales before returns (USD)'),
                    (.47, f'${data.line_total.sum():,.0f}', 'Net sales (USD)'),
                    (.74, f'{len(sales):,}', 'Purchases')]:
    fig.text(x, .865, n, fontsize=20, weight='bold', color='#251f21')
    fig.text(x, .841, label, fontsize=11, color='#585254')
ax = fig.add_axes([.12, .518, .80, .23])
ax.plot(range(12), monthly.values, marker='o', color='#367c6c', lw=2.2)
ax.set_xticks(range(12), list('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()))
ax.set_ylim(0, 16000)
ax.set_yticks([0, 4000, 8000, 12000, 16000])
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.set_title('Monthly sales before returns (USD)', loc='left', pad=15, fontsize=15, weight='semibold')
ax.grid(axis='y', alpha=.24)
ax = fig.add_axes([.40, .150, .52, .255])
bars = ax.barh(cat.index, cat.values, color=['#c1ded6'] * 4 + ['#73a89a'])
ax.bar_label(bars, labels=[f'${value:,.0f}' for value in cat], padding=6, fontsize=11)
ax.set_xlim(0, 36500)
ax.set_xticks([])
fig.text(.12, .436, 'Top five categories by sales before returns (USD)', fontsize=15, weight='semibold')
fig.text(.12, .086, 'Sales before returns are after discounts. Net sales deduct refunds.', fontsize=11, color='#585254')
fig.text(.12, .059, 'All figures are simulated; this is a guided case study, not client work.', fontsize=11, color='#585254')
for ax in fig.axes:
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, labelsize=11)
fig.savefig(root / 'dashboard.png', dpi=150)
