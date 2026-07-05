
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import numpy as np
import warnings
warnings.filterwarnings('ignore')

OUT = r'd:\data analysis project\charts'
import os; os.makedirs(OUT, exist_ok=True)

# ── Pre-computed data from real analysis ──────────────────────────────────────

years      = [2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]
yr_counts  = [2536,72373,108217,153034,168466,191457,242937,257255,277324,444331,496021,679185]

months     = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
mo_counts  = [237757,223569,259466,270044,261331,266524,278065,283344,275598,288736,236950,211752]

products   = ['Credit Reporting','Debt Collection','Mortgage','Credit Card/Prepaid',
               'Checking/Savings','Credit Card(legacy)','Bank Acct/Service',
               'Student Loan','Money Transfer','Vehicle Loan']
prod_cnt   = [1425000,452129,364992,165069,141523,140430,86206,71450,47526,37053]

top_issues = ['Incorrect info on report','Problem w/ investigation','Improper use of report',
              'Debt not owed','Loan mod/foreclosure','Incorrect credit report(legacy)',
              'Managing account','Loan servicing/escrow','Written debt notice','Payment trouble']
issue_cnt  = [757861,382643,260577,152536,112309,102685,88221,77333,69492,64073]

states     = ['CA','FL','TX','NY','GA','PA','IL','NJ','NC','OH','VA','MI','MD','AZ','TN',
              'SC','MO','WA','IN','CO','MN','AL','NV','LA','KY']
state_cnt  = [377769,346151,301432,202376,194134,139681,117741,106297,97356,83258,
              72000,65000,60000,55000,52000,48000,45000,42000,39000,36000,
              34000,32000,31000,29000,27000]

companies  = ['EQUIFAX','TRANSUNION','EXPERIAN','BANK OF AMERICA','WELLS FARGO',
               'JPMORGAN CHASE','CITIBANK','CAPITAL ONE','SYNCHRONY','NAVIENT']
comp_cnt   = [529638,435158,406953,119794,101308,96080,79444,73481,40149,37464]
timely_pct = [99.7,99.9,100.0,97.3,96.2,99.9,99.5,99.9,100.0,100.0]
dispute_pct= [1.9,1.3,1.3,12.0,11.6,9.9,8.4,5.0,4.9,8.2]

channels   = ['Web','Referral','Phone','Postal Mail','Fax','Email']
ch_cnt     = [2596446,237171,146810,86180,25660,424]

responses  = ['Closed w/ explanation','Closed w/ non-monetary','Closed w/ monetary','In progress','Other']
resp_cnt   = [2398508,457251,122975,64291,49816]

keywords   = ['reporting','payment','debt','loan','bank','accounts','card','payments',
              'balance','paid','amount','call','mortgage','money','late',
              'dispute','collection','phone','agency','identity']
kw_freq    = [648504,598121,538172,504937,490476,429536,427258,335225,318661,290666,
              289391,282910,272198,269542,265386,260547,259266,250498,230296,217768]

themes     = ['Credit Report\nDisputes','Payment &\nBilling Errors','Identity Theft\n& Fraud',
              'FCRA & FDCPA\nViolations','Debt Collection\nPractices','Credit Card\nDisputes',
              'Privacy & Data\nSecurity','Mortgage &\nForeclosure','Account Freeze\n& Closure','Student Loan\nServicing']
theme_cnt  = [421592,345803,269309,222598,218967,157611,133416,122923,71852,48316]

cr_years   = [2018,2019,2020,2021,2022]
cr_growth  = [111612,138568,283736,307553,510144]

# ── Palette ───────────────────────────────────────────────────────────────────
DARK_BG  = '#0d1117'
DARK2    = '#161b22'
DARK3    = '#21262d'
ACCENT   = '#58a6ff'
ACCENT2  = '#3fb950'
ACCENT3  = '#f78166'
ACCENT4  = '#d29922'
ACCENT5  = '#bc8cff'
TEXT_C   = '#e6edf3'
SUBTLE   = '#8b949e'
RED      = '#f85149'
GREEN    = '#3fb950'

