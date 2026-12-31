const shop = {
  "customers": {
    "columns": ["id", "name", "area", "note"],
    "types": ["INTEGER PRIMARY KEY", "TEXT NOT NULL", "TEXT NOT NULL", "TEXT"],
    "rows": [[1,"Ash","Hill",null],[2,"Bee","Park","Call"],[3,"Cal","Hill","Text"],[4,"Dee","Lake",null],[5,"Eli","Park",""]]
  },
  "bikes": {
    "columns": ["id", "customer_id", "model"],
    "types": ["INTEGER PRIMARY KEY", "INTEGER NOT NULL REFERENCES customers(id)", "TEXT NOT NULL"],
    "rows": [[1,2,"Swift"],[2,1,"Comet"],[3,2,"Dune"],[4,4,"Pine"],[5,3,"Wave"]]
  },
  "visits": {
    "columns": ["id", "bike_id", "fee", "paid"],
    "types": ["INTEGER PRIMARY KEY", "INTEGER NOT NULL REFERENCES bikes(id)", "INTEGER NOT NULL", "INTEGER NOT NULL CHECK(paid IN (0,1))"],
    "rows": [[1,1,12,1],[2,2,30,0],[3,1,18,1],[4,3,12,0],[5,2,10,0],[6,1,30,0],[7,4,14,1]]
  },
  "parts": {
    "columns": ["id", "visit_id", "item", "cost"],
    "types": ["INTEGER PRIMARY KEY", "INTEGER NOT NULL REFERENCES visits(id)", "TEXT NOT NULL", "INTEGER NOT NULL"],
    "rows": [[1,2,"Tube",5],[2,2,"Bell",8],[3,5,"Tube",5],[4,6,"Chain",16],[5,7,"Pad",9]]
  }
};

