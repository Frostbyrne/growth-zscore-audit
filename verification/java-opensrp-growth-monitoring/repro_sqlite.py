#!/usr/bin/env python3
"""The library's WFH lookup on a real SQLite engine.
Table DDL: repository/WeightForHeightRepository.java L23-30; rows inserted as quoted text by
service/intent/WeightForHeightIntentService.java (parseWFHCSV); query L59-61:
    sex = ? AND height = ?   with selectionArgs {gender, String.valueOf(height)}
`height` arrives as Height.getCm(), a java.lang.Float widened to double (WeightForHeightMonitoringFragment.java L144),
so String.valueOf gives e.g. "78.30000305175781". Java's Double.toString and Python's repr agree on these values.
"""
import sqlite3, struct, sys
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE weight_for_height_z_values (_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, sex VARCHAR NOT NULL,"
           "height REAL NOT NULL, l REAL NOT NULL, m REAL NOT NULL, s REAL NOT NULL, UNIQUE(sex, height) ON CONFLICT REPLACE)")
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])][1:]
db.executemany("INSERT INTO weight_for_height_z_values (sex,height,l,m,s) VALUES (?,?,?,?,?)", [r[:5] for r in rows if r[0]])
f32 = lambda x: struct.unpack("f", struct.pack("f", x))[0]
print("sqlite", sqlite3.sqlite_version)
tot = hit = 0
for cm10 in range(650, 1201):
    s = repr(f32(cm10 / 10))
    n = db.execute("SELECT count(*) FROM weight_for_height_z_values WHERE sex = ? AND height = ? ", ("1", s)).fetchone()[0]
    tot += 1; hit += n
    if cm10 in (783, 785, 750, 994):
        print(f"  height {cm10/10:5.1f} cm entered -> Float -> String.valueOf = {s!r:22s} rows matched: {n}")
print(f"  0.1-cm heights 65.0..120.0 that find their row via the Float path: {hit} of {tot}")
