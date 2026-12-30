-- Sample data for testing. Trips match the project's demo data; bus numbers are fictional.
-- No passenger or booking data is included.
-- Run schema.sql first, then this file.
USE SmartBusDB;

INSERT INTO buses (bus_name, bus_number, total_seats) VALUES
 ('Smart Express',       'MH-12-AB-1001', 40),
 ('Deccan Express',      'MH-12-CD-2002', 40),
 ('Royal Travels',       'MH-14-EF-3003', 40),
 ('Maharashtra Express', 'MH-31-GH-4004', 40),
 ('Coastal Rider',       'MH-12-JK-5005', 40),
 ('City Connect',        'MH-15-LM-6006', 40);

-- Each trip finds its bus by bus_number, so it works whatever ids the buses receive.
INSERT INTO trips (trip_id, bus_id, source, destination, travel_date, departure_time, fare) VALUES
 (1,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-12-AB-1001'), 'Mumbai', 'Pune',   '2026-10-30', '09:00:00',  450.00),
 (2,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-12-JK-5005'), 'Mumbai', 'Goa',    '2026-11-01', '21:00:00', 1200.00),
 (3,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-12-CD-2002'), 'Mumbai', 'Nashik', '2026-11-02', '14:00:00',  650.00),
 (4,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-12-CD-2002'), 'Mumbai', 'Pune',   '2026-10-31', '08:00:00',  450.00),
 (5,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-14-EF-3003'), 'Pune',   'Goa',    '2026-11-03', '20:00:00', 1100.00),
 (6,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-14-EF-3003'), 'Pune',   'Nashik', '2026-10-31', '10:30:00',  550.00),
 (7,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-15-LM-6006'), 'Nashik', 'Mumbai', '2026-11-02', '09:00:00',  500.00),
 (8,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-31-GH-4004'), 'Nagpur', 'Pune',   '2026-11-04', '06:00:00', 1000.00),
 (9,  (SELECT bus_id FROM buses WHERE bus_number = 'MH-31-GH-4004'), 'Pune',   'Nagpur', '2026-11-01', '07:30:00',  950.00),
 (17, (SELECT bus_id FROM buses WHERE bus_number = 'MH-12-AB-1001'), 'Mumbai', 'Pune',   '2026-10-31', '09:00:00',  450.00);
