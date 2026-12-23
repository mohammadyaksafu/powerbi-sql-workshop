# Builds practical/index.html (Days 05-08 practical) from the screenshots in shots/.
# Run:  python practical/build.py
import html, json, pathlib

ROOT = pathlib.Path(__file__).parent
MARKS = json.loads((ROOT / "shots" / "marks.json").read_text())
W, H = 1920, 1029

slides = []          # html strings
toc = {}             # day -> [(slide number, title)]
day = None
n_step = 0
e = html.escape


def add(s, title=None):
    slides.append(s)
    if title and day:
        toc[day].append((len(slides), title))


def step(shot, title, clicks, why, code=None, crop=None, tip=None):
    """One screenshot slide. clicks[i] describes red box i+1."""
    global n_step
    n_step += 1
    marks = MARKS[shot]
    assert len(clicks) == len(marks), f"{shot}: {len(clicks)} texts for {len(marks)} boxes"
    x1, y1, x2, y2 = crop or (0, 0, W, H)
    cw, ch = x2 - x1, y2 - y1
    maxw, maxh = 856, 470 if code else 560
    s = min(maxw / cw, maxh / ch)
    vw, vh = round(cw * s), round(ch * s)

    boxes = full = ""
    for i, (a, b, c, d) in enumerate(marks, 1):
        side = " in" if (a - x1) * s < 24 else ""
        boxes += (f'<i class="mk{side}" style="left:{a*s:.1f}px;top:{b*s:.1f}px;width:{(c-a)*s:.1f}px;'
                  f'height:{(d-b)*s:.1f}px"><b>{i}</b></i>')
        side = " in" if a < 60 else ""
        full += (f'<i class="mk{side}" style="left:{a/W:.3%};top:{b/H:.3%};width:{(c-a)/W:.3%};'
                 f'height:{(d-b)/H:.3%}"><b>{i}</b></i>')
    items = "".join(f"<li><b>{i}</b><span>{t}</span></li>" for i, t in enumerate(clicks, 1))
    add(f'''<section class="slide step">
  <header><div class="kicker"><span class="num">DAY {day}</span> Step {n_step}</div><h2>{title}</h2></header>
  <div class="grid">
    <div class="col">
      <div class="shot" style="width:{vw}px;height:{vh}px" data-full="{e(full)}" data-src="shots/{shot}.png" title="Click to zoom">
        <div class="layer" style="width:{W*s:.1f}px;height:{H*s:.1f}px;left:{-x1*s:.1f}px;top:{-y1*s:.1f}px">
          <img src="shots/{shot}.png" alt="{e(title)}">{boxes}
        </div>
      </div>
      {f'<pre class="dax">{e(code)}</pre>' if code else ''}
    </div>
    <aside>
      <h4>What to click</h4><ol>{items}</ol>
      <div class="why"><h4>Why</h4><p>{why}</p></div>
      {f'<div class="tip">{tip}</div>' if tip else ''}
    </aside>
  </div>
</section>''', title)


def concept(title, body, lead=""):
    add(f'''<section class="slide concept">
  <header><div class="kicker"><span class="num">{"SET UP" if day == "00" else "DAY " + day}</span> Understand it</div><h2>{title}</h2>
  {f'<p class="lead">{lead}</p>' if lead else ''}</header>
  <div class="cbody">{body}</div>
</section>''', title)


def table(head, rows):
    return ('<table class="tbl sm"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>")


def cards(*items):
    return '<div class="cards">' + "".join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in items) + "</div>"


def section(num, title, goal, topics):
    global day
    day = num
    toc[day] = []
    add(f'''<section class="slide dark"><div class="section">
  <div class="big-num">{num}</div><h2>{title}</h2><p class="lead">{goal}</p>
  <div class="topics">{"".join(f"<span>{t}</span>" for t in topics)}</div>
</div></section>''', None)
    toc[day].append((len(slides), title))


TOP = (0, 0, 1920, 1029)
PQ = (0, 0, 1920, 560)          # Power Query: ribbon + data
FORMULA = (0, 40, 1920, 700)    # measure formula bar
DAXGRID = (0, 40, 1920, 760)    # data view
CANVAS = (0, 200, 1920, 1000)   # report canvas + panes

# ------------------------------------------------------------------ intro
add('''<section class="slide dark"><div class="section">
  <div class="kicker">Practical session · follow along</div>
  <h1>Days 05–08<br><span class="hl">Power BI, hands on</span></h1>
  <p class="lead">Connect to SQL → clean → model → DAX → dashboard. Every screenshot is real; the red numbers show what to click, in order.</p>
  <p class="lead" style="font-size:17px">Click any screenshot to zoom. Press <b>Esc</b> to close. Arrow keys move between slides.</p>
</div></section>''')
add('<!--TOC-->')

day = "00"
toc[day] = []
concept("Before you start: set up your computer", f'''<div class="two">
<ol class="big">
<li><b>Power BI Desktop</b> (Microsoft Store).</li>
<li><b>MySQL Server</b> and a client such as MySQL Workbench.</li>
<li><b>MySQL Connector/NET</b> from dev.mysql.com. Without it, Power BI cannot open the MySQL connector. Restart Power BI after installing.</li>
<li>Run <a href="mysql_setup.sql">mysql_setup.sql</a> once, as an admin user.</li>
</ol>
<div><pre class="dax">mysql -u root -p < mysql_setup.sql</pre>
{table(["Setting","Use"], [["Server","127.0.0.1 (port 3306 is the default)"],["Database","workshop_sales"],["User","student"],["Password","student123"]])}
<p class="note">The screenshots show <code>127.0.0.1:3307</code> because they were taken on a separate test server. On a normal install type <code>127.0.0.1</code>.</p></div>
</div>''', "The script creates the database, the practice tables and a read-only student user.")

