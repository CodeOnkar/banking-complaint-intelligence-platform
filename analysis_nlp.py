
import pandas as pd
import numpy as np
import re
import sys
import warnings
from collections import Counter
warnings.filterwarnings('ignore')

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

PATH = r'd:\data analysis project\complaints.csv\complaints.csv'
CHUNKSIZE = 150_000

COLS = ['Company', 'Timely response?', 'Consumer disputed?',
        'Company response to consumer', 'Consumer complaint narrative',
        'Submitted via']

DTYPES = {
    'Company': 'category', 'Submitted via': 'category',
    'Company response to consumer': 'category',
    'Timely response?': 'category', 'Consumer disputed?': 'category',
}

print("Loading data...")
chunks = []
total = 0
for i, chunk in enumerate(pd.read_csv(PATH, usecols=COLS, dtype=DTYPES,
                                       chunksize=CHUNKSIZE, low_memory=True)):
    chunks.append(chunk)
    total += len(chunk)
    if (i+1) % 10 == 0:
        print(f"  {total:,} rows...")

df = pd.concat(chunks, ignore_index=True)
del chunks
import gc; gc.collect()
print(f"Loaded: {len(df):,} rows\n")

# ============================================================
# BEST / WORST COMPANIES
# ============================================================
print("=" * 70)
print("COMPANY PERFORMANCE RANKINGS")
print("=" * 70)

top20 = df['Company'].value_counts().head(20).index
df20 = df[df['Company'].isin(top20)].copy()
df20['_timely']   = (df20['Timely response?'] == 'Yes').astype('int8')
df20['_disputed'] = (df20['Consumer disputed?'] == 'Yes').astype('int8')
df20['_monetary'] = (df20['Company response to consumer'] == 'Closed with monetary relief').astype('int8')

grp = df20.groupby('Company', observed=True)
comp_perf = pd.DataFrame({
    'volume':       grp.size(),
    'timely_sum':   grp['_timely'].sum(),
    'disp_sum':     grp['_disputed'].sum(),
    'mon_sum':      grp['_monetary'].sum(),
})
comp_perf['timely_rate']  = (comp_perf['timely_sum']  / comp_perf['volume'] * 100).round(1)
comp_perf['dispute_rate'] = (comp_perf['disp_sum']    / comp_perf['volume'] * 100).round(1)
comp_perf['monetary_rate']= (comp_perf['mon_sum']     / comp_perf['volume'] * 100).round(1)

