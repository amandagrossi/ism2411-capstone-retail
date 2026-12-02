# Retail Store Sales Analysis Report

## Project purpose

The purpose of this project is to use Python to turn a raw retail sales dataset
into useful business information. The dataset contains transaction-level records
for 2025, including product category, region, price, quantity, and customer
segment. The analysis focuses on performance by product, geography, customer
type, month, and returns.

## Data preparation

The original file contained 5,000 rows. Before analysis, 40 exact duplicates
were removed and 41 rows with invalid or missing dates were removed. Prices were
converted from text to numbers, category spelling was standardized, and missing
regions were labeled `Unknown`. Missing or impossible quantities were replaced
with the median valid quantity of 2. Negative prices were retained because they
represent returns. The final clean dataset contains 4,919 rows with no missing
values.

## Overall performance

The store generated **$2,037,165.96 in gross sales**. Returns reduced revenue by
**$40,296.67**, producing **$1,996,869.29 in net revenue** for 2025.

## Question 1: Which product category generated the most net revenue?

Electronics ranked first with **$827,174.16**, or approximately 41% of total net
revenue. Furniture was second at $325,125.47, followed by Appliances at
$304,992.62. Electronics is therefore the company’s strongest revenue category,
but its large share also means that overall results depend heavily on this one
category.

![Net revenue by product category](charts/01_revenue_by_category.png)

## Question 2: Which region generated the most net revenue?

The South ranked first with **$608,560.75** in net revenue. The West followed at
$545,783.03, and the North generated $443,470.19. There were also 132 orders with
an unknown region, representing $54,219.31 in net revenue. The regional field
should be required in future data collection so every sale can support reliable
geographic decisions.

![Net revenue by region](charts/02_revenue_by_region.png)

## Question 3: Which customer segment generated the most net revenue?

Corporate customers generated the most net revenue at **$971,162.18**. Consumer
customers generated $792,833.38, while Home Office customers generated
$232,873.73. Although the Consumer segment had more order rows, the Corporate
segment produced more revenue, making it especially important for retention and
account-development efforts.

![Net revenue by customer segment](charts/03_revenue_by_segment.png)

## Question 4: Which month generated the most net revenue?

December was the strongest month at **$211,178.25**, followed by November at
$208,339.28 and October at $189,839.69. Revenue generally increased during the
year, and the fourth quarter was the strongest period. Inventory and marketing
planning should prepare for greater demand near the end of the year.

![Monthly net revenue](charts/04_monthly_revenue.png)

## Question 5: Which category had the greatest value of returns?

Furniture had the largest return impact at **$22,908.51 across 55 return rows**.
Electronics was second at $6,933.91. Furniture should be reviewed for common
reasons such as damage, delivery problems, product expectations, or quality.
Reducing furniture returns could protect revenue without requiring additional
sales.

![Value of returns by product category](charts/05_returns_by_category.png)

## Recommendations

1. Protect the Electronics category through inventory availability, supplier
   reliability, and focused promotions because it produces the most revenue.
2. Study the South’s product and customer mix to identify strategies that may
   transfer to other regions.
3. Strengthen Corporate customer retention while developing Consumer customers
   with high-value purchase patterns.
4. Prepare inventory, staffing, and marketing plans for the strong fourth-quarter
   demand shown in October through December.
5. Investigate Furniture returns by reason and supplier, then track whether
   corrective actions reduce return value.
6. Make region a required field so future geographic analysis is complete.

## Limitations

The dataset covers only one year and does not include profit, product-level
costs, return reasons, individual product names, or customer identifiers.
Therefore, revenue is not the same as profit, and the findings show patterns
rather than causes. Future analysis could combine multiple years and add cost,
profit, customer, and return-reason data.

## Conclusion

The analysis shows that Electronics, the South, Corporate customers, and the
fourth quarter are the strongest contributors to revenue. It also identifies
Furniture returns and missing region values as areas for improvement. Together,
these findings give the business clear priorities for revenue protection,
seasonal planning, customer strategy, and better data collection.
