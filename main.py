from cpi_analyzer import CPIAnalyzer
from visualizer import generate_html_report
import pandas as pd

# --- Configuration ---
CITIES = ['Hanoi', 'HCMC']
CONFIG = {
    'prices_paths': {
        'Hanoi': 'data/hanoi_monthly.csv',
        'HCMC': 'data/hcmc_monthly.csv'
    },
    'weekly_prices_paths': {
        'Hanoi': 'data/hanoi_weekly.csv',
        'HCMC': 'data/hcmc_weekly.csv'
    },
    'weights_path': 'data/weights.csv',
    'base_date': '2025-07-31'
}

def main():
    """
    Main function to run the CPI analysis and generate a single,
    self-contained HTML report.
    """
    pd.set_option('display.float_format', '{:.2f}'.format)
    pd.set_option('display.width', 120)

    # --- 1. Run Core Analysis ---
    analyzer = CPIAnalyzer(
        prices_paths=CONFIG['prices_paths'],
        weights_path=CONFIG['weights_path'],
        base_date=CONFIG['base_date']
    )
    results_df = analyzer.run_analysis()

    # --- 1b. Weekly Analysis (latest 4 weeks) ---
    weekly_analyzer = CPIAnalyzer(
        prices_paths=CONFIG['weekly_prices_paths'],
        weights_path=CONFIG['weights_path'],
        base_date=CONFIG['base_date']
    )
    results_df_weekly = weekly_analyzer.run_analysis()
    
    # --- 2. Display Summary in Console ---
    print("\n--- CPI Analysis Results ---")
    display_cols = [col for col in results_df.columns if 'cat_cpi' not in col]
    print(results_df[display_cols].tail())

    # --- 3. Get Contribution Data for the Report ---
    contributions = {
        city: analyzer.get_latest_contribution(city) for city in CITIES
    }

    # --- 3b. Latest prices by category for each city ---
    latest_prices = {
        city: analyzer.get_latest_prices_by_category(city) for city in CITIES
    }

    # Weekly counterparts
    weekly_contributions = {
        city: weekly_analyzer.get_latest_contribution(city) for city in CITIES
    }
    weekly_latest_prices = {
        city: weekly_analyzer.get_latest_prices_by_category(city) for city in CITIES
    }

    # --- 4. Generate the Beautiful HTML Report ---
    # Timestamped report filename
    ts = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
    report_name = f"report/cpi_report_{ts}.html"

    generate_html_report(
        results_df=results_df,
        contribution_data=contributions,
        latest_prices=latest_prices,
        cities=CITIES,
        filename=report_name,
        weekly_results_df=results_df_weekly.tail(4),
        weekly_contribution_data=weekly_contributions,
        weekly_latest_prices=weekly_latest_prices,
    )

if __name__ == "__main__":
    main()
