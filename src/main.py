import datetime

from storage import *

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
TIMESTAMP_EXAMPLE = "YYYY-MM-DD HH:MM:SS"

class Project:
    def __init__(self, id, name, pay_type, rate):
        self.id = id
        self.name = name
        self.pay_type = pay_type
        self.rate = rate

    def pay_summary(self, hours):
        if self.pay_type == "hourly":
            return hours * self.rate
        else:  # fixed price
            return self.rate / hours if hours > 0 else None

def add_project(projects):
    """
    Validates input and adds a new project to the projects list.
    """
    name = input("Enter project name: ").strip()
    pay_type = input("Enter pay type (hourly/fixed): ").strip().lower()
    rate = input("Enter rate: ")

    if not name: 
        raise ValueError("Project name cannot be empty")

    if pay_type not in ["hourly", "fixed"]:
        raise ValueError("Pay type must be 'hourly' or 'fixed'")
    
    try: rate = float(rate)
    except:
        raise ValueError("Rate must be a number")
    else:
        if rate <= 0:
            raise ValueError("Rate must be positive")

    id = len(projects) + 1
    ids = [project.id for project in projects]
    if id in ids:
        id = max(ids) + 1

    new_project = Project(id, name, pay_type, rate)

    projects.append(new_project)
    save_projects(projects)

def list_projects(projects):
    if not projects:
        print("No projects found.")
        return

    print("\nProjects:")
    projects_lines = [f"{project.name}\n- Pay Type: {project.pay_type}\n- Rate: ${project.rate}{'/hr' if project.pay_type == 'hourly' else ''}\n- ID: {project.id}" for project in projects]
    print("\n\n".join(projects_lines))

class StartSessionError(Exception):
    pass

def start_session(projects, sessions):
    for session in sessions:
        if session["status"] == "active":
            raise StartSessionError("There is already an active session. Please end it before starting a new one.")

    project_input = input("Enter project name or ID to start a session: ").strip()
    if project_input.isdigit():
        project_id = int(project_input)
        project = [p for p in projects if p.id == project_id]
    else:
        project = [p for p in projects if p.name.lower() == project_input.lower()]

    if not project:
        raise StartSessionError("Project not found. Please check the name or ID and try again.")

    project = project[0]  # Get the first matching project (should only be one, but if there are many with the same name we'll just take the first one)

    start_input = input(f"Enter start datetime ({TIMESTAMP_EXAMPLE}) or leave blank for now/current time: ").strip()
    try:
        start_datetime = read_timestamp(start_input)
    except (ValueError, FutureTimestampError) as e:
        raise StartSessionError(str(e)) from e

    id = len(sessions) + 1
    ids = [s["id"] for s in sessions]
    if id in ids:
        id = max(ids) + 1

    session = {
        "id": id,
        "project_id": project.id,
        "start": start_datetime.isoformat(" ", 'seconds'),
        "end": "",
        "status": "active"
    }

    sessions.append(session)
    save_sessions(sessions)

class EndSessionError(Exception):
    pass

def end_session(sessions, breaks):
    active_sessions = [s for s in sessions if s["status"] == "active"]

    # Only one active session is allowed at a time, so if there are multiple, we can just take the first one. If there are none, we raise an error.
    if not active_sessions:
        raise ValueError("No active session found.")
    session = active_sessions[0]  # Only one at a time

    active_breaks = [b for b in breaks if b["session_id"] == session["id"] and b["status"] == "active"]
    if active_breaks:
        raise EndSessionError("There is an active break in this session. Please end the break before ending the session.")

    end_input = input(f"Enter end datetime ({TIMESTAMP_EXAMPLE}) or leave blank for now/current time: ").strip()
    try:
        end_datetime = read_timestamp(end_input)
    except (ValueError, FutureTimestampError) as e:
        raise EndSessionError(str(e)) from e

    start = datetime.datetime.fromisoformat(session["start"])
    if end_datetime <= start:
        raise EndSessionError(f"End time {end_datetime} must be after start time {start}.")

    break_past_time = []
    for b in breaks:
        if end_datetime < read_timestamp(b["end"]) and b["session_id"] == session["id"]:
            break_past_time.append(b)

    if break_past_time:
        raise EndSessionError(f"{len(break_past_time)} break(s) end past that time. Session end time must be after the end of all breaks.\nBreaks past time:\n{'\n'.join(['- ID: ' + str(b['id']) + " | End Time: " + b['end'] for b in break_past_time])}")

    session["end"] = end_datetime.isoformat(" ", 'seconds')
    session["status"] = "finished"
    save_sessions(sessions)

