from flask import Flask, render_template, request, redirect, url_for, send_file , abort
import os
import subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
from static.plots.barPlot import barPlot as bar_generate_plot
from static.plots.piePlot import pie_plot as pie_generate_plot
from static.plots.linePlot import linePlot as line_generate_plot

from datetime import datetime
import numpy as np


app = Flask(__name__, static_folder='static')

Upload_files = 'Input'
Exit_files = 'Output'
os.makedirs(Upload_files,exist_ok=True)
os.makedirs(Exit_files,exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def logUpload():
    if request.method == 'POST':
        file = request.files.get('file')
        if file:
            upload_path = os.path.join(Upload_files, file.filename)
            csv_path = os.path.join(Exit_files, file.filename + '.csv')
            file.save(upload_path)
            # Define CSV output path in Output folder
            csv_filename = file.filename + '.csv'
            csv_path = os.path.join(Exit_files, csv_filename)
            
            with open(csv_path, 'w') as csv_file:
                subprocess.run(['bash', 'bash.sh', upload_path], stdout=csv_file, check=True)

            return redirect(url_for('logDisplay', filename=file.filename + '.csv'))
        # If file is missing, show the upload page again (optionally with an error message)
        return render_template('logUpload.html')
    # Always return a response for GET requests
    return render_template('logUpload.html')


@app.route('/logDisplay')
def logDisplay():
    filename = request.args.get('filename')
    csv_path = os.path.join(Exit_files, filename)

    if not os.path.isfile(csv_path):
        return f"CSV file not found at {csv_path}", 404

    data = []
    try:
        with open(csv_path, 'r') as f:
            lines = f.readlines()
            
            for line in lines:
                # Strip newline and split by comma
                row = line.strip().split(',')
                data.append(row)
    except Exception as e:
        return f"Error reading CSV file: {e}", 500

    return render_template('logDisplay.html', filename=filename, data=data)


@app.route('/download/<filename>')
def download_log(filename) :
    filepath = os.path.join(Exit_files,filename)
    return send_file(filepath,as_attachment=True)

def filter_data_by_time(csv_lines, start_time=None, end_time=None):
    header = csv_lines[0].strip().split(',')
    time_idx = header.index('Time')
    
    filtered = [csv_lines[0]]  # Keep header
    
    for line in csv_lines[1:]:
        try:
            timestamp_str = line.split(',')[time_idx].strip()
            timestamp = datetime.strptime(timestamp_str, "%a %b %d %H:%M:%S %Y")
            
            if (start_time is None or timestamp >= start_time) and \
               (end_time is None or timestamp <= end_time):
                filtered.append(line)
                
        except Exception as e:
            print(f"Skipping malformed line: {e}")
    return filtered

        

@app.route('/graphs_and_plots/<filename>', methods=['GET','POST'])
def graphs_and_plots(filename):
    csv_path = os.path.join(Exit_files, filename)

    if not os.path.exists(csv_path):
        return f"File {filename} not found!", 404
    
    # Initialize time variables
    start_time = None
    end_time = None

    # Process time filter form
    if request.method == 'POST':
        try:
            if request.form.get('start_time'):
                start_time = datetime.fromisoformat(request.form['start_time'])
            if request.form.get('end_time'):
                end_time = datetime.fromisoformat(request.form['end_time'])
            
            # Auto-correct reversed ranges
            if start_time and end_time and start_time > end_time:
                start_time, end_time = end_time, start_time
        except Exception as e:
            return f"Invalid date format: {str(e)}", 400
        
    with open(csv_path, 'r') as f:
        csv_lines = f.read().splitlines()
    if start_time or end_time :
        filtered_lines = filter_data_by_time(csv_lines, start_time, end_time)
    else:
        filtered_lines = csv_lines  # Use full dataset by default


    try :

        fig_line = line_generate_plot(filtered_lines)
        # Create temporary filtered CSV for bar/pie plots
        filtered_csv_path = os.path.join(Exit_files, f"temp_{filename}")
        with open(filtered_csv_path, 'w') as temp_file:
            temp_file.write('\n'.join(filtered_lines))
        
        # Generate bar and pie plots
        fig_bar = bar_generate_plot(filtered_csv_path)
        fig_pie = pie_generate_plot(filtered_csv_path)
        
        # Clean up temporary file
        os.remove(filtered_csv_path)

        def fig_to_base64(fig):
            buf = io.BytesIO()
            fig.savefig(buf, format='png')
            plt.close(fig)
            buf.seek(0)
            return base64.b64encode(buf.getvalue()).decode('ascii')
        

        bar_url = "data:image/png;base64," + fig_to_base64(fig_bar)
        pie_url = "data:image/png;base64," + fig_to_base64(fig_pie)
        line_url = "data:image/png;base64," + fig_to_base64(fig_line) 

        start_iso = start_time.strftime('%Y-%m-%dT%H:%M') if start_time else ''
        end_iso = end_time.strftime('%Y-%m-%dT%H:%M') if end_time else ''


        return render_template('graphs_and_plots.html',
                               bar_url=bar_url,
                               pie_url=pie_url,
                               line_url=line_url,
                               filename=filename,
                               start_time=start_iso,
                               end_time=end_iso)
    except Exception as e:
        return f"Error generating plots: {str(e)}", 500

    



@app.route('/download_csv/<filename>')
def download_csv(filename):
    filepath = os.path.join(Exit_files, filename)
    return send_file(filepath, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
