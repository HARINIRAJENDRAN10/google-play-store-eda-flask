================================================================================
  BEFORE & AFTER TRANSFORMATIONS — ALL 10 EXPERIMENTS EXPLAINED
================================================================================

1. OVERVIEW METRICS (exp1)
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - Raw CSV loaded: 10,841 apps with text + numeric fields
  - Examples: Rating="4.1", Installs="1,000,000+", Price="$2.99", Size="19M"
  - Data types: string (text)

OPERATION:
  - Remove "+" and "," from Installs → convert to numeric
  - Remove "$" from Price → convert to numeric
  - Convert Rating, Reviews to numeric
  - Convert Size (e.g., "19M" → 19.0 MB, "500k" → 0.49 MB)

AFTER:
  - Same 10,841 rows, but now Rating/Reviews/Installs/Price/Size_MB are numeric
  - Example row: Rating=4.1 (float), Installs=1000000 (int), Price=2.99 (float)
  - Now can calculate: mean, median, quartiles, histograms

WHY: Numbers allow statistical analysis (mean, std, percentiles).


2. DATA COMPLETENESS (exp2)
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - 10,841 rows, some columns have NaN or empty strings ('')
  - Example: Row 5 has Rating='NaN' or missing entirely
  - Not enforced uniformly

OPERATION:
  - Scan each column: count null/NaN/empty strings
  - Check what % of data is missing per column
  - Compare 3 strategies:
    a) Drop all rows with ANY null → lose ~1,000 rows
    b) Fill missing Rating with average (mean=4.19) → keep all 10,841
    c) Fill missing Rating with median (median=4.2) → keep all 10,841

AFTER:
  - Report: e.g., "Rating has 1,474 nulls (13.6% missing)"
  - Show: Before drop: 10,841 rows | After drop: 9,000 rows | Data lost: 1,841
  - Show: Original avg rating: 4.19 | After mean-fill avg: 4.19 (small difference)

WHY: Decide whether to drop incomplete rows or use imputation (filling). 
     Different choices affect dataset size & summary statistics.


3. REVIEWS LINK (exp3) — DATA MERGING
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  Dataset A (Apps):     10,841 rows with columns App, Category, Rating, ...
  Dataset B (Reviews):  500-10,000 rows with columns App, Sentiment, Polarity, ...
  
  Example:
    App A: "Facebook" → Rating 4.5
    App B: "Instagram" → Rating 4.6
    App C: "WhatsApp" → no review row

OPERATION:
  Merge A + B on "App" column using 3 join types:
  
  a) INNER JOIN: Keep only apps that exist in BOTH datasets
     → Match "Facebook" with its reviews if both have it
     → Drop "WhatsApp" if only in A
     
  b) LEFT JOIN: Keep all apps from A, add matching reviews from B
     → "WhatsApp" stays, but Sentiment column is NULL
     → Result: all 10,841 apps, reviews may be empty for some
     
  c) OUTER JOIN: Keep all rows from both A and B
     → Includes unmatched apps from both sides

AFTER:
  INNER result:  ~3,000 rows (only perfectly matched apps)
  LEFT result:   ~10,841 rows (all apps, with revews where match exists)
  OUTER result:  ~11,500 rows (all unique apps, all reviews, with gaps)
  
  Sentiment summary: "GAME category: 450 Positive, 120 Negative, 80 Neutral"

WHY: Understand merge impact. Inner join loses data but is clean. 
     Left join keeps all your main data (apps) even if some have no reviews.


4. CATEGORY DRILL-DOWN (exp4) — OLAP
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - 10,841 apps (or fewer if some have null Rating/Installs)
  - Each row: App, Category (e.g., "GAME", "FAMILY"), Type (Free/Paid), Rating, Installs

OPERATION:
  Break data into groups and aggregate:
  
  a) Roll-Up: Calculate overall (all apps across all categories)
     → Average rating: 4.19 ★
     → Total installs: 50 billion
     → By Type: Free avg=4.17, Paid avg=4.35
  
  b) Slice (filter): Look only at GAME category
     → Result: 1,400 games with their avg rating + installs by Free/Paid
  
  c) Dice (multi-filter): Games that are Free AND rating > 4.0
     → Result: 850 games match this criteria
  
  d) Pivot: Top 8 categories × statistics
     → GAME | avg rating: 4.1 | avg installs: 5M | count: 1,400
     → FAMILY | avg rating: 4.2 | avg installs: 10M | count: 2,100
     → ... (6 more categories)

AFTER:
  - Overall KPIs: 1 row with global average rating, total installs
  - Category breakdown: 8 rows (one per top category)
  - Category × Type breakdown: 20 rows (top 8 × Free/Paid)
  - Filtered subsets: counts for specific criteria

WHY: Understand performance by category/type. Which segment is strongest?


5. VISUAL PATTERNS (exp5) — CHARTS
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - 10,841 apps with Rating, Installs, Category, Content Rating fields
  
