# Exploring Guatemala as a Tourist Destination Through Data

## Team

Hyerim Hong, Isabel Ortiz Naranjo, George, and Arnau Oliva.

## Executive summary

This project applies a complete data science workflow to tourism demand in Guatemala. The analysis uses official public data from INGUAT and the World Bank to understand visitor volume, seasonality, origin markets, growth patterns, forecasting opportunities, and market segmentation.

The main business finding is that Guatemala's tourism demand is growing, but the visitor base is highly concentrated in regional markets. In 2025 Guatemala received 3.36 million non-resident visitors, an 11% increase versus 2024. Central America represented 62% of visitors, and El Salvador alone represented 46%. The modeling section adds two analytical outputs: a monthly demand forecast and a k-means segmentation of origin markets.

## 1. Business Understanding

### 1.1 Definition of the project objectives

The objective of this data science project is to analyze Guatemala as a tourism destination through official data. The project aims to identify:

- Monthly seasonality in non-resident visitor arrivals.
- The balance between tourists and excursionists.
- The most important origin markets.
- The origin markets with the strongest growth.
- A simple forecast of future monthly visitor demand.
- Data-driven visitor market segments that can support promotion strategies.

The main business question is:

> How can Guatemala use tourism data to identify visitor patterns and improve international promotion strategies?

### 1.2 Requirement understanding

The project must answer a real business problem using data science methods. The required workflow includes business understanding, data understanding, exploratory analysis, data preparation, modeling, evaluation, and deployment. The final outputs must include a Python project, a Jupyter notebook, visualizations, a report, and a presentation.

The analytical requirements are:

- Use reliable data sources instead of an unrelated or generic dataset.
- Explain the business context and why the topic matters.
- Describe the variables used in the project.
- Clean and prepare the data.
- Include visual exploratory analysis.
- Analyze missing values, errors, and outliers.
- Apply appropriate modeling techniques.
- Explain whether the problem is classification, regression, or clustering.
- Tune at least one model hyperparameter.
- Evaluate the results against the original business objective.
- Propose a realistic deployment plan.

### 1.3 Business context in detail

Guatemala has strong tourism assets: Mayan heritage, Antigua Guatemala, Lake Atitlan, Tikal, volcanoes, nature, gastronomy, and cultural diversity. Tourism can create value for hotels, restaurants, tour operators, local communities, transport providers, and public institutions. However, tourism promotion can become too generic if decision-makers do not understand who visits the country, when they visit, and which markets are growing.

This project is useful because it transforms public tourism statistics into practical evidence. The results can support campaign timing, regional market priorities, capacity planning, and future data collection.

## 2. Exploratory Analysis and Data Understanding

### 2.1 Data collected description

The project uses two main data sources:

- **INGUAT annual tourism statistics bulletins 2024 and 2025.** These are the primary source because they include Guatemala-specific data by month, visitor type, and origin market.
- **World Bank World Development Indicators tourism data.** This is a secondary source used for regional historical comparison.

The datasets are stored in:

- `data/raw/inguat_monthly_visitors_2024_2025.csv`
- `data/raw/inguat_origin_visitors_2024_2025.csv`
- `data/raw/world_bank_tourism_indicators.csv`

### 2.2 Variables used

The main variables are:

- `year`: calendar year of the observation.
- `month` and `month_number`: month labels and ordering for seasonality analysis.
- `tourists`: non-resident visitors who stayed overnight.
- `cruise_excursionists`: cruise passengers counted as same-day visitors.
- `day_visitors`: same-day visitors excluding cruise excursionists.
- `total_excursionists`: cruise excursionists plus day visitors.
- `total_nonresident_visitors`: total monthly visitor demand.
- `origin`: country, region, or visitor segment of residence.
- `share_of_total`: market share of each origin.
- `absolute_change` and `relative_change`: growth versus the previous year.
- `time_index`: sequential month number used for forecasting.
- `tourist_share` and `excursionist_share`: engineered visitor-mix features.
- `predicted_visitors`: model forecast for future monthly visitors.
- `cluster_label`: market segment assigned by k-means clustering.

The complete data dictionary is saved in `data/processed/data_dictionary.csv`.

### 2.3 Data visualization

The project generated the following visualizations:

- Monthly visitors in 2024 and 2025.
- Visitor type mix: tourists versus excursionists.
- Top origin markets in 2025.
- Historical regional comparison using World Bank arrivals.
- Forecast validation: actual versus predicted visitors.
- 2026 monthly forecast.
- Origin-market clusters.