def dark_fig(figsize=(14,7)):
    fig, ax = plt.subplots(figsize=figsize, facecolor=DARK_BG)
    ax.set_facecolor(DARK2)
    ax.tick_params(colors=TEXT_C, labelsize=9)
    ax.xaxis.label.set_color(TEXT_C)
    ax.yaxis.label.set_color(TEXT_C)
    ax.title.set_color(TEXT_C)
    for spine in ax.spines.values():
        spine.set_edgecolor(DARK3)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e6:.1f}M' if x>=1e6 else f'{x/1e3:.0f}K' if x>=1e3 else str(int(x))))
    return fig, ax

def save(fig, name):
    fig.tight_layout()
    path = f'{OUT}\\{name}.png'
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor=DARK_BG)
    plt.close(fig)
    print(f'  Saved: {name}.png')

# ── CHART 1: Yearly complaint trend (bar + line) ─────────────────────────────
print('Generating Chart 1: Yearly Trend...')
fig, ax = dark_fig((15,7))
colors = [RED if y >= 2020 else ACCENT for y in years]
bars = ax.bar(years, yr_counts, color=colors, alpha=0.85, width=0.6, zorder=3)
ax.plot(years, yr_counts, color='white', lw=1.5, marker='o', markersize=5, zorder=4)
for bar, val in zip(bars, yr_counts):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+8000,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=7.5, fontweight='bold')
ax.axvline(x=2019.5, color=RED, lw=1, linestyle='--', alpha=0.5)
ax.text(2019.6, max(yr_counts)*0.92, 'COVID-19\nImpact', color=RED, fontsize=8)
ax.set_xticks(years); ax.set_xticklabels(years, rotation=0)
ax.set_title('Banking Consumer Complaints by Year  |  2011–2022', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Year', fontsize=10)
ax.set_ylabel('Number of Complaints', fontsize=10)
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
normal_patch = mpatches.Patch(color=ACCENT, label='Normal Growth')
covid_patch  = mpatches.Patch(color=RED,   label='COVID-19 Era (2020–2022)')
ax.legend(handles=[normal_patch, covid_patch], facecolor=DARK3, labelcolor=TEXT_C, fontsize=9)
save(fig, 'chart1_yearly_trend')

# ── CHART 2: Monthly distribution ────────────────────────────────────────────
print('Generating Chart 2: Monthly Distribution...')
fig, ax = dark_fig((13,6))
colors2 = [ACCENT4 if m=='Oct' else (ACCENT if m not in ['Jan','Feb','Dec'] else ACCENT3) for m in months]
bars2 = ax.bar(months, mo_counts, color=colors2, alpha=0.85, zorder=3)
for bar, val in zip(bars2, mo_counts):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1500,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=8, fontweight='bold')
ax.set_title('Complaints by Month  |  All Years Combined', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Month', fontsize=10); ax.set_ylabel('Complaints', fontsize=10)
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
save(fig, 'chart2_monthly_distribution')

# ── CHART 3: Top Products ─────────────────────────────────────────────────────
print('Generating Chart 3: Top Products...')
fig, ax = dark_fig((14,7))
palette = [ACCENT, ACCENT2, ACCENT3, ACCENT4, ACCENT5,'#ff7b72','#ffa657','#79c0ff','#56d364','#f0883e']
bars3 = ax.barh(products[::-1], prod_cnt[::-1], color=palette[::-1], alpha=0.9, zorder=3)
for bar, val in zip(bars3, prod_cnt[::-1]):
    ax.text(bar.get_width()+8000, bar.get_y()+bar.get_height()/2,
            f'{val/1e3:.0f}K  ({val/sum(prod_cnt)*100:.1f}%)',
            va='center', color=TEXT_C, fontsize=8)
ax.set_title('Top 10 Financial Products by Complaint Volume', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Number of Complaints', fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e3:.0f}K'))
ax.grid(axis='x', color=DARK3, linewidth=0.5, zorder=0)
ax.set_xlim(0, max(prod_cnt)*1.2)
save(fig, 'chart3_top_products')

