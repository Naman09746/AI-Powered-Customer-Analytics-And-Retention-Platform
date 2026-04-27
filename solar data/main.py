import requests
import datetime
import statistics
from collections import defaultdict
import matplotlib.pyplot as plt

def fetch_nasa_power_data(lat, lon, start_date, end_date):
    """
    Fetches daily solar irradiance data from NASA POWER API.
    
    Parameters:
        lat (float): Latitude of the location.
        lon (float): Longitude of the location.
        start_date (str): Start date in YYYYMMDD format.
        end_date (str): End date in YYYYMMDD format.
    
    Returns:
        dict: A dictionary where keys are date strings (YYYYMMDD) and values are irradiance data.
    """
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        'parameters': 'ALLSKY_SFC_SW_DWN',
        'community': 'RE',
        'latitude': 10.00,
        'longitude': 76.30,
        'start': start_date,
        'end': end_date,
        'format': 'JSON'
    }
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception("Error fetching data from NASA POWER API")
    
    data = response.json()
    try:
        daily_data = data['properties']['parameter']['ALLSKY_SFC_SW_DWN']
    except KeyError:
        raise Exception("Unexpected data format returned by NASA POWER API")
    return daily_data

def compute_daily_means(daily_data):
    """
    Computes the mean irradiance for each calendar day (MM-DD) across the provided period.
    February 29 is skipped.
    
    Parameters:
        daily_data (dict): Dictionary with date keys (YYYYMMDD) and irradiance values.
    
    Returns:
        dict: Dictionary with keys as "MM-DD" and values as the mean irradiance.
    """
    # Group values by calendar day
    day_values = defaultdict(list)
    for date_str, value in daily_data.items():
        # Convert the date string to a datetime object
        date_obj = datetime.datetime.strptime(date_str, '%Y%m%d')
        # Skip leap day (Feb 29)
        if date_obj.month == 2 and date_obj.day == 29:
            continue
        day_key = date_obj.strftime('%m-%d')
        day_values[day_key].append(value)
    
    # Compute the mean value for each day
    daily_means = {day: statistics.mean(values) for day, values in day_values.items()}
    return daily_means

def plot_daily_means(daily_means):
    """
    Plots the mean daily irradiance over one typical year.
    
    Parameters:
        daily_means (dict): Dictionary with keys as "MM-DD" and values as mean irradiance.
    """
    # Sort the keys in calendar order
    days = list(daily_means.keys())
    # Convert each day to a tuple (month, day) for sorting
    day_tuples = [(int(day.split('-')[0]), int(day.split('-')[1])) for day in days]
    sorted_day_tuples = sorted(day_tuples)
    sorted_days = ["{:02d}-{:02d}".format(month, day) for month, day in sorted_day_tuples]
    
    # Get the corresponding mean values in sorted order
    y_values = [daily_means[day] for day in sorted_days]
    
    plt.figure(figsize=(15, 5))
    plt.plot(sorted_days, y_values, marker='o', linestyle='-')
    plt.title("Mean Daily All-Sky Surface Shortwave Downward Irradiance")
    plt.xlabel("Day (MM-DD)")
    plt.ylabel("Irradiance (W/m²)")
    plt.xticks(rotation=90, fontsize=8)
    plt.tight_layout()
    plt.show()

def main():
    # Input coordinates (example: Los Angeles)
    lat = 34.05    # Latitude
    lon = -118.25  # Longitude

    # Define a 5-year period (adjust these dates as needed)
    start_date = "20160101"  # January 1, 2016
    end_date   = "20201231"  # December 31, 2020
    
    # Fetch data from NASA POWER API
    daily_data = fetch_nasa_power_data(lat, lon, start_date, end_date)
    
    # Compute the mean for each calendar day across the 5 years
    daily_means = compute_daily_means(daily_data)
    
    # Plot the mean daily values over a typical year
    plot_daily_means(daily_means)

if __name__ == "__main__":
    main()
