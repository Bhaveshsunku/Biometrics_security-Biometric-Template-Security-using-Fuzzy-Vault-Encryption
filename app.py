from flask import Flask, render_template, jsonify, request, send_file
import subprocess
import json
import os

from werkzeug.utils import secure_filename
import datetime
import csv

app = Flask(__name__)

RESULTS_FILE = 'results.json'
LOG_FILE = 'process_log.json'

def get_results():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r') as f:
            return json.load(f)
    return {}

def append_log(status):
    log = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            log = json.load(f)
    log.append({
        'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': status
    })
    with open(LOG_FILE, 'w') as f:
        json.dump(log[-20:], f)  # keep last 20 entries

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/results')
def api_results():
    return jsonify(get_results())

# Log endpoint
@app.route('/api/log')
def api_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            return jsonify(json.load(f))
    return jsonify([])


# Endpoint to trigger fuzzy vault processing
@app.route('/api/process', methods=['POST'])
def process_vault():
    import os
    fp_file = 'fingerprint.tif'
    pp_file = 'palmprint.tif'
    if not os.path.exists(fp_file) or not os.path.exists(pp_file):
        msg = f"Missing biometric files: {'fingerprint.tif' if not os.path.exists(fp_file) else ''} {'palmprint.tif' if not os.path.exists(pp_file) else ''}. Please upload both files."
        append_log(msg)
        return jsonify({"status": "error", "error": msg}), 400
    try:
        result = subprocess.run([
            os.path.join('.venv311', 'Scripts', 'python3.exe'),
            'fuzzy_vault.py',
            fp_file,
            pp_file
        ], capture_output=True, text=True)
        if result.returncode == 0:
            append_log('Processed existing images successfully')
            return jsonify({"status": "success", "output": result.stdout})
        else:
            append_log('Error: ' + result.stderr)
            return jsonify({"status": "error", "error": result.stderr}), 500
    except Exception as e:
        append_log('Error: ' + str(e))
        return jsonify({"status": "error", "error": str(e)}), 500

# Upload endpoint
@app.route('/api/upload', methods=['POST'])
def upload_images():
    import uuid
    try:
        if 'fingerprint' not in request.files or 'palmprint' not in request.files:
            return jsonify({'status': 'error', 'error': 'Both fingerprint and palmprint images are required.'}), 400
        fp = request.files['fingerprint']
        pp = request.files['palmprint']
        fp.save('fingerprint.tif')
        pp.save('palmprint.tif')
        # Check if files saved correctly
        if not os.path.exists('fingerprint.tif') or not os.path.exists('palmprint.tif'):
            msg = "Upload failed: Files not saved. Check permissions and try again."
            append_log(msg)
            return jsonify({'status': 'error', 'error': msg}), 500
        # Process after upload with filenames
        result = subprocess.run([
            os.path.join('.venv311', 'Scripts', 'python3.exe'),
            'fuzzy_vault.py',
            'fingerprint.tif',
            'palmprint.tif'
        ], capture_output=True, text=True)
        if result.returncode == 0:
            append_log('Uploaded and processed new images successfully')
            return jsonify({'status': 'success'})
        else:
            append_log('Upload error: ' + result.stderr)
            return jsonify({'status': 'error', 'error': result.stderr}), 500
    except Exception as e:
        append_log('Upload error: ' + str(e))
        return jsonify({'status': 'error', 'error': str(e)}), 500

# Download endpoint
@app.route('/api/download')
def download_results():
    type_ = request.args.get('type', 'json')
    if type_ == 'csv':
        # Convert results.json to CSV
        if not os.path.exists(RESULTS_FILE):
            return 'No results', 404
        with open(RESULTS_FILE, 'r') as f:
            data = json.load(f)
        csv_file = 'results.csv'
        with open(csv_file, 'w', newline='') as csvf:
            writer = csv.writer(csvf)
            writer.writerow(['x', 'y'])
            for xi, yi in zip(data.get('x', []), data.get('y', [])):
                writer.writerow([xi, yi])
        return send_file(csv_file, as_attachment=True)
    else:
        if not os.path.exists(RESULTS_FILE):
            return 'No results', 404
        return send_file(RESULTS_FILE, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