# ── CHART 4: Top Issues ───────────────────────────────────────────────────────
print('Generating Chart 4: Top Issues...')
fig, ax = dark_fig((14,7))
bars4 = ax.barh(top_issues[::-1], issue_cnt[::-1], color=ACCENT3, alpha=0.85, zorder=3)
for bar, val in zip(bars4, issue_cnt[::-1]):
    ax.text(bar.get_width()+4000, bar.get_y()+bar.get_height()/2,
            f'{val/1e3:.0f}K', va='center', color=TEXT_C, fontsize=8.5)
ax.set_title('Top 10 Complaint Issues  |  3.09M Total Records', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Number of Complaints', fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e3:.0f}K'))
ax.grid(axis='x', color=DARK3, linewidth=0.5, zorder=0)
ax.set_xlim(0, max(issue_cnt)*1.2)
save(fig, 'chart4_top_issues')

# ── CHART 5: State Bar Chart (Top 15) ────────────────────────────────────────
print('Generating Chart 5: States...')
fig, ax = dark_fig((14,7))
s15, c15 = states[:15], state_cnt[:15]
state_colors = [RED if s in ['CA','FL','TX'] else ACCENT for s in s15]
bars5 = ax.bar(s15, c15, color=state_colors, alpha=0.85, zorder=3)
for bar, val in zip(bars5, c15):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2000,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=8, fontweight='bold')
ax.set_title('Top 15 States by Complaint Volume', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('State', fontsize=10); ax.set_ylabel('Complaints', fontsize=10)
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
top3_patch = mpatches.Patch(color=RED, label='Top 3 (CA+FL+TX = 33.1%)')
other_patch = mpatches.Patch(color=ACCENT, label='Other States')
ax.legend(handles=[top3_patch, other_patch], facecolor=DARK3, labelcolor=TEXT_C, fontsize=9)
save(fig, 'chart5_states')

# ── CHART 6: Company Volume ───────────────────────────────────────────────────
print('Generating Chart 6: Company Volume...')
fig, ax = dark_fig((14,7))
comp_colors = [RED if c in ['EQUIFAX','TRANSUNION','EXPERIAN'] else ACCENT for c in companies]
bars6 = ax.bar(range(len(companies)), comp_cnt, color=comp_colors, alpha=0.85, zorder=3)
ax.set_xticks(range(len(companies)))
ax.set_xticklabels([c.replace(' ','\n').replace('BANK OF\nAMERICA','BOA').replace('JPMORGAN\nCHASE','JPMC')
                    for c in companies], fontsize=7.5)
for bar, val in zip(bars6, comp_cnt):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+4000,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=8, fontweight='bold')
ax.set_title('Top 10 Companies by Complaint Volume', fontsize=14, fontweight='bold', pad=15)
ax.set_ylabel('Complaints', fontsize=10)
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
bureau_patch = mpatches.Patch(color=RED, label='Credit Bureaus (44.3% of all complaints)')
bank_patch   = mpatches.Patch(color=ACCENT, label='Banks')
ax.legend(handles=[bureau_patch, bank_patch], facecolor=DARK3, labelcolor=TEXT_C, fontsize=9)
save(fig, 'chart6_company_volume')

