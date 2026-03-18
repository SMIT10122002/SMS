from tkinter import *
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
import re

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",         
        password="10122002",
        database="student_db"
    )

# ================== MAIN WINDOW ==================
win = Tk()
win.state('zoomed')
win.config(bg="lightgray")
# win.resizable(False, False)
win.title("Student Management System")

# ================== TREEVIEW STYLE ==================
style = ttk.Style()
style.theme_use("default")
style.configure("Treeview",font=("Arial", 13),rowheight=30)
style.configure("Treeview.Heading",font=("Arial", 14, "bold"))

selected_roll = None  # store original roll for update

# ================== VALIDATION FUNCTIONS ==================
def validate_dob(dob):
    try:
        datetime.strptime(dob, "%d-%m-%Y")
        return True
    except:
        return False


def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)


def validate_contact(contact):
    return contact.isdigit() and len(contact) == 10

# ================== CLEAR FIELDS ==================
def clear_fields():
    global selected_roll
    selected_roll = None
    e1.delete(0,END)
    e2.delete(0, END)
    gender.set("")
    e3.delete(0,END)
    e4.delete(0, END)
    e5.delete(0, END)
    address_txt.delete("1.0", END)

# ================== FETCH DATA ==================
def fetch_data():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT name, rollno , gender, dob, contact, email, address FROM students")
    rows = cur.fetchall()

    tabel.delete(*tabel.get_children())
    for row in rows:
        dob = row[3].strftime("%d-%m-%Y")
        tabel.insert("", END, values=(row[0], row[1], row[2], dob, row[4], row[5], row[6]))

    conn.close()

# ================== ADD STUDENT ==================
def add_student():
    name = e1.get()
    roll = e2.get()
    gen = gender.get()
    email = e3.get()
    contact = e4.get()
    dob_input = e5.get()
    address = address_txt.get("1.0", END).strip()

    if name == "" or roll == "":
        messagebox.showerror("Error", "Name and Roll No are required")
        return

    if not validate_dob(dob_input):
        messagebox.showerror("Error", "DOB format should be DD-MM-YYYY")
        return
    
    if not validate_email(email):
        messagebox.showerror("Error", "Invalid Email Format")
        return 
    
    if not validate_contact(contact):
        messagebox.showerror("Error", "Contact must be 10 digits")
        return
    
    dob = datetime.strptime(dob_input, "%d-%m-%Y").strftime("%Y-%m-%d")

    conn = connect_db()
    cur = conn.cursor()

    # Duplicate roll check
    cur.execute("SELECT * FROM students WHERE rollno=%s", (roll,))
    if cur.fetchone():
        messagebox.showerror("Error", "Roll Number already exists")
        conn.close()
        return
    
    cur.execute(
        "INSERT INTO students (name, rollno, gender, dob, contact, email, address) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (name, roll, gen, dob, contact, email, address)
    )
    conn.commit()
    conn.close()

    fetch_data()
    clear_fields()
    messagebox.showinfo("Success", "Student Added Successfully")

# ================== SELECT ROW ==================
def get_selected_row(event):
    global selected_roll
    selected = tabel.focus()
    if selected == "":
        return

    data = tabel.item(selected, "values")

    clear_fields()   # Clear first
    selected_roll = data[1]   # Then store roll

    e1.insert(0, data[0])
    e2.insert(0, data[1])
    gender.set(data[2])
    e5.insert(0, data[3])
    e4.insert(0, data[4])
    e3.insert(0, data[5])
    address_txt.insert("1.0", data[6])


