import pandas as pd
from typing import Dict
import numpy as np

class CPIAnalyzer:
    """
    A class to load, process, and analyze CPI data for multiple cities.
    It handles data loading, validation, CPI calculation, and inflation contribution analysis.
    """
    def __init__(self, prices_paths: Dict[str, str], weights_path: str, base_date: str):
        """
        Initializes the CPIAnalyzer.

        Args:
            prices_paths (Dict[str, str]): Maps city names to their price CSV paths.
            weights_path (str): The file path for the category weights CSV.
            base_date (str): The base period date as a string (e.g., '2025-07-31').
        """
        self.prices_paths = prices_paths
        self.weights_path = weights_path
        self.base_date = pd.to_datetime(base_date)
        self.weights_df = None
        self.prices_dfs = {}
        self.results_df = None

    def _load_and_validate_data(self):
        """
        Loads all required data from CSV files and performs critical validation checks.
        """
        try:
            self.weights_df = pd.read_csv(self.weights_path).set_index('category')
            for city, path in self.prices_paths.items():
                df = self._read_prices_file(path)
                df['date'] = pd.to_datetime(df['date'])
                # Ensure column ordering and types
                df = df[['date', 'category', 'item', 'price']].copy()
                self.prices_dfs[city] = df
            print("Successfully loaded all data files.")
        except FileNotFoundError as e:
            print(f"Error loading data: {e}. Please check your file paths in CONFIG.")
            raise

        # --- **NEW**: Weight Validation ---
        for city in self.prices_paths.keys():
            weight_col = f'weight_{city.lower()}'
            if weight_col not in self.weights_df.columns:
                raise ValueError(f"Weight column '{weight_col}' not found in weights.csv.")
            
            total_weight = self.weights_df[weight_col].sum()
            if not np.isclose(total_weight, 1.0):
                print(f"\n--- VALIDATION WARNING for {city} ---")
                print(f"The sum of weights in '{weight_col}' is {total_weight:.2f}, not 1.0.")
                print("Results may be skewed. Please ensure weights sum to 1.0.")

    def _calculate_city_cpi(self, city: str) -> pd.DataFrame:
        """
        Calculates the overall and category-level CPI for a single city.
        This includes mapping base prices and weights to the price data.
        """
        prices_df = self.prices_dfs[city]
        city_lower = city.lower()
        weight_col = f'weight_{city_lower}'
        
        base_prices = prices_df[prices_df['date'] == self.base_date].set_index('item')['price']

        if base_prices.empty:
            raise ValueError(
                f"\n\nERROR: The base_date '{self.base_date.date()}' was not found "
                f"in the price data for {city}. Please check the date in main.py.\n"
            )
        
        prices_df['base_price'] = prices_df['item'].map(base_prices)
        prices_df['weight'] = prices_df['category'].map(self.weights_df[weight_col])

        # --- Robust Data Validation ---
        nan_weights = prices_df[prices_df['weight'].isna()]
        if not nan_weights.empty:
            missing_cats = nan_weights['category'].unique()
            raise SystemExit(
                f"\nVALIDATION ERROR: The following categories in '{self.prices_paths[city]}' "
                f"do not have a corresponding weight in 'weights.csv': {', '.join(missing_cats)}"
            )
        
        nan_base_prices = prices_df[prices_df['base_price'].isna()]
        if not nan_base_prices.empty:
            missing_items = nan_base_prices['item'].unique()
            raise SystemExit(
                f"\nVALIDATION ERROR: The following items did not have a price for the "
                f"base_date '{self.base_date.date()}': {', '.join(missing_items)}"
            )
        
        prices_df['price_relative'] = prices_df['price'] / prices_df['base_price']
        prices_df['weighted_price_relative'] = prices_df['price_relative'] * prices_df['weight']

        # Calculate overall CPI (index = 100 for base period)
        overall_cpi = prices_df.groupby('date')['weighted_price_relative'].sum() * 100
        overall_cpi = overall_cpi.rename(f'cpi_{city_lower}')

        # Calculate category-level price indices
        category_indices = prices_df.groupby(['date', 'category'])['price_relative'].mean().unstack()
        
        # Make category column names unique to prevent collisions when merging cities
        category_indices.columns = [
            f'cat_cpi_{city_lower}_{col.replace(" & ", "_").replace(" ", "_").lower()}' for col in category_indices.columns
        ]
        
        return pd.concat([overall_cpi, category_indices], axis=1)

    def run_analysis(self) -> pd.DataFrame:
        """
        Executes the full analysis pipeline: load, validate, calculate, and merge.

        Returns:
            pd.DataFrame: A comprehensive DataFrame with CPI, MoM/YoY inflation,
                          and category-level indices for all cities.
        """
        self._load_and_validate_data()
        
        city_results = [self._calculate_city_cpi(city) for city in self.prices_paths.keys()]
        
        self.results_df = pd.concat(city_results, axis=1)

        # Calculate MoM and YoY Inflation rates
        for city in self.prices_paths.keys():
            cpi_col = f'cpi_{city.lower()}'
            self.results_df[f'mom_inflation_{city.lower()}_%'] = self.results_df[cpi_col].pct_change() * 100
            self.results_df[f'yoy_inflation_{city.lower()}_%'] = self.results_df[cpi_col].pct_change(periods=12) * 100

        # Ensure the index is a DatetimeIndex for time-series plotting
        self.results_df.index = pd.to_datetime(self.results_df.index)
        
        return self.results_df
        
    def get_latest_contribution(self, city: str) -> pd.Series:
        """
        Calculates how much each category contributed to the latest MoM inflation.

        The contribution is the category's price change (MoM) multiplied by its
        weight in the overall CPI basket. A positive value indicates inflationary
        pressure, while a negative value indicates deflationary pressure.

        Args:
            city (str): The city to analyze ('Hanoi' or 'HCMC').

        Returns:
            pd.Series: A series where the index is the category and the values are
                       their percentage point contribution to the total MoM inflation.
        """
        if self.results_df is None or len(self.results_df) < 2:
            return pd.Series(dtype=float, name="Contribution")

        latest_date = self.results_df.index[-1]
        prev_date = self.results_df.index[-2]
        
        city_lower = city.lower()
        contributions = {}
        for category in self.weights_df.index:
            weight_col = f'weight_{city_lower}'
            cat_cpi_col = f'cat_cpi_{city_lower}_{category.replace(" & ", "_").replace(" ", "_").lower()}'
            
            if cat_cpi_col not in self.results_df.columns:
                continue

            weight = self.weights_df.loc[category, weight_col]
            cat_cpi_latest = self.results_df.loc[latest_date, cat_cpi_col]
            cat_cpi_prev = self.results_df.loc[prev_date, cat_cpi_col]
            
            # Formula: (Category % Change) * (Category Weight)
            contribution = ((cat_cpi_latest / cat_cpi_prev) - 1) * weight * 100
            contributions[category] = contribution
            
        return pd.Series(contributions, name="Contribution").sort_values(ascending=False)

    def get_latest_prices_by_category(self, city: str) -> pd.DataFrame:
        """
        Return the latest available item price for each category for a given city.

        Args:
            city (str): City name matching the keys in prices_paths.

        Returns:
            pd.DataFrame: Columns [category, item, price, date] for the latest month.
        """
        if city not in self.prices_dfs:
            raise ValueError(f"City '{city}' not loaded. Run run_analysis() first.")

        df = self.prices_dfs[city].copy()
        if df.empty:
            return pd.DataFrame(columns=["category", "item", "price", "date"])  # empty

        latest_date = df['date'].max()
        latest_df = df[df['date'] == latest_date].copy()

        # In case multiple items exist within a category, keep the first deterministic one
        latest_df.sort_values(["category", "item"], inplace=True)
        latest_unique = latest_df.drop_duplicates(subset=["category"], keep="first")

        # Select and order columns
        latest_unique = latest_unique[["category", "item", "price", "date"]]
        return latest_unique.reset_index(drop=True)

    # --- Helpers for flexible input formats ---
    def _read_prices_file(self, path: str) -> pd.DataFrame:
        """
        Reads a prices CSV file which can be in either:
        - Long format: columns [date, category, item, price]
        - Transposed wide format with two header rows (category, item) and date column

        Returns a standardized long-form DataFrame with columns:
        [date, category, item, price]
        """
        # Try transposed wide format with two header rows first
        try:
            df_multi = pd.read_csv(path, header=[0, 1])
            # Flatten columns to strings for robust handling
            flat_cols: list[str] = []
            date_col_name = None
            for col in df_multi.columns:
                if isinstance(col, tuple):
                    l0 = '' if pd.isna(col[0]) else str(col[0]).strip()
                    l1 = '' if pd.isna(col[1]) else str(col[1]).strip()
                    if l0.lower() == 'date' or l1.lower() == 'date':
                        flat_cols.append('date')
                        date_col_name = 'date'
                    else:
                        flat_cols.append(f"{l0}|||{l1}")
                else:
                    # Single-level column (unexpected in transposed), just coerce
                    name = '' if pd.isna(col) else str(col).strip()
                    if name.lower() == 'date':
                        flat_cols.append('date')
                        date_col_name = 'date'
                    else:
                        flat_cols.append(name)
            df_flat = df_multi.copy()
            df_flat.columns = flat_cols
            if date_col_name is None or 'date' not in df_flat.columns:
                raise ValueError("Not a transposed file or date column not found")

            long_df = df_flat.melt(id_vars=['date'], var_name='cat_item', value_name='price')
            # Split cat/item back
            split = long_df['cat_item'].astype(str).str.split('|||', n=1, expand=True, regex=False)
            long_df['category'] = split[0].str.strip()
            long_df['item'] = split[1].str.strip()
            long_df = long_df.drop(columns=['cat_item'])
            # Drop rows where cat/item missing
            long_df = long_df.dropna(subset=['category', 'item'])
            return long_df[['date', 'category', 'item', 'price']]
        except Exception:
            # Fallback to the original expected long format
            df = pd.read_csv(path)
            cols = [c.strip().lower() for c in df.columns]
            # Try to standardize column names
            rename_map = {}
            for c in df.columns:
                cl = c.strip().lower()
                if cl == 'date':
                    rename_map[c] = 'date'
                elif cl == 'category':
                    rename_map[c] = 'category'
                elif cl == 'item':
                    rename_map[c] = 'item'
                elif cl == 'price':
                    rename_map[c] = 'price'
            df = df.rename(columns=rename_map)
            required = {'date', 'category', 'item', 'price'}
            if not required.issubset(set(df.columns)):
                missing = required.difference(set(df.columns))
                raise ValueError(f"Unsupported CSV format for {path}. Missing columns: {', '.join(missing)}")
            return df[['date', 'category', 'item', 'price']]
