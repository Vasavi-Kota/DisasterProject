# dap0_disaster_tracker.py
import mysql.connector
import pandas as pd
import logging
from tabulate import tabulate
import matplotlib.pyplot as plt
import seaborn as sns

# Logging setup
logging.basicConfig(filename='disaster_log.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# MySQL connection
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="vasavi@123",
        database="rev"
    )
    cursor = conn.cursor()
except Exception as e:
    logging.error("Connection failed: %s", e)
    print("Database connection failed.")
    exit()

# Table creation
def create_table():
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS disaster_data (
            disaster_type VARCHAR(50),
            country VARCHAR(50),
            state VARCHAR(50),
            city VARCHAR(50),
            start_date DATE,
            end_date DATE,
            population_affected INT,
            economic_loss_usd BIGINT,
            relief_measures TEXT
        )
    ''')
    conn.commit()

# Load CSV data
def load_data_to_mysql():
    df = pd.read_csv("disaster1.csv")
    for _, row in df.iterrows():
        cursor.execute('''
            INSERT INTO disaster_data 
            (disaster_type, country, state, city, start_date, end_date, 
             population_affected, economic_loss_usd, relief_measures)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ''', tuple(row))
    conn.commit()
    print("✅ Data loaded successfully.")

# Display all records
def view_all_records():
    cursor.execute("SELECT * FROM disaster_data")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=[i[0] for i in cursor.description])
    print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))

# View by disaster type
def view_by_disaster_type():
    dtype = input("Enter disaster type: ").strip()
    cursor.execute("SELECT * FROM disaster_data WHERE disaster_type = %s", (dtype,))
    rows = cursor.fetchall()
    if rows:
        df = pd.DataFrame(rows, columns=[i[0] for i in cursor.description])
        print(tabulate(df, headers='keys', tablefmt='fancy_grid', showindex=False))
    else:
        print("No records found for this type.")

# View relief measures
def view_all_relief_measures():
    cursor.execute("SELECT DISTINCT relief_measures FROM disaster_data")
    rows = cursor.fetchall()
    print("\nRelief Measures:")
    for r in rows:
        print("-", r[0])

# View by state
def view_by_state():
    state = input("Enter state name: ").strip()
    cursor.execute("SELECT * FROM disaster_data WHERE state = %s", (state,))
    rows = cursor.fetchall()
    if rows:
        df = pd.DataFrame(rows, columns=[i[0] for i in cursor.description])
        print(tabulate(df, headers='keys', tablefmt='fancy_grid', showindex=False))
    else:
        print("No disasters found in that state.")

# View by date range
def view_by_date_range():
    start = input("Enter start date (YYYY-MM-DD): ")
    end = input("Enter end date (YYYY-MM-DD): ")
    cursor.execute("SELECT * FROM disaster_data WHERE start_date BETWEEN %s AND %s", (start, end))
    rows = cursor.fetchall()
    if rows:
        df = pd.DataFrame(rows, columns=[i[0] for i in cursor.description])
        print(tabulate(df, headers='keys', tablefmt='fancy_grid', showindex=False))
    else:
        print("No disasters in this date range.")

# Export current query to Excel
def export_query_to_excel():
    cursor.execute("SELECT * FROM disaster_data")
    df = pd.DataFrame(cursor.fetchall(), columns=[i[0] for i in cursor.description])
    filename = "exported_disaster_data.xlsx"
    df.to_excel(filename, index=False)
    print(f"✅ Data exported to {filename}")

# Table: Disasters per state
def show_disaster_count_by_state():
    cursor.execute("SELECT state, COUNT(*) FROM disaster_data GROUP BY state")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=['State', 'Disaster Count'])
    print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))

# Graph 1: Disaster type frequency
def show_disaster_type_graph():
    cursor.execute("SELECT disaster_type, COUNT(*) FROM disaster_data GROUP BY disaster_type")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=['Disaster Type', 'Count'])

    sns.barplot(data=df, x='Disaster Type', y='Count', palette='Set3')
    plt.title("Disaster Type Frequency")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# Graph 2: State-wise disaster pie chart
def show_state_pie_chart():
    cursor.execute("SELECT state, COUNT(*) FROM disaster_data GROUP BY state")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=['State', 'Count'])
    plt.pie(df['Count'], labels=df['State'], autopct='%1.1f%%', startangle=140)
    plt.title("Disaster Share by State")
    plt.axis('equal')
    plt.show()

# Graph 3: Year-wise economic loss
def show_yearly_loss_line_chart():
    cursor.execute("SELECT YEAR(start_date) as year, SUM(economic_loss_usd) FROM disaster_data GROUP BY year")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=['Year', 'Total Economic Loss'])

    sns.lineplot(data=df, x='Year', y='Total Economic Loss', marker='o')
    plt.title("Year-wise Economic Loss")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# Main menu
def main():
    create_table()
    while True:
        print("\n🔹 Disaster Affected Region Tracker (DAP0) 🔹")
        print("1. Load CSV data to MySQL")
        print("2. View all disaster records")
        print("3. View by disaster type")
        print("4. View all relief measures")
        print("5. View disasters from a specific state")
        print("6. View disasters in date range")
        print("7. Export all data to Excel")
        print("8. Table: Disaster count by state")
        print("9. Graph: Disaster type frequency")
        print("10. Graph: State-wise disaster pie chart")
        print("11. Graph: Year-wise economic loss")
        print("12. Exit")

        ch = input("Enter your choice (1-12): ")
        if ch == '1':
            load_data_to_mysql()
        elif ch == '2':
            view_all_records()
        elif ch == '3':
            view_by_disaster_type()
        elif ch == '4':
            view_all_relief_measures()
        elif ch == '5':
            view_by_state()
        elif ch == '6':
            view_by_date_range()
        elif ch == '7':
            export_query_to_excel()
        elif ch == '8':
            show_disaster_count_by_state()
        elif ch == '9':
            show_disaster_type_graph()
        elif ch == '10':
            show_state_pie_chart()
        elif ch == '11':
            show_yearly_loss_line_chart()
        elif ch == '12':
            print("🔚 Thank you for using DAP0. Goodbye!")
            break
        else:
            print("❌ Invalid option. Please choose again.")

if __name__ == "__main__":
    main()