# ================== UPDATE ==================
def update_student():
    global selected_roll

    if not selected_roll:
        messagebox.showerror("Error", "Select a record first")
        return

    dob_input = e5.get().strip()

    if not validate_dob(dob_input):
        messagebox.showerror("Error", "DOB format should be DD-MM-YYYY")
        return

    if not validate_email(e3.get()):
        messagebox.showerror("Error", "Invalid Email Format")
        return

    if not validate_contact(e4.get()):
        messagebox.showerror("Error", "Contact must be 10 digits")
        return

    dob = datetime.strptime(dob_input, "%d-%m-%Y").strftime("%Y-%m-%d")

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        UPDATE students SET
        name=%s, rollno=%s, gender=%s, dob=%s,
        contact=%s, email=%s, address=%s
        WHERE rollno=%s
    """, (
        e1.get().strip(),
        e2.get().strip(),
        gender.get(),
        dob,
        e4.get().strip(),
        e3.get().strip(),
        address_txt.get("1.0", END).strip(),
        selected_roll
    ))

    conn.commit()
    conn.close()

    fetch_data()
    clear_fields()
    messagebox.showinfo("Success", "Student Updated Successfully")

# ================== DELETE ==================
def delete_student():
    global selected_roll

    if not selected_roll:
        messagebox.showerror("Error", "Select a record first")
        return

    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE rollno=%s", (selected_roll,))
    conn.commit()
    conn.close()

    fetch_data()
    clear_fields()
    messagebox.showinfo("Success", "Student Deleted Successfully")

# ================== SEARCH ==================
def search_student():
    search_by = search_combbx.get()
    search_txt = search_entry.get().strip()

    if search_by == "" or search_txt == "":
        messagebox.showerror("Error", "Please select search type and enter text")
        return

    column_map = {
        "Name": "name",
        "Roll No": "rollno",
        "Contact": "contact",
        "Email": "email"
    }

    conn = connect_db()
    cur = conn.cursor()

    query = f"""
        SELECT name, rollno, gender, dob, contact, email, address
        FROM students
        WHERE {column_map[search_by]} LIKE %s
    """

    cur.execute(query, (f"%{search_txt}%",))
    rows = cur.fetchall()

    tabel.delete(*tabel.get_children())

    for row in rows:
        dob = row[3].strftime("%d-%m-%Y")
        tabel.insert("", END, values=(row[0], row[1], row[2], dob, row[4], row[5], row[6]))

    conn.close()
    
# ================== UI ==================
Label(win,text="Student Management System",font="Arial 30 bold",bg="blue",fg="white",pady=5).pack(fill=X, pady=(0, 3))

lf1 = LabelFrame(win,text="Student Details",font="Arial 20 bold",bg="white",fg="#2563eb",bd=3,relief=GROOVE)
lf1.place(x=20, y=60, width=1510, height=160)

# ================== LABELS ==================
Label(lf1, text="Name:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=30, y=10)
Label(lf1, text="Roll No:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=30, y=50)
Label(lf1, text="Gender:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=30, y=90)

Label(lf1, text="Email:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=400, y=10)
Label(lf1, text="Contact:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=400, y=50)
Label(lf1, text="DOB:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=400, y=90)

Label(lf1, text="Address:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=790, y=10)

# ================== ENTRY FIELDS ==================
e1= Entry(lf1, font="Arial 12", bd=2, relief=GROOVE); e1.place(x=150, y=10, width=220, height=28)
e2 = Entry(lf1, font="Arial 12", bd=2, relief=GROOVE);e2.place(x=150, y=50, width=220, height=28)
gender = ttk.Combobox(lf1,font="Arial 12", state="readonly")
gender['values'] = ("Male", "Female", "Other")
gender.place(x=150, y=90, width=220, height=28)
e3 = Entry(lf1, font="Arial 12", bd=2, relief=GROOVE);e3.place(x=530, y=10, width=220, height=28)
e4 = Entry(lf1, font="Arial 12", bd=2, relief=GROOVE);e4.place(x=530, y=50, width=220, height=28)
e5 = Entry(lf1, font="Arial 12", bd=2, relief=GROOVE);e5.place(x=530, y=90, width=220, height=28)
address_txt = Text(lf1, font="Arial 12", bd=2, relief=GROOVE);address_txt.place(x=930, y=10, width=480, height=80)

# =================Left Frame ==================

lf2 = LabelFrame(win, bg="white", bd=4, relief=GROOVE)
lf2.place(x=20, y=235, width=1510, height=595)
lf2.pack_propagate(False)

# ================== Searchbar ==================

Label(lf2,text="Search By:", font="Arial 15 bold", bg="white", fg="#1f2937").place(x=270, y=15)

search_combbx = ttk.Combobox(lf2,font="Arial 12 bold",)
search_combbx['values'] = ("Name", "Roll No", "Contact", "Email")
search_combbx.place(x=410, y=15, width=220, height=28)

search_entry = Entry(lf2, font="Arial 12", bd=2, relief=GROOVE)
search_entry.place(x=670, y=15, width=240, height=28)

# ================== Buttons==================

Button(lf2,text="Search",font="Arial 12 bold", bg="#2563eb",   command=search_student,fg="white", bd=0, relief=GROOVE).place(x=950, y=15, width=100, height=28)
Button(lf2,text="Show All",font="Arial 12 bold", bg="#2563eb",    command=fetch_data, fg="white", bd=0, relief=GROOVE).place(x=1070, y=15, width=110, height=28)

# ================= Table Frame ==================

table_frame = LabelFrame(lf2, text="Student Data", font="Arial 12 bold", bd=5, relief=GROOVE)
table_frame.place(x=10, y=60, relwidth=0.985, height=440)

# ================== Headings for Table ==================

tabel = ttk.Treeview(table_frame, columns=("Name", "Roll No", "Gender", "DOB", "Contact", "Email", "Address"), show='headings')

for col in ("Name", "Roll No", "Gender", "DOB", "Contact", "Email", "Address"):
    tabel.heading(col, text=col)
    tabel.column(col, width=150)

tabel.pack(fill=BOTH, expand=True)
tabel.bind("<ButtonRelease-1>", get_selected_row)

# ================== CRUD Buttons Frame ==================

btn_frame = Frame(lf2, bg="white")
btn_frame.place(x=10, y=510, relwidth=0.985, height=50)

Button(btn_frame,text="ADD",font="Arial 14 bold",command=add_student,bg="darkgreen",fg="white",bd=0).pack(side=LEFT, fill=X, expand=True, padx=3, pady=5)

Button(btn_frame,text="UPDATE",font="Arial 14 bold",command=update_student,bg="#2563eb",fg="white",bd=0).pack(side=LEFT, fill=X, expand=True, padx=3, pady=5)

Button(btn_frame,text="DELETE",font="Arial 14 bold",command=delete_student,bg="red",fg="white",bd=0).pack(side=LEFT, fill=X, expand=True, padx=3, pady=5)

Button(btn_frame,text="CLEAR",font="Arial 14 bold",command=clear_fields,bg="gray",fg="white",bd=0,).pack(side=LEFT, fill=X, expand=True, padx=3, pady=5)

Button(btn_frame,text="EXIT",font="Arial 14 bold",bg="black",fg="white",bd=0,command=win.destroy).pack(side=LEFT, fill=X, expand=True, padx=3, pady=5)


fetch_data()



# ================== MAIN LOOP ==================
win.mainloop()
