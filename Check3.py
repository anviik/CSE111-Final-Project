import sqlite3
#from sqlite3 import Error

def openConnection(dbFile):
    conn = sqlite3.connect(dbFile)
    return conn

def closeConnection(conn):
    conn.close()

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
    # User types a breed (or part of one) and sees matching cats,
    # using INNER JOIN between Cats table and Breeds table
def searchCatsByBreed(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("1. Search cats by breed")
    breed = input("Enter breed or part of it (e.g. shorthair): ")

    sql = """
        SELECT c.cat_id,
            c.cat_name,
            c.breed_name,
            b.size
        FROM Cats c
        INNER JOIN Breeds b
            ON c.breed_name = b.breed_name
        WHERE c.breed_name LIKE ?
        ORDER BY c.cat_name;
    """
    # % lets LIKE match part of the breed name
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
    # User can add a new cat to the system
    # inputs all required info
def addCat(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("2. Add a New Cat")
    cat_name = input("Enter cat's name: ")
    breed_name = input("Enter cat's breed: ")
    age = int(input("Enter cat's age: "))
    weight = float(input("Enter cat's weight: "))
    intake_date = input("Enter cat's intake date (YYYY-MM-DD): ")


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
    # User sees which fosters have room for more cats.
    # COUNT + GROUP BY counts each foster's current cats
    # (a placement with no end_date means the cat is still there)
def fosterOpenSpots(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("3. Foster homes with open spots")
    min_open = int(input("Show fosters with at least how many open spots? "))

    sql = """
        SELECT f.foster_id,
            f.foster_firstname,
            f.max_capacity,
            COUNT(fp.cat_id) AS current_cats,
            f.max_capacity - COUNT(fp.cat_id) AS open_spots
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
    # user can view minimum number of staff for each
    # shift date from an area of their choice


def viewShiftStaff(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("4. View shift staffing information for desired area: ")
    area = input("Enter desired area (A, B, C): ").upper()
    if area not in ("A", "B", "C"):
        print("Invalid area.")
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
    # User places a cat with a foster. Inserting into FosterPlacement
    # fires the trigger trg_new_foster_placement, which sets the
    # cat's in_shelter to 0 (cat is no longer in the shelter)
def placeCatWithFoster(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("5. Place a cat with a foster")
    cat_id = int(input("Enter cat ID: "))
    foster_id = int(input("Enter foster ID (see option 3 for open spots): "))
    start_date = input("Enter start date (YYYY-MM-DD): ")

    # check that the cat exists
    cursor = conn.execute("SELECT cat_name FROM Cats WHERE cat_id = ?;", (cat_id,))
    cat = cursor.fetchone()
    if cat is None:
        print("No cat found with that ID.")
        return

    # check that the foster exists
    cursor = conn.execute("SELECT max_capacity FROM Foster WHERE foster_id = ?;", (foster_id,))
    foster = cursor.fetchone()
    if foster is None:
        print("No foster found with that ID.")
        return

    # check that the foster has room
    cursor = conn.execute("""
        SELECT COUNT(*)
        FROM FosterPlacement
        WHERE foster_id = ?
            AND end_date IS NULL;
    """, (foster_id,))
    current_cats = cursor.fetchone()[0]
    if current_cats >= foster[0]:
        print("That foster is already full.")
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
    min_staff = int(input("Enter new minimum amount of staff: "))
    # min_staff input validation
    if min_staff <= 0:
        print("Minimum staff must be greater than 0.")
        return
    area = input("Enter the area you want to update (A, B, C): ").upper()
    shift_date = input("Enter date of Shift to update (YYYY-MM-DD): ")
   
    sql = """
        UPDATE Shifts
        SET min_staff = ?
        WHERE area = ?
            AND shift_date = ?;
    """
   
    cursor = conn.execute(sql, (min_staff, area, shift_date))
   
    conn.commit()

    if cursor.rowcount > 0:
        print(f"Minimum staff for area {area} on {shift_date} has been updated!")
       
    else:
        print(f"No shifts found for area {area} on {shift_date}")
    print("++++++++++++++++++++++++++++++++++")

# Option 7: Remove a staff member from a shift
    # User sees who is working a shift, then removes
    # one staff member from it (DELETE from ShiftAssignment)
def removeStaffFromShift(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("7. Remove a staff member from a shift")
    shift_id = int(input("Enter shift ID: "))

    # show staff on this shift, using INNER JOIN to get their names
    sql = """
        SELECT sa.staff_id,
            s.staff_firstname,
            s.staff_lastname,
            sa.assigned_role
        FROM ShiftAssignment sa
        INNER JOIN Staff s
            ON sa.staff_id = s.staff_id
        WHERE sa.shift_id = ?;
    """
    cursor = conn.execute(sql, (shift_id,))
    rows = cursor.fetchall()

    if not rows:
        print("No staff are assigned to that shift.")
        return

    print("\nStaff ID   Name                  Role")
    print("-----------------------------------------------")
    for row in rows:
        name = row[1] + " " + row[2]
        print(f"{row[0]:<11}{name:<22}{row[3]}")

    staff_id = int(input("\nEnter staff ID to remove: "))

    sql = """
        DELETE FROM ShiftAssignment
        WHERE staff_id = ?
            AND shift_id = ?;
    """
    cursor = conn.execute(sql, (staff_id, shift_id))
    conn.commit()

    if cursor.rowcount > 0:
        print(f"Staff {staff_id} was removed from shift {shift_id}!")
    else:
        print(f"Staff {staff_id} is not on shift {shift_id}.")
    print("++++++++++++++++++++++++++++++++++")

# Option 8: Find cats seen by a vet between dates
    # User can see which cats had saw the vet during a lapse of time.  
def findCatsByDate(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("8. Find cats seen by a vet between dates")
       
    start_date = input("Enter the starting date of the range (YYYY-MM-DD): ")
    end_date = input("Enter the ending date for desired range (YYYY-MM-DD): ")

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
        print(f"No vet visits found for dates {start_date} to {end_date}.")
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
        print("8. Find cats seen by a vet between certain dates")
        print("10. Exit")
        choice = input("Enter your choice: ")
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
        elif choice == "10":
            print("Thank you!")
            break
        else:
            print("Invalid choice. Try again")

    closeConnection(conn)

if __name__ == "__main__":
    main()
