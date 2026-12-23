"""Builds practical/mysql_setup.sql from the workshop CSV files."""
import csv, random, pathlib
root = pathlib.Path(__file__).resolve().parent
data = root.parent / 'sales-project' / 'data'
read = lambda n: list(csv.DictReader(open(data / f'{n}.csv', encoding='utf-8-sig')))
q = lambda v: 'NULL' if v is None else "'" + str(v).replace("'", "''") + "'"
def insert(t, rows, cols):
    return f"INSERT INTO {t} ({', '.join(cols)}) VALUES\n" + ',\n'.join(
        '(' + ', '.join(q(r[c]) for c in cols) + ')' for r in rows) + ';\n'
out = ['-- Workshop practical, Days 5-8 (MySQL 8). Safe to run again.',
 'DROP DATABASE IF EXISTS workshop_sales;', 'CREATE DATABASE workshop_sales;', 'USE workshop_sales;',
 'CREATE TABLE regions  (region_id INT PRIMARY KEY, region_name VARCHAR(40) NOT NULL);',
 'CREATE TABLE channels (channel_id INT PRIMARY KEY, channel_name VARCHAR(40) NOT NULL);',
 'CREATE TABLE products (product_id INT PRIMARY KEY, product_name VARCHAR(60) NOT NULL, category VARCHAR(40) NOT NULL, list_price DECIMAL(12,2) NOT NULL);',
 'CREATE TABLE orders (order_id VARCHAR(12) PRIMARY KEY, order_date DATE NOT NULL, region_id INT NOT NULL, channel_id INT NOT NULL, product_id INT NOT NULL, quantity INT NOT NULL, unit_price DECIMAL(12,2) NOT NULL, unit_cost DECIMAL(12,2) NOT NULL,\n  FOREIGN KEY (region_id) REFERENCES regions(region_id), FOREIGN KEY (channel_id) REFERENCES channels(channel_id), FOREIGN KEY (product_id) REFERENCES products(product_id));']
for t in ('regions', 'channels', 'products', 'orders'):
    rows = read(t); out.append(insert(t, rows, list(rows[0])))

# A deliberately messy table for the Power Query cleaning steps
random.seed(5)
names = ['rahim uddin', '  Nusrat Jahan', 'KARIM HOSSAIN  ', 'sumaiya akter', 'Tania Islam ', 'arif ahmed']
cities = ['dhaka', 'SYLHET ', ' Chattogram', None, 'sylhet', 'Dhaka']
fb = [dict(feedback_id=i + 1, customer_name=names[i], city=cities[i], rating=[5, 4, None, 5, 3, 4][i]) for i in range(6)]
fb += [dict(fb[0]), dict(fb[3])]
out.append('CREATE TABLE customer_feedback (feedback_id INT, customer_name VARCHAR(60), city VARCHAR(40), rating INT);')
out.append(insert('customer_feedback', fb, ['feedback_id', 'customer_name', 'city', 'rating']))

# A wide table for Unpivot
regions = read('regions')
months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
wide = [dict(region_name=r['region_name'], **{m: random.randrange(20, 80) * 5000 for m in months}) for r in regions]
out.append('CREATE TABLE targets_wide (region_name VARCHAR(40), ' + ', '.join(f'`{m}` INT' for m in months) + ');')
out.append('INSERT INTO targets_wide VALUES\n' + ',\n'.join(
    '(' + q(r['region_name']) + ', ' + ', '.join(str(r[m]) for m in months) + ')' for r in wide) + ';')

# Two halves of the year for Append
for name, cond in (('orders_h1', '<'), ('orders_h2', '>=')):
    out.append(f"CREATE TABLE {name} AS SELECT * FROM orders WHERE order_date {cond} '2025-07-01';")

out.append('''CREATE VIEW vw_fact_sales AS
SELECT order_id, order_date, region_id, channel_id, product_id, quantity, unit_price, unit_cost,
       CAST(quantity * unit_price AS DECIMAL(14,2)) AS sales_amount,
       CAST(quantity * unit_cost AS DECIMAL(14,2)) AS cost_amount
FROM orders;''')
out.append("CREATE USER IF NOT EXISTS 'student'@'localhost' IDENTIFIED BY 'student123';")
out.append("GRANT SELECT ON workshop_sales.* TO 'student'@'localhost';")
(root / 'mysql_setup.sql').write_text('\n'.join(out) + '\n', encoding='utf-8')