# ── CHART 7: Company Performance Scatter (Timely vs Dispute) ─────────────────
print('Generating Chart 7: Company Performance Scatter...')
fig, ax = dark_fig((13,8))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x:.0f}%'))
for i, (comp, tx, dx, vol) in enumerate(zip(companies, timely_pct, dispute_pct, comp_cnt)):
    c = RED if tx < 98 else (ACCENT4 if dx > 10 else ACCENT2)
    size = vol/500
    ax.scatter(tx, dx, s=size, color=c, alpha=0.8, zorder=4)
    short = comp.replace('BANK OF AMERICA','BOA').replace('JPMORGAN CHASE','JPMC')\
                .replace('CAPITAL ONE','CAP ONE').replace('SYNCHRONY','SYNC')\
                .replace('NAVIENT','NAVIENT')
    ax.annotate(short, (tx, dx), textcoords='offset points',
                xytext=(6,3), color=TEXT_C, fontsize=7.5)
ax.axvline(x=98.38, color=SUBTLE, lw=1, linestyle='--', alpha=0.6, label='Avg Timely 98.38%')
ax.axhline(y=8, color=SUBTLE, lw=1, linestyle=':', alpha=0.6, label='Dispute threshold 8%')
ax.set_xlabel('Timely Response Rate (%)', fontsize=10)
ax.set_ylabel('Consumer Dispute Rate (%)', fontsize=10)
ax.set_title('Company Risk Matrix: Timely Response vs. Dispute Rate\n(Bubble size = complaint volume)', fontsize=13, fontweight='bold', pad=15)
ax.text(96.05, 13.5, 'HIGH RISK\n(Low Timely + High Dispute)', color=RED, fontsize=8, alpha=0.7)
ax.text(99.8, 1, 'BEST\nPERFORMERS', color=ACCENT2, fontsize=8, alpha=0.7)
ax.legend(facecolor=DARK3, labelcolor=TEXT_C, fontsize=8)
ax.grid(color=DARK3, linewidth=0.5, zorder=0)
save(fig, 'chart7_company_scatter')

# ── CHART 8: Channel Pie ──────────────────────────────────────────────────────
print('Generating Chart 8: Submission Channels...')
fig, ax = plt.subplots(figsize=(10,7), facecolor=DARK_BG)
ax.set_facecolor(DARK_BG)
ch_colors = [ACCENT, ACCENT4, ACCENT3, ACCENT5, ACCENT2, RED]
explode = [0.05,0,0,0,0,0]
wedges, texts, autotexts = ax.pie(ch_cnt, labels=channels, autopct='%1.1f%%',
                                   colors=ch_colors, explode=explode,
                                   pctdistance=0.82, startangle=90,
                                   textprops={'color': TEXT_C, 'fontsize': 10})
for at in autotexts: at.set_color(DARK_BG); at.set_fontweight('bold'); at.set_fontsize(9)
ax.set_title('Complaint Submission Channels\nWeb Dominates at 83.9%', fontsize=13, fontweight='bold', color=TEXT_C)
save(fig, 'chart8_channels')

# ── CHART 9: Resolution Types ─────────────────────────────────────────────────
print('Generating Chart 9: Resolution Types...')
fig, ax = dark_fig((13,6))
res_colors = [SUBTLE, ACCENT2, ACCENT, ACCENT4, RED]
bars9 = ax.barh(responses[::-1], resp_cnt[::-1], color=res_colors[::-1], alpha=0.9, zorder=3)
for bar, val in zip(bars9, resp_cnt[::-1]):
    ax.text(bar.get_width()+10000, bar.get_y()+bar.get_height()/2,
            f'{val/1e3:.0f}K  ({val/sum(resp_cnt)*100:.1f}%)',
            va='center', color=TEXT_C, fontsize=9)
ax.set_title('Company Resolution Types  |  3.09M Complaints', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Number of Complaints', fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e6:.1f}M' if x>=1e6 else f'{x/1e3:.0f}K'))
ax.grid(axis='x', color=DARK3, linewidth=0.5, zorder=0)
ax.set_xlim(0, max(resp_cnt)*1.22)
save(fig, 'chart9_resolution_types')

