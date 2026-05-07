from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Pricing Data
cloud_data = {
    'AWS': {
        'compute': 0.24,
        'storage': 0.10,
        'network': 0.08
    },
    'Azure': {
        'compute': 0.26,
        'storage': 0.11,
        'network': 0.09
    },
    'GCP': {
        'compute': 0.20,
        'storage': 0.09,
        'network': 0.07
    }
}


# Database Setup
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS comparisons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cpu INTEGER,
        storage INTEGER,
        bandwidth INTEGER,
        aws REAL,
        azure REAL,
        gcp REAL,
        recommendation TEXT
    )
    ''')

    conn.commit()
    conn.close()


# Cost Calculation
def calculate_cost(provider, cpu, storage, bandwidth):
    compute_cost = cpu * cloud_data[provider]['compute']
    storage_cost = storage * cloud_data[provider]['storage']
    network_cost = bandwidth * cloud_data[provider]['network']

    total = compute_cost + storage_cost + network_cost
    return round(total, 2)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/compare', methods=['POST'])
def compare():

    cpu = int(request.form['cpu'])
    storage = int(request.form['storage'])
    bandwidth = int(request.form['bandwidth'])

    aws_cost = calculate_cost('AWS', cpu, storage, bandwidth)
    azure_cost = calculate_cost('Azure', cpu, storage, bandwidth)
    gcp_cost = calculate_cost('GCP', cpu, storage, bandwidth)

    costs = {
        'AWS': aws_cost,
        'Azure': azure_cost,
        'GCP': gcp_cost
    }

    recommendation = min(costs, key=costs.get)

    # Save to Database
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    INSERT INTO comparisons
    (cpu, storage, bandwidth, aws, azure, gcp, recommendation)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        cpu,
        storage,
        bandwidth,
        aws_cost,
        azure_cost,
        gcp_cost,
        recommendation
    ))

    conn.commit()
    conn.close()

    return render_template(
        'dashboard.html',
        aws=aws_cost,
        azure=azure_cost,
        gcp=gcp_cost,
        recommendation=recommendation
    )


@app.route('/recommendation')
def recommendation_page():
    return render_template('recommendation.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)