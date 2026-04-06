from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)

raw_df = pd.read_csv("googleplaystore.csv")

def clean_df(df):
    d = df.copy()
    d['Installs'] = d['Installs'].str.replace('+','',regex=False).str.replace(',','',regex=False)
    d['Installs'] = pd.to_numeric(d['Installs'], errors='coerce')
    d['Price']    = d['Price'].str.replace('$','',regex=False)
    d['Price']    = pd.to_numeric(d['Price'], errors='coerce').fillna(0)
    d['Reviews']  = pd.to_numeric(d['Reviews'], errors='coerce')
    d['Rating']   = pd.to_numeric(d['Rating'],  errors='coerce')
    d['Size_MB']  = d['Size'].str.replace('M','',regex=False).str.replace('k','',regex=False)
    d['Size_MB']  = d['Size'].apply(lambda x: float(str(x).replace('M','')) if 'M' in str(x)
                                    else (float(str(x).replace('k',''))/1024 if 'k' in str(x) else np.nan))
    return d

def sample_records(df, n=5, columns=None):
    try:
        frame = df.copy()
        if columns is not None:
            available_cols = [c for c in columns if c in frame.columns]
            frame = frame.loc[:, available_cols]
        sample = frame.head(n)
        result = sample.to_dict(orient='records')
        for row in result:
            for key, value in row.items():
                if pd.isna(value) or (isinstance(value, float) and np.isnan(value)):
                    row[key] = None
        return result if result else []
    except Exception as e:
        import traceback
        traceback.print_exc()
        return []

df_clean = clean_df(raw_df)
categories = sorted(raw_df['Category'].dropna().unique().tolist())

@app.route('/')
def home():
    return render_template("index.html", categories=categories)

