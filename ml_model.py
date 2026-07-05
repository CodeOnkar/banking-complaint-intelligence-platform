
import sys
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import re
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, confusion_matrix,
                             accuracy_score, ConfusionMatrixDisplay)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
import gc

OUT_CHARTS = r'd:\data analysis project\charts'
PATH = r'd:\data analysis project\complaints.csv\complaints.csv'

print("=" * 65)
print("ML MODEL: COMPLAINT CATEGORY PREDICTOR")
print("TF-IDF + Logistic Regression | scikit-learn")
print("=" * 65)

# ── Load only narrative + product columns ─────────────────────────
print("\nLoading data...")
COLS = ['Consumer complaint narrative', 'Product']
chunks = []
for chunk in pd.read_csv(PATH, usecols=COLS, chunksize=100_000, low_memory=True):
    chunk = chunk.dropna(subset=['Consumer complaint narrative', 'Product'])
    chunks.append(chunk)
df = pd.concat(chunks, ignore_index=True)
del chunks; gc.collect()

print(f"Records with narratives: {len(df):,}")

# ── Simplify product labels (group legacy categories) ─────────────
def simplify_product(p):
    p = str(p).lower()
    if 'credit reporting' in p or 'credit repair' in p: return 'Credit Reporting'
    if 'debt collection' in p:                           return 'Debt Collection'
    if 'mortgage' in p:                                  return 'Mortgage'
    if 'credit card' in p or 'prepaid card' in p:        return 'Credit Card'
    if 'checking' in p or 'savings' in p or 'bank account' in p: return 'Checking/Savings'
    if 'student loan' in p:                              return 'Student Loan'
    if 'vehicle' in p:                                   return 'Vehicle Loan'
    if 'payday' in p or 'personal loan' in p:            return 'Payday/Personal Loan'
    if 'money transfer' in p or 'money service' in p:   return 'Money Transfer'
    if 'consumer loan' in p:                             return 'Consumer Loan'
    return 'Other'

df['Category'] = df['Product'].apply(simplify_product)

print(f"\nSimplified product categories:")
cat_counts = df['Category'].value_counts()
for cat, cnt in cat_counts.items():
    print(f"  {cat:<30}: {cnt:>8,}  ({cnt/len(df)*100:.1f}%)")

# ── Text cleaning ──────────────────────────────────────────────────
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'xxxx+', '', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("\nCleaning narratives...")
df['clean_text'] = df['Consumer complaint narrative'].apply(clean_text)

# ── Downsample for balanced training (max 30K per class) ──────────
MAX_PER_CLASS = 30_000
df_balanced = df.groupby('Category', group_keys=False).apply(
    lambda x: x.sample(min(len(x), MAX_PER_CLASS), random_state=42)
).reset_index(drop=True)

print(f"\nBalanced training set: {len(df_balanced):,} records")
print("Class distribution after balancing:")
for cat, cnt in df_balanced['Category'].value_counts().items():
    print(f"  {cat:<30}: {cnt:>7,}")

# ── Train/Test Split ───────────────────────────────────────────────
X = df_balanced['clean_text']
y = df_balanced['Category']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print(f"\nTrain set: {len(X_train):,} | Test set: {len(X_test):,}")

# ── TF-IDF + Logistic Regression Pipeline ─────────────────────────
print("\nTraining TF-IDF + Logistic Regression pipeline...")
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        max_features=15_000,
        ngram_range=(1, 2),
        min_df=5,
        max_df=0.85,
        sublinear_tf=True
    )),
    ('clf', LogisticRegression(
        C=1.0,
        max_iter=1000,
        solver='lbfgs',
        random_state=42,
        n_jobs=-1
    ))
])

pipeline.fit(X_train, y_train)
print("Training complete!")

# ── Evaluation ────────────────────────────────────────────────────
y_pred = pipeline.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print(f"\n{'='*65}")
print(f"MODEL PERFORMANCE RESULTS")
print(f"{'='*65}")
print(f"Overall Accuracy: {acc*100:.2f}%")
print(f"\nDetailed Classification Report:")
print(classification_report(y_test, y_pred))

# ── Confusion Matrix ───────────────────────────────────────────────
print("Generating confusion matrix chart...")
DARK_BG = '#0d1117'
plt.rcParams['figure.facecolor'] = DARK_BG
plt.rcParams['axes.facecolor']   = '#161b22'
plt.rcParams['text.color']       = '#e6edf3'
plt.rcParams['xtick.color']      = '#e6edf3'
plt.rcParams['ytick.color']      = '#e6edf3'

