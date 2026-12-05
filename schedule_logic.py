import json

def convert_to_12hr(time_str):
    """
    Strictly converts 24-hour time (e.g., "15:00") to 12-hour format (e.g., "3:00 PM").
    """
    if not time_str:
        return ""
    
    # Clean up noise, keep digits/colon
    clean_time = "".join([c for c in time_str if c.isdigit() or c == ':'])
    
    if ':' not in clean_time:
        return time_str
        
    try:
        parts = clean_time.split(':')
        hour = int(parts[0])
        minute = parts[1]
        
        ampm = 'PM' if hour >= 12 else 'AM'
        
        # Convert 24h -> 12h
        hour = hour % 12
        if hour == 0:
            hour = 12
            
        return f"{hour}:{minute} {ampm}"
    except (ValueError, IndexError):
        return time_str

def format_time_range(range_str):
    """
    Parses "13:00-14:50" into "1:00 PM - 2:50 PM".
    """
    if not range_str:
        return ""
        
    # Handle ranges with dash
    if '-' in range_str:
        parts = range_str.split('-')
        start = convert_to_12hr(parts[0])
        end = convert_to_12hr(parts[1]) if len(parts) > 1 else ""
        return f"{start} - {end}"
    
    # Handle single time or malformed
    return convert_to_12hr(range_str)

def parse_schedule_text(raw_text):
    """
    Main function to parse tab-separated schedule text.
    Returns a dictionary grouped by Day.
    """
    lines = raw_text.split('\n')
    parsed_events = []

    # Day Mapping for Input Codes (M, T, W...)
    day_map = {
        'M': {'name': 'Monday'},
        'T': {'name': 'Tuesday'},
        'W': {'name': 'Wednesday'},
        'TH': {'name': 'Thursday'},
        'F': {'name': 'Friday'},
        'S': {'name': 'Saturday'},
        'SU': {'name': 'Sunday'},
    }

    # Strict Sort Order Map for Full Names
    day_sort_order = {
        'Monday': 1,
        'Tuesday': 2,
        'Wednesday': 3,
        'Thursday': 4,
        'Friday': 5,
        'Saturday': 6,
        'Sunday': 7
    }

    for line in lines:
        if not line.strip():
            continue
            
        # Strict split by Tab
        parts = line.split('\t')
        
        if len(parts) < 5:
            continue

        # Robust destructuring
        course_code = parts[0] if len(parts) > 0 else ""
        title = parts[1] if len(parts) > 1 else ""
        section = parts[2] if len(parts) > 2 else ""
        # index 3 is units, skip
        days_raw = parts[4] if len(parts) > 4 else ""
        times_raw = parts[5] if len(parts) > 5 else ""
        rooms_raw = parts[6] if len(parts) > 6 else ""

        days_list = [d.strip() for d in days_raw.split('/')]
        times_list = [t.strip() for t in times_raw.split('/')]
        rooms_list = [r.strip() for r in rooms_raw.split('/')]

        for i, day_code in enumerate(days_list):
            clean_code = "".join([c for c in day_code.upper() if c.isalpha()])
            day_info = day_map.get(clean_code)
            
            if day_info:
                time_range = times_list[i] if i < len(times_list) else times_list[0]
                room = rooms_list[i] if i < len(rooms_list) else rooms_list[0]
                
                # Calculate raw start time for sorting (still use 24h for sorting logic)
                raw_start_time = time_range.split('-')[0] if '-' in time_range else "00:00"

                event_obj = {
                    "courseCode": course_code,
                    "title": title.strip(),
                    "section": section.strip(), 
                    "day": day_info['name'],
                    "timeRange": format_time_range(time_range), # Converted to 12h
                    "rawStartTime": raw_start_time,
                    "room": room.strip() if room else "TBA"
                }
                parsed_events.append(event_obj)

    # Group by Day
    grouped_schedule = {}
    for event in parsed_events:
        day = event['day']
        if day not in grouped_schedule:
            grouped_schedule[day] = []
        grouped_schedule[day].append(event)

    # Sort events within each day
    for day in grouped_schedule:
        grouped_schedule[day].sort(key=lambda x: x['rawStartTime'])

    # Sort days strictly by Mon-Sun order
    sorted_days = sorted(grouped_schedule.keys(), key=lambda d: day_sort_order.get(d, 99))
    
    return {day: grouped_schedule[day] for day in sorted_days}