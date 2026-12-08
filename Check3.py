import sqlite3
#from sqlite3 import Error
from datetime import datetime

def openConnection(dbFile):
    conn = sqlite3.connect(dbFile)
    return conn

def closeConnection(conn):
    conn.close()

# Validate age
def validateAge():
    while True:
        try:
            age = int(input("Enter cat's age: "))
            if age >= 0:
                return age
            print("Age cannot be negative.")
        except ValueError:
            print("Please enter a valid whole number.")

# Validate weight
def validateWeight():
    while True:
        try:
            weight = float(input("Enter cat's weight: "))
            if weight > 0:
                return weight
            print("Weight must be greater than 0.")
        except ValueError:
            print("Please enter a valid number.")

# Validate area for shifts
def validateArea():
    while True:
        area = input("Enter desired area (A, B, C): ").upper()
        if area in ("A", "B", "C"):
            return area
        print("\nInvalid area. Please enter A, B, or C.")
        print("1. Try again")
        print("2. Return to main menu")
        choice = input("Enter your choice: ")
        if choice == "2":
            return None
        elif choice != "1":
            print("Invalid choice. Returning to main menu.")
            return None

# Validate minimum staff
def validateMinStaff():
    while True:
        try:
            min_staff = int(input("Enter new minimum amount of staff: "))
            if min_staff > 0:
                return min_staff
            print("Minimum staff must be greater than 0.")

        except ValueError:
            print("Invalid input. Please enter a whole number.")
        print("1. Try again")
        print("2. Return to main menu")
        choice = input("Enter your choice: ")
        if choice == "2":
            return None
        elif choice != "1":
            print("Invalid choice. Returning to main menu.")
            return None
        
# Validate date
def validateDate(prompt):
    while True:
        date = input(prompt)
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            print("Invalid date.")
            print("1. Try again. Please use YYYY-MM-DD.")
            print("2. Return to main menu")
            choice = input("Enter your choice: ")
            if choice == "2":
                return None
            elif choice != "1":
                print("Invalid choice. Returning to main menu.")
                return None