concept("The road you will walk", cards(
    ("MySQL", "Where the data lives. SQL answers questions about it."),
    ("Power Query", "Day 05. Cleans and reshapes data before it loads."),
    ("Data model", "Day 06. Connects the tables so filters flow."),
    ("DAX", "Day 07. Calculates the numbers you report."),
    ("Report canvas", "Day 08. Shows the answer to a human.")),
    "Each tool has one job. Using the right one keeps the report fast and easy to fix.")

# ------------------------------------------------------------------ DAY 05
section("05", "Connecting and cleaning", "Bring MySQL data into Power BI and make it trustworthy.",
        ["Get Data", "Import vs DirectQuery", "Native SQL", "Power Query", "Unpivot", "Append vs Merge", "Close & Apply"])

step("d5_01_start", "Start: Get data", ["Click <b>Get data from other sources</b>."],
     "The start screen shows only popular sources. MySQL is in the full list.", crop=(0, 40, 1920, 760))
step("d5_02_getdata", "Choose the Database category", ["Click <b>Database</b>."],
     "Connectors are grouped by type. A database connector reads live tables, so <b>Refresh</b> brings new rows. An exported CSV does not.")
step("d5_03_mysql", "Pick MySQL database", ["Select <b>MySQL database</b>.", "Click <b>Connect</b>."],
     "Each database has its own driver. Our data is in MySQL. For SQL Server you would choose SQL Server database, and the steps are almost the same.")
step("d5_04_server", "Say where the data is", ["Type the <b>Server</b> address.", "Type the database: <code>workshop_sales</code>.", "<b>Advanced options</b> (next slide).", "Click <b>OK</b>."],
     "Server = which computer. Database = which set of tables on it. 127.0.0.1 means “this computer”.",
     tip="Normal install: <code>127.0.0.1</code>. The picture uses port 3307.")
step("d5_05_sql", "Writing your own SQL in the connector", ["Open <b>Advanced options</b>.", "Type a SQL statement.", "<b>OK</b> would load only the query result."],
     "Use it to filter or group in the database, so less data travels. The cost: Power Query usually cannot push later steps back to the database.",
     code="SELECT region_id, SUM(sales_amount) AS revenue\nFROM vw_fact_sales\nGROUP BY region_id",
     tip="For this lab <b>leave the SQL box empty</b>. We need every row.")
step("d5_06_login", "Sign in to the database", ["Choose the <b>Database</b> tab (not Windows).", "User name: <code>student</code>.", "Password: <code>student123</code>.", "Click <b>Connect</b>."],
     "MySQL has its own users. A read-only account can look but cannot change or delete data.",
     tip="An “unencrypted connection” question may appear for a local server. OK is fine for this practice database.")
step("d5_07_navigator", "Pick tables in the Navigator", ["Tick <b>vw_fact_sales</b> and the other tables. Leave <b>orders</b> unticked.", "Check the preview.", "Click <b>Transform Data</b>, not Load."],
     "The view already holds every order plus sales and cost amounts, so loading <code>orders</code> too would duplicate it. Transform Data lets you clean first.",
     tip="Tick: channels, customer_feedback, orders_h1, orders_h2, products, regions, targets_wide.")

concept("Import vs DirectQuery", table(["", "Import", "DirectQuery"], [
    ["Where the data sits", "Copied into the .pbix file", "Stays in the database"],
    ["Speed", "Very fast", "Depends on the database"],
    ["Freshness", "As of the last Refresh", "Queried live"],
    ["DAX and Power Query", "Everything", "Some limits"],
    ["Choose it when", "Most reports (start here)", "Huge or must-be-live data"]]),
    "The MySQL connector offers Import only, so you will not see this choice today. SQL Server shows it on the server screen.")

step("d5_08_pq", "Meet the Power Query Editor", ["<b>Queries</b>: one per table.", "<b>Ribbon</b>: cleaning tools.", "<b>Formula bar</b>: the M code of this step.", "<b>Applied steps</b>: your recipe. Click ✕ to undo one.", "<b>Close & Apply</b> when finished."],
     "Power Query records every action as a step and replays it at each Refresh. The source database is never changed.")
step("d5_09_unpivot_menu", "Unpivot the targets table", ["Open <b>targets_wide</b> and right-click the <b>region_name</b> header.", "Click <b>Unpivot Other Columns</b>."],
     "Month names are column headers. Charts and relationships need months as <i>values</i> in one column. “Other columns” also works when July is added later.", crop=(0, 0, 1400, 840))
step("d5_10_unpivot_done", "Check the unpivot", ["Now 3 columns: region, Attribute, Value.", "A new step was recorded."],
     "One row per region per month: 8 regions × 6 months = <b>48 rows</b>. This “long” shape is what Power BI works best with.")
step("d5_11_dirty", "Look at the dirty data", ["Names: extra spaces and mixed CASE.", "City: mixed case and <b>null</b> (empty).", "Rating: also has a null."],
     "Power BI treats “dhaka” and “ Dhaka” as different text in places, and messy labels split your totals. Open <b>customer_feedback</b> and find the problems first.", crop=PQ)
