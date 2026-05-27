# Speaker Notes: Full CRISP-DM Presentation

## Slide 1: Title

Introduce the project as a complete data science analysis of Guatemala tourism using official data from INGUAT and the World Bank.

## Slide 2: Contents

Explain that the presentation follows the required project structure: business understanding, EDA, data quality, preparation, modeling, evaluation, and deployment.

## Slide 3: Business understanding

State the main business question: how Guatemala can use tourism data to improve promotion strategies. Mention the objectives: seasonality, visitor mix, origin markets, forecasting, and segmentation.

## Slide 4: Requirements and context

Explain that the project is designed for both business and technical requirements. The business context is that tourism promotion needs evidence instead of generic assumptions.

## Slide 5: Data collected

Explain why INGUAT is the correct primary dataset: it includes month, visitor type, origin market, and year-over-year comparison. The World Bank is used only for regional context.

## Slide 6: Variables

Describe the variable groups: time, visitor volume, origin markets, growth, and modeling variables. Mention that the full dictionary is saved as a CSV file.

## Slide 7: Data visualization

Highlight the seasonality chart. December is the peak month and September is the lowest month in 2025.

## Slide 8: Attribute analysis

Present the key numbers: 3.36M visitors in 2025, 11% growth, 76% tourists, and 24% excursionists.

## Slide 9: Data quality

Explain that outliers were reviewed instead of deleted. December and Central America are valid business signals, not data errors.

## Slide 10: Data preparation

Walk through the cleaning workflow: collect, standardize, validate, and export clean files.

## Slide 11: Feature engineering

Explain the forecasting features and clustering features. Emphasize that they are interpretable and connected to the business objective.

## Slide 12: Modeling task

Clarify that the project uses regression and clustering. It does not use classification because there is no labeled category to predict.

## Slide 13: Model theory

Briefly explain linear regression, ridge regression, and k-means. Mention that the theory references are included in the source links file.

## Slide 14: Hyperparameter adjustment

Explain that the regression tested alpha values and the clustering tested k values. The selected regression result was linear regression with seasonal features, and clustering selected k=3.

## Slide 15: Regression results

Explain that the model was validated using July to December 2025. It beat the seasonal naive baseline and is useful for planning, not as an official forecast.

## Slide 16: Clustering results

Explain the three market segments: core high-volume, growth opportunity, and secondary niche. Connect each segment to a possible tourism strategy.

## Slide 17: Evaluation

Mention that the results are useful, but the dataset has limitations: only two years of monthly data and no attraction-level visitor counts.

## Slide 18: Validation against business objectives

Show how the results answer the original business question: seasonality, market prioritization, growth opportunities, and repeatable project workflow.

## Slide 19: Deployment

Explain the proposed deployment: update data, run the pipeline, refresh outputs, share insights, and act on the findings.

## Slide 20: Conclusions

Close with the main message: Guatemala tourism is growing, regional, seasonal, and measurable. The next best improvement is destination-level data.
