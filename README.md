# Google Play Store EDA Flask App

This Flask web application performs Exploratory Data Analysis (EDA) on Google Play Store data, including app ratings, reviews, installs, and more.

## Features

The app includes 10 different experiments (exp1 to exp10) covering:
- Descriptive statistics and data cleaning
- Handling missing values
- Data merging and joins
- Aggregation and grouping (drill-down, roll-up)
- Data visualization (histograms, bar charts, scatter plots, etc.)
- Time series analysis
- Regression analysis
- Forecasting
- Hypothesis testing
- Success metrics and KPIs

## Installation and Setup

1. **Clone the repository:**
   ```
   git clone https://github.com/yourusername/google-play-store-eda.git
   cd google-play-store-eda
   ```

2. **Install dependencies:**
   ```
   pip install flask pandas numpy scipy
   ```

3. **Run the application:**
   ```
   python app.py
   ```

4. **Open in browser:**
   Navigate to `http://localhost:5000`

## Data Files

- `googleplaystore.csv`: Main dataset with app information
- `googleplaystore_user_reviews.csv`: User reviews dataset
- `BEFORE_AFTER_TRANSFORMATIONS.md`: Documentation of data transformations

## Project Structure

- `app.py`: Main Flask application
- `templates/index.html`: HTML template for the web interface
- `static/style.css`: CSS styles
- Data files and documentation

## Deployment

This app can be deployed to cloud platforms like:
- Heroku
- Render
- AWS Elastic Beanstalk
- Google App Engine

For Heroku deployment:
1. Install Heroku CLI
2. Login: `heroku login`
3. Create app: `heroku create your-app-name`
4. Push to Heroku: `git push heroku master`
5. Open: `heroku open`

Note: For production, set `app.run(debug=False)` and use environment variables for sensitive data.

## License

See `license.txt` for details.

## Contributing

Feel free to fork and contribute!</content>
<parameter name="filePath">d:\EDA lab project\project\README.md