step("d5_12_format", "Trim, then Capitalize", ["Select name and city (Ctrl+click), open <b>Transform</b>.", "Open <b>Format</b>.", "Click <b>Trim</b>.", "Open Format again: <b>Capitalize Each Word</b>."],
     "Trim removes spaces at both ends. Capitalize makes “SYLHET” and “sylhet” the same word: Sylhet.", crop=PQ)
step("d5_13_trimmed", "Clean text", ["Spaces gone, names consistent.", "Two new steps: Trimmed, Capitalized."],
     "You can click any earlier step to see the data as it was. That is your audit trail.", crop=PQ)
step("d5_14_replace", "Replace nulls", ["Value to find: <code>null</code>.", "Replace with: <code>Unknown</code>.", "Click <b>OK</b>."],
     "Select the <b>city</b> column, then Transform → Replace Values. A blank shows as “(Blank)” in charts; “Unknown” is honest and readable. We leave the null rating: inventing a number would change the average.")
step("d5_15_dedup_menu", "Remove duplicate rows", ["Click the small <b>table icon</b>.", "Click <b>Remove Duplicates</b>."],
     "Duplicates count the same feedback twice. The table icon compares the <i>whole row</i>; a column header would compare only that column.", crop=(0, 0, 1400, 840))
step("d5_16_dedup_done", "8 rows became 6", ["The clean rows.", "The steps, in order.", "The row count at the bottom."],
     "Always check the row count after removing data, so you know exactly what you removed.")
step("d5_17_renamed", "Give everything a friendly name", ["Double-click each query and rename it.", "Or type it in the <b>Name</b> box."],
     "These names appear in the report and in every formula. Use <b>Sales, Product, Region, Channel, Targets, Feedback, Orders_H1, Orders_H2</b>. In Targets, double-click the headers: Attribute → <b>Month</b>, Value → <b>Target</b>.")

concept("Append vs Merge", cards(
    ("Append = stack rows", "Same columns, more rows. Like SQL <code>UNION ALL</code>.<br>January–June orders + July–December orders."),
    ("Merge = add columns", "Match on a key, bring columns across. Like SQL <code>JOIN</code>.<br>Targets + region_id from Region.")),
    "Ask: do I need more rows, or more columns?")
step("d5_18_append_menu", "Append the two half-year tables", ["With Orders_H1 selected: <b>Home → Append Queries</b>.", "Choose <b>Append Queries as New</b>."],
     "“As New” keeps the two originals untouched and creates a combined query.", crop=PQ)
step("d5_19_append_dialog", "Choose the two tables", ["First table: <b>Orders_H1</b>.", "Second table: <b>Orders_H2</b>.", "Click <b>OK</b>."],
     "Columns are matched by name, so both tables must use the same column names.")
step("d5_20_append_done", "Check the append", ["The formula: <code>Table.Combine</code>.", "<b>659 rows</b>.", "The new query. Rename it <b>Orders_All</b>."],
     "659 is the number of orders in the full year, the same as the Sales view. That proves nothing was lost.")
step("d5_21_merge_dialog", "Merge: add region_id to Targets", ["Click <b>region_name</b> in Targets.", "Pick the <b>Region</b> table.", "Click <b>region_name</b> in Region.", "Join kind: <b>Left Outer</b>.", "Click <b>OK</b>."],
     "Select Targets, then Home → Merge Queries. Left Outer keeps every target row even if a region has no match. The green tick says 48 of 48 matched.",
     crop=(480, 130, 1500, 900))
step("d5_22_merged", "Open the merged column", ["Click the <b>expand</b> icon (two arrows).", "Region is a table inside each cell."],
     "A merge brings the whole matching row. You now choose which columns you actually want.", crop=PQ)
step("d5_23_expand", "Keep only the key", ["Tick only <b>region_id</b>.", "Untick <b>Use original column name as prefix</b>.", "Click <b>OK</b>."],
     "The key is all the model needs to connect Targets to Region. Extra copied columns make a bigger, confusing model.", crop=(0, 100, 1400, 700))
step("d5_24_remove_col", "Remove columns you do not need", ["Right-click the relationship column <b>workshop_sales.orders</b>.", "Click <b>Remove</b>."],
     "The connector adds these “Value/Table” columns automatically. Do this in <b>Product, Region and Channel</b>.", crop=(0, 0, 1920, 620))
step("d5_25_disable_load", "Do not load helper tables", ["Right-click <b>Orders_H1</b>.", "Untick <b>Enable load</b>."],
     "Repeat for <b>Orders_H2</b> and <b>Orders_All</b>. They were practice for Append; loading them would store the same sales again. Their names turn <i>italic</i>.", crop=(0, 0, 1400, 700))

concept("Where does the cleaning belong?", table(["Do it in", "Good for", "Example"], [
    ["<b>SQL / database</b>", "Filtering, joins, logic other reports also need", "the view vw_fact_sales"],
    ["<b>Power Query</b>", "Shaping and cleaning for this report", "trim, unpivot, append"],
    ["<b>DAX</b>", "Numbers that react to filters", "Profit Margin"]]),
    "Rule of thumb: clean as close to the source as you can, calculate as late as you must.")
step("d5_26_close_apply", "Close & Apply", ["Click <b>Close & Apply</b>."],
     "Runs all the steps and loads the result into the model. Then save your file (Ctrl+S).")

