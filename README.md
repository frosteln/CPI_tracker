# **Vietnam Urban CPI Tracker**

## 1. Project Overview

This project provides a robust Python framework for tracking, analyzing, and comparing a personalized Consumer Price Index (CPI) for Vietnam's two major cities: **Hanoi** and **Ho Chi Minh City**.

The goal is to move beyond the national CPI average and create a more nuanced, city-specific view of inflation based on localized consumption patterns. The system is designed to be data-driven, modular, and extensible, providing actionable insights through both console reports and interactive visualizations.

## 2. The Expert Analysis (The "Why")

The project's design is based on a structured, multi-phase analysis to ensure accuracy and practicality.

### 2.1. Initial Planning & Goals
The primary goal was to create two parallel but comparable "baskets of goods" for each city. The core idea was to:
- Identify representative goods and services for each city.
- Establish a reliable data collection strategy.
- Implement a weighted-average formula for CPI calculation.
- Focus on comparative analysis to understand the inflation spread between the two cities.

### 2.2. Core Challenges Identified (Self-Reflection)
A deeper analysis revealed several potential pitfalls that needed to be addressed:
- **Comparability:** Ensuring an "apples-to-apples" comparison when local products differ (e.g., `Bún chả` in Hanoi vs. `Cơm tấm` in HCMC). The solution was to harmonize the *categories* even if specific items differed.
- **Data Sourcing:** Relying solely on a single source is fragile. A tiered approach (official sources, major retailers, local vendors) was deemed necessary for robustness.
- **Regional Differences:** Consumption habits are not identical. The weighting system must account for structural differences, such as the need for winter clothing in Hanoi, which is a non-existent expense in HCMC.

### 2.3. Refined Strategy (The "How")
Based on the challenges, the plan was refined to a more advanced strategy:
- **Object-Oriented Design:** Encapsulate the logic within a class (`CPIAnalyzer`) to make the code clean, reusable, and scalable.
- **Deeper Analytics:** Go beyond the headline CPI number. The system must calculate Month-over-Month (MoM) and Year-over-Year (YoY) inflation rates and, crucially, identify which spending categories are the primary **drivers of inflation** each month.
- **Interactive Visualization:** Static charts are not enough. Use a powerful library like **Plotly** to create an interactive dashboard that allows for drilling down into the data.

### 2.4. Basket and Weight Example
#### **Step 1: Construct the City-Specific Baskets**

**Basket Harmonization:** While the items will differ, the *categories* must be identical, based on the GSO's 11 official groups. This ensures a structured comparison. Inside the "Food" category, Hanoi might have `Bún chả` while HCMC has `Cơm tấm`, but they both contribute to the same overarching category.

Create two baskets that are comparable by category but specific in their items. Below is a detailed example. You must customize this based on your own consumption.

| Category | Hanoi Specific Items | Ho Chi Minh City Specific Items | Data Source Suggestion | Interval |
| :--- | :--- | :--- | :--- | :--- |
| **1. Food & Catering** | Gạo ST25, Thịt lợn ba chỉ, Bún chả (1 suất), Phở bò (1 bát), Cà phê trứng | Gạo ST25, Thịt lợn ba chỉ, Cơm tấm sườn bì chả (1 đĩa), Hủ tiếu gõ (1 tô), Cà phê sữa đá | Supermarket websites (WinMart, Go!), specific local quán you frequent | Weekly |
| **2. Housing & Utilities**| Rent (Căn hộ 70m² ở Cầu Giấy), Electricity (Giá điện EVN Hanoi), Water, LPG Gas | Rent (Căn hộ 70m² ở Bình Thạnh), Electricity (Giá điện EVN HCMC), Water, LPG Gas | Batdongsan.com.vn (for rent), EVN websites, utility bills | Monthly |
| **3. Transport** | Xăng RON95, Vé xe bus tháng, GrabBike (chuyến 5km) | Xăng RON95, GrabBike (chuyến 5km), Chi phí gửi xe máy tháng | Petrolimex, Grab app, local parking fee checks | Weekly/Monthly |
| **4. Garments & Footwear**| Áo khoác gió (seasonal check), T-shirt (e.g., Canifa/Uniqlo) | Quần short/jeans, T-shirt (e.g., local brand/Uniqlo) | Retailer websites, in-store checks | Monthly |
| **5. Household Items** | Nước rửa chén Sunlight | Nước rửa chén Sunlight | Supermarket websites | Monthly |
| **6. Medicine** | Panadol Extra (hộp), Nước muối sinh lý | Panadol Extra (hộp), Nước muối sinh lý | Pharmacity, Long Châu websites | Monthly |
| **7. Education** | Vở kẻ ngang (1 quyển), Tiền học thêm (if applicable) | Vở kẻ ngang (1 quyển), Tiền học thêm (if applicable) | Bookstore websites, personal tracking | Quarterly |
| **8. Culture & Ent.** | Vé xem phim (CGV), Trà chanh (vỉa hè) | Vé xem phim (CGV), Cà phê bệt (Nhà thờ Đức Bà) | CGV app, manual check | Monthly |
| **9. Other Services** | Cắt tóc nam (tiệm bình dân) | Cắt tóc nam (tiệm bình dân) | Manual check | Monthly |
| **10. Beverages** | Bia Hà Nội (1 lon) | Bia Saigon (1 lon) | Supermarket websites | Weekly |
| **11. Telecom** | Gói cước di động 4G (Vinaphone/Viettel), Internet FPT/Viettel | Gói cước di động 4G (Vinaphone/Viettel), Internet FPT/Viettel | Service provider websites | Monthly |