def list_sessions(sessions, projects):
    if not sessions:
        print("No sessions found.")
    else:
        print("\nSessions:")
        sessions_lines = []
        for session in sessions:
            session_project = [p for p in projects if p.id == session["project_id"]][0]
            sessions_lines.append(f"Project: {session_project.name}\n- Start: {session['start']}\n- End: {session['end'] or 'N/A'}\n- Status: {session['status']}\n- Session ID: {session['id']}")
    
        print("\n\n".join(sessions_lines))

class FutureTimestampError(Exception):
    pass

def read_timestamp(timestamp_string):
    """Parse YYYY-MM-DD HH:MM:SS or use the current time on blank input."""
    now = datetime.datetime.now().replace(microsecond=0)
    if not timestamp_string:
        return now

    try:
        parsed = datetime.datetime.strptime(timestamp_string, TIMESTAMP_FORMAT)
    except ValueError as e:
        raise ValueError(f"Invalid timestamp format: {timestamp_string}. Expected format: {TIMESTAMP_EXAMPLE}") from e

    if parsed.isoformat(" ", "seconds") != timestamp_string: # Make sure the parsed timestamp is the same as the input string, if not, input was invalid
        raise ValueError(f"Invalid timestamp format: {timestamp_string}. Expected format: {TIMESTAMP_EXAMPLE}")
    if parsed > now:
        raise FutureTimestampError(f"Timestamp {timestamp_string} is in the future. Please provide a valid timestamp.")

    return parsed

class BreakError(Exception):
    pass

def start_break(sessions, breaks):
    active_session = [s for s in sessions if s["status"] == "active"]

    if not active_session:
        raise BreakError("No active session found.")

    active_session = active_session[0]  # Only one at a time

    for b in breaks: 
        if b["status"] == "active":
            raise BreakError("There is already an active break.")

    start_input = input(f"Enter start datetime ({TIMESTAMP_EXAMPLE}) or leave blank for now/current time: ").strip()
    try:
        start_datetime = read_timestamp(start_input)
    except (ValueError, FutureTimestampError) as e:
        raise BreakError(str(e)) from e

    if start_datetime < datetime.datetime.fromisoformat(active_session["start"]):
        raise BreakError(f"Start time must be after the session start time: {active_session['start']}.")

    for other_break in breaks:
        if other_break["session_id"] != active_session["id"] or other_break["status"] != "finished":
            continue

        other_break_start = datetime.datetime.fromisoformat(other_break["start"])
        other_break_end = datetime.datetime.fromisoformat(other_break["end"])

        if other_break_start <= start_datetime < other_break_end:
            raise BreakError(f"Break {other_break['id']} is from {other_break_start} to {other_break_end}. Choose a start time before {other_break_start} or at or after {other_break_end}.")

    id = len(breaks) + 1
    ids = [b["id"] for b in breaks]
    if id in ids:
        id = max(ids) + 1

    break_ = {
        "id": id,
        "session_id": active_session["id"],
        "start": start_datetime.isoformat(" ", 'seconds'),
        "end": "",
        "status": "active"
    }

    breaks.append(break_)
    save_breaks(breaks)
    
def end_break(sessions, breaks):
    active_session = [s for s in sessions if s["status"] == "active"]
    
    if not active_session:
        raise BreakError("No active session found.")
    
    session = active_session[0]
    active_breaks = [b for b in breaks if b["status"] == "active"]  # Only one at a time

    if not active_breaks:
        raise BreakError("No active break found.")

    break_ = [b for b in breaks if b["session_id"] == session["id"] and b["status"] == "active"][0]
    
    end_input = input(f"Enter end datetime ({TIMESTAMP_EXAMPLE}) or leave blank for now/current time: ").strip()
    try:
        end_datetime = read_timestamp(end_input)
    except (ValueError, FutureTimestampError) as e:
        raise BreakError(str(e)) from e
    
    break_start = datetime.datetime.fromisoformat(break_["start"])
    if end_datetime <= break_start:
        raise BreakError(f"Break end time must be after {break_start}.")

    # Check if the break end time is overlapping a finished break in the same session
    for other_break in breaks:
        if other_break["session_id"] != session["id"] or other_break["status"] != "finished":
            continue

        other_break_start = datetime.datetime.fromisoformat(other_break["start"])
        other_break_end = datetime.datetime.fromisoformat(other_break["end"])

        if (break_start < other_break_end and end_datetime > other_break_start):
            raise BreakError(f"Break {other_break['id']} is from {other_break_start} to {other_break_end}. You must end the break at or before {other_break_start}.")
    
    break_["end"] = end_datetime.isoformat(" ", 'seconds')
    break_["status"] = "finished"
    save_breaks(breaks)