# ------------------------------------------------------------------ DAY 06
section("06", "Data modelling", "Arrange tables as a star so every filter and total is correct.",
        ["Fact & dimension", "Star schema", "Relationships", "Calendar", "Sort by column"])

concept("Fact table and dimension table", cards(
    ("Fact: Sales", "One row per event (an order). Many rows. Holds numbers you add up and keys that point outward."),
    ("Dimension: Product, Region, Channel, Calendar", "One row per thing. Few rows. Holds the words you slice by: category, region name, month.")),
    "Facts are what happened. Dimensions are who, what, where and when.")
step("d6_01_modelview", "Open Model view", ["Click the <b>Model view</b> icon.", "<b>Sales</b>: the fact table.", "<b>Product</b>: a dimension.", "<b>Manage relationships</b> lists all links."],
     "Model view shows how tables connect. Power BI already detected relationships from matching key names. Always check them.")
step("d6_02_newtable_btn", "Make a calendar table", ["Click <b>New table</b>."],
     "Time calculations (year to date, last month) need a table with <i>every</i> date, with no gaps. Sales dates alone have gaps.", crop=(0, 40, 1920, 1029))
step("d6_03_calendar_dax", "Type the calendar formula", ["Paste the DAX below.", "Click the <b>✓</b> to confirm."],
     "<code>CALENDAR</code> makes one row per day; <code>ADDCOLUMNS</code> adds Year, month number, month name and quarter.",
     code='Calendar =\nADDCOLUMNS ( CALENDAR ( DATE(2025,1,1), DATE(2025,12,31) ),\n    "Year", YEAR([Date]), "MonthNo", MONTH([Date]),\n    "Month", FORMAT([Date], "MMM"), "Quarter", "Q" & QUARTER([Date]) )',
     crop=(0, 180, 1920, 1029))
step("d6_04_calendar_done", "Calendar table created", ["<b>Calendar</b> appears in the Data pane."],
     "A table made with DAX is a <b>calculated table</b>. It has 365 rows for 2025.")

concept("Relationships, cardinality and direction", table(["Term", "Meaning", "Use"], [
    ["Relationship", "A line joining a key column in two tables", "Lets one table filter another"],
    ["One to many (1:*)", "One product, many orders", "The normal case"],
    ["One to one", "One row matches one row", "Rare; often merge instead"],
    ["Many to many", "Repeats on both sides", "Avoid until you know why"],
    ["Single direction", "Dimension filters fact", "Default: predictable"],
    ["Both directions", "Filters flow both ways", "Can give surprising totals"]]))
step("d6_05_manage_rel", "Check relationships", ["<b>New relationship</b> to add one.", "The four detected links.", "<b>Autodetect</b> searches again."],
     "Home → Manage relationships. You want Sales → Channel, Product, Region and Targets → Region, all many-to-one and Active.", crop=(300, 80, 1600, 960))
step("d6_06_new_rel", "Connect Sales to Calendar", ["From table: <b>Sales</b>.", "Click the <b>order_date</b> column.", "To table: <b>Calendar</b>.", "Click the <b>Date</b> column.", "Many to one (*:1), <b>Single</b>.", "Click <b>Save</b>."],
     "Now choosing a month in Calendar filters the orders of that month.", crop=(460, 80, 1460, 1000))
step("d6_07_star", "Arrange the star", ["<b>Sales</b> in the middle.", "<b>Calendar</b>.", "<b>Channel</b> and <b>Product</b>.", "<b>Region</b> (also filters Targets).", "“1” and “*” show the direction of the link."],
     "Drag the tables. A star is easy to read, fast, and makes DAX short. Feedback has no key to Sales, so it stands alone.", crop=(0, 250, 1530, 900))
step("d6_09_mark_date", "Mark it as the date table", ["In Table view select <b>Calendar</b>.", "Click <b>Mark as date table</b>."],
     "This tells Power BI which column is the real date, so time functions behave correctly.", crop=DAXGRID)
step("d6_10_mark_dialog", "Choose the date column", ["Switch <b>On</b>.", "Date column: <b>Date</b>.", "<b>Save</b>."],
     "Power BI checks that the dates are unique with no gaps, then says “Validated successfully”.", crop=(350, 80, 1720, 960))
step("d6_11_sort", "Sort Month by MonthNo", ["Select Month, then <b>Sort by column</b>.", "Choose <b>MonthNo</b>."],
     "Text sorts A–Z (Apr, Aug, Dec…). Sorting by the number gives Jan, Feb, Mar.", crop=DAXGRID)
step("d6_08_hide", "Tidy the model for report users", ["Right-click a key column such as <b>product_id</b>.", "Click <b>Hide in report view</b>."],
     "ID columns are for relationships, not for charts. Hide all the <code>_id</code> columns so users only see useful fields.", crop=(0, 250, 1920, 1029))

# ------------------------------------------------------------------ DAY 07
section("07", "DAX basics", "Write the measures and columns that answer business questions.",
        ["Column vs measure", "SUM & COUNT", "SUMX", "IF & SWITCH", "DIVIDE", "CALCULATE", "Time", "RELATED"])

concept("DAX in one minute", table(["Operator", "Symbols", "Example"], [
    ["Arithmetic", "+ − * /", "Sales[quantity] * Sales[unit_price]"],
    ["Comparison", "= &lt; &gt; &lt;= &gt;= &lt;&gt;", "Sales[quantity] &gt;= 10"],
    ["Text join", "&amp;", '"Q" &amp; QUARTER([Date])'],
    ["List", "IN", 'Region[region_name] IN {"Dhaka","Sylhet"}'],
    ["Logic", "AND &amp;&amp; · OR || · NOT", "AND is true only if both are; OR if either is"]]),
    "DAX = Data Analysis Expressions. Pattern: Name = FUNCTION ( Table[column] )")
