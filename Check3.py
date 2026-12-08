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
            print("Invalid date. Please use YYYY-MM-DD.")
            print("1. Try again")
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
        CREATE VIEW IF NOT EXISTS ShiftStaff AS
        SELECT shift_date, min_staff, area
        FROM Shifts;
    """
    conn.executescript(sql)

# Option 1: 


# Option 2: Add a new cat
    # User can add a new cat to the system
    # inputs all required info
def addCat(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("2. Add a New Cat to Shelter")
    cat_name = validateText("Enter cat's name: ")
    breed_name = validateText("Enter cat's breed: ")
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

# Option 3:

# Option 4: View shift staffing information
    # user can view minimum number of staff for each
    # shift date from an area of their choice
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

# Option 5:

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
        print(f"No shifts found for area {area} on {shift_date}.")

    print("++++++++++++++++++++++++++++++++++")

# Option 7:

# Option 8: Find cats seen by a vet between dates
    # User can see which cats have health records whith in a selected date range.  
def findCatsByDate(conn):
    print("++++++++++++++++++++++++++++++++++")
    print("8. Find cats seen by a vet between dates")
       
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
        print(f"No vet visits found for dates {start_date} to {end_date}.")
    print("++++++++++++++++++++++++++++++++++")

# Main menu
def main():
    database = "Checkpoint2-dbase.sqlite3"
    conn = openConnection(database)

    try:
        createShiftStaffView(conn)

        while True:
            print("\n===== CAT SHELTER MANAGEMENT =====")
            print("1. ")
            print("2. Add a new cat")
            print("3. ")
            print("4. View shift staffing information")
            print("5. ")
            print("6. Update minimum staff required")
            print("7. ")
            print("8. Find cats seen by a vet between certain dates")
            print("9. Exit")
            choice = input("Enter your choice: ")
            if choice == "2":
                addCat(conn)
            elif choice == "4":
                viewShiftStaff(conn)
            elif choice == "6":
                updateMinStaff(conn)
            elif choice == "8":
                findCatsByDate(conn)
            elif choice == "9":
                print("Thank you for using Cat Shelter Management!")
                break
            else:
                print("Invalid choice. Try again")
    finally:
        closeConnection(conn)

if __name__ == "__main__":
    main()
