# Exploring Guatemala as a Tourist Destination Through Data

Data science project analyzing inbound tourism in Guatemala using official public sources.

## Project question

How can tourism data reveal Guatemala's strongest visitor patterns, seasonal opportunities, and international promotion priorities?

## Why we chose this topic

We chose Guatemala tourism because it connects a real-world business problem with measurable public data. Guatemala has strong cultural, natural, archaeological, and gastronomic attractions, but it is often less internationally visible than other Latin American destinations. That makes it a good data science case: the topic is meaningful, the data can be analyzed with Python, and the results can support practical decisions about promotion, seasonality, and market prioritization.

This topic is also useful for class because it lets us practice the full data science workflow:

- defining a business problem
- selecting reliable datasets
- cleaning and combining CSV/API data
- exploring trends with Pandas
- preparing data for modeling
- applying forecasting and clustering techniques
- tuning and evaluating model hyperparameters
- creating visualizations
- translating results into recommendations

## Business problem

Tourism institutions, hotels, local businesses, and promotion teams need clearer evidence about who visits Guatemala, when they visit, and which visitor markets are growing. Without accessible analysis, tourism promotion can become too generic: campaigns may target the wrong season, overlook regional visitors, or miss opportunities to convert short visits into longer stays.

The business problem is:

> How can Guatemala use tourism data to identify visitor patterns and improve international promotion strategies?

This project uses tourism data to help answer:

- Which months receive the most and fewest visitors?
- What visitor types are most important: tourists or excursionists?
- Which countries or regions generate the largest visitor flows?
- Which source markets are driving recent growth?
- How does Guatemala compare with nearby countries using international data?

## Correct dataset

The main dataset is INGUAT, not Kaggle, because it directly answers the questions in the project proposal:

- Non-resident visitors by month.
- Traveler type: tourists and excursionists.
- Country or region of residence.
- 2024 vs. 2025 comparison.

The World Bank is used as a secondary dataset for historical regional context because it allows Guatemala to be compared with nearby countries using a common international methodology.

## Variables used

The main analysis uses these variable groups:

- Time variables: `year`, `month`, `month_number`
- Visitor volume variables: `tourists`, `excursionists`, `total_nonresident_visitors`, `total_visitors`
- Visitor type variables: `cruise_excursionists`, `day_visitors`, `total_excursionists`
- Market variables: `origin`, `category_level`, `share_of_total`
- Growth variables: `previous_year_total`, `absolute_change`, `relative_change`, `monthly_change_abs`, `monthly_change_pct`
- World Bank comparison variables: `country`, `country_iso3`, `indicator_code`, `indicator_name`, `value`

The full variable dictionary is saved in `data/processed/data_dictionary.csv`.

## Project structure

- `data/raw/inguat_monthly_visitors_2024_2025.csv`: INGUAT monthly visitor dataset.
- `data/raw/inguat_origin_visitors_2024_2025.csv`: INGUAT visitor origin dataset by country/region of residence.
- `data/raw/world_bank_tourism_indicators.csv`: dataset downloaded from the World Bank API.
- `data/processed/data_dictionary.csv`: variable names, definitions, and analytical use.
- `notebooks/guatemala_tourism_analysis.ipynb`: Jupyter notebook explaining the first analysis.
- `notebooks/guatemala_tourism_full_project.ipynb`: complete notebook following the required CRISP-DM project structure.
- `src/fetch_worldbank_data.py`: downloads comparable historical data from the World Bank.
- `src/analyze_tourism.py`: cleans data, calculates metrics, and generates tables/figures.
- `src/model_tourism.py`: forecasting, k-means segmentation, hyperparameter tuning, outlier analysis, and missing-value strategy.
- `src/build_report_docx.py`: builds the Word version of the final project report.
- `src/run_project.py`: runs the complete local project pipeline.
- `outputs/tables/`: tables ready to explain in class.
- `outputs/figures/`: exported charts.
- `deliverables/`: final presentation, final report, speaker notes, and submission checklist.

## How to run it

```bash
pip install -r requirements.txt
python src/fetch_worldbank_data.py
python src/analyze_tourism.py
python src/model_tourism.py
python src/build_report_docx.py
```

If `matplotlib` is not installed, the script generates fallback charts with `Pillow`.

You can also run the local pipeline with:

```bash
python src/run_project.py
```

Use this command only if you want to download the World Bank data again:

```bash
python src/run_project.py --refresh-worldbank
```

## Final deliverables

- `deliverables/Exploring_Guatemala_Tourism_Data_Science.pptx`
- `deliverables/Guatemala_Tourism_Full_CRISP_DM_Project.pptx`
- `deliverables/Final_Project_Report.md`
- `deliverables/Final_Project_Report_CRISP_DM.docx`
- `deliverables/Presentation_Speaker_Notes.md`
- `deliverables/Presentation_Speaker_Notes_Full_CRISP_DM.md`
- `deliverables/Submission_Checklist.md`
- `notebooks/guatemala_tourism_analysis.ipynb`
- `notebooks/guatemala_tourism_full_project.ipynb`

## Main insights

- Guatemala received 3.36M non-resident visitors in 2025, 11% more than in 2024.
- Inbound tourism remains dominated by overnight visitors: 76% tourists and 24% excursionists in 2025.
- El Salvador was the largest origin market in 2025 with 1.54M visitors, 46% of the total.
- Seasonality is clear: December was the 2025 peak with 370,164 visitors; September was the lowest month with 220,474.
- Central America explains most recent growth: +265,698 visitors versus 2024.
- The selected forecasting model was linear regression with seasonal features because it had the lowest validation RMSE.
- K-means segmentation selected `k=3`, separating high-volume markets, growth/short-stay opportunity markets, and secondary niche markets.

## Conclusions

- Guatemala's tourism demand is growing: non-resident visitors increased from 3.04M in 2024 to 3.36M in 2025.
- The visitor base is strongly regional: Central America represented 62% of 2025 visitors, and El Salvador alone represented 46%.
- Seasonality matters: December was the strongest month in 2025, while September was the weakest month.
- Tourists remain the dominant visitor type: 76% of 2025 non-resident visitors were tourists, while 24% were excursionists.
- The best next step is to add destination-level visitor data if available, so the project can move from demand analysis to attraction-level planning.
- The deployment proposal is a repeatable monthly tourism dashboard that refreshes the data, reruns the model, and updates market recommendations.

## Sources

The sources used are listed in `data/raw/source_links.md`.