cm = confusion_matrix(y_test, y_pred, labels=pipeline.classes_)
fig, ax = plt.subplots(figsize=(13, 10), facecolor=DARK_BG)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=pipeline.classes_)
disp.plot(ax=ax, colorbar=True, cmap='Blues', xticks_rotation=45)
ax.set_facecolor('#161b22')
ax.set_title(f'Complaint Category Predictor — Confusion Matrix\nAccuracy: {acc*100:.2f}%',
             fontsize=13, fontweight='bold', color='#e6edf3', pad=15)
plt.tight_layout()
plt.savefig(f'{OUT_CHARTS}\\chart13_ml_confusion_matrix.png', dpi=150,
            bbox_inches='tight', facecolor=DARK_BG)
plt.close()
print(f"  Saved: chart13_ml_confusion_matrix.png")

# ── Feature Importance (top TF-IDF features per class) ────────────
print("\nTop 10 most predictive keywords per category:")
tfidf = pipeline.named_steps['tfidf']
clf   = pipeline.named_steps['clf']
feature_names = np.array(tfidf.get_feature_names_out())

fig, axes = plt.subplots(2, 5, figsize=(20, 10), facecolor=DARK_BG)
axes = axes.flatten()
colors = ['#58a6ff','#3fb950','#f85149','#d29922','#bc8cff',
          '#ff7b72','#ffa657','#79c0ff','#56d364','#f0883e']

print(f"\n{'Category':<25} {'Top 10 Keywords'}")
print("-" * 80)
for i, (cat, coefs) in enumerate(zip(clf.classes_, clf.coef_)):
    top_idx = coefs.argsort()[-10:][::-1]
    top_words = feature_names[top_idx]
    top_vals  = coefs[top_idx]
    print(f"{cat:<25} {', '.join(top_words[:5])}")
    ax = axes[i]
    ax.set_facecolor('#161b22')
    bars = ax.barh(range(len(top_words)), top_vals[::-1], color=colors[i % len(colors)], alpha=0.85)
    ax.set_yticks(range(len(top_words)))
    ax.set_yticklabels(top_words[::-1], fontsize=8, color='#e6edf3')
    ax.set_title(cat, fontsize=9, fontweight='bold', color='#e6edf3', pad=6)
    ax.tick_params(colors='#e6edf3')
    for spine in ax.spines.values(): spine.set_edgecolor('#21262d')
    ax.grid(axis='x', color='#21262d', linewidth=0.5)

plt.suptitle(f'Top Predictive TF-IDF Features per Category\nModel Accuracy: {acc*100:.2f}%',
             fontsize=14, fontweight='bold', color='#e6edf3', y=1.01)
plt.tight_layout()
plt.savefig(f'{OUT_CHARTS}\\chart14_ml_feature_importance.png', dpi=150,
            bbox_inches='tight', facecolor=DARK_BG)
plt.close()
print(f"\n  Saved: chart14_ml_feature_importance.png")

# ── Live Predictions Demo ──────────────────────────────────────────
print(f"\n{'='*65}")
print("LIVE PREDICTION DEMO")
print(f"{'='*65}")

test_samples = [
    "I have an incorrect account on my credit report that does not belong to me. "
    "I disputed with Equifax and they said the investigation is complete but nothing changed.",

    "The debt collector keeps calling me multiple times a day threatening legal action. "
    "I have asked them to stop and send written validation but they refused.",

    "My mortgage servicer denied my loan modification request and started foreclosure "
    "proceedings without proper notice.",

    "My credit card was fraudulently charged and the bank refuses to reverse the charges "
    "after I reported the unauthorized transaction.",

    "I applied for a student loan deferment due to financial hardship but my servicer "
    "keeps applying late fees.",
]

print()
for sample in test_samples:
    pred = pipeline.predict([clean_text(sample)])[0]
    proba = pipeline.predict_proba([clean_text(sample)])[0]
    conf = max(proba) * 100
    print(f"Input:      {sample[:80]}...")
    print(f"Prediction: [{pred}]  |  Confidence: {conf:.1f}%")
    print()

print("=" * 65)
print("ML MODEL COMPLETE")
print(f"  Final Accuracy:  {acc*100:.2f}%")
print(f"  Training Size:   {len(X_train):,}")
print(f"  Test Size:       {len(X_test):,}")
print(f"  Features (TF-IDF): 15,000 unigrams + bigrams")
print(f"  Algorithm:       Logistic Regression (multinomial)")
print(f"  Charts saved:    chart13, chart14")
print("=" * 65)