def calculate_total_hours(session, breaks):
    start = datetime.datetime.fromisoformat(session["start"])
    end = datetime.datetime.fromisoformat(session["end"])
    total_time = end - start

    # Subtract break times from that session
    session_breaks = [b for b in breaks if b["session_id"] == session["id"]]
    break_time = datetime.timedelta()
    for b in session_breaks:
        if b["status"] == "finished":
            break_start = datetime.datetime.fromisoformat(b["start"])
            break_end = datetime.datetime.fromisoformat(b["end"])
            break_time += (break_end - break_start)

    total_time -= break_time
    return total_time.total_seconds() / 3600  # Convert from the timedelta object to seconds, then to hours

def edit_session(sessions, breaks):
    session_id_input = input("Enter the session ID to edit: ").strip()
    if not session_id_input.isdigit():
        raise ValueError("Session ID must be a number.")

    try:    
        session_id = int(session_id_input)
    except ValueError:
        raise ValueError("Session ID must be a number.")
    
    session = [s for s in sessions if s["id"] == session_id]

    if not session:
        raise ValueError(f"No session found with ID {session_id}.")

    session = session[0]  # Get the first (AND ONLY) matching session

    if session["status"] == "active":
        raise ValueError("Cannot edit an active session.")

    new_start_input = input(f"Enter new start datetime ({TIMESTAMP_EXAMPLE}) or leave blank to skip: ").strip()
    new_end_input = input(f"Enter new end datetime ({TIMESTAMP_EXAMPLE}) or leave blank to skip: ").strip()
    new_start_datetime = None
    new_end_datetime = None

    session_copy = session.copy()  # Create a copy of the session to validate changes before saving

    if new_start_input:
        try:
            new_start_datetime = read_timestamp(new_start_input)
            session_copy["start"] = new_start_datetime.isoformat(" ", 'seconds')
        except (ValueError, FutureTimestampError) as e:
            raise ValueError(str(e)) from e

    start_datetime = new_start_datetime or datetime.datetime.fromisoformat(session["start"])

    if new_end_input:
        try:
            new_end_datetime = read_timestamp(new_end_input)
            session_copy["end"] = new_end_datetime.isoformat(" ", 'seconds')
        except (ValueError, FutureTimestampError) as e:
            raise ValueError(str(e)) from e

    end_datetime = new_end_datetime or datetime.datetime.fromisoformat(session["end"])

    if end_datetime <= start_datetime:
        raise ValueError(f"End time {end_datetime} must be after start time {start_datetime}.")

    session_breaks = [b for b in breaks if b["session_id"] == session["id"]]
    breaks_out_of_bounds = []
    for break_ in session_breaks:
        break_start = datetime.datetime.fromisoformat(break_["start"])
        break_end = datetime.datetime.fromisoformat(break_["end"])
        if break_start < start_datetime or break_end > end_datetime:
            breaks_out_of_bounds.append(f"Break ID {break_['id']} is outside the new session time range. Your session must start at or before {break_start} and end at or after {break_end}.")

    if breaks_out_of_bounds:
        raise ValueError("\n".join(breaks_out_of_bounds))

    # If all validations pass, update the session
    session["start"] = session_copy["start"]
    session["end"] = session_copy["end"]

    save_sessions(sessions)

def view_report(projects, sessions, breaks):
    if not projects:
        print("No projects found.")
        return

    total_hours = 0
    total_pay = 0

    print("\nPay Report:\n")

    for project in projects:
        project_sessions = [s for s in sessions if s["project_id"] == project.id and s["status"] == "finished"]
        project_pay = 0
        project_hours = 0

        for session in project_sessions:
            hours = calculate_total_hours(session, breaks)
            project_hours += hours
        
        pay = project.pay_summary(project_hours)

        if project.pay_type == "hourly":
            print(f"Project: {project.name}\n- Pay Rate: ${project.rate}/hr\n- Total Hours: {project_hours:.2f}\n- Total Pay: ${pay:.2f}\n")
            total_pay += pay
        else:  # fixed price. effective rate is total pay / total hours, if total hours is 0, effective rate is N/A
            effective_rate = f"${pay:.2f}/hr" if pay is not None else "N/A"
            print(f"Project: {project.name}\n- Effective Hourly Rate: {effective_rate}\n- Total Hours: {project_hours:.2f}\n- Total Contract Pay: ${project.rate:.2f}\n")
            total_pay += project.rate  # For fixed price, add the fixed rate to total pay

        total_hours += project_hours

    print(f"Overall Total Hours: {total_hours:.2f}\nOverall Total Pay: ${total_pay:.2f}\n")
    