The exported charts are saved in `outputs/figures/`.

### 2.4 Attribute analysis and data statistics

Key statistics from the exploratory analysis:

- Guatemala received 3.36 million non-resident visitors in 2025.
- Total visitors increased by 11% compared with 2024.
- Tourists represented 76% of 2025 non-resident visitors.
- Excursionists represented 24% of 2025 non-resident visitors.
- December was the strongest month in 2025, with 370,164 visitors.
- September was the weakest month in 2025, with 220,474 visitors.
- El Salvador was the largest origin market, with 1.54 million visitors.
- Central America represented 62% of visitors in 2025.

### 2.5 Outliers analysis and strategy

The project uses the 1.5 IQR rule to identify potential outliers. The main flagged records were:

- December 2025 in the monthly dataset, because it was the strongest month.
- Central America in the origin dataset, because it represented a very large share of visitors.

These records are not removed. They are valid business signals, not data errors. December is an expected seasonal peak, and Central America is an important market concentration. The strategy is to keep these values and interpret them in context.

The detailed outlier table is saved in `outputs/tables/outlier_analysis.csv`.

### 2.6 Strategy to treat missing and erroneous data

The only missing values in the main INGUAT monthly dataset are the first-month values for `monthly_change_abs` and `monthly_change_pct`. These are structural missing values because January has no previous month inside the same year. They are not errors.

The strategy is:

- Keep raw missing values when they are structurally meaningful.
- Recalculate change variables when they are needed for modeling.
- Validate totals against component columns.
- Avoid imputing tourism demand values unless a source correction is available.
- Keep official source labels for reproducibility.

The missing-value strategy table is saved in `outputs/tables/missing_values_strategy.csv`.

## 3. Data Preparation

### 3.1 Data cleansing process description

The data cleansing process included:

- Standardizing month names in English.
- Standardizing origin-market labels in English.
- Ensuring all numeric columns are stored as numeric values.
- Separating raw data from processed data.
- Saving clean datasets in `data/processed/`.
- Recalculating growth metrics and shares.
- Filtering aggregate rows when needed to avoid double counting.

The main cleaned files are:

- `data/processed/monthly_visitors_clean.csv`
- `data/processed/origin_visitors_clean.csv`
- `data/processed/world_bank_tourism_clean.csv`

### 3.2 Feature selection and feature engineering

The project created modeling features that connect directly to the business problem:

- `time_index`: captures the overall time trend.
- Seasonal sine and cosine features: capture recurring monthly seasonality.
- December indicator: captures high-demand peak season.
- September indicator: captures low-demand shoulder season.
- `tourist_share`: measures overnight visitor importance.
- `excursionist_share`: measures same-day visitor intensity.
- `log_total_visitors`: reduces scale differences for clustering.
- `share_of_total`: captures market concentration.
- `relative_change`: captures growth speed by origin market.

The selected features were chosen because they are interpretable and can be explained to non-technical tourism stakeholders.

## 4. Modelling

### 4.1 Selection and application of modeling techniques

The project uses two modeling techniques:

- **Regression forecasting** to estimate future monthly non-resident visitors.
- **Clustering** to segment origin markets based on similar visitor behavior.

This project does not use classification because there is no labeled target class such as "high risk" or "low risk." The tourism problem is mainly about predicting a numeric quantity and grouping markets.

### 4.2 Which task are we facing?

The project includes:

- **Regression task:** predict the numeric value `total_nonresident_visitors`.
- **Unsupervised clustering task:** group origin markets without predefined labels.

### 4.3 Which algorithms are used?

The algorithms used are:

- **Seasonal naive baseline:** predicts a month using the same month from the previous year.
- **Linear regression with seasonal features:** predicts visitor volume using trend and seasonality variables.
- **Ridge regression:** tests whether regularization improves validation performance.
- **K-means clustering:** segments origin markets using market size, share, growth, and excursionist share.

### 4.4 Theoretical introduction and tunable hyperparameters

**Linear regression** estimates a numeric target by fitting a linear relationship between features and the target variable. It is easy to interpret and works well as a baseline for small datasets.

**Ridge regression** is a regularized version of linear regression. It adds a penalty to reduce overly large coefficients. The main hyperparameter is `alpha`, which controls regularization strength. Higher `alpha` values create stronger shrinkage.