def validateText(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")

#CREATE ShiftStaff View with python
def createShiftStaffView(conn):
    sql = """
            DROP VIEW IF EXISTS ShiftStaff;
            CREATE VIEW ShiftStaff AS
            SELECT shift_date, min_staff, area
            FROM Shifts;
        """
    conn.executescript(sql)

# Option 1: Search cats by breed
    # User types a breed (or part of a multibreed) and sees matching cats using INNER JOIN between Cats table and Breeds table
def searchCatsByBreed(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("1. Search cats by breed")
    breed = input("Enter breed or part of it (ex: shorthair): ")
    sql = """
        SELECT c.cat_id,c.cat_name, c.breed_name, b.size
        FROM Cats c
        INNER JOIN Breeds b
            ON c.breed_name = b.breed_name
        WHERE c.breed_name LIKE ?
        ORDER BY c.cat_name;
    """
    cursor = conn.execute(sql, ("%" + breed + "%",))
    rows = cursor.fetchall()
    if rows:
        print("\nCat ID   Cat Name     Breed                 Size")
        print("--------------------------------------------------")
        for row in rows:
            print(f"{row[0]:<9}{row[1]:<13}{row[2]:<22}{row[3]}")
    else:
        print("No cats found for that breed.")
    print("++++++++++++++++++++++++++++++++++")

# Option 2: Add a new cat
    # User can add a new cat to the system inputs all required info
def addCat(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("2. Add a New Cat")
    cat_name = validateText("Enter cat's name: ")
    breed_name = validateText("Enter cat's breed: ")

    # check the breed exists in the Breeds table (NOCASE: "siberian" matches "Siberian")
    cursor = conn.execute("SELECT breed_name FROM Breeds WHERE breed_name = ? COLLATE NOCASE;", (breed_name,))
    breed = cursor.fetchone()
    if breed is None:
        print("That breed is not in the system. Use option 1 to see breeds.")
        return
    breed_name = breed[0]   # use the spelling stored in Breeds

    age = validateAge()
    weight = validateWeight()
    intake_date = validateDate("Enter cat's intake date (YYYY-MM-DD): ")
    if intake_date is None:
        return

    sql = """
        INSERT INTO Cats (cat_name, breed_name, age,
                            weight, intake_date, in_shelter)
        VALUES (?, ?, ?, ?, ?, 1);
    """
    conn.execute(sql, ( cat_name, breed_name, age,
                       weight, intake_date ))
    conn.commit()
    print("New cat successfully added!")
    print("++++++++++++++++++++++++++++++++++")

# Option 3: Foster homes with open spots
    # User sees which fosters have room for more cats.COUNT + GROUP BY counts each foster's current cats (a placement with no end_date means the cat is still there)
def fosterOpenSpots(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("3. Foster homes with minimum open spots")
    min_open = int(input("Show fosters with at least how many open spots? "))
    sql = """
        SELECT f.foster_id, f.foster_firstname, f.max_capacity, COUNT(fp.cat_id) AS current_cats, f.max_capacity - COUNT(fp.cat_id) AS open_spots
        FROM Foster f
        LEFT JOIN FosterPlacement fp
            ON f.foster_id = fp.foster_id
            AND fp.end_date IS NULL
        GROUP BY f.foster_id
        HAVING open_spots >= ?
        ORDER BY open_spots DESC;
    """
    cursor = conn.execute(sql, (min_open,))
    rows = cursor.fetchall()
    if rows:
        print("\nFoster ID  Name         Capacity   Current   Open Spots")
        print("--------------------------------------------------------")
        for row in rows:
            print(f"{row[0]:<11}{row[1]:<13}{row[2]:<11}{row[3]:<10}{row[4]}")
    else:
        print(f"No fosters have {min_open} or more open spots.")
    print("++++++++++++++++++++++++++++++++++")

# Option 4: View shift staffing information
    # user can view minimum number of staff for each shift date from an area of their choice
def viewShiftStaff(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("4. View shift staffing information")
    area = validateArea()
    if area is None:
        return
    sql = """
        SELECT area, shift_date, min_staff
        FROM ShiftStaff
        WHERE area = ?
        ORDER BY shift_date;
    """
    cursor = conn.execute(sql, (area,))
    rows = cursor.fetchall()
    if rows:
        print("\nArea     Shift Date       Minimum Staff")
        print("---------------------------------------")
        for row in rows:
            print(f"{row[0]:<9}{row[1]:<17}{row[2]}")
    else:
        print("No shift information found for that area.")
    print("++++++++++++++++++++++++++++++++++")

# Option 5: Place a cat with a foster
    # User places a cat with a foster. Inserting into FosterPlacement runs trg_new_foster_placement, which sets the cat's in_shelter to 0 (cat no longer in the shelter)
def placeCatWithFoster(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("5. Place a cat with a foster")
    cat_id = int(input("Enter cat ID: "))
    foster_id = int(input("Enter foster ID (see option 3 for open spots): "))
    start_date = validateDate("Enter start date (YYYY-MM-DD): ")
    if start_date is None:
        return

    # check cat exists
    cursor = conn.execute("SELECT cat_name FROM Cats WHERE cat_id = ?;", (cat_id,))
    cat = cursor.fetchone()
    if cat is None:
        print("No cat found with that ID.")
        return

    # check foster exists
    cursor = conn.execute("SELECT max_capacity FROM Foster WHERE foster_id = ?;", (foster_id,))
    foster = cursor.fetchone()
    if foster is None:
        print("No foster found with that ID.")
        return

    # check that foster has room
    cursor = conn.execute("""
        SELECT COUNT(*)
        FROM FosterPlacement
        WHERE foster_id = ?
            AND end_date IS NULL;
    """, (foster_id,))
    current_cats = cursor.fetchone()[0]
    if current_cats >= foster[0]:
        print("Foster is already full.")
        return

    sql = """
        INSERT INTO FosterPlacement (cat_id, foster_id, start_date, end_date)
        VALUES (?, ?, ?, NULL);
    """
    try:
        conn.execute(sql, (cat_id, foster_id, start_date))
        conn.commit()
    except sqlite3.IntegrityError:
        print("That placement already exists.")
        return

    # check the cat's status to show the trigger worked
    cursor = conn.execute("SELECT in_shelter FROM Cats WHERE cat_id = ?;", (cat_id,))
    in_shelter = cursor.fetchone()[0]

    print(f"{cat[0]} was placed with foster {foster_id}!")
    if in_shelter == 0:
        print(f"{cat[0]} is no longer in the shelter.")
    print("++++++++++++++++++++++++++++++++++")

# Option 6: Update minimum staff
    # User can update minumum staff needed for an
    # area in a specific shift
def updateMinStaff(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("6. Update minimum staff required on an area for a given shift")
    
    min_staff = validateMinStaff()
    if min_staff is None:
        return
    area = validateArea()
    if area is None:
        return
    shift_date = validateDate("Enter date of Shift to update (YYYY-MM-DD): ")
    if shift_date is None:
        return

    # each area can have more than one shift per day, so ask which one
    shift_start = input("Enter shift start time (07:00, 11:00, 15:00): ").strip()
    if shift_start not in ("07:00", "11:00", "15:00"):
        print("Invalid start time.")
        return

    sql = """
        UPDATE Shifts
        SET min_staff = ?
        WHERE area = ?
            AND shift_date = ?
            AND shift_start = ?;
    """

    cursor = conn.execute(sql, (min_staff, area, shift_date, shift_start))
    conn.commit()

    if cursor.rowcount > 0:
        print(f"Minimum staff for area {area} on {shift_date} at {shift_start} has been updated!")
    else:
        print(f"No shift found for area {area} on {shift_date} at {shift_start}")
    print("++++++++++++++++++++++++++++++++++")

# Option 7: Remove a staff member from a shift
    # User picks a date and sees who is working that day (with staff ID and shift ID), then removes a staff member from a shift (DELETE from ShiftAssignment table)
def removeStaffFromShift(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("7. Remove a staff member from a shift")
    shift_date = validateDate("Enter shift date (YYYY-MM-DD): ")
    if shift_date is None:
        return

    # show everyone working that day so the user can find the IDs
    cursor = conn.execute("""
        SELECT sh.shift_id, sh.area, sh.shift_start, sh.shift_end,
               s.staff_id, s.staff_firstname || ' ' || s.staff_lastname, sa.assigned_role
        FROM ShiftAssignment sa
        INNER JOIN Shifts sh ON sa.shift_id = sh.shift_id
        INNER JOIN Staff s ON sa.staff_id = s.staff_id
        WHERE sh.shift_date = ?
        ORDER BY sh.shift_id, s.staff_id;
    """, (shift_date,))
    rows = cursor.fetchall()
    if not rows:
        print(f"No staff are assigned to shifts on {shift_date}.")
        print("++++++++++++++++++++++++++++++++++")
        return

    print("\n#    Shift ID  Area  Time         Name                 Role")
    print("--------------------------------------------------------------------------")
    for i, row in enumerate(rows, start=1):
        print(f"{i:<5}{row[0]:<10}{row[1]:<6}{row[2] + '-' + row[3]:<13}{row[5]:<21}{row[6]}")
    print()

    # user picks a row number instead of typing staff ID and shift ID
    choice = int(input("Enter the # of the staff member to remove: "))
    if choice < 1 or choice > len(rows):
        print("Invalid number.")
        print("++++++++++++++++++++++++++++++++++")
        return
    shift_id = rows[choice - 1][0]
    staff_id = rows[choice - 1][4]
    name = rows[choice - 1][5]

    sql = """
        DELETE FROM ShiftAssignment
        WHERE staff_id = ?
            AND shift_id = ?;
    """
    conn.execute(sql, (staff_id, shift_id))
    conn.commit()
    print(f"{name} was removed from shift {shift_id}!")
    print("++++++++++++++++++++++++++++++++++")


# Option 8: Find cats with health records within selected date  range
    # User can see which cats have health records whith in a selected date range.  
def findCatsByDate(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("8. Find cats with health records within selected date  range")
       
    start_date = validateDate("Enter the starting date (YYYY-MM-DD): ")
    if start_date is None:
        return

    end_date = validateDate("Enter the ending date (YYYY-MM-DD): ")
    if end_date is None:
        return

    # Checking end date is not before start date
    while end_date < start_date:
        print("Ending date cannot be earlier than starting date.")
        end_date = validateDate("Enter ending date (YYYY-MM-DD): ")
        if end_date is None:
            return
    sql = """
        SELECT c.cat_id,
            c.cat_name,
            h.visit_date AS visit_date
        FROM Cats c
        INNER JOIN Healthrecords h
            ON c.cat_id = h.cat_id
        WHERE h.visit_date >= ?
            AND h.visit_date <= ?
        ORDER BY h.visit_date;
    """
    cursor = conn.execute(sql, (start_date, end_date))
    rows = cursor.fetchall()

    if rows:
        print("\nCat ID     Cat Name     Visit Date")
        print("------------------------------------")
        for row in rows:
            print(f"{row[0]:<11}{row[1]:<13}{row[2]}")
    else:
        print(f"No health records found for dates {start_date} to {end_date}.")
    print("++++++++++++++++++++++++++++++++++")

# Main menu
def main():
    database = "Checkpoint2-dbase.sqlite3"
    conn = openConnection(database)
    createShiftStaffView(conn)

    while True:
        print("\n===== CAT SHELTER MANAGEMENT =====")
        print("1. Search cats by breed")
        print("2. Add a new cat")
        print("3. View foster homes with open spots")
        print("4. View shift staffing information")
        print("5. Place a cat with a foster")
        print("6. Update minimum staff required")
        print("7. Remove a staff member from a shift")
        print("8. Find cats with healthrecords within selected date range")
        print("9. Exit")
        choice = input("Enter your choice: ")
        # if the user types letters where a number is expected,
        # show a message instead of crashing the program
        try:
            if choice == "1":
                searchCatsByBreed(conn)
            elif choice == "2":
                addCat(conn)
            elif choice == "3":
                fosterOpenSpots(conn)
            elif choice == "4":
                viewShiftStaff(conn)
            elif choice == "5":
                placeCatWithFoster(conn)
            elif choice == "6":
                updateMinStaff(conn)
            elif choice == "7":
                removeStaffFromShift(conn)
            elif choice == "8":
                findCatsByDate(conn)
            elif choice == "9":
                print("Thank you!")
                break
            else:
                print("Invalid choice. Try again")
        except ValueError:
            print("Invalid input. Please enter a number where an ID or amount is asked.")

    closeConnection(conn)

if __name__ == "__main__":
    main()
