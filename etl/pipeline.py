from extract import extract_data
from transform import transform_data
from load import save_processed_data

def run_pipeline():

    print("\n==============================")
    print("STARTING ETL PIPELINE")
    print("==============================\n")

    # EXTRACT

    print("Extracting datasets...\n")

    datasets = extract_data()

    # TRANSFORM
   
    print("\nTransforming datasets...\n")

    unified_df = transform_data(
        datasets
    )
    # VALIDATION
    # =====================================

    print("\n==============================")
    print("DATASET VALIDATION")
    print("==============================\n")

    print("Shape:")
    print(unified_df.shape)

    print("\nColumns:")
    print(unified_df.columns)

    print("\nMissing Values:")
    print(unified_df.isnull().sum())

    print("\nData Types:")
    print(unified_df.dtypes)

    print("\nPreview:")
    print(unified_df.head())
    
    # LOAD

    print("\nSaving processed dataset...\n")

    save_processed_data(
        unified_df
    )

    print("\n==============================")
    print("ETL PIPELINE COMPLETED")
    print("==============================\n")

# EXECUTE PIPELINE

if __name__ == "__main__":

    run_pipeline()