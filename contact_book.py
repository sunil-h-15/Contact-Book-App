import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

FILE = "contacts.json"
contacts = []
phones = set()

def load():
    global contacts, phones
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                contacts = json.load(f)
        except (json.JSONDecodeError, OSError):
            contacts = []
    phones = {c["phone"] for c in contacts}

def save():
    with open(FILE, "w") as f:
        json.dump(contacts, f, indent=4)

def show(data=None):
    table.delete(*table.get_children())
    for c in sorted(data if data is not None else contacts,
                    key=lambda x: x["name"].lower()):
        table.insert("", "end", values=(
            c["name"], c["phone"], c["email"]
        ))
    count.config(text=f"Total Contacts: {len(contacts)}")

def clear():
    for e in entries:
        e.delete(0, "end")

def add():
    name, phone, email = [e.get().strip() for e in entries]

    if not name or not phone:
        messagebox.showwarning("Warning", "Name and phone are required!")
        return

    if not phone.isdigit() or len(phone) != 10:
        messagebox.showwarning("Warning", "Enter a valid 10-digit phone number!")
        return

    if phone in phones:
        messagebox.showwarning("Warning", "Phone number already exists!")
        return

    contacts.append({"name": name, "phone": phone, "email": email})
    phones.add(phone)
    save()
    show()
    clear()
    messagebox.showinfo("Success", "Contact added successfully!")

def select(event):
    selected = table.selection()
    if not selected:
        return

    name, phone, email = table.item(selected[0], "values")
    clear()
    for e, value in zip(entries, (name, phone, email)):
        e.insert(0, value)

def update():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a contact first!")
        return

    old_phone = table.item(selected[0], "values")[1]
    name, phone, email = [e.get().strip() for e in entries]

    if not name or not phone or not phone.isdigit() or len(phone) != 10:
        messagebox.showwarning("Warning", "Enter valid name and phone!")
        return

    if phone in phones and phone != old_phone:
        messagebox.showwarning("Warning", "Phone number already exists!")
        return

    for c in contacts:
        if c["phone"] == old_phone:
            c.update({"name": name, "phone": phone, "email": email})
            break

    phones.clear()
    phones.update(c["phone"] for c in contacts)
    save()
    show()
    clear()
    messagebox.showinfo("Success", "Contact updated!")

def delete():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a contact first!")
        return

    phone = table.item(selected[0], "values")[1]

    if messagebox.askyesno("Confirm", "Delete this contact?"):
        contacts[:] = [c for c in contacts if c["phone"] != phone]
        phones.discard(phone)
        save()
        show()
        clear()

def search():
    q = search_entry.get().lower().strip()
    result = [c for c in contacts
            if q in c["name"].lower() or q in c["phone"]]
    show(result)

root = tk.Tk()
root.title("Contact Book App")
root.geometry("950x620")
root.configure(bg="#f1f3fa")
root.minsize(800, 550)

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=35, font=("Arial", 11),
                background="white", fieldbackground="white")
style.configure("Treeview.Heading", font=("Arial", 11, "bold"),
                background="#e6e9ff", foreground="#29265c")
style.map("Treeview", background=[("selected", "#dcd6ff")])

header = tk.Frame(root, bg="#5145cd", height=110)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(header, text="📒  CONTACT BOOK APP",
        font=("Arial", 25, "bold"),
        bg="#5145cd", fg="white").pack(pady=(18, 3))

tk.Label(header, text="Manage your contacts easily",
        font=("Arial", 11), bg="#5145cd",
        fg="#e4e1ff").pack()

main = tk.Frame(root, bg="#f1f3fa")
main.pack(fill="both", expand=True, padx=25, pady=20)

form = tk.LabelFrame(main, text="  Contact Details  ",
                    font=("Arial", 12, "bold"),
                    bg="white", fg="#5145cd",
                    padx=18, pady=15)
form.pack(fill="x", pady=(0, 15))

entries = []
for i, label in enumerate(["Full Name", "Phone Number", "Email Address"]):
    tk.Label(form, text=label, bg="white",
            font=("Arial", 10, "bold")).grid(
                row=0, column=i, sticky="w", padx=10)

    e = tk.Entry(form, width=27, font=("Arial", 11),
                relief="solid", bd=1)
    e.grid(row=1, column=i, padx=10, pady=8, ipady=7)
    entries.append(e)

buttons = tk.Frame(main, bg="#f1f3fa")
buttons.pack(fill="x", pady=5)

def btn(text, color, command):
    tk.Button(buttons, text=text, bg=color, fg="white",
            font=("Arial", 10, "bold"), width=14,
            relief="flat", cursor="hand2",
            command=command, pady=9).pack(side="left", padx=5)

btn("＋ Add Contact", "#16a36a", add)
btn("✎ Update", "#5145cd", update)
btn("✕ Delete", "#e34d62", delete)
btn("Clear", "#64748b", clear)

search_frame = tk.Frame(main, bg="#f1f3fa")
search_frame.pack(fill="x", pady=12)

search_entry = tk.Entry(search_frame, width=35,
                        font=("Arial", 11), relief="solid", bd=1)
search_entry.pack(side="left", ipady=7)

tk.Button(search_frame, text="🔍 Search", bg="#5145cd",
        fg="white", font=("Arial", 10, "bold"),
        relief="flat", command=search, padx=15,
        pady=7).pack(side="left", padx=8)

tk.Button(search_frame, text="Show All", bg="#64748b",
        fg="white", relief="flat", command=lambda: show(),
        padx=15, pady=7).pack(side="left")

card = tk.Frame(main, bg="white", padx=10, pady=10)
card.pack(fill="both", expand=True)

tk.Label(card, text="Saved Contacts",
        font=("Arial", 14, "bold"),
        bg="white", fg="#29265c").pack(anchor="w", pady=8)

columns = ("Name", "Phone", "Email")
table = ttk.Treeview(card, columns=columns, show="headings")

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=250, anchor="center")

table.pack(fill="both", expand=True)
table.bind("<<TreeviewSelect>>", select)

count = tk.Label(main, text="Total Contacts: 0",
                bg="#f1f3fa", fg="#5145cd",
                font=("Arial", 10, "bold"))
count.pack(anchor="e", pady=5)

load()
show()
root.mainloop()