def main():
    # Lists for the menu session.
    projects = load_projects()
    projects = [Project(**p) for p in projects] # Convert dicts to Project objects (** passes the dicts items as args)
    sessions = load_sessions() # {"id": int, "project_id": int, "start": str, "end": str, "status": str} *status can only be active or completed
    breaks = load_breaks() # {"id": int, "session_id": int, "start": str, "end": str, "status": str} *status can only be active or completed

    while True:
        menu: dict[str, list[str]] = {
            "Projects Menu": ["Add project", "List projects", "Back to main menu"],
            "Sessions Menu": ["Start session", "End session", "List sessions", "Edit session", "Back to main menu"],
            "Breaks Menu": ["Start break", "End break", "Break status", "Back to main menu"],
            "View pay report": [],
            "Exit": []
        }

        print("\nMain Menu:")
        for i, submenu in enumerate(menu):
            print(f"{i+1}. {submenu}")

        choice = input(f"Enter your choice (1-{len(menu)}): ").strip()

        try: choice = int(choice)
        except: 
            print("Invalid input. Please try again.")
            continue
        if choice not in range(1, len(menu) + 1):
            print("Invalid choice. Please try again.")
            continue

        main_choice = choice
        submenu_name = list(menu.keys())[main_choice - 1]
        submenu = menu[submenu_name]

        if main_choice == len(menu): # Exit
            print("Exiting.")
            break

        if main_choice == len(menu) - 1: # View pay report
            view_report(projects, sessions, breaks)
            input("Press Enter to continue to the main menu.")
            continue

        while True:
            print(f"\n{submenu_name}:")
            for i, subsubmenu in enumerate(submenu):
                print(f"{i+1}. {subsubmenu}")
            
            sub_choice = input(f"Enter your choice (1-{len(submenu)}): ").strip()
            
            try: sub_choice = int(sub_choice)
            except: 
                print("Invalid input. Please try again.")
                continue
            if sub_choice not in range(1, len(menu) + 1):
                print("Invalid choice. Please try again.")
                continue

            choices = (main_choice, sub_choice)

            # 1. Projects Menu, 2. Sessions Menu, 3. Breaks Menu, 4. Exit
            # - 1. Add project, 2. List projects, 3. Back to main menu
            # - 2: 1. Start session, 2. End session, 3. List sessions, 4. Edit session, 5. Back to main menu
            # - 3: 1. Start break, 2. End break, 3. Break status, 4. Back to main menu
            # - 4: View pay report 
            # - 5: Exit
            match choices:
                case (1, 1):
                    try:
                        add_project(projects)
                        print("Project added successfully.")
                    except ValueError as e:
                        print(f"Error: {e}")
                case (1, 2):
                    list_projects(projects)
                case (2, 1):
                    try:
                        start_session(projects, sessions)
                        print("Session started successfully.")
                    except StartSessionError as e:
                        print(f"Error: {e}")
                case (2, 2):
                    try:
                        end_session(sessions, breaks)
                        print("Session ended successfully.")
                    except EndSessionError as e:
                        print(f"Error: {e}")
                    except ValueError as e:
                        print(f"Error: {e}")
                case (2, 3):
                    list_sessions(sessions, projects)
                case (2, 4):
                    try:
                        edit_session(sessions, breaks)
                        print("Session edited successfully.")
                    except ValueError as e:
                        print(f"Error: {e}")
                case (3, 1):
                    try: 
                        start_break(sessions, breaks)
                        print("Break started successfully.")
                    except BreakError as e:
                        print(f"Error: {e}")
                case (3, 2):
                    try:
                        end_break(sessions, breaks)
                        print("Break ended successfully.")
                    except BreakError as e:
                        print(f"Error: {e}")
                case (3, 3):
                    active_breaks = [b for b in breaks if b["status"] == "active"]
                    print(f"Break active: {len(active_breaks) > 0}")
                case (1, 3) | (2, 5) | (3, 4):
                    print("Returning to main menu.")
                    break

if __name__ == "__main__":
    main()
