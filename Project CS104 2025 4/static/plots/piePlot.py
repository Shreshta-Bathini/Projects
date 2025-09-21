import matplotlib.pyplot as py
import numpy as np

def pie_plot(csv_path) :
    count = np.zeros(2,dtype=int)
    with open(csv_path, 'r') as f:
        header_line = f.readline()
        header = [h.strip() for h in header_line.split(',')]

        for line in f:
            row = [p.strip() for p in line.split(',')]
            if len(row) > 3 :
                level = row[1]
                if level == 'notice':
                    count[0] += 1
                elif level == 'error':
                    count[1] += 1

    labels = ['notice', 'error']
    sizes = [count[0], count[1]]

    fig, ax = py.subplots(figsize=(10, 8))
    ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')
    ax.set_title('Level State Distribution')
    return fig