#### **Step 2: Establish Weights for Each City**

This is crucial. Your spending habits might differ if you were living in each city. If you live in one, estimate for the other based on perceived costs.

**Example Weighting (Hypothetical):**

| Category | Hanoi Weight | HCMC Weight | Rationale for Difference |
| :--- | :--- | :--- | :--- |
| Food & Catering | 40% | 38% | Slightly higher eating-out culture in HCMC, but could be similar. |
| Housing & Utilities | 30% | 35% | Rent is often perceived as slightly higher in HCMC for comparable locations. |
| Transport | 8% | 10% | Larger city sprawl and potentially longer commutes in HCMC. |
| Garments | 5% | 3% | Hanoians need a winter wardrobe, a negligible expense in HCMC. |
| Other Categories | 17% | 14% | Summing up the rest. |
| **Total** | **100%** | **100%** | **Must sum to 100%** |

## 3. Implementation Details

### 3.1. Project Structure

```
CPI_tracker/
│
├── data/
│   ├── hanoi_prices.csv        # Price data for Hanoi
│   ├── hcmc_prices.csv         # Price data for HCMC
│   └── weights.csv             # Category weights for both cities
│
├── cpi_analyzer.py             # Core OOP class for all calculations
├── visualizer.py               # Module for creating Plotly graphs
└── main.py                     # Main execution script
```

### 3.2. How to Use the Project

#### Step 1: Prerequisites
Ensure you have Python installed. Then, install the required libraries:
```bash
pip install pandas plotly kaleido
```

#### Step 2: Prepare the Data
The entire analysis is driven by the three CSV files in the `data/` directory.
- **`weights.csv`**: Defines the percentage of your budget spent on each category. The weights for each city **must sum to 1.0**.
  ```csv
  category,weight_hanoi,weight_hcmc
  Food & Catering,0.35,0.34
  Housing & Utilities,0.28,0.32
  ...
  ```
- **`hanoi_prices.csv` / `hcmc_prices.csv`**: Contain the raw price data. For the analysis to work correctly:
    - The `date` column must be in `YYYY-MM-DD` format.
    - Each item must have a price entry for every date in the series.
    - For YoY calculations, you must have at least 13 months of data.
  ```csv
  date,category,item,price
  2024-09-30,Food & Catering,Pho Bo,50000
  2024-10-31,Food & Catering,Pho Bo,52000
  ...
  ```

#### Step 3: Run the Analysis
Navigate to the project's root directory (`cpi_tracker_advanced/`) in your terminal and execute the main script:
```bash
python main.py
```

#### Step 4: Interpret the Output
1.  **Console Output:** The terminal will display a summary DataFrame with the latest CPI values, MoM, and YoY inflation rates. It will also print a detailed breakdown of which categories contributed most to the latest month's inflation.
2.  **Interactive Plots:** Your default web browser will automatically open three tabs containing:
    - A line chart of the overall CPI trend.
    - A dashboard of MoM and YoY inflation rates.
    - A pie chart showing the inflation drivers for the most recent month.

### 3.3. Code Architecture
- **`main.py`**: Acts as the controller. It sets the configuration, initializes the `CPIAnalyzer`, runs the analysis, and calls the `visualizer` functions to display the results.
- **`cpi_analyzer.py`**: The engine of the project. The `CPIAnalyzer` class handles all the heavy lifting: loading data, calculating the base CPI, computing advanced metrics (MoM, YoY), and determining inflation contribution by category.
- **`visualizer.py`**: A dedicated module for presentation. It takes the final processed data from the analyzer and transforms it into interactive Plotly graphs. This separation keeps the logic and presentation layers distinct.

## 4. Future Development Roadmap

This project is a strong foundation. A new developer can contribute by focusing on the following areas:

### 4.1. Data Automation & Management
- **Web Scraping:** The most impactful next step. Develop Python scripts using `BeautifulSoup` or `Scrapy` to automatically collect price data from online sources (e.g., supermarket websites like WinMart, e-commerce platforms like Tiki, property sites like Batdongsan.com.vn, and official sources like Petrolimex).
- **Database Integration:** Replace the CSV files with a database (like SQLite or PostgreSQL) to handle larger volumes of data more efficiently and robustly.

### 4.2. Advanced Analysis & Features
- **Benchmark Against Official Data:** Incorporate official CPI data from the General Statistics Office of Vietnam (GSO) into the dashboard to compare your personal index against the national average.
- **Statistical Analysis:** Calculate the volatility of prices for different categories to identify which goods have the most unstable prices.
- **"What-If" Scenarios:** Add features to simulate the impact of future price shocks. For example, "If petrol prices increase by 20%, what is the immediate impact on my personal CPI?"

### 4.3. Application & User Interface
- **Web Application:** Build a user-friendly web front-end using a framework like **Streamlit** (for rapid development) or **Flask/Django** (for a full-featured application). This would allow a non-technical user to input their own spending weights, view charts, and track their personal inflation over time without running a script.
- **Alerting System:** Implement an email or push notification system that triggers an alert when the inflation rate for a specific category (e.g., "Transport") exceeds a predefined threshold.