**K-means clustering** is an unsupervised learning method that divides observations into `k` clusters. It assigns each observation to the nearest centroid and updates centroids iteratively. The main hyperparameter is `k`, the number of clusters.

The project documents these model ideas using public references from IBM's CRISP-DM documentation and scikit-learn's Ridge, K-means, and silhouette analysis documentation.

### 4.5 Hyperparameter adjustment

For regression, the project tested:

- Seasonal naive baseline.
- Linear regression with `alpha = 0`.
- Ridge regression with `alpha = 0.1`, `1`, `10`, `100`, and `1000`.

The best validation result was linear regression with seasonal features:

- MAE: 26,125 visitors.
- RMSE: 31,446 visitors.
- MAPE: 8.4%.

For clustering, the project tested:

- `k = 2`
- `k = 3`
- `k = 4`

The selected solution was `k = 3`, because it produced the strongest interpretable segmentation for market strategy.

Hyperparameter results are saved in:

- `outputs/tables/regression_hyperparameter_tuning.csv`
- `outputs/tables/clustering_hyperparameter_tuning.csv`

## 5. Evaluation

### 5.1 Results evaluation

The regression model was evaluated using a time-based validation period: July to December 2025. The selected model outperformed the seasonal naive baseline:

- Linear regression RMSE: 31,446 visitors.
- Seasonal naive RMSE: 40,467 visitors.

The 2026 forecast estimates total non-resident visitors by month and keeps December as the expected peak month. The forecast is useful for planning, but it should be treated as a simple academic model because only two years of monthly data are available.

The clustering model created three market segments:

- **Core high-volume market:** El Salvador and the United States.
- **Growth opportunity market:** Honduras, Belize, and cruise visitors.
- **Secondary niche market:** Mexico, Canada, and Rest of Central America.

### 5.2 Validation against business objectives

The models support the original business objectives:

- The forecast helps anticipate monthly demand and seasonality.
- The clusters help prioritize promotion strategies by market behavior.
- The analysis identifies which origin markets deserve different actions.
- The results are interpretable enough for tourism managers and class presentation.

### 5.3 Interpretation and contextualization

The results show that Guatemala should not treat all visitors as one single market. El Salvador and the United States are high-volume markets, but Honduras, Belize, and cruise visitors show strong growth or short-stay conversion opportunities. September is a weaker month and could benefit from targeted promotions, while December requires capacity planning.

The model is intentionally simple because the dataset is small. A future version should include more years, destination-level demand, flight capacity, hotel occupancy, prices, events, and marketing spend.

## 6. Deployment

The proposed deployment is a repeatable monthly tourism intelligence workflow:

1. Update the INGUAT source data when new bulletins are published.
2. Run `python src/run_project.py`.
3. Refresh the clean datasets, model outputs, charts, and tables.
4. Update a dashboard or presentation for tourism stakeholders.
5. Review changes in forecasts and market segments.
6. Use the findings to guide campaign timing, regional promotion, and capacity planning.

The deployment is not a production web application yet. For a class project, the deployment artifact is a reproducible local pipeline with clear output files.

## 7. Conclusions

Guatemala's tourism demand is growing, but it is strongly concentrated in nearby regional markets. The country received 3.36 million non-resident visitors in 2025, with 11% growth versus 2024. Central America represented 62% of visitors, and El Salvador alone represented 46%.

The data also shows strong seasonality. December is the peak month, while September is the weakest month. This creates a clear opportunity to plan high-season capacity and design shoulder-season promotions.

The modeling results add practical value. Regression provides a simple monthly forecast, and clustering creates market segments that can guide promotion strategies. The project shows how tourism data can move from descriptive statistics to actionable recommendations.

## 8. Limitations

- The main dataset only includes 2024 and 2025 monthly data.
- The project does not include attraction-level visitor counts.
- The World Bank tourism series is useful for historical comparison but not for the latest Guatemala-specific monthly analysis.
- The forecast should be interpreted as a simple academic model, not as an official forecast.
- More external variables would improve model accuracy.

## 9. Bibliography and sources

- INGUAT annual tourism statistics bulletins 2024 and 2025.
- World Bank World Development Indicators, International tourism arrivals (`ST.INT.ARVL`).
- IBM documentation on CRISP-DM methodology.
- Scikit-learn documentation for Ridge regression.
- Scikit-learn documentation for K-means clustering.
- Scikit-learn silhouette analysis example for choosing the number of clusters.

All source links are saved in `data/raw/source_links.md`.