concept("Calculated column vs measure", table(["", "Calculated column", "Measure"], [
    ["Calculated", "Row by row, at Refresh", "When a visual asks"],
    ["Stored", "Yes, makes the file bigger", "No"],
    ["Changes with slicers", "No", "Yes"],
    ["Use for", "Labels to slice by: Bulk / Retail", "Totals, ratios, averages"]])
    + '<div class="drill"><b>Drill:</b> column or measure? 1) Profit margin % &nbsp; 2) Order size label &nbsp; 3) Orders this month'
      '<details><summary>Show answers</summary>1) Measure &nbsp; 2) Column &nbsp; 3) Measure</details></div>')

step("d7_01_newmeasure_btn", "Create a measure", ["Select the <b>Sales</b> table, then click <b>New measure</b>."],
     "The measure is stored in the selected table. For each measure on the next slides: New measure, paste, Enter.", crop=(0, 40, 1920, 1029))


def measure(shot, title, dax, why, result=None):
    step(shot, title, ["Type the formula in the <b>formula bar</b>.", "Press <b>✓</b> or Enter."],
         why, code=dax, crop=FORMULA, tip=result and f"Check: <b>{result}</b>")


measure("d7_02_total_sales", "SUM: Total Sales", "Total Sales = SUM ( Sales[sales_amount] )", "Adds one column. This is the base for many other measures.", "28,079,610")
measure("d7_03_cost", "SUM: Total Cost", "Total Cost = SUM ( Sales[cost_amount] )", "Same function, different column.", "19,538,240")
measure("d7_04_profit", "Measures that use measures", "Profit = [Total Sales] - [Total Cost]", "Reuse measures: fix a rule once and everything follows.", "8,541,370")
measure("d7_05_margin", "DIVIDE: Profit Margin", "Profit Margin = DIVIDE ( [Profit], [Total Sales], 0 )", "<code>DIVIDE</code> returns 0 (your third value) instead of an error when the bottom is zero.", "30.42% after formatting")
measure("d7_06_orders", "COUNTROWS: Orders", "Orders = COUNTROWS ( Sales )", "Counts rows of a table. One row = one order.", "659")
measure("d7_07_avg", "AVERAGE: Avg Order Value", "Avg Order Value = AVERAGE ( Sales[sales_amount] )", "The typical size of an order.", "about 42,609")

concept("The six measures to build in the lab", table(["#", "Measure", "Question it answers"], [
    ["1", "Total Sales", "How much did we sell?"], ["2", "Total Cost", "What did it cost?"],
    ["3", "Profit", "What did we keep?"], ["4", "Profit Margin", "How much of each taka is profit?"],
    ["5", "Orders", "How many orders?"], ["6", "Avg Order Value", "How big is a typical order?"]]),
    "You have just built all six. The next slides go further.")

measure("d7_08_min", "MIN", "Min Order = MIN ( Sales[sales_amount] )", "The smallest order.", "860")
measure("d7_09_max", "MAX", "Max Order = MAX ( Sales[sales_amount] )", "The largest order.", "271,600")
measure("d7_10_count", "COUNT", "Order IDs = COUNT ( Sales[order_id] )", "Counts non-blank values in a column. <code>COUNTROWS</code> counts rows of a table.", "659")
measure("d7_11_distinct", "DISTINCTCOUNT", "Products Sold = DISTINCTCOUNT ( Sales[product_id] )", "Counts each different value once: how many products sold at least once.", "13")
measure("d7_12_sumx", "SUMX and the X functions", "Sales SUMX =\nSUMX ( Sales, Sales[quantity] * Sales[unit_price] )", "X functions work row by row, then add. Use them when the number is not stored in one column. AVERAGEX, MINX, MAXX work the same way.", "28,079,610, the same as Total Sales")
measure("d7_13_calculate", "CALCULATE: change the filter", 'Online Sales =\nCALCULATE ( [Total Sales], Channel[channel_name] = "Online" )', "The most important DAX function: it works out a measure under a filter you choose.", "12,711,940")
measure("d7_14_all", "REMOVEFILTERS: share of total", "Sales Share =\nDIVIDE ( [Total Sales],\n    CALCULATE ( [Total Sales], REMOVEFILTERS () ) )", "The bottom ignores all filters, so each region or product shows its part of the whole.", "100% with nothing filtered")
measure("d7_15_ytd", "Year to date", "Sales YTD = TOTALYTD ( [Total Sales], 'Calendar'[Date] )", "A running total from 1 January. This is why we built a Calendar table.")
measure("d7_16_prev", "Previous month", "Sales Last Month =\nCALCULATE ( [Total Sales],\n    DATEADD ( 'Calendar'[Date], -1, MONTH ) )", "<code>DATEADD</code> shifts the dates back one month.")
step("d7_17_mom", "Month-over-month growth", ["The finished formula.", "Set <b>Format</b> to Percentage."],
     "Change divided by the old value. Create <i>Sales Last Month</i> first, because this measure uses it.",
     code="MoM Growth =\nDIVIDE ( [Total Sales] - [Sales Last Month], [Sales Last Month] )", crop=FORMULA,
     tip="Check: filtered to December it is about <b>56%</b>.")