const sqlExercises = [
  {
    "id": "names", "title": "Your first SELECT",
    "teach": "SQL is a language for working with data. A query asks a database a question. The customers table shows one row per customer and a heading for each column. SELECT picks columns and FROM names the table. A star (*) here shows every column.",
    "goal": "Return only the name column for all customers. Replace * below, then press Run and Check.",
    "starter": "SELECT *\nFROM customers;",
    "hint": "Put name between SELECT and FROM. You can end a statement with a semicolon.",
    "solution": "SELECT name FROM customers;"
  },
  {
    "id": "areas", "title": "Keep repeated rows",
    "teach": "SELECT keeps repeated results unless you ask for DISTINCT. A comma separates two columns.",
    "goal": "Return one area per customer, including repeats.",
    "starter": "SELECT DISTINCT area\nFROM customers;",
    "hint": "Remove DISTINCT. Each customer should contribute one row.",
    "solution": "SELECT area FROM customers;"
  },
  {
    "id": "hill", "title": "Filter with WHERE",
    "teach": "WHERE keeps rows for which its condition is true. Use = for equality and single quotes around text.",
    "goal": "Show just the names of customers in Hill.",
    "starter": "SELECT name FROM customers\nWHERE area = 'Park';",
    "hint": "Use the spelling and capitalization shown in the area column.",
    "solution": "SELECT name FROM customers WHERE area = 'Hill';"
  },
  {
    "id": "last-two", "title": "Sort and limit",
    "teach": "Without ORDER BY, SQLite does not guarantee row order. DESC sorts from high to low. LIMIT caps how many rows come back.",
    "goal": "Return id and name for the two highest customer IDs, highest first.",
    "starter": "SELECT id, name FROM customers\nORDER BY id\nLIMIT 2;",
    "hint": "Add DESC after id in the ORDER BY clause.",
    "solution": "SELECT id, name FROM customers ORDER BY id DESC LIMIT 2;",
    "ordered": true
  },
  {
    "id": "null-notes", "title": "Find missing notes",
    "teach": "NULL represents a missing value. The comparison note = NULL gives NULL, so WHERE will not keep it. An empty string ('') is a real text value.",
    "goal": "Show the names of customers whose note is NULL. Exclude empty text.",
    "starter": "SELECT name FROM customers\nWHERE note = NULL;",
    "hint": "Use IS NULL instead of = NULL.",
    "solution": "SELECT name FROM customers WHERE note IS NULL;"
  },
  {
    "id": "totals", "title": "Count visits and add fees",
    "teach": "Each id identifies one row in its table. The new visits table uses bike_id to refer to bikes.id. A bike can have many visits. Each visit has a service fee in dollars. COUNT(*) counts rows and SUM(fee) adds non-NULL fees.",
    "goal": "Return one row with the number of visits, then the sum of all fees.",
    "starter": "SELECT COUNT(*)\nFROM visits;",
    "hint": "Add SUM(fee) after a comma. AS gives a result column a label.",
    "solution": "SELECT COUNT(*) AS visits, SUM(fee) AS fees FROM visits;"
  },
  {
    "id": "paid-range", "title": "Compare paid fees",
    "teach": "Here paid is 1 for paid and 0 for unpaid. WHERE filters the rows before MIN and MAX find the smallest and largest values.",
    "goal": "Return the smallest and largest paid service fees, in that order.",
    "starter": "SELECT MIN(fee), MAX(fee)\nFROM visits;",
    "hint": "Add WHERE paid = 1 before the semicolon.",
    "solution": "SELECT MIN(fee), MAX(fee) FROM visits WHERE paid = 1;"
  },
  {
    "id": "per-bike", "title": "Group by bike",
    "teach": "GROUP BY bike_id puts visits for the same bike together. An aggregate like SUM then gives one value per group.",
    "goal": "Return bike_id and total service fees for each bike with visits.",
    "starter": "SELECT bike_id, SUM(fee)\nFROM visits\nGROUP BY id;",
    "hint": "Group on the bike identifier, not the unique visit identifier.",
    "solution": "SELECT bike_id, SUM(fee) FROM visits GROUP BY bike_id;"
  },
  {
    "id": "repeat", "title": "Keep groups with HAVING",
    "teach": "WHERE filters individual rows before grouping. HAVING can filter groups by an aggregate such as COUNT(*).",
    "goal": "Return bike_id and visit count for bikes with at least two visits.",
    "starter": "SELECT bike_id, COUNT(*)\nFROM visits\nGROUP BY bike_id;",
    "hint": "After GROUP BY, use HAVING COUNT(*) >= 2.",
    "solution": "SELECT bike_id, COUNT(*) FROM visits GROUP BY bike_id HAVING COUNT(*) >= 2;"
  },
  {
    "id": "owners", "title": "Join bikes to owners",
    "teach": "JOIN pairs rows that satisfy ON. Each bikes.customer_id points to a customers.id. Short names like b and c are table aliases.",
    "goal": "Return each bike model and its owner's name, in that column order.",
    "starter": "SELECT b.model, c.name\nFROM bikes AS b\nJOIN customers AS c ON b.id = c.id;",
    "hint": "The owner link is b.customer_id. A bike ID identifies a bike, not its owner.",
    "solution": "SELECT b.model, c.name FROM bikes b JOIN customers c ON c.id = b.customer_id;"
  },
  {
    "id": "parts-used", "title": "Follow a part to a bike",
    "teach": "The shop now records each part used at a visit. Parts cost extra. A visit can use several parts, so a join can return several rows for one visit.",
    "goal": "Return the bike model and part item for each part used. Keep duplicates.",
    "starter": "SELECT b.model, p.item\nFROM parts p\nJOIN visits v ON p.visit_id = v.id\nJOIN bikes b ON b.id = v.id;",
    "hint": "Follow parts.visit_id to visits.id, then visits.bike_id to bikes.id.",
    "solution": "SELECT b.model, p.item FROM parts p JOIN visits v ON p.visit_id = v.id JOIN bikes b ON v.bike_id = b.id;"
  },
  {
    "id": "all-bikes", "title": "Include bikes with no visits",
    "teach": "A LEFT JOIN keeps unmatched left rows with NULLs on the right. COUNT(v.id) skips those NULLs, while COUNT(*) would count the unmatched row.",
    "goal": "Return every bike model and its visit count, including zero.",
    "starter": "SELECT b.model, COUNT(*)\nFROM bikes b\nLEFT JOIN visits v ON v.bike_id = b.id\nGROUP BY b.id;",
    "hint": "Count a non-NULL visit identifier on the right side of the join.",
    "solution": "SELECT b.model, COUNT(v.id) FROM bikes b LEFT JOIN visits v ON b.id = v.bike_id GROUP BY b.id;"
  },
  {
    "id": "above", "title": "Compare to a subquery",
    "teach": "A SELECT inside parentheses can supply a value to another query. AVG(fee) gives the mean of the non-NULL fees.",
    "goal": "Return visit id and fee where the fee is strictly above the average of all visits.",
    "starter": "SELECT id, fee FROM visits\nWHERE fee > (SELECT MIN(fee) FROM visits);",
    "hint": "Compute AVG(fee) across all visits in the inner SELECT.",
    "solution": "SELECT id, fee FROM visits WHERE fee > (SELECT AVG(fee) FROM visits);"
  },
  {
    "id": "cte", "title": "Name an intermediate result",
    "teach": "WITH can name a query result for use in one statement. This is a common table expression (CTE). Here it collects unpaid fees per bike.",
    "goal": "Return bike model and total unpaid fees for bikes with unpaid visits.",
    "starter": "WITH due AS (\n  SELECT bike_id, SUM(fee) AS amount\n  FROM visits WHERE paid = 0\n  GROUP BY bike_id\n)\nSELECT * FROM due;",
    "hint": "Join due to bikes using due.bike_id and bikes.id. Select model and amount.",
    "solution": "WITH due AS (SELECT bike_id, SUM(fee) AS amount FROM visits WHERE paid = 0 GROUP BY bike_id)\nSELECT b.model, d.amount FROM due d JOIN bikes b ON b.id = d.bike_id;"
  },
  {
    "id": "numbering", "title": "Number visits within each bike",
    "teach": "ROW_NUMBER() assigns a position starting at 1 within each PARTITION BY group. The order inside OVER controls numbering, not the final display order.",
    "goal": "Return visit id and its position within its bike's visits, numbering by increasing visit id.",
    "starter": "SELECT id, ROW_NUMBER() OVER (\n  ORDER BY id\n) AS position\nFROM visits;",
    "hint": "Add PARTITION BY bike_id before ORDER BY inside OVER.",
    "solution": "SELECT id, ROW_NUMBER() OVER (PARTITION BY bike_id ORDER BY id) AS position FROM visits;"
  },
  {
    "id": "running", "title": "Build a running total",
    "teach": "A windowed SUM keeps individual rows. ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW includes all rows from the start of the window through this row.",
    "goal": "Return visit id and cumulative fees across all bikes, in increasing visit id order.",
    "starter": "SELECT id, SUM(fee) OVER () AS total\nFROM visits ORDER BY id;",
    "hint": "Order the window by the unique id. Keep the final ORDER BY for display.",
    "solution": "SELECT id, SUM(fee) OVER (ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS total FROM visits ORDER BY id;",
    "ordered": true
  },
  {
    "id": "insert-part", "title": "Add a part, then roll back",
    "teach": "INSERT adds rows. Match the VALUES to the column list. Run opens a transaction with BEGIN, shows the changed parts table, then uses ROLLBACK to undo the change.",
    "goal": "Insert one part with id 6, visit_id 3, item 'Grip' and cost 7. Leave the other rows unchanged.",
    "starter": "INSERT INTO parts (id, visit_id, item, cost)\nVALUES (6, 3, 'Grip', 0);",
    "hint": "Change the final value to 7. Run handles the transaction, so enter just the INSERT.",
    "solution": "INSERT INTO parts (id, visit_id, item, cost) VALUES (6, 3, 'Grip', 7);",
    "write": "parts"
  },
  {
    "id": "settle", "title": "Update a payment safely",
    "teach": "UPDATE changes rows selected by WHERE. Without WHERE it targets every row. Run previews the visits table inside a transaction, then rolls it back.",
    "goal": "Mark only visit 2 as paid. Keep all other values unchanged.",
    "starter": "UPDATE visits SET paid = 1\nWHERE bike_id = 2;",
    "hint": "Use the visit's id in WHERE. A bike can have several visits.",
    "solution": "UPDATE visits SET paid = 1 WHERE id = 2;",
    "write": "visits"
  },
  {
    "id": "indexing", "title": "Index the lookup column",
    "teach": "An index can help SQLite find rows without scanning a whole table. It takes storage and must be maintained on writes. SQLite chooses whether to use it. Compare the plans for SELECT id FROM visits WHERE bike_id = 1 before and after your change.",
    "goal": "Create a full, non-unique index on visits(bike_id) alone. Choose any index name.",
    "starter": "CREATE INDEX by_bike ON visits(fee);",
    "hint": "Put the column used to look up a bike inside the parentheses. Run shows the index and rolls it back.",
    "solution": "CREATE INDEX by_bike ON visits(bike_id);",
    "index": true
  },
  {
    "id": "plan", "title": "Read a query plan",
    "teach": "This exercise starts with an index on visits(bike_id). EXPLAIN QUERY PLAN shows SQLite's strategy without running the query. In the plan, id labels a step. SEARCH narrows the rows examined. SCAN can read a whole table or index. A covering index holds all the data needed for that lookup. Plans can vary. Run also executes the underlying query separately so you can check the rows.",
    "goal": "Use EXPLAIN QUERY PLAN on a query returning only visit IDs for bike 1.",
    "starter": "EXPLAIN QUERY PLAN\nSELECT id FROM visits;",
    "hint": "Add WHERE bike_id = 1. Look for SEARCH and the index name in the detail column.",
    "solution": "EXPLAIN QUERY PLAN SELECT id FROM visits WHERE bike_id = 1;",
    "plan": true
  }
];
