import pandas as pd
import sqlite3

def clean_met_office_data(file_path, station_name):
    # 1. Load data and let Pandas figure out the columns itself first
    df = pd.read_csv(file_path, sep=r'\s+', skiprows=7, na_values='---', on_bad_lines='skip')
    
    # 2. Logic: Only name the columns that actually exist to avoid the 'mismatch' error
    standard_names = ['Year', 'Month', 'Max_Temp', 'Min_Temp', 'AF_Days', 'Rain_mm', 'Sun_Hours']
    df.columns = standard_names[:len(df.columns)]
    
    # 3. Add the station tag
    df['Station'] = station_name
    
    # 4. Clean symbols (* or #) from the numeric columns that exist
    for col in ['Max_Temp', 'Min_Temp', 'Rain_mm', 'Sun_Hours']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(r'[*#]', '', regex=True), errors='coerce')
    
    return df

# --- Main Pipeline ---
braemar_df = clean_met_office_data('Braemar.txt', 'Braemar')
leuchars_df = clean_met_office_data('Leuchars.txt', 'Leuchars')

combined_weather = pd.concat([braemar_df, leuchars_df], ignore_index=True)

# Save to the SQL database
conn = sqlite3.connect('scotland_weather.db')
combined_weather.to_sql('weather_data', conn, if_exists='replace', index=False)
conn.close()

print("Success! Your 'scotland_weather.db' is ready.")