step("d7_18_format_pct", "Formatting a measure", ["Click the measure name in the Data pane.", "Click the <b>%</b> button."],
     "Formatting on the measure applies in every visual. Do the same for Profit Margin and MoM Growth. Never format numbers as text in DAX just to make them look nice.", crop=(0, 0, 1920, 760))

step("d7_19_newcolumn_btn", "Create a calculated column", ["In Table view open <b>Table tools</b>.", "Click <b>New column</b>."],
     "Use a column when you want a value on every row, to filter or group by.", crop=DAXGRID)


def column(shot, title, dax, why):
    step(shot, title, ["Type the formula; the new column fills every row."], why, code=dax, crop=DAXGRID)


column("d7_19_col_profit", "A row-by-row column", "Line Profit = Sales[sales_amount] - Sales[cost_amount]", "Profit for each order.")
column("d7_20_col_if", "IF: two choices", 'Order Type = IF ( Sales[quantity] >= 10, "Bulk", "Retail" )', "IF ( test, value if true, value if false ).")
column("d7_21_col_switch", "SWITCH: many choices", 'Order Band = SWITCH ( TRUE (),\n    Sales[sales_amount] >= 100000, "High",\n    Sales[sales_amount] >= 25000, "Medium", "Low" )', "Tests run top to bottom; the first true one wins. Much clearer than nested IFs.")
column("d7_22_col_related", "RELATED: bring a value from the one side", "Category = RELATED ( Product[category] )", "From Sales (many) look up to Product (one). It works only because of the relationship.")
column("d7_23_col_relatedtable", "RELATEDTABLE: count the many side", "Orders per Product = COUNTROWS ( RELATEDTABLE ( Sales ) )", "Create it in the <b>Product</b> table: from one product, look down to all its orders.")

# ------------------------------------------------------------------ DAY 08
section("08", "Dashboard design", "Build one page that answers a question in ten seconds.",
        ["Question first", "Layout", "Right visual", "Titles", "Slicers", "Interactions", "Navigation"])

concept("Start with the question, not the canvas", cards(
    ("Who reads it?", "A sales manager, on Monday morning."),
    ("What must they decide?", "Which region and channel need attention."),
    ("Which numbers?", "Sales, profit, margin, orders; by month, region, channel, product.")),
    "Write these three lines before you drag a single visual.")
concept("Visual hierarchy, grid and white space", cards(
    ("Hierarchy", "The eye starts top-left. Put the headline first, then KPIs, then charts, then detail."),
    ("Grid", "Align edges. Equal gaps. Same size for equal importance."),
    ("White space", "Space separates groups. If everything is crowded, nothing stands out.")))
concept("Choose the right visual", table(["Your question", "Use", "Why"], [
    ["One number?", "Card", "Readable at a glance"], ["Change over time?", "Line", "The slope shows the trend"],
    ["Compare names?", "Bar (sorted)", "Long labels fit"], ["Compare a few groups?", "Column", "Heights compare easily"],
    ["Exact values?", "Table / matrix", "Precise look-up"], ["Let the reader filter?", "Slicer", "Visible control"]]))
concept("Visuals to avoid, and why", table(["Avoid", "Because", "Use instead"], [
    ["Pie or donut with many slices", "Angles are hard to compare", "Sorted bar"], ["3D charts", "Perspective distorts size", "Flat chart"],
    ["Two different y-axes", "Suggests links that are not there", "Two charts"], ["Many gauges", "Much space, little information", "Cards"],
    ["Rainbow colours", "Colour stops meaning anything", "One colour + one highlight"]]))

step("d8_01_canvas", "Know the report canvas", ["<b>Canvas</b>: the page.", "<b>Visualizations</b>: chart types.", "<b>Data</b>: your fields.", "<b>Format</b>: the look of the selected visual."],
     "Pattern for every visual: click an empty spot, pick the visual, tick the fields.", crop=(0, 40, 1920, 1029))
step("d8_02_card_add", "Add KPI cards", ["Click the <b>Card</b> visual.", "Tick <b>Total Sales</b>.", "It appears under <b>Value</b>."],
     "A card shows one headline number.", crop=CANVAS)
step("d8_03_kpi_done", "Four KPIs in a row", ["Drag and resize across the top.", "Same card visual for all four."],
     "Also tick Profit, Profit Margin and Orders. Managers read these first, so they go at the top.", crop=CANVAS)
step("d8_04_line", "Line chart: change over time", ["Pick <b>Line chart</b>.", "X-axis: <b>Month</b>. Y-axis: <b>Total Sales</b>.", "Place it left."],
     "A line shows trend and peaks. Month comes from the <b>Calendar</b> table.", crop=CANVAS)
step("d8_05_bar", "Bar chart: compare regions", ["Pick <b>Clustered bar</b>.", "Y-axis: <b>region_name</b>. X-axis: <b>Total Sales</b>.", "Place it right."],
     "Horizontal bars keep long names readable and rank Dhaka to Mymensingh at once.", crop=CANVAS)
step("d8_06_column", "Column chart: compare channels", ["Pick <b>Clustered column</b>.", "X: <b>channel_name</b>. Y: <b>Total Sales</b>.", "Place it bottom left."],
     "Only three groups with short names: columns work well.", crop=CANVAS)
step("d8_07_table", "Table: the detail", ["Pick <b>Table</b>.", "Tick product_name, Total Sales, Profit Margin.", "Place it at the bottom."],
     "When the reader needs exact values, a table beats a chart. Detail goes last.", crop=CANVAS)
