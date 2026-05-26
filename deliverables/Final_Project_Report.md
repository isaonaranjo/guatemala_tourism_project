# Exploring Guatemala as a Tourist Destination Through Data

## Team

Hyerim Hong, Isabel Ortiz Naranjo, George, and Arnau Oliva.

## Project objective

The objective of this data science project is to analyze tourism-related data for Guatemala in order to identify visitor patterns, seasonality, origin markets, growth drivers, and opportunities for international tourism promotion.

## Why we chose this topic

Guatemala has strong tourism potential because of its cultural heritage, archaeological sites, volcanoes, lakes, biodiversity, gastronomy, and natural landscapes. However, compared with other Latin American destinations, Guatemala is still less visible internationally. This makes tourism promotion a meaningful business problem and a strong data science topic.

The topic is also appropriate for a data science class because it requires the full workflow: finding reliable data, cleaning datasets, combining public sources, exploring trends, building visualizations, and translating findings into recommendations.

## Business problem

Tourism institutions, hotels, local businesses, and promotion teams need clearer evidence about who visits Guatemala, when they visit, and which visitor markets are growing. Without accessible analysis, promotion strategies can become too generic and may miss important opportunities.

The main business question is:

> How can Guatemala use tourism data to identify visitor patterns and improve international promotion strategies?

## Data sources

The project uses two main sources:

- INGUAT annual tourism statistics bulletins for 2024 and 2025.
- World Bank World Development Indicators tourism data, downloaded through the World Bank API.

INGUAT is the primary source because it contains Guatemala-specific monthly arrivals, visitor type, and origin-market data. World Bank data is used as a secondary source for historical regional comparison.

## Main variables

The analysis uses these variable groups:

- Time variables: `year`, `month`, `month_number`
- Visitor volume variables: `tourists`, `excursionists`, `total_nonresident_visitors`, `total_visitors`
- Visitor type variables: `cruise_excursionists`, `day_visitors`, `total_excursionists`
- Market variables: `origin`, `category_level`, `share_of_total`
- Growth variables: `previous_year_total`, `absolute_change`, `relative_change`, `monthly_change_abs`, `monthly_change_pct`
- World Bank comparison variables: `country`, `country_iso3`, `indicator_code`, `indicator_name`, `value`

The complete variable dictionary is available in `data/processed/data_dictionary.csv`.

## Methodology

1. Collected official tourism data from INGUAT and the World Bank.
2. Standardized month names, origin-market names, and source labels in English.
3. Cleaned and saved processed datasets.
4. Calculated key metrics, growth rates, market shares, and monthly comparisons.
5. Created visualizations for seasonality, visitor type mix, origin markets, and regional context.
6. Built a presentation and notebook explaining the analysis.

## Key findings

- Guatemala received 3.36M non-resident visitors in 2025.
- Visitor volume increased 11% compared with 2024.
- Tourists represented 76% of 2025 non-resident visitors, while excursionists represented 24%.
- El Salvador was the largest origin market, with 1.54M visitors and 46% of the 2025 total.
- Central America represented 62% of 2025 visitors.
- December was the strongest month in 2025, with 370,164 visitors.
- September was the weakest month in 2025, with 220,474 visitors.
- Central America generated most of the recent growth, adding 265,698 visitors versus 2024.

## Recommendations

- Focus regional campaigns on El Salvador, Honduras, Belize, and other Central American markets.
- Use December as a high-demand planning period for capacity, lodging, transport, and premium packages.
- Use September and February for shoulder-season promotions.
- Create tourism products that convert excursionists and same-day visitors into overnight visitors.
- Add destination-level visitor data in the future to identify the most visited attractions and regions inside Guatemala.

## Limitations

The selected official dataset does not include attraction-level visitor counts. For that reason, this project does not claim a ranking of the most visited destinations inside Guatemala. Instead, it focuses on visitor demand, seasonality, origin markets, and growth patterns.

World Bank tourism indicators are useful for regional context, but they are not the best source for Guatemala's latest recovery because several tourism indicators stop before the most recent years.

## Conclusion

Guatemala's tourism data shows a growing visitor base, strong regional dependence, clear seasonal patterns, and practical opportunities for tourism promotion. The analysis suggests that Guatemala should combine international visibility campaigns with regional market strategies, shoulder-season promotions, and improved destination-level data collection.
