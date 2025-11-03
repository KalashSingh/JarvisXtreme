# JARVIS_XTREME/modules/data_analyzer.py
import pandas as pd
import matplotlib.pyplot as plt
import os
import logging

def analyze_csv(file_path):
    """Pandas se CSV analyze karta hai aur Matplotlib se plot dikhata hai."""
    try:
        expanded_path = os.path.expanduser(file_path)
        
        if not os.path.exists(expanded_path):
            logging.error(f"File not found: {expanded_path}")
            return f"Boss, yeh file '{file_path}' mujhe mil nahi rahi hai. Path check karein?"

        df = pd.read_csv(expanded_path)
        logging.info(f"Analyzing CSV: {expanded_path}")

        # Basic analysis
        summary = f"Sir, file '{os.path.basename(file_path)}' analyze kar li hai.\n"
        summary += f"Total rows: {len(df)}\n"
        summary += "Column names hain: " + ", ".join(df.columns) + "\n"
        
        # Simple description (agar numerical data hai)
        desc = df.describe()
        if not desc.empty:
            summary += "\nData ka descriptive summary:\n" + str(desc)

        # Plot generate karein
        numerical_cols = df.select_dtypes(include=['number']).columns
        if not numerical_cols.empty:
            first_num_col = numerical_cols[0]
            plt.figure(figsize=(10, 6))
            df[first_num_col].hist(bins=20, grid=False, edgecolor='black')
            plt.title(f'Histogram of {first_num_col}')
            plt.xlabel(first_num_col)
            plt.ylabel('Frequency')
            plt.tight_layout()
            
            # Plot ko pop-up window mein dikhayein
            logging.info(f"Displaying histogram for {first_num_col}")
            # Use plt.show(block=False) on macOS to prevent program freeze
            plt.show(block=False) 
            summary += f"\n...aur maine {first_num_col} ka histogram plot display kar diya hai."
        else:
            summary += "\n...is file mein koi numerical data nahi mila plot karne ke liye."

        return summary

    except Exception as e:
        logging.error(f"Error during CSV analysis: {e}")
        return f"Sir, file analyze karte time error aa gaya: {e}"

# Test if Matplotlib is working