print("\nBest Performing Companies (Highest Timely Response Rate):")
for comp, row in comp_perf.nlargest(5, 'timely_rate').iterrows():
    print(f"  [BEST] {str(comp)[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

print("\nWorst Performing Companies (Lowest Timely Response Rate):")
for comp, row in comp_perf.nsmallest(5, 'timely_rate').iterrows():
    print(f"  [WORST] {str(comp)[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

print("\nHighest Dispute Rate Companies:")
for comp, row in comp_perf.nlargest(5, 'dispute_rate').iterrows():
    print(f"  [HIGH DISPUTE] {str(comp)[:50]}: Dispute={row['dispute_rate']}%, Volume={int(row['volume']):,}")

print("\nHighest Monetary Relief Rate Companies:")
for comp, row in comp_perf.nlargest(5, 'monetary_rate').iterrows():
    print(f"  [MONETARY] {str(comp)[:50]}: Monetary Relief={row['monetary_rate']}%, Volume={int(row['volume']):,}")

# ============================================================
# SECTION 5 & 6: NLP ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTIONS 5 & 6: NLP ANALYSIS")
print("=" * 70)

narratives = df['Consumer complaint narrative'].dropna()
narr_count = len(narratives)
print(f"\nNarratives available: {narr_count:,}")

stop_words = set([
    'the','a','an','and','or','but','in','on','at','to','for','of','with',
    'by','is','was','are','were','be','been','being','have','has','had',
    'do','does','did','will','would','could','should','may','might','shall',
    'can','this','that','these','those','i','me','my','we','our','you',
    'your','they','their','it','its','he','she','him','her','not','no',
    'from','as','into','about','which','when','what','who','how','if','then',
    'so','than','more','also','any','all','one','out','up','there','after',
    'before','just','said','per','am','us','don','didn','hasn','isn','wasn',
    'each','some','other','such','over','under','same','only','again',
    'further','very','even','still','back','since','through','during','within',
    'between','both','few','while','without','sent','get','got','two','three',
    'four','five','told','called','know','make','made','states','state',
    'company','consumer','complaint','please','because','however','never',
    'now','new','like','well','many','see','go','put','set','let','yes',
    'date','contact','file','filed','provide','provided','take','received',
    'letter','time','days','months','years','day','month','year','number','name',
    'report','account','information','response','credit'
])

print("Counting keywords (this may take a few minutes)...")
word_freq = Counter()
narr_list = narratives.tolist()
BATCH = 50_000
for i in range(0, len(narr_list), BATCH):
    for text in narr_list[i:i+BATCH]:
        t = re.sub(r'xxxx+', ' ', str(text).lower())
        t = re.sub(r'[^a-z\s]', ' ', t)
        words = [w for w in t.split() if len(w) > 3 and w not in stop_words]
        word_freq.update(words)
    if (i + BATCH) % 200_000 == 0 or (i + BATCH) >= len(narr_list):
        print(f"  {min(i+BATCH, len(narr_list)):,} / {len(narr_list):,} processed...")

print("\nTOP 40 KEYWORDS:")
print(f"{'Rank':<5} {'Keyword':<30} {'Frequency':>12}")
print("-" * 50)
for rank, (word, freq) in enumerate(word_freq.most_common(40), 1):
    print(f"{rank:<5} {word:<30} {freq:>12,}")

# Pain Point Categorization
print("\n" + "=" * 70)
print("PAIN POINT CATEGORIES (Vectorized str.contains)")
print("=" * 70)

narr_series = pd.Series(narr_list, dtype=str).str.lower().fillna('')

pain_patterns = {
    'Fraud & Identity Theft':      r'fraud|identity|theft|stolen|unauthorized|scam|fraudulent',
    'Credit Reporting Errors':     r'inaccurate|incorrect report|bureau|fcra|equifax|transunion|experian',
    'Debt Collection Harassment':  r'collection|collector|harass|validate debt|cease|fdcpa',
    'Loan & Mortgage Issues':      r'mortgage|foreclosure|modification|forbearance|servicer|loan',
    'Billing & Fee Disputes':      r'billing|overdraft|interest rate|penalty|fees|statement',
    'Account Management Issues':   r'account closed|account frozen|blocked account|access denied',
    'Customer Service Failure':    r'ignored|no response|unresolved|supervisor|callback|hold',
    'Data Privacy Concerns':       r'privacy|data breach|consent|disclosed|third party',
    'Student Loan Issues':         r'student loan|repayment plan|deferment|forgiveness|navient',
    'Credit Card Problems':        r'credit card|chargeback|reward point|refund|dispute',
}

print(f"\n{'Category':<35} {'Count':>10} {'% Narratives':>13}")
print("-" * 60)
for cat, pattern in pain_patterns.items():
    cnt = narr_series.str.contains(pattern, regex=True, na=False).sum()
    pct = cnt / narr_count * 100
    print(f"{cat:<35} {cnt:>10,} {pct:>12.1f}%")

# Theme Detection
print("\n" + "=" * 70)
print("TOP 10 COMPLAINT THEMES")
print("=" * 70)

themes = {
    'Identity Theft & Fraud':       r'fraud|identity theft|stolen|scam|unauthorized',
    'Credit Report Disputes':       r'dispute|inaccurate|incorrect|remove account|bureau',
    'Debt Collection Practices':    r'collection|collector|harass|validate|cease|desist',
    'Mortgage & Foreclosure':       r'mortgage|foreclosure|modification|forbearance|escrow',
    'Account Freeze & Closure':     r'account closed|frozen|blocked|access|restriction',
    'Payment & Billing Errors':     r'payment|billing|overdraft|penalty|interest',
    'Privacy & Data Security':      r'privacy|data breach|consent|disclosed|personal info',
    'Student Loan Servicing':       r'student loan|repayment|forgiveness|deferment',
    'Credit Card Disputes':         r'credit card|chargeback|reward|merchant|refund',
    'FCRA & FDCPA Violations':      r'fcra|fdcpa|violation|rights|section 6|statute',
}

print(f"\n{'Theme':<35} {'Count':>10} {'% Narratives':>13}")
print("-" * 60)
for theme, pattern in themes.items():
    cnt = narr_series.str.contains(pattern, regex=True, na=False).sum()
    pct = cnt / narr_count * 100
    print(f"{theme:<35} {cnt:>10,} {pct:>12.1f}%")

print("\n=== NLP COMPLETE ===")