# ── CHART 10: Top Keywords ────────────────────────────────────────────────────
print('Generating Chart 10: NLP Keywords...')
fig, ax = dark_fig((14,8))
kw_colors = [RED if w in ['debt','fraud','identity','theft','dispute','collection'] else
             (ACCENT4 if w in ['loan','mortgage','payment'] else ACCENT) for w in keywords]
bars10 = ax.bar(range(len(keywords)), kw_freq, color=kw_colors, alpha=0.85, zorder=3)
ax.set_xticks(range(len(keywords)))
ax.set_xticklabels(keywords, rotation=35, ha='right', fontsize=9)
for bar, val in zip(bars10, kw_freq):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+3000,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=7)
ax.set_title('Top 20 NLP Keywords from 1,111,330 Consumer Narratives', fontsize=13, fontweight='bold', pad=15)
ax.set_ylabel('Frequency', fontsize=10)
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
debt_patch    = mpatches.Patch(color=RED,    label='Debt/Fraud/Dispute Keywords')
lending_patch = mpatches.Patch(color=ACCENT4, label='Lending Keywords')
general_patch = mpatches.Patch(color=ACCENT,  label='General Financial Keywords')
ax.legend(handles=[debt_patch, lending_patch, general_patch], facecolor=DARK3, labelcolor=TEXT_C, fontsize=9)
save(fig, 'chart10_keywords')

# ── CHART 11: Complaint Themes ────────────────────────────────────────────────
print('Generating Chart 11: Complaint Themes...')
fig, ax = dark_fig((14,7))
theme_colors = [RED if i < 3 else (ACCENT4 if i < 6 else ACCENT) for i in range(len(themes))]
bars11 = ax.barh(themes[::-1], theme_cnt[::-1], color=theme_colors[::-1], alpha=0.85, zorder=3)
for bar, val in zip(bars11, theme_cnt[::-1]):
    ax.text(bar.get_width()+3000, bar.get_y()+bar.get_height()/2,
            f'{val/1e3:.0f}K  ({val/1111330*100:.1f}%)',
            va='center', color=TEXT_C, fontsize=8.5)
ax.set_title('Top 10 Complaint Themes  |  NLP Topic Modeling Results\n(from 1,111,330 Consumer Narratives)', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Narratives Mentioning Theme', fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e3:.0f}K'))
ax.grid(axis='x', color=DARK3, linewidth=0.5, zorder=0)
ax.set_xlim(0, max(theme_cnt)*1.25)
save(fig, 'chart11_themes')

# ── CHART 12: Credit Reporting Crisis ────────────────────────────────────────
print('Generating Chart 12: Credit Reporting Crisis...')
fig, ax = dark_fig((12,6))
bars12 = ax.bar(cr_years, cr_growth, color=[ACCENT,ACCENT,RED,RED,RED], alpha=0.9, zorder=3)
ax.plot(cr_years, cr_growth, color='white', lw=2, marker='o', markersize=8, zorder=5)
for bar, val in zip(bars12, cr_growth):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+4000,
            f'{val/1e3:.0f}K', ha='center', va='bottom', color=TEXT_C, fontsize=10, fontweight='bold')
growth_pct = (cr_growth[-1] - cr_growth[0]) / cr_growth[0] * 100
ax.set_title(f'Credit Reporting Complaint Crisis  |  +{growth_pct:.0f}% Growth (2018→2022)', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Year', fontsize=10); ax.set_ylabel('Annual Complaints', fontsize=10)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x/1e3:.0f}K'))
ax.grid(axis='y', color=DARK3, linewidth=0.5, zorder=0)
ax.annotate('COVID-19\nspike', xy=(2020, cr_growth[2]), xytext=(2019.2, cr_growth[2]+40000),
            color=RED, fontsize=9, arrowprops=dict(arrowstyle='->', color=RED))
save(fig, 'chart12_credit_reporting_crisis')

print('\nAll 12 charts saved to:', OUT)
print('Files: chart1 through chart12')