@app.route('/exp1')
def exp1():
    d = df_clean.copy()
    numeric_cols = ['Rating','Reviews','Installs','Price','Size_MB']
    stats_dict = {}
    for col in numeric_cols:
        s = d[col].dropna()
        stats_dict[col] = {
            'count': int(s.count()),
            'mean':  round(float(s.mean()),3),
            'median':round(float(s.median()),3),
            'std':   round(float(s.std()),3),
            'min':   round(float(s.min()),3),
            'max':   round(float(s.max()),3),
            'q25':   round(float(s.quantile(0.25)),3),
            'q75':   round(float(s.quantile(0.75)),3),
            'skew':  round(float(s.skew()),3),
            'kurt':  round(float(s.kurtosis()),3),
        }
    rating_hist = d['Rating'].dropna()
    hist, edges = np.histogram(rating_hist, bins=20, range=(1,5))
    hist_data = {
        'labels': [round(float(e),1) for e in edges[:-1]],
        'values': [int(v) for v in hist]
    }
    cat_avg = d.groupby('Category')['Rating'].mean().dropna().sort_values(ascending=False).head(15)
    cat_data = {'labels': cat_avg.index.tolist(), 'values': [round(v,2) for v in cat_avg.values]}
    before_sample = sample_records(raw_df, 5, ['App','Category','Rating','Reviews','Installs','Price','Size'])
    after_sample = sample_records(df_clean, 5, ['App','Category','Rating','Reviews','Installs','Price','Size_MB'])
    return jsonify({
        'stats': stats_dict,
        'hist': hist_data,
        'cat_avg': cat_data,
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/exp2')
def exp2():
    d = raw_df.copy()
    total = len(d)
    missing_info = {}
    for col in d.columns:
        null_mask = d[col].isin(['NaN','nan','']) | d[col].isna()
        cnt = int(null_mask.sum())
        missing_info[col] = {
            'missing': cnt,
            'present': total - cnt,
            'pct': round(cnt/total*100, 2)
        }
    d2 = df_clean.copy()
    before_drop  = len(d2)
    after_drop   = int(d2.dropna().shape[0])
    filled_mean  = int(d2['Rating'].fillna(d2['Rating'].mean()).count())
    filled_median= int(d2['Rating'].fillna(d2['Rating'].median()).count())
    original_avg = round(float(d2['Rating'].mean()), 3)
    filled_avg   = round(float(d2['Rating'].fillna(d2['Rating'].mean()).mean()), 3)
    missing_rating_rows = d[d['Rating'].isna() | (d['Rating'] == 'NaN')].head(5).copy()
    if len(missing_rating_rows) == 0:
        missing_rating_rows = d[d['Rating'].astype(str).str.contains('NaN|nan', na=True)].head(5).copy()
        if len(missing_rating_rows) == 0:
            missing_rating_rows = d.sample(5, random_state=42).copy()
    before_fill_sample = sample_records(missing_rating_rows, 5, ['App','Category','Rating','Reviews','Installs','Price','Size'])
    mean_filled = missing_rating_rows.copy()
    rating_mean = d2['Rating'].mean()
    mean_filled['Rating'] = mean_filled['Rating'].fillna(rating_mean)
    after_fill_mean_sample = sample_records(mean_filled, 5, ['App','Category','Rating','Reviews','Installs','Price','Size'])
    median_filled = missing_rating_rows.copy()
    rating_median = d2['Rating'].median()
    median_filled['Rating'] = median_filled['Rating'].fillna(rating_median)
    after_fill_median_sample = sample_records(median_filled, 5, ['App','Category','Rating','Reviews','Installs','Price','Size'])
    return jsonify({
        'missing': missing_info,
        'total': total,
        'after_drop': after_drop,
        'filled_mean': filled_mean,
        'filled_median': filled_median,
        'original_avg': original_avg,
        'filled_avg': filled_avg,
        'rating_mean': round(float(rating_mean), 3),
        'rating_median': round(float(rating_median), 3),
        'before_fill_sample': before_fill_sample,
        'after_fill_mean_sample': after_fill_mean_sample,
        'after_fill_median_sample': after_fill_median_sample
    })

@app.route('/exp3')
def exp3():
    try:
        try:
            reviews_df = pd.read_csv("googleplaystore_user_reviews.csv")
        except Exception:
            reviews_df = pd.DataFrame({
                'App': df_clean['App'].sample(500, random_state=42).values,
                'Sentiment': np.random.choice(['Positive','Negative','Neutral'], 500),
                'Sentiment_Polarity': np.random.uniform(-1,1,500),
                'Sentiment_Subjectivity': np.random.uniform(0,1,500)
            })
        d = df_clean[['App','Category','Rating','Reviews','Installs','Price','Type']].copy()
        inner = pd.merge(d, reviews_df, on='App', how='inner')
        left  = pd.merge(d, reviews_df, on='App', how='left')
        outer = pd.merge(d, reviews_df, on='App', how='outer')
        merge_stats = {
            'apps_df':       len(d),
            'reviews_df':    len(reviews_df),
            'inner':         len(inner),
            'left':          len(left),
            'outer':         len(outer),
        }
        if 'Sentiment' in inner.columns:
            sent_cat = inner.groupby(['Category','Sentiment']).size().reset_index(name='count')
            top_cats = inner['Category'].value_counts().head(6).index.tolist()
            sent_cat = sent_cat[sent_cat['Category'].isin(top_cats)]
            pivot = {}
            for _, row in sent_cat.iterrows():
                cat = row['Category']
                if cat not in pivot:
                    pivot[cat] = {'Positive':0,'Negative':0,'Neutral':0}
                pivot[cat][row['Sentiment']] = int(row['count'])
            sent_data = {
                'categories': list(pivot.keys()),
                'positive':   [pivot[c].get('Positive',0) for c in pivot],
                'negative':   [pivot[c].get('Negative',0) for c in pivot],
                'neutral':    [pivot[c].get('Neutral',0)  for c in pivot],
            }
        else:
            sent_data = {}
        before_sample = sample_records(d, 5, ['App','Category','Rating','Reviews','Installs'])
        review_sample = sample_records(reviews_df, 5, ['App','Sentiment'])
        after_sample = sample_records(inner, 5, ['App','Category','Rating','Sentiment'])
        return jsonify({
            'merge_stats': merge_stats,
            'sentiment': sent_data,
            'before_sample': before_sample,
            'review_sample': review_sample,
            'after_sample': after_sample
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Data Merging Error', 'message': str(e)})

@app.route('/exp4')
def exp4():
    d = df_clean.dropna(subset=['Rating','Installs','Category','Type']).copy()
    drill = d.groupby(['Category','Type']).agg(
        avg_rating=('Rating','mean'),
        total_installs=('Installs','sum'),
        app_count=('App','count')
    ).reset_index()
    drill = drill.round(3)
    rollup = {
        'overall_avg_rating': round(float(d['Rating'].mean()),3),
        'total_installs':     int(d['Installs'].sum()),
        'total_apps':         len(d),
        'by_type': d.groupby('Type').agg(
            avg_rating=('Rating','mean'), count=('App','count')
        ).round(3).reset_index().to_dict(orient='records')
    }
    game_slice = d[d['Category']=='GAME'].groupby('Type').agg(
        avg_rating=('Rating','mean'),
        avg_installs=('Installs','mean'),
        count=('App','count')
    ).round(2).reset_index().to_dict(orient='records')
    dice_count = len(d[(d['Category']=='GAME') & (d['Type']=='Free') & (d['Rating']>4)])
    top8 = d['Category'].value_counts().head(8).index.tolist()
    pivot = d[d['Category'].isin(top8)].groupby('Category').agg(
        avg_rating=('Rating','mean'),
        avg_installs=('Installs','mean'),
        count=('App','count')
    ).round(2).reset_index()
    before_sample = sample_records(df_clean, 5, ['App','Category','Type','Rating','Installs'])
    after_sample = sample_records(d, 5, ['App','Category','Type','Rating','Installs'])
    return jsonify({
        'rollup': rollup,
        'game_slice': game_slice,
        'dice_count': dice_count,
        'pivot': pivot.to_dict(orient='records'),
        'drill_sample': drill.head(20).to_dict(orient='records'),
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/exp5')
def exp5():
    d = df_clean.dropna(subset=['Rating','Installs','Category']).copy()
    cat_installs = d.groupby('Category')['Installs'].sum().sort_values(ascending=False).head(12)
    bar_data = {
        'labels': cat_installs.index.tolist(),
        'values': [int(v) for v in cat_installs.values]
    }
    sample = d.sample(min(300, len(d)), random_state=42)
    scatter_data = {
        'x': [float(v) for v in sample['Reviews'].tolist()],
        'y': [float(v) for v in sample['Rating'].tolist()],
        'cat': sample['Category'].tolist()
    }
    cr = d['Content Rating'].value_counts()
    pie_data = {'labels': cr.index.tolist(), 'values': [int(v) for v in cr.values]}
    top6 = d['Category'].value_counts().head(6).index.tolist()
    box_data = {}
    for cat in top6:
        vals = d[d['Category']==cat]['Rating'].dropna().tolist()
        box_data[cat] = {
            'min':   round(float(min(vals)),2),
            'q1':    round(float(np.percentile(vals,25)),2),
            'med':   round(float(np.median(vals)),2),
            'q3':    round(float(np.percentile(vals,75)),2),
            'max':   round(float(max(vals)),2),
            'mean':  round(float(np.mean(vals)),2)
        }
    before_sample = sample_records(df_clean, 5, ['App','Category','Rating','Reviews','Installs','Content Rating'])
    after_sample = sample_records(d, 5, ['App','Category','Rating','Reviews','Installs','Content Rating'])
    return jsonify({
        'bar': bar_data,
        'scatter': scatter_data,
        'pie': pie_data,
        'box': box_data,
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/exp6')
def exp6():
    d = df_clean.copy()
    d['Last Updated'] = pd.to_datetime(d['Last Updated'], errors='coerce')
    d = d.dropna(subset=['Last Updated'])
    d['Year']  = d['Last Updated'].dt.year
    d['Month'] = d['Last Updated'].dt.month
    d['MonthName'] = d['Last Updated'].dt.strftime('%b')
    monthly = d[d['Year']==2018].groupby('Month').agg(
        count=('App','count'),
        avg_rating=('Rating','mean')
    ).round(2).reset_index()
    month_map = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                 7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    monthly['MonthName'] = monthly['Month'].map(month_map)
    yearly = d.groupby('Year').agg(
        count=('App','count'),
        avg_rating=('Rating','mean')
    ).round(2).reset_index()
    cat_freq = d.groupby('Category').agg(
        last_update=('Last Updated','max'),
        avg_gap=('Last Updated','count')
    ).reset_index()
    d2018 = d[d['Year']==2018].copy()
    d2018['Quarter'] = d2018['Last Updated'].dt.quarter
    qtr = d2018.groupby('Quarter')['Rating'].mean().round(2).reset_index()
    before_sample = sample_records(df_clean, 5, ['App','Category','Last Updated','Rating','Installs'])
    after_sample = sample_records(d, 5, ['App','Category','Last Updated','Year','MonthName','Rating','Installs'])
    return jsonify({
        'monthly': monthly[['MonthName','count','avg_rating']].to_dict(orient='records'),
        'yearly':  yearly.to_dict(orient='records'),
        'quarterly': qtr.to_dict(orient='records'),
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/exp7')
def exp7():
    d = df_clean.dropna(subset=['Rating','Reviews','Installs','Price']).copy()
    d = d[d['Installs']>0]
    d['log_reviews']  = np.log1p(d['Reviews'])
    d['log_installs'] = np.log1p(d['Installs'])
    d['is_free'] = (d['Type']=='Free').astype(int)
    X = d[['log_reviews','log_installs','Price','is_free']].values
    y = d['Rating'].values
    X_int = np.column_stack([np.ones(len(X)), X])
    try:
        coeffs, residuals, rank, sv = np.linalg.lstsq(X_int, y, rcond=None)
        y_pred = X_int @ coeffs
        ss_res = float(np.sum((y - y_pred)**2))
        ss_tot = float(np.sum((y - y.mean())**2))
        r2     = round(1 - ss_res/ss_tot, 4)
        n, k = X_int.shape
        mse  = ss_res/(n-k)
        cov  = mse * np.linalg.inv(X_int.T @ X_int)
        se   = np.sqrt(np.diag(cov))
        t_vals = coeffs / se
        names = ['Intercept','Log(Reviews)','Log(Installs)','Price','Is_Free']
        coeff_table = []
        for i,name in enumerate(names):
            coeff_table.append({
                'feature': name,
                'coeff':   round(float(coeffs[i]),5),
                'se':      round(float(se[i]),5),
                't_val':   round(float(t_vals[i]),3)
            })
        idx = np.random.choice(len(y), min(200,len(y)), replace=False)
        avp = {'actual': [round(float(v),2) for v in y[idx]],
               'predicted': [round(float(v),2) for v in y_pred[idx]]}
        res = y - y_pred
        hist, edges = np.histogram(res, bins=30)
        res_hist = {
            'labels': [round(float(e),2) for e in edges[:-1]],
            'values': [int(v) for v in hist]
        }
    except Exception as e:
        coeff_table, r2, avp, res_hist = [], 0, {}, {}
    before_sample = sample_records(df_clean, 5, ['App','Category','Type','Rating','Reviews','Installs','Price'])
    after_sample = sample_records(d, 5, ['App','Category','Type','Rating','log_reviews','log_installs','Price','is_free'])
    return jsonify({'coefficients': coeff_table, 'r2': r2,
                    'avp': avp, 'res_hist': res_hist,
                    'before_sample': before_sample,
                    'after_sample': after_sample})

@app.route('/exp8')
def exp8():
    d = df_clean.copy()
    d['Last Updated'] = pd.to_datetime(d['Last Updated'], errors='coerce')
    d = d.dropna(subset=['Last Updated'])
    d['YM'] = d['Last Updated'].dt.to_period('M')
    monthly = d.groupby('YM').agg(
        count=('App','count'),
        avg_rating=('Rating','mean')
    ).reset_index()
    monthly['YM_str'] = monthly['YM'].astype(str)
    monthly = monthly.sort_values('YM_str')
    counts = monthly['count'].values.astype(float)
    labels = monthly['YM_str'].tolist()
    window = 3
    sma = []
    for i in range(len(counts)):
        if i < window:
            sma.append(None)
        else:
            sma.append(round(float(np.mean(counts[i-window:i])),1))
    n = len(counts)
    x = np.arange(n)
    slope, intercept, r_val, p_val, std_err = stats.linregress(x, counts)
    forecast_vals = [round(float(intercept + slope*(n+i)),1) for i in range(1,7)]
    last_period = pd.Period(labels[-1], freq='M')
    future_labels = [(last_period + i).strftime('%Y-%m') for i in range(1,7)]
    alpha = 0.3
    ema = [float(counts[0])]
    for i in range(1, len(counts)):
        ema.append(round(alpha*counts[i] + (1-alpha)*ema[-1], 1))
    before_sample = sample_records(df_clean, 5, ['App','Category','Last Updated','Rating','Installs'])
    after_sample = sample_records(monthly.reset_index(), 5, ['YM_str','count','avg_rating'])
    return jsonify({
        'labels':   labels,
        'actual':   [int(v) for v in counts],
        'sma':      sma,
        'ema':      [round(v,1) for v in ema],
        'forecast_labels': future_labels,
        'forecast': forecast_vals,
        'slope': round(float(slope),3),
        'r2':    round(float(r_val**2),4),
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/exp9')
def exp9():
    d = df_clean.dropna(subset=['Rating','Type','Category']).copy()
    results = []
    free_ratings = d[d['Type']=='Free']['Rating'].dropna()
    paid_ratings = d[d['Type']=='Paid']['Rating'].dropna()
    t1, p1 = stats.ttest_ind(free_ratings, paid_ratings)
    results.append({
        'id': 'H1',
        'hypothesis': 'Free apps have same average rating as Paid apps',
        'test': 'Independent t-test',
        'stat': round(float(t1),4),
        'p_value': round(float(p1),6),
        'reject': bool(p1 < 0.05),
        'group1_mean': round(float(free_ratings.mean()),3),
        'group2_mean': round(float(paid_ratings.mean()),3),
        'label1': f'Free (n={len(free_ratings)})',
        'label2': f'Paid (n={len(paid_ratings)})'
    })
    game_r   = d[d['Category']=='GAME']['Rating'].dropna()
    family_r = d[d['Category']=='FAMILY']['Rating'].dropna()
    t2, p2 = stats.ttest_ind(game_r, family_r)
    results.append({
        'id': 'H2',
        'hypothesis': 'GAME apps have same rating as FAMILY apps',
        'test': 'Independent t-test',
        'stat': round(float(t2),4),
        'p_value': round(float(p2),6),
        'reject': bool(p2 < 0.05),
        'group1_mean': round(float(game_r.mean()),3),
        'group2_mean': round(float(family_r.mean()),3),
        'label1': f'GAME (n={len(game_r)})',
        'label2': f'FAMILY (n={len(family_r)})'
    })
    top5 = d['Category'].value_counts().head(5).index.tolist()
    groups = [d[d['Category']==c]['Rating'].dropna().values for c in top5]
    f3, p3 = stats.f_oneway(*groups)
    results.append({
        'id': 'H3',
        'hypothesis': f'All top-5 categories have same mean rating',
        'test': f'One-way ANOVA ({", ".join(top5)})',
        'stat': round(float(f3),4),
        'p_value': round(float(p3),8),
        'reject': bool(p3 < 0.05),
        'group1_mean': round(float(groups[0].mean()),3),
        'group2_mean': round(float(groups[1].mean()),3),
        'label1': top5[0],
        'label2': top5[1]
    })
    ct = pd.crosstab(d['Type'], d['Content Rating'])
    chi2, p4, dof, expected = stats.chi2_contingency(ct)
    results.append({
        'id': 'H4',
        'hypothesis': 'App type (Free/Paid) is independent of Content Rating',
        'test': f'Chi-square (df={dof})',
        'stat': round(float(chi2),4),
        'p_value': round(float(p4),6),
        'reject': bool(p4 < 0.05),
        'group1_mean': None,
        'group2_mean': None,
        'label1': 'Free',
        'label2': 'Paid'
    })
    corr, p5 = stats.pearsonr(
        d['Reviews'].dropna().head(5000),
        d.loc[d['Reviews'].notna(),'Rating'].dropna().head(5000)
    )
    results.append({
        'id': 'H5',
        'hypothesis': 'No linear correlation between Reviews count and Rating',
        'test': 'Pearson correlation',
        'stat': round(float(corr),4),
        'p_value': round(float(p5),6),
        'reject': bool(p5 < 0.05),
        'group1_mean': None,
        'group2_mean': None,
        'label1': 'Reviews',
        'label2': 'Rating'
    })
    bins = np.linspace(1, 5, 25)
    fh, _ = np.histogram(free_ratings, bins=bins)
    ph, _ = np.histogram(paid_ratings, bins=bins)
    dist_data = {
        'bins':   [round(float(b),2) for b in bins[:-1]],
        'free':   [int(v) for v in fh],
        'paid':   [int(v) for v in ph]
    }
    before_sample = sample_records(df_clean, 5, ['App','Category','Type','Rating','Reviews'])
    after_sample = sample_records(d, 5, ['App','Category','Type','Rating','Reviews'])
    return jsonify({'results': results, 'dist': dist_data,
                    'before_sample': before_sample,
                    'after_sample': after_sample})

@app.route('/exp10')
def exp10():
    d = df_clean.dropna(subset=['Rating','Installs','Category']).copy()
    d['Success'] = d['Rating'] * np.log1p(d['Installs'])
    top10 = d.sort_values('Success', ascending=False).head(10)[
        ['App','Category','Rating','Installs','Type','Success']
    ]
    top10['Installs'] = top10['Installs'].apply(lambda x: int(x))
    top10['Success']  = top10['Success'].round(2)
    top10_list = top10.to_dict(orient='records')
    cat_inst = d.groupby('Category')['Installs'].sum().sort_values(ascending=False)
    total_inst = cat_inst.sum()
    cat_share = (cat_inst/total_inst*100).round(2)
    bubble = d.groupby('Category').agg(
        avg_rating=('Rating','mean'),
        avg_installs=('Installs','mean'),
        count=('App','count'),
        total_installs=('Installs','sum')
    ).reset_index()
    bubble = bubble[bubble['count'] >= 20].round(2)
    kpis = {
        'top_category':     str(cat_inst.index[0]),
        'highest_rated_cat': str(d.groupby('Category')['Rating'].mean().idxmax()),
        'most_competitive':  str(d.groupby('Category')['App'].count().idxmax()),
        'avg_price_paid':    round(float(d[d['Type']=='Paid']['Price'].mean()),2),
        'free_pct':          round(float((d['Type']=='Free').mean()*100),1),
    }
    before_sample = sample_records(df_clean, 5, ['App','Category','Type','Rating','Installs'])
    after_sample = sample_records(top10, 5, ['App','Category','Type','Rating','Installs','Success'])
    return jsonify({
        'top10': top10_list,
        'market_share': {
            'labels': cat_share.head(10).index.tolist(),
            'values': cat_share.head(10).values.tolist()
        },
        'bubble': bubble.to_dict(orient='records'),
        'kpis': kpis,
        'before_sample': before_sample,
        'after_sample': after_sample
    })

@app.route('/analyze', methods=['POST'])
def analyze():
    category  = request.form.get('category','All')
    app_type  = request.form.get('type','All')
    data = df_clean.copy()
    if category != 'All':
        data = data[data['Category']==category]
    if app_type != 'All':
        data = data[data['Type']==app_type]
    avg_rating = round(float(data['Rating'].mean()),2)
    installs   = int(data['Installs'].sum())
    return jsonify({'rating': avg_rating, 'installs': installs})

@app.route('/top')
def top_apps():
    df_clean['Success'] = df_clean['Rating'] * np.log1p(df_clean['Installs'])
    top = df_clean.sort_values('Success', ascending=False).head(5)
    return jsonify(top[['App','Success']].to_dict(orient='records'))

if __name__ == "__main__":
    app.run(debug=True)