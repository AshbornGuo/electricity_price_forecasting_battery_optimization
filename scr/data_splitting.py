import os
import pandas as pd


"""
Split the electricity price feature dataset into training, validation, and test sets.

The data is split chronologically based on the year in Dutch local time:
- Training set: 2022–2023
- Validation set: 2024
- Test set: 2025

The script checks the total number of samples and the chronological order
of the splits, then saves them as CSV files in the data/split folder.
"""

def splitting():
    # Load feature dataset
    df = pd.read_csv(
        "data/processed/features22_25.csv",
        index_col=0
    )

    df.index = pd.to_datetime(df.index, utc=True)
    df = df.sort_index()

    # print("Original dataset shape:", df.shape)

    # Convert to Dutch local time
    local_time = df.index.tz_convert("Europe/Amsterdam")

    # Training set: 2022-2023
    train_df = df.loc[
        (local_time.year >= 2022)
        & (local_time.year <= 2023)
    ].copy()

    # Validation set: 2024 
    val_df = df.loc[
        local_time.year == 2024
    ].copy()

    # Test set: 2025
    test_df = df.loc[
        local_time.year == 2025
    ].copy()

    ## check the reuslt
    # print("\nTraining dataset:")
    # print("Shape:", train_df.shape)
    # print("Start:", train_df.index.min())
    # print("End:", train_df.index.max())

    # print("\nValidation dataset:")
    # print("Shape:", val_df.shape)
    # print("Start:", val_df.index.min())
    # print("End:", val_df.index.max())

    # print("\nTest dataset:")
    # print("Shape:", test_df.shape)
    # print("Start:", test_df.index.min())
    # print("End:", test_df.index.max())

    # Check total number of samples
    assert len(train_df) + len(val_df) + len(test_df) == len(df)

    # Check chronological order
    assert train_df.index.max() < val_df.index.min()
    assert val_df.index.max() < test_df.index.min()



    # Create output directory
    os.makedirs("data/split", exist_ok=True)

    # Save datasets
    train_df.to_csv("data/split/train.csv")
    val_df.to_csv("data/split/validation.csv")
    test_df.to_csv("data/split/test.csv")

    print("\nDataset splitting completed.")

if __name__ == "__main__":
    splitting()