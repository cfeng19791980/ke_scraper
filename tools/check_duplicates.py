"""Check if duplicates are real or false positive"""
import sqlite3

conn = sqlite3.connect('fz_listings.db')

# 1. Check if any hid appears more than once (should be 0 since hid is PRIMARY KEY)
cur = conn.execute('SELECT COUNT(*) FROM listings')
total = cur.fetchone()[0]
print(f"Total rows: {total}")

# 2. Check hid range distribution
cur = conn.execute('SELECT MIN(hid), MAX(hid) FROM listings')
r = cur.fetchone()
print(f"hid range: {r[0]} ~ {r[1]}")

# 3. Split by hid prefix to see distribution
cur = conn.execute("SELECT COUNT(*) FROM listings WHERE hid < '105122000000'")
print(f"hid < 105122000000: {cur.fetchone()[0]}")
cur = conn.execute("SELECT COUNT(*) FROM listings WHERE hid >= '105122000000'")
print(f"hid >= 105122000000: {cur.fetchone()[0]}")

# 4. Check how many unique hids per page would be new
# Simulate: if we had 41 items per page for 205 pages, max possible = 205*41 = 8405
# But we only have 2877, meaning most items repeat across pages
print(f"\nMax possible (205 pages x 41 items): {205*41}")
print(f"Actual unique: {total}")
print(f"Ratio: {total/(205*41)*100:.1f}%")

# 5. Check if the same hid appears on different pages
# We can't check this directly since we don't store page number,
# but we can check if the data makes sense
cur = conn.execute("SELECT hid, title FROM listings ORDER BY hid DESC LIMIT 5")
print("\nLatest 5 listings (highest hid):")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1][:30]}")

cur = conn.execute("SELECT hid, title FROM listings ORDER BY hid ASC LIMIT 5")
print("\nEarliest 5 listings (lowest hid):")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1][:30]}")

conn.close()