step("d8_08_slicer", "Add a slicer", ["Pick <b>Slicer</b>.", "Field: <b>Quarter</b>.", "Narrow, at the edge."],
     "A slicer is a filter the reader can see and use. The Filters pane suits filters you set as the author.", crop=CANVAS)
step("d8_09_textbox", "Add a headline", ["Home → <b>Text box</b>.", "Type the message.", "Select the text, size <b>20</b>."],
     "The headline says the conclusion: “Dhaka and Online lead 2025 sales”.", crop=(0, 40, 1920, 1029))
step("d8_10_position", "Position by numbers", ["<b>Height</b> and <b>Width</b>.", "<b>Horizontal</b> and <b>Vertical</b> = 0."],
     "With the text box selected: Format → <b>General</b> → Properties. Typing numbers aligns exactly; dragging by hand rarely does.", crop=(960, 200, 1920, 960))
step("d8_11_layout", "The finished layout", ["1. Headline.", "2. KPIs.", "3. Trend and ranking.", "4. Detail and slicer."],
     "Top to bottom goes from summary to detail. Related things sit side by side.", crop=(130, 230, 1345, 920))
step("d8_12_title", "Titles that say something", ["Format → <b>General</b> → Title.", "Type the finding in <b>Text</b>.", "The chart now tells the story."],
     "“April and December are the peak months” beats “Total Sales by Month”.",
     tip="A typed title does not change with a slicer. Pick Q4 and check it is still true.")
step("d8_13_gridlines", "Gridlines and snap to grid", ["Open <b>View</b>.", "Tick <b>Gridlines</b>.", "Tick <b>Snap to grid</b>."],
     "They help you keep the layout grid: edges line up and gaps stay equal.", crop=(0, 40, 1400, 800))
step("d8_14_theme", "Colour with a theme", ["Open <b>Design</b>.", "Pick a theme.", "Or <b>Customize theme</b>."],
     "A theme colours every visual consistently. Keep one main colour; use a second only to draw attention. Check the contrast.", crop=(0, 40, 1400, 800))
step("d8_15_slicer_q4", "Use the slicer", ["Click <b>Q4</b>.", "Every visual updates."],
     "Sales become 8.15M and orders 203: measures recalculate under the filter. Click Q4 again to clear.", crop=(0, 200, 1400, 1000))
step("d8_16_interactions", "Control interactions", ["Select a chart, open <b>Format</b>.", "Click <b>Edit interactions</b>.", "On other visuals choose filter, highlight or none."],
     "By default a click on one chart changes the others. Turn that off where it confuses (for example a KPI that must stay total). Click Edit interactions again to finish.")
step("d8_17_newpage", "Add a second page", ["Click <b>+</b> (the new page tab appears)."],
     "One page, one question. Put deeper detail on another page.", crop=(0, 600, 960, 1029))
step("d8_18_navigator", "Add page navigation", ["<b>Insert</b>.", "<b>Buttons</b>.", "<b>Navigator</b>.", "<b>Page navigator</b>."],
     "It builds one button per page and keeps them up to date when you rename or add pages.", crop=(0, 40, 1400, 800))
step("d8_19_navigator_done", "Navigation ready", ["The page buttons."],
     "Copy it to page 1 too, in the same place. In Desktop use <b>Ctrl+click</b> to follow a button.", crop=(0, 200, 1400, 1000))
step("d8_20_filters", "The Filters pane", ["Open or close the pane with the arrows.", "Filters for this page or all pages."],
     "Use it for fixed rules such as “only 2025”. Hide it from readers if slicers are enough.", crop=(480, 180, 1920, 1000))

concept("Design review checklist", '''<ul class="check">
<li>Can a stranger say the main message in 10 seconds?</li><li>Are the most important numbers top-left?</li>
<li>Do edges and gaps line up?</li><li>Is every visual needed for the question?</li>
<li>Do titles state findings, and stay true when filtered?</li><li>One main colour, readable contrast?</li>
<li>Are numbers formatted (%, thousands)?</li><li>Are ID columns hidden?</li>
<li>Do slicers and clicks behave as expected?</li><li>Did a classmate try it without your help?</li></ul>''',
    "Click each line to tick it. Swap reports with a partner and check each other.")

add('''<section class="slide dark"><div class="section">
  <h2>Your turn</h2>
  <p class="lead">Rebuild the report from an empty file without looking. Then add one page that answers: <b>which product category earns the best margin?</b></p>
  <p class="lead">Compare with <a href="workshop_practical.pbix">workshop_practical.pbix</a>.</p>
</div></section>''')

# ------------------------------------------------------------------ contents slide
names = {"00": "Set up", "05": "Day 05", "06": "Day 06", "07": "Day 07", "08": "Day 08"}
cols = "".join(
    f'<div class="card"><h3>{names[d]}</h3>' + "".join(f'<a href="#{n}" data-go>{t}</a>' for n, t in toc[d]) + "</div>"
    for d in ["05", "06", "07", "08"])
slides[1] = f'''<section class="slide"><h2>Contents</h2>
  <p class="muted" style="margin-top:6px">Click a title to jump. <a href="#{toc["00"][0][0]}" data-go>Start with computer set up →</a></p>
  <div class="toc">{cols}</div></section>'''

