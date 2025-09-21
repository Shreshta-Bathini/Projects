import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

def timeStampsfromLog(csv_lines):
    timeStamps = []
    header = csv_lines[0].strip().split(',')
    print(f"CSV header columns: {header}")
    
    try:
        time_idx = header.index('Time')
    except ValueError:
        raise ValueError("'Time' column not found in CSV header.")

    for row in csv_lines[1:]:
        row = row.strip()
        if not row:
            continue
        parts = row.split(',')
        if len(parts) <= time_idx:
            continue
        time_str = parts[time_idx].strip()

        print(f"Parsing timestamp: '{time_str}'")

        try:
            timestamp = datetime.strptime(time_str, "%a %b %d %H:%M:%S %Y")
            timeStamps.append(timestamp)
        except Exception as e:
            print(f"Failed to parse timestamp '{time_str}': {e}")
            continue

    return timeStamps


def linePlot(csv_data):
    timestamps = timeStampsfromLog(csv_data)

    if not timestamps:
        raise ValueError("No valid timestamps found.")

    np_times = np.array(timestamps, dtype='datetime64[s]')
    unique_times, counts = np.unique(np_times, return_counts=True)
    plot_times = unique_times.astype('O')

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.plot(plot_times, counts, linestyle='-', marker='o', color='red')
    ax.set_title("Event Count Over Time")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Count")
    ax.tick_params(axis='x', rotation=45)
    fig.tight_layout()

    return fig
