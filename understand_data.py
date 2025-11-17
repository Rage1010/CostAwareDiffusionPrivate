import pandas as pd
import sys

def analyze_columns(file_path, columns):
    """
    Analyzes specified columns in a CSV file for distinct, min, max, 
    and missing values.

    Args:
        file_path (str): The path to the CSV file.
        columns (list): A list of column names to analyze (e.g., ['x', 'y']).
    """
    print(f"--- Analyzing CSV File ---")
    print(f"Path: {file_path}\n")

    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(file_path)

        # Iterate over the columns the user wants to analyze
        for col in columns:
            if col in df.columns:
                # Check that the data is integral, as specified
                if pd.api.types.is_integer_dtype(df[col]):
                    
                    # --- Perform the analysis ---
                    distinct_count = df[col].nunique()
                    min_value = df[col].min()
                    max_value = df[col].max()
                    
                    print(f"Results for Column: '{col}'")
                    print(f"  - Number of Distinct Values: {distinct_count}")
                    print(f"  - Minimum Value: {min_value}")
                    print(f"  - Maximum Value: {max_value}")

                    # --- New code to find missing integers ---
                    if pd.isna(min_value) or pd.isna(max_value):
                        print("  - Cannot check for missing integers (min/max is NaN).")
                    else:
                        # Create a set of all integers in the expected range
                        expected_values = set(range(int(min_value), int(max_value) + 1))
                        
                        # Create a set of the actual values present in the column
                        actual_values = set(df[col].dropna().unique())
                        
                        # Find the difference
                        missing_values = expected_values - actual_values
                        
                        if not missing_values:
                            print("  - No missing integers in the range.")
                        else:
                            print(f"  - Found {len(missing_values)} missing integer(s).")
                            # To avoid printing thousands of numbers, print a sample
                            missing_list = sorted(list(missing_values))
                            if len(missing_list) > 20:
                                print(f"    - Sample of missing values: {missing_list[:10]} ... {missing_list[-10:]}")
                            else:
                                print(f"    - Missing values: {missing_list}")
                    # --- End of new code ---

                    print("-" * 20)
                    
                else:
                    print(f"Warning: Column '{col}' is not integral. Skipping.")
                    print("-" * 20)
            else:
                print(f"Error: Column '{col}' not found in the file.")
                print("-" * 20)

    except FileNotFoundError:
        print(f"ERROR: File not found at the specified path.")
        print("Please check that the path is correct.")
    except Exception as e:
        print(f"An error occurred: {e}")

# --- Configuration ---

# The file path you provided
FILE_PATH = "/mnt/home/sabil/raghav/cost_aware_version/CostTabDiff/data/toydata/toydata.csv"

# The columns you want to analyze
COLUMNS_TO_ANALYZE = ['x', 'y']

# --- Run the Analysis ---
if __name__ == "__main__":
    # Check if pandas is installed
    try:
        pd
    except NameError:
        print("pandas library not found.")
        print("Please install it by running: pip install pandas")
        sys.exit(1)
        
    analyze_columns(FILE_PATH, COLUMNS_TO_ANALYZE)