OPERATION:
  Create chart-ready summaries:
  
  a) Bar chart data: Sum installs per category (top 12)
     → Transform: Group by Category, SUM(Installs)
     → Result: GAME=500M installs, FAMILY=450M, COMMUNICATION=400M, ...
  
  b) Scatter data: Reviews vs Rating (sample 300 random apps)
     → Transform: Select 300 random rows, map Reviews to X-axis, Rating to Y-axis
     → Result: 300 coordinate pairs showing correlation
  
  c) Pie data: Count apps by Content Rating
     → Transform: Count rows per rating type (Everyone, Teen, Mature, 12+)
     → Result: Everyone=50%, Teen=25%, Mature=15%, 12+=10%
  
  d) Box plot data: Rating distribution by top 6 categories
     → Transform: Group by Category, calculate min/Q1/median/Q3/max for Rating
     → Result: GAME box plot shows Rating ranges 3.5 to 4.8

AFTER:
  - 4 chart datasets ready for Chart.js rendering
  - Each dataset formatted as {labels: [...], values: [...]}
  - Sample data: 300-2,000 points per chart

WHY: Visualize patterns. Are installs concentrated in few categories? 
     Does rating correlate with review count? Distribution shape check.


6. TREND TIMELINE (exp6) — TIME SERIES
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - 10,841 apps, each with "Last Updated" date (text: "July 15, 2018")
  
OPERATION:
  Parse dates and group by time:
  
  a) Convert "Last Updated" text → datetime objects
     → Now can extract Year, Month, Quarter
  
  b) Group by Month (2018 focus):
     → Jan 2018: 450 apps updated | avg rating: 4.15
     → Feb 2018: 380 apps updated | avg rating: 4.18
     → ...
     → Dec 2018: 520 apps updated | avg rating: 4.22
  
  c) Group by Year (across all years):
     → 2016: 2,000 apps | avg rating: 4.10
     → 2017: 3,500 apps | avg rating: 4.15
     → 2018: 4,200 apps | avg rating: 4.20
     → 2019: 1,141 apps | avg rating: 4.25
  
  d) Group by Quarter (2018):
     → Q1: avg rating: 4.17
     → Q2: avg rating: 4.18
     → Q3: avg rating: 4.20 (highest)
     → Q4: avg rating: 4.19

AFTER:
  - Time series: 36 months (2016-2019) with update counts + avg rating
  - Yearly summary: 4 years with counts + rating
  - Quarterly (2018): 4 quarters with avg rating

WHY: Identify seasonality. Do updates peak in summer? Are newer apps higher-rated?


7. RATING DRIVERS (exp7) — REGRESSION
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - Raw numeric columns: Reviews, Installs, Price, Type (Free/Paid)
  - Goal: Predict what influences Rating
  
  Example row: Reviews=100,000 | Installs=5,000,000 | Price=$2.99 | Type="Free"

OPERATION:
  Transform input features + fit linear regression:
  
  a) Create log-scaled features (log transforms skewed distributions):
     → Log(Reviews+1): 100,000 → log scale
     → Log(Installs+1): 5,000,000 → log scale
  
  b) Encode categorical: Type as is_free (Free=1, Paid=0)
  
  c) Fit OLS regression:
     Rating = Intercept + Coeff_LogReviews × Log(Reviews)
                        + Coeff_LogInstalls × Log(Installs)
                        + Coeff_Price × Price
                        + Coeff_IsFree × Is_Free
  
  d) Calculate: R² = 0.32 (means 32% of rating variance explained by these features)
  
  e) Get actual vs predicted for 200 sample apps:
     → Actual: 4.2, Predicted: 4.15
     → Actual: 3.8, Predicted: 3.90
     → ... (show residuals)

AFTER:
  - Coefficients: Log(Reviews): +0.15 (more reviews → higher rating)
  - Coefficients: Log(Installs): +0.08 (more installs → higher rating)
  - Coefficients: Price: -0.05 (more expensive → slightly lower rating)
  - Coefficients: Is_Free: +0.12 (free apps → higher rating)
  - R²: 0.32 (model accuracy)
  - Residual distribution: Shows prediction errors

WHY: Understand what drives high ratings. Review count effect is strongest.


8. FUTURE FORECAST (exp8)
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - Historical monthly app update counts (36 months):
  - Jan 2018: 450 | Feb 2018: 380 | Mar 2018: 400 | ... | Dec 2019: 520

OPERATION:
  Calculate smooth trends + project forward 6 months:
  
  a) Apply Simple Moving Average (3-month window):
     → Jan: NaN, Feb: NaN, Mar: (450+380+400)/3 = 410
     → Apr: (380+400+420)/3 = 400
     → ... smooth out noise
  
  b) Apply Exponential Moving Average (α=0.3 weights recent data more):
     → Recent months influence forecast more than old months
  
  c) Fit linear trend to all historical data:
     → Slope: +5 apps/month (upward trend)
     → R²: 0.65 (moderate fit)
  
  d) Project 6 months forward:
     → Last month reported: 520 apps
     → Jan (future): 520 + 5×1 = 525 prediction
     → Feb (future): 520 + 5×2 = 530
     → ... Jun (future): 520 + 5×6 = 550

