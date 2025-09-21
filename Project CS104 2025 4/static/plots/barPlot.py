import matplotlib.pyplot as py
import numpy as np

def barPlot(csv_path):
    count = np.zeros(6, dtype=int)
    with open(csv_path, 'r') as f:
        header_line = f.readline()
        header = [h.strip() for h in header_line.split(',')]
        for line in f:
            row = [p.strip() for p in line.split(',')]
            if len(row) > 3:
                event_code = row[3].strip()  # Strip whitespace here
                if event_code == "E1":
                    count[0] += 1
                elif event_code == "E2":
                    count[1] += 1
                elif event_code == "E3":
                    count[2] += 1
                elif event_code == "E4":
                    count[3] += 1
                elif event_code == "E5":
                    count[4] += 1
                elif event_code == "E6":
                    count[5] += 1
            else:
                print(f"Skipping malformed row: {row}")

    print("Event counts:", count)  # Debug print

    labels = ["E1", "E2", "E3", "E4", "E5", "E6"]
    size = count.tolist()

    fig, ax = py.subplots(figsize=(10, 8))
    ax.bar(labels, size, color='purple')
    ax.set_title("Event Code Distribution")
    ax.set_xlabel("Event code")
    ax.set_ylabel("Count")
    ax.tick_params(axis='x', rotation=45)
    fig.tight_layout()

    return fig
