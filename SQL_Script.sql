CREATE DATABASE IF NOT EXISTS Spacex2
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE Spacex2;
CREATE TABLE IF NOT EXISTS launches (
    id VARCHAR(100) NOT NULL PRIMARY KEY,
    name TEXT,
    date_utc VARCHAR(50),
    date_unix BIGINT,
    date_local VARCHAR(50),
    flight_number INT,
    success TINYINT,
    upcoming TINYINT,
    cores JSON,
    payloads JSON,
    rocket VARCHAR(100),
    details TEXT,
    fairings JSON,
    links JSON
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;


--  Total launches, successes, success rate
SELECT 
    COUNT(*) AS total_launches,
    SUM(success) AS total_successes,
    ROUND(SUM(success) / COUNT(*) * 100, 2) AS success_rate_percent
FROM launches
WHERE success IS NOT NULL;

-- Upcoming Launches
SELECT id, name, date_utc, details
FROM launches
WHERE upcoming = 1
ORDER BY date_utc ASC;

--  Top 5 rockets by number of launches
Select rocket, count(*) as Rocket_launches
from launches
group by rocket
order by Rocket_launches DESC
limit 5;