AFTER:
  - Actual time series: 36 points
  - SMA smoothed: 36 points (first 2 are null)
  - EMA smoothed: 36 points
  - Forecast: 6 future values
  - Trend slope: +5 apps/month
  - Model R²: 0.65

WHY: Plan for future. If update volume is rising, expect more activity ahead.


9. COMPARE GROUPS (exp9) — HYPOTHESIS TESTS
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - Apps grouped by Type (Free vs Paid) or Category (GAME vs FAMILY)
  - Each group has Rating distribution
  
  Free apps ratings: [4.1, 4.2, 3.9, 4.3, ...]
  Paid apps ratings: [4.4, 4.5, 4.2, 4.6, ...]

OPERATION:
  Run statistical tests to check if groups differ meaningfully:
  
  a) Test H1 (Free vs Paid): t-test
     → Free avg: 4.16, n=9,500
     → Paid avg: 4.35, n=1,200
     → Difference: 0.19 stars
     → t-statistic: -8.5, p-value: 0.000001
     → Result: REJECT H0 (difference is significant)
     → Interpretation: Paid apps ARE rated higher (not by chance)
  
  b) Test H2 (GAME vs FAMILY categories): t-test
     → GAME avg: 4.08
     → FAMILY avg: 4.22
     → p-value: 0.002
     → Result: REJECT H0 (difference is significant)
  
  c) Test H3 (Top 5 categories all equal?): ANOVA
     → Test if GAME, FAMILY, COMMUNICATION, TOOLS, SOCIAL all have same avg
     → F-stat: 12.3, p-value: 0.00001
     → Result: REJECT H0 (at least one category differs)
  
  d) Test H4 (Type independent of Content Rating?): Chi-square
     → Check if distribution of Free/Paid varies by content rating
     → Chi² stat: 45.2, p-value: 0.00001
     → Result: REJECT H0 (Type & Content Rating are related)
  
  e) Test H5 (Reviews & Rating correlated?): Pearson correlation
     → Correlation coefficient: 0.28
     → p-value: 0.00001
     → Result: REJECT H0 (weak positive correlation: more reviews → slightly higher rating)

AFTER:
  - 5 test results with:
    → Test name, statistic value, p-value, conclusion
    → Whether to reject null hypothesis (significance check)
    → Visualization: rating distribution for Free vs Paid (histogram)

WHY: Distinguish real differences from sampling noise. Does paid truly rate higher,
     or is it random variation? Use α=0.05 (95% confidence).


10. TOP PERFORMERS (exp10) — EXECUTIVE DASHBOARD
────────────────────────────────────────────────────────────────────────────────
BEFORE:
  - 10,841 apps with all fields: Rating, Installs, Category, Type, Price, ...

OPERATION:
  Calculate success score + segment data:
  
  a) Define Success Score = Rating × Log(Installs)
     → App with Rating=4.5 and 1M installs: 4.5 × log(1,000,000) = 4.5 × 13.8 = 62
     → Higher rating × higher installs = higher score
  
  b) Rank apps by Success Score:
     → #1: Facebook | Rating 4.4 | 10B installs | Success: 4.4 × 23 = 101
     → #2: WhatsApp | Rating 4.3 | 5B installs | Success: 4.3 × 22 = 94
     → #3: Messenger | Rating 4.2 | 5B installs | Success: 4.2 × 22 = 92
     → ... (top 10)
  
  c) Market share (installs by category):
     → GAME: 500B installs = 25% of total
     → FAMILY: 450B installs = 22.5% of total
     → ...
  
  d) Category bubble analysis:
     → X-axis: avg rating (3.8 → 4.6)
     → Y-axis: avg installs per app (1M → 50M)
     → Bubble size: app count
     → GAME bubble: avg rating 4.1, avg installs 5M, size 1,400 apps
     → FAMILY bubble: avg rating 4.2, avg installs 10M, size 2,100 apps
  
  e) KPIs (key performance indicators):
     → Top category by installs: GAME
     → Highest rated category: FAMILY
     → Most competitive (most apps): COMMUNICATION
     → Avg paid app price: $2.99
     → % of free apps: 92.6%

AFTER:
  - Top 10 apps ranked by Success Score (table)
  - Market share % per category (pie chart)
  - Bubble chart: category positioning
  - 5 KPI cards: executive snapshot

WHY: Board-level summary. Which categories dominate? Which are most successful?
     Where should we focus development effort?

================================================================================
  SUMMARY OF TRANSFORMATIONS
================================================================================

EXP 1: Raw text → Numeric (data prep)
EXP 2: Count nulls + test fill strategies (data quality)
EXP 3: Merge two datasets (data context)
EXP 4: Group & aggregate by category/type (business segments)
EXP 5: Create chart-ready summaries (visualization prep)
EXP 6: Parse dates + group by time (time series)
EXP 7: Log transform + fit regression (predictive model)
EXP 8: SMA + EMA + linear forecast (time projection)
EXP 9: Statistical tests on groups (validation)
EXP 10: Calculate success metric + rank (executive view)

All transformations preserve original data—no rows deleted except exp2 (optional drop).

================================================================================
