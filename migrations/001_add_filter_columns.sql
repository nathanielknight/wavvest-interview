-- Add columns for filtering events
ALTER TABLE events ADD COLUMN investorId TEXT;
ALTER TABLE events ADD COLUMN ts TEXT;
ALTER TABLE events ADD COLUMN eventType TEXT;

-- Create indexes for better query performance
CREATE INDEX idx_events_investorId ON events(investorId);
CREATE INDEX idx_events_ts ON events(ts);
CREATE INDEX idx_events_eventType ON events(eventType);
