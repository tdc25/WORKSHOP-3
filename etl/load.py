import os

# SAVE PROCESSED DATA

def save_processed_data(
    df,
    output_path="data/processed/",
    file_name="unified_happiness.csv"
):

    os.makedirs(
        output_path,
        exist_ok=True
    )

    full_path = os.path.join(
        output_path,
        file_name
    )

    df.to_csv(
        full_path,
        index=False
    )

    print(f"Dataset saved successfully: {full_path}")