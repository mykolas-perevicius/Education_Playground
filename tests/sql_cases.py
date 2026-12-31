"""Independent equivalents and plausible mistakes, in addition to the published solutions."""

RIGHT = {
    "names": [
        "SELECT c.name AS customer FROM customers c ORDER BY id DESC",
        "SELECT name FROM customers WHERE 1",
        "WITH people AS (SELECT name FROM customers) SELECT * FROM people",
    ],
    "areas": [
        "SELECT area FROM customers ORDER BY area",
        "SELECT area AS region FROM customers c",
        "SELECT area FROM customers GROUP BY id",
    ],
    "hill": [
        "SELECT name FROM customers WHERE area IN ('Hill')",
        "SELECT name FROM customers WHERE 'Hill'=area ORDER BY name DESC",
        "SELECT name FROM customers WHERE area IS 'Hill'",
    ],
    "last-two": [
        "SELECT id,name FROM customers ORDER BY 1 DESC LIMIT 0,2",
        "SELECT id,name FROM customers ORDER BY -id LIMIT 2",
        "SELECT id,name FROM customers WHERE id IN (SELECT id FROM customers ORDER BY id DESC LIMIT 2) ORDER BY id DESC",
    ],
    "null-notes": [
        "SELECT name FROM customers WHERE note ISNULL",
        "SELECT name FROM customers WHERE NOT (note IS NOT NULL)",
        "SELECT name FROM customers WHERE typeof(note)='null'",
    ],
    "totals": [
        "SELECT count(id),sum(fee) FROM visits",
        "SELECT count(1),total(fee) FROM visits",
        "SELECT (SELECT count(*) FROM visits),(SELECT sum(fee) FROM visits)",
    ],
    "paid-range": [
        "SELECT min(fee),max(fee) FROM visits WHERE paid",
        "SELECT min(fee) FILTER(WHERE paid),max(fee) FILTER(WHERE paid) FROM visits",
        "SELECT min(fee),max(fee) FROM (SELECT * FROM visits WHERE paid IS TRUE)",
    ],
    "per-bike": [
        "SELECT bike_id,total(fee) FROM visits GROUP BY 1",
        "SELECT DISTINCT bike_id,sum(fee) OVER (PARTITION BY bike_id) FROM visits",
        "SELECT bike_id, sum(fee) FROM visits GROUP BY bike_id ORDER BY 2 DESC",
    ],
    "repeat": [
        "SELECT bike_id,count(fee) FROM visits GROUP BY 1 HAVING count(1)>1",
        "SELECT * FROM (SELECT bike_id,count(*) n FROM visits GROUP BY bike_id) WHERE n>=2",
        "SELECT bike_id,count(id) n FROM visits GROUP BY bike_id HAVING n>1 ORDER BY n",
    ],
    "owners": [
        "SELECT model,name FROM customers c JOIN bikes b ON c.id=b.customer_id",
        "SELECT model,(SELECT name FROM customers WHERE id=b.customer_id) FROM bikes b",
        "SELECT model,name FROM customers c,bikes b WHERE b.customer_id=c.id",
    ],
    "parts-used": [
        "SELECT model,item FROM bikes b,visits v,parts p WHERE b.id=v.bike_id AND v.id=p.visit_id",
        "SELECT model,item FROM bikes b JOIN visits v ON b.id=v.bike_id JOIN parts p ON p.visit_id=v.id ORDER BY item",
        "SELECT (SELECT model FROM bikes WHERE id=v.bike_id),item FROM parts p JOIN visits v ON p.visit_id=v.id",
    ],
    "all-bikes": [
        "SELECT model,(SELECT count(*) FROM visits WHERE bike_id=b.id) FROM bikes b",
        "SELECT model,count(v.fee) FROM bikes b LEFT JOIN visits v ON b.id=v.bike_id GROUP BY model",
        "SELECT model,coalesce(n,0) FROM bikes b LEFT JOIN (SELECT bike_id,count(*) n FROM visits GROUP BY 1) v ON b.id=v.bike_id",
    ],
    "above": [
        "WITH a AS (SELECT avg(fee) m FROM visits) SELECT id,fee FROM visits,a WHERE fee>m",
        "SELECT id,fee FROM (SELECT *,avg(fee) OVER () m FROM visits) WHERE fee>m",
        "SELECT id,fee FROM visits WHERE fee>(SELECT total(fee)/count(*) FROM visits) ORDER BY id DESC",
    ],
    "cte": [
        "SELECT model,sum(fee) FROM bikes b JOIN visits v ON b.id=v.bike_id WHERE NOT paid GROUP BY model",
        "WITH unpaid AS (SELECT * FROM visits WHERE paid=0) SELECT model,total(fee) FROM unpaid u JOIN bikes b ON b.id=u.bike_id GROUP BY b.id",
        "SELECT model,(SELECT sum(fee) FROM visits WHERE bike_id=b.id AND paid=0) AS due FROM bikes b WHERE due IS NOT NULL",
    ],
    "numbering": [
        "SELECT id,rank() OVER (PARTITION BY bike_id ORDER BY id) FROM visits",
        "SELECT id,count(*) OVER (PARTITION BY bike_id ORDER BY id) FROM visits ORDER BY id DESC",
        "SELECT id,(SELECT count(*) FROM visits v WHERE v.bike_id=x.bike_id AND v.id<=x.id) FROM visits x",
    ],
    "running": [
        "SELECT id,sum(fee) OVER (ORDER BY id) FROM visits ORDER BY id",
        "SELECT id,(SELECT sum(fee) FROM visits v WHERE v.id<=x.id) FROM visits x ORDER BY id",
        "SELECT a.id,sum(b.fee) FROM visits a JOIN visits b ON b.id<=a.id GROUP BY a.id ORDER BY a.id",
    ],
    "insert-part": [
        "INSERT INTO parts VALUES(6,3,'Grip',7)",
        "INSERT INTO parts(item,cost,visit_id) VALUES('Grip',7,3)",
        "INSERT INTO parts SELECT 6,3,'Grip',7 RETURNING *",
    ],
    "settle": [
        "UPDATE visits SET paid=TRUE WHERE id IN (2)",
        "UPDATE visits SET paid=CASE WHEN id=2 THEN 1 ELSE paid END",
        "UPDATE visits SET paid=1 WHERE 2=id RETURNING id",
    ],
    "indexing": [
        "CREATE INDEX ix ON visits(bike_id DESC)",
        "CREATE INDEX IF NOT EXISTS lookup ON visits (bike_id ASC)",
        'CREATE INDEX "bike lookup" ON "visits" ("bike_id")',
    ],
    "plan": [
        "explain query plan select id from visits where 1=bike_id",
        "-- inspect\n EXPLAIN /* strategy */ QUERY PLAN SELECT v.id FROM visits v WHERE bike_id IN (1) ORDER BY id DESC",
        "EXPLAIN QUERY PLAN SELECT id AS visit FROM visits NOT INDEXED WHERE bike_id=1",
    ],
}

