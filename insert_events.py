#!/usr/bin/env python3
"""Insert events from events.json into events.db"""

import sqlite3
import json
import re

# Read and parse the JSON file
with open('events.json', 'r') as f:
    content = f.read()

# Fix the malformed JSON (missing commas after string values)
# Match pattern: "value" followed by newline and spaces and a quote
content = re.sub(r'("\s*)\n(\s*")', r'\1,\n\2', content)

events = json.loads(content)

# Connect to the database
conn = sqlite3.connect('events.db')
cursor = conn.cursor()

# Insert each event as JSON into the body column, plus extract fields for filtering
for event in events:
    event_json = json.dumps(event)
    investor_id = event.get('investorId')
    ts = event.get('ts')
    event_type = event.get('type')

    cursor.execute(
        'INSERT INTO events (body, investorId, ts, eventType) VALUES (?, ?, ?, ?)',
        (event_json, investor_id, ts, event_type)
    )

# Commit and close
conn.commit()
conn.close()

print(f"Successfully inserted {len(events)} events into events.db")
