
from pathlib import Path
import pandas as pd


"""
Convert Dutch day-ahead electricity prices from 15-minute to hourly data.

This script processes October, November, and December 2025.
It calculates the hourly average price and saves the results as CSV files.
The original 15-minute files are not modified.

Run this script from the project root.
"""

def covert_m_h():
    # Run from the project root. Originals are never modified.
    input_folder = Path('data/raw/minutes')
    output_folder = Path('data/raw/prices')

    # Validate all input files before writing output.
    results = []
    for month in (10, 11, 12):
        input_file = input_folder / f'2025_{month:02d}_15min.csv'
        output_file = output_folder / f'2025_{month:02d}.csv'

        df = pd.read_csv(input_file, index_col=0)
        df.index = pd.to_datetime(df.index, utc=True)
        if df.index.has_duplicates:
            raise ValueError(f'{input_file}: duplicated timestamps')
        if df.shape[1] != 1:
            raise ValueError(f'{input_file}: expected one price column')
        df = df.apply(pd.to_numeric, errors='raise').sort_index()
        start = pd.Timestamp(f'2025-{month:02d}-01', tz='Europe/Amsterdam').tz_convert('UTC')
        end = (pd.Timestamp(f'2025-{month:02d}-01', tz='Europe/Amsterdam') + pd.DateOffset(months=1)).tz_convert('UTC')
        expected = pd.date_range(start, end, freq='15min', inclusive='left')
        if not df.index.equals(expected) or df.isna().any().any():
            raise ValueError(f'{input_file}: missing, extra, or invalid 15-minute records; no output written')
        results.append((output_file, df.resample('1h').mean().round(2)))

    output_folder.mkdir(parents=True, exist_ok=True)
    for output_file, hourly in results:
        hourly.to_csv(output_file, index_label='timestamp')
        print(f'Saved {output_file}: {len(hourly)} hourly rows')

if __name__ == "__main__":
    covert_m_h()