WRONG = {
    "names": [
        "SELECT * FROM customers",
        "SELECT area FROM customers",
        "SELECT 'name' FROM customers",
    ],
    "areas": [
        "SELECT DISTINCT area FROM customers",
        "SELECT area FROM customers WHERE note IS NOT NULL",
        "SELECT area,note FROM customers",
    ],
    "hill": [
        "SELECT name FROM customers",
        "SELECT name FROM customers WHERE area='hill'",
        "SELECT area FROM customers WHERE area='Hill'",
    ],
    "last-two": [
        "SELECT id,name FROM customers ORDER BY id LIMIT 2",
        "SELECT id,name FROM customers WHERE id>=4 ORDER BY id",
        "SELECT name,id FROM customers ORDER BY id DESC LIMIT 2",
    ],
    "null-notes": [
        "SELECT name FROM customers WHERE note=NULL",
        "SELECT name FROM customers WHERE note=''",
        "SELECT name FROM customers WHERE coalesce(note,'')=''",
    ],
    "totals": [
        "SELECT count(DISTINCT fee),sum(fee) FROM visits",
        "SELECT count(*),sum(DISTINCT fee) FROM visits",
        "SELECT sum(fee),count(*) FROM visits",
    ],
    "paid-range": [
        "SELECT min(fee),max(fee) FROM visits",
        "SELECT min(fee),max(fee) FROM visits WHERE paid=0",
        "SELECT max(fee),min(fee) FROM visits WHERE paid=1",
    ],
    "per-bike": [
        "SELECT bike_id,sum(fee) FROM visits GROUP BY id",
        "SELECT bike_id,count(*) FROM visits GROUP BY bike_id",
        "SELECT bike_id,sum(fee) FROM visits WHERE paid GROUP BY bike_id",
    ],
    "repeat": [
        "SELECT bike_id,count(*) FROM visits GROUP BY bike_id",
        "SELECT bike_id,count(*) FROM visits GROUP BY bike_id HAVING count(*)>2",
        "SELECT bike_id,count(*) FROM visits GROUP BY bike_id HAVING count(*)=2",
    ],
    "owners": [
        "SELECT model,name FROM bikes b JOIN customers c ON b.id=c.id",
        "SELECT model,name FROM bikes,customers",
        "SELECT name,model FROM bikes b JOIN customers c ON b.customer_id=c.id",
    ],
    "parts-used": [
        "SELECT DISTINCT model,item FROM parts p JOIN visits v ON p.visit_id=v.id JOIN bikes b ON v.bike_id=b.id",
        "SELECT model,item FROM bikes b JOIN parts p ON p.visit_id=b.id",
        "SELECT model,item FROM bikes b JOIN visits v ON v.id=b.id JOIN parts p ON v.id=p.visit_id",
    ],
    "all-bikes": [
        "SELECT model,count(*) FROM bikes b LEFT JOIN visits v ON b.id=v.bike_id GROUP BY b.id",
        "SELECT model,count(v.id) FROM bikes b JOIN visits v ON b.id=v.bike_id GROUP BY b.id",
        "SELECT model,count(v.id) FROM bikes b LEFT JOIN visits v ON b.id=v.bike_id GROUP BY v.bike_id HAVING count(*)>1",
    ],
    "above": [
        "SELECT id,fee FROM visits WHERE fee>=(SELECT avg(fee) FROM visits)",
        "SELECT id,fee FROM visits WHERE fee>(SELECT min(fee) FROM visits)",
        "SELECT DISTINCT fee FROM visits WHERE fee>(SELECT avg(fee) FROM visits)",
    ],
    "cte": [
        "SELECT model,sum(fee) FROM bikes b JOIN visits v ON b.id=v.bike_id WHERE paid GROUP BY b.id",
        "SELECT model,sum(fee) FROM bikes b JOIN visits v ON b.id=v.bike_id GROUP BY b.id",
        "SELECT bike_id,sum(fee) FROM visits WHERE NOT paid GROUP BY bike_id",
    ],
    "numbering": [
        "SELECT id,row_number() OVER(ORDER BY id) FROM visits",
        "SELECT id,row_number() OVER(PARTITION BY bike_id ORDER BY id DESC) FROM visits",
        "SELECT id,count(*) OVER(PARTITION BY bike_id) FROM visits",
    ],
    "running": [
        "SELECT id,sum(fee) OVER() FROM visits ORDER BY id",
        "SELECT id,sum(fee) OVER(ORDER BY id) FROM visits ORDER BY id DESC",
        "SELECT id,sum(fee) OVER(PARTITION BY bike_id ORDER BY id) FROM visits ORDER BY id",
    ],
    "insert-part": [
        "INSERT INTO parts VALUES(6,3,'Grip',0)",
        "INSERT INTO parts VALUES(6,2,'Grip',7)",
        "INSERT INTO parts VALUES(6,3,'Grip',7),(7,3,'Grip',7)",
    ],
    "settle": [
        "UPDATE visits SET paid=1",
        "UPDATE visits SET paid=1 WHERE bike_id=2",
        "UPDATE visits SET paid=0 WHERE id=2",
    ],
    "indexing": [
        "CREATE INDEX ix ON visits(fee)",
        "CREATE INDEX ix ON visits(bike_id,fee)",
        "CREATE INDEX ix ON visits(bike_id) WHERE paid=0",
    ],
    "plan": [
        "SELECT id FROM visits WHERE bike_id=1",
        "EXPLAIN QUERY PLAN SELECT id FROM visits WHERE id=1",
        "EXPLAIN QUERY PLAN SELECT * FROM visits WHERE bike_id=1",
    ],
}
