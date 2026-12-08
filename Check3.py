# cat shelter management - cse 111 checkpoint 3
# anvi kudaraya & marisol lopez lomeli
# menu based program that runs sql on our sqlite database

import sqlite3
#from sqlite3 import Error
from datetime import datetime

# connect to the .sqlite3 file
def openConnection(dbFile):
    conn = sqlite3.connect(dbFile)
    return conn

# close it when the user exits
def closeConnection(conn):
    conn.close()

# helper functions below keep asking until the input is ok so the program doesnt crash on bad input

# age has to be a whole number, 0 or more
def validateAge():
    while True:
        try:
            age = int(input("Enter cat's age: "))
            if age >= 0:
                return age
            print("Age cannot be negative.")
        except ValueError:
            print("Please enter a valid whole number.")

# weight can be a decimal but has to be more than 0
def validateWeight():
    while True:
        try:
            weight = float(input("Enter cat's weight: "))
            if weight > 0:
                return weight
            print("Weight must be greater than 0.")
        except ValueError:
            print("Please enter a valid number.")

# shelter only has areas a, b, c. returns None if user wants to go back to menu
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

# min staff has to be at least 1. returns None if user goes back to menu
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
        
# date has to be yyyy-mm-dd, strptime throws ValueError if its not a real date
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

# makes sure text fields like name arent left blank
def validateText(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")

# makes the shiftstaff view (shift date, min staff, area)
# drop first so it doesnt error if the view is already there
def createShiftStaffView(conn):
    sql = """
            DROP VIEW IF EXISTS ShiftStaff;
            CREATE VIEW ShiftStaff AS
            SELECT shift_date, min_staff, area
            FROM Shifts;
        """
    conn.executescript(sql)

# option 1: search cats by breed
    # user types a breed (or part of one) and we join cats with breeds to also show size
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
    # % on both sides so like matches part of the name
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

# option 2: add a new cat
    # user enters the cats info and it gets inserted into cats in_shelter is set to 1 since a new cat starts in the shelter
def addCat(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("2. Add a New Cat")
    cat_name = validateText("Enter cat's name: ")
    breed_name = validateText("Enter cat's breed: ")

    # check the breed is in the breeds table first (nocase so capitals dont matter)
    cursor = conn.execute("SELECT breed_name FROM Breeds WHERE breed_name = ? COLLATE NOCASE;", (breed_name,))
    breed = cursor.fetchone()
    if breed is None:
        print("That breed is not in the system. Use option 1 to see breeds.")
        return
    breed_name = breed[0]   # save it how its spelled in breeds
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

# option 3: foster homes with open spots
    # shows fosters that have room for more cats a placement with no end_date means the cat is still there, so we count those left join so fosters with 0 cats still show up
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

# option 4: view shift staffing info
    # user picks an area and sees the min staff for each shift date this one uses the shiftstaff view instead of the shifts table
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

# option 5: place a cat with a foster
    # inserting into fosterplacement fires trg_new_foster_placement the trigger sets in_shelter to 0 and closes the cats old placement if it had one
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

    # count cats the foster has right now and compare to max_capacity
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

    # end_date is null because the placement is still going
    sql = """
        INSERT INTO FosterPlacement (cat_id, foster_id, start_date, end_date)
        VALUES (?, ?, ?, NULL);
    """
    try:
        conn.execute(sql, (cat_id, foster_id, start_date))
        conn.commit()
    # same cat, foster, and start date already exists (primary key)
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

# option 6: update minimum staff
    # user changes the min staff needed for one shift (picked by area, date, and start time)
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

    # rowcount is 0 if no shift matched
    if cursor.rowcount > 0:
        print(f"Minimum staff for area {area} on {shift_date} at {shift_start} has been updated!")
    else:
        print(f"No shift found for area {area} on {shift_date} at {shift_start}")
    print("++++++++++++++++++++++++++++++++++")

# option 7: remove a staff member from a shift
    # user picks a date, we list everyone working that day, then they pick a row and we delete it from shiftassignment
def removeStaffFromShift(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("7. Remove a staff member from a shift")
    shift_date = validateDate("Enter shift date (YYYY-MM-DD): ")
    if shift_date is None:
        return

    # join shiftassignment with shifts and staff to get the times and names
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

    # user picks a row number instead of typing the staff id and shift id
    choice = int(input("Enter the # of the staff member to remove: "))
    if choice < 1 or choice > len(rows):
        print("Invalid number.")
        print("++++++++++++++++++++++++++++++++++")
        return
    # -1 because the list starts at 1 but python starts at 0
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


# option 8: find cats with health records in a date range
    # joins cats with healthrecords and shows visits between the two dates
def findCatsByDate(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("8. Find cats with health records within selected date  range")
       
    start_date = validateDate("Enter the starting date (YYYY-MM-DD): ")
    if start_date is None:
        return

    end_date = validateDate("Enter the ending date (YYYY-MM-DD): ")
    if end_date is None:
        return

    # end date cant be before start date
    # comparing strings works here since theyre all yyyy-mm-dd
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

# main menu
# opens the database, makes the view, then loops until the user picks 9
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