CSS = """
.slide { padding: 40px 56px 60px; }
.concept h2, .step h2 { margin-top: 6px; }
.step { padding: 20px 28px 52px; }
.step h2 { font-size: 30px; }
.step .grid { display: flex; gap: 20px; margin-top: 12px; flex: 1; min-height: 0; }
.col { width: 856px; flex: none; }
.shot { position: relative; overflow: hidden; border: 1px solid var(--line); border-radius: 10px; background: #fff; cursor: zoom-in; }
.layer { position: absolute; }
.layer img, .zoom img { width: 100%; height: 100%; display: block; }
.mk { position: absolute; border: 3px solid #E11D48; border-radius: 4px; pointer-events: none; }
.mk b { position: absolute; right: 100%; top: -3px; background: #E11D48; color: #fff; font: 800 13px/20px Inter, sans-serif; min-width: 20px; text-align: center; border-radius: 4px; font-style: normal; }
.mk.in b { right: auto; left: -3px; top: -23px; }
aside { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 10px; }
aside h4 { font-size: 11px; letter-spacing: .18em; text-transform: uppercase; color: var(--muted); }
aside ol { list-style: none; display: flex; flex-direction: column; gap: 7px; }
aside li { display: flex; gap: 8px; font-size: 14.5px; line-height: 1.35; }
aside li > b { background: #E11D48; color: #fff; width: 20px; height: 20px; flex: none; border-radius: 5px; display: grid; place-items: center; font-size: 12px; }
.why { background: var(--yellow-l); border-radius: 12px; padding: 12px 14px; }
.why p { font-size: 14.5px; line-height: 1.45; margin-top: 4px; }
.tip { background: var(--blue-l); border-radius: 12px; padding: 10px 14px; font-size: 13.5px; line-height: 1.4; }
.dax { margin-top: 10px; background: var(--navy); color: #E6EDF7; border-radius: 10px; padding: 10px 16px; font: 15px/1.45 "JetBrains Mono", Consolas, monospace; white-space: pre-wrap; user-select: text; }
.cbody { flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; gap: 20px; }
.cbody .tbl { align-self: stretch; }
.cbody .tbl td { white-space: normal; }
.cards { display: flex; gap: 18px; align-self: stretch; }
.cards .card { flex: 1; }
.cards p { margin-top: 10px; font-size: 18px; line-height: 1.5; color: var(--muted); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; align-self: stretch; }
.two .tbl { width: 100%; }
.big { padding-left: 22px; font-size: 19px; line-height: 1.5; display: flex; flex-direction: column; gap: 12px; }
.two .dax { margin: 0 0 14px; }
.note { font-size: 14px; color: var(--muted); margin-top: 12px; }
.drill { font-size: 17px; }
.drill summary { cursor: pointer; color: var(--blue); margin-top: 8px; }
.check { list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 14px 30px; font-size: 19px; }
.check li { cursor: pointer; } .check li::before { content: "☐ "; } .check li.done::before { content: "☑ "; color: var(--ok); }
.toc { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 14px; flex: 1; min-height: 0; }
.toc .card { padding: 14px; overflow-y: auto; }
.toc h3 { font-size: 16px; margin-bottom: 4px; }
.toc a { display: block; font-size: 10.5px; line-height: 1.25; padding: 0; color: var(--ink); text-decoration: none; }
.toc a:hover { color: var(--blue); }
.dark a { color: var(--yellow); }
.section { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.section .big-num { font-size: 180px; font-weight: 800; line-height: .9; color: transparent; -webkit-text-stroke: 2px rgba(242,200,17,.55); }
.section h2 { font-size: 64px; }
.topics { display: flex; gap: 10px; margin-top: 28px; flex-wrap: wrap; }
.topics span { border: 1px solid #2E4470; color: #D6DEEC; padding: 8px 16px; border-radius: 999px; font-size: 16px; }
.zoom { position: fixed; inset: 0; background: rgba(5, 10, 25, .94); z-index: 100; display: grid; place-items: center; cursor: zoom-out; }
.zoom div { position: relative; width: min(98vw, calc(96vh * 1920 / 1029)); aspect-ratio: 1920 / 1029; }
@page { size: 1280px 720px; margin: 0; }
@media print {
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .deck { display: block; } .stage { width: 1280px; }
  .slide { overflow: hidden; break-inside: avoid; }
  .toc .card { overflow: hidden; }
}
"""

JS = """
document.addEventListener('click', ev => {
  const open = document.querySelector('.zoom');
  if (open) return open.remove();
  const s = ev.target.closest('.shot');
  if (s) document.body.insertAdjacentHTML('beforeend', `<div class="zoom"><div><img src="${s.dataset.src}" alt="">${s.dataset.full}</div></div>`);
  const li = ev.target.closest('.check li');
  if (li) li.classList.toggle('done');
});
addEventListener('keydown', ev => {
  const open = document.querySelector('.zoom');
  if (open) { ev.stopImmediatePropagation(); ev.preventDefault(); open.remove(); }
}, true);
addEventListener('hashchange', () => location.reload());
"""

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Days 05–08 · Practical — Power BI with SQL</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/deck.css">
<style>{CSS}</style>
</head>
<body>
<div class="deck"><div class="stage" data-label="Practical · Days 05–08">
{chr(10).join(slides)}
</div></div>
<script>{JS}</script>
<script src="../assets/deck.js"></script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")
used = {s for s in MARKS if f'shots/{s}.png' in page}
print(len(slides), "slides,", n_step, "screenshot steps; unused shots:", sorted(set(MARKS) - used))
