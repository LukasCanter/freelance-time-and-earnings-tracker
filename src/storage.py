import csv

def save_projects(projects):
    columns = ["id", "name", "pay_type", "rate"] # keys

    with open("storage/projects.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows([vars(project) for project in projects]) # Convert Project objects (arguments) to dicts

def load_projects():
    projects = []

    try:
        with open("storage/projects.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                # DictReader returns all values/rows as strings, so convert them
                row["id"] = int(row["id"])
                row["rate"] = float(row["rate"])

                projects.append(row)
    except FileNotFoundError: # File doesn't exist until initial save
        pass

    return projects

def save_sessions(sessions):
    columns = ["id", "project_id", "start", "end", "status"] # keys

    with open("storage/sessions.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(sessions)

def load_sessions():
    sessions = []

    try:
        with open("storage/sessions.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                # DictReader returns all values/rows as strings, so convert them
                row["id"] = int(row["id"])
                row["project_id"] = int(row["project_id"])

                sessions.append(row)
    except FileNotFoundError: # File doesn't exist until initial save
        pass

    return sessions

def load_breaks():
    breaks = []
    
    try:
        with open("storage/breaks.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
    
            for row in reader:
                # DictReader returns all values/rows as strings, so convert them
                row["id"] = int(row["id"])
                row["session_id"] = int(row["session_id"])
    
                breaks.append(row)
    except FileNotFoundError: # File doesn't exist until initial save
        pass
    
    return breaks

def save_breaks(breaks):
    columns = ["id", "session_id", "start", "end", "status"] # keys
    
    with open("storage/breaks.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(breaks)