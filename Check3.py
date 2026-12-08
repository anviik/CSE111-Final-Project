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
        print("2. Add a new cat")
        print("4. View shift staffing information")
        print("6. Update minimum staff required")
        print("8. Find cats seen by a vet between certain dates")
        print("10. Exit")
        choice = input("Enter your choice: ")
        if choice == "2":
            addCat(conn)
        elif choice == "4":
            viewShiftStaff(conn)
        elif choice == "6":
            updateMinStaff(conn)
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
