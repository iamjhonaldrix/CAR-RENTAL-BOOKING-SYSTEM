import os
import io
import csv
import math
import sqlite3
from datetime import date, datetime, timedelta

import flet as ft

APP_NAME = "AP Car Rentals"
DB = os.path.join(os.getenv("FLET_APP_STORAGE_DATA", "."), "rental.db")

con = sqlite3.connect(DB, check_same_thread=False)
con.executescript("""
CREATE TABLE IF NOT EXISTS cars(id INTEGER PRIMARY KEY, plate TEXT UNIQUE,
  model TEXT, rate REAL);
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT,
  phone TEXT, license TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS rentals(id INTEGER PRIMARY KEY, car_id INTEGER,
  customer_id INTEGER, start TEXT, due TEXT, total REAL, returned TEXT);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, rental_id INTEGER,
  paid_on TEXT, amount REAL);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, car_id INTEGER,
  spent_on TEXT, note TEXT, amount REAL);
""")

if "tip" not in [c[1] for c in con.execute("PRAGMA table_info(payments)")]:
    with con:
        con.execute("ALTER TABLE payments ADD COLUMN tip REAL DEFAULT 0")

if "canceled" not in [c[1] for c in con.execute("PRAGMA table_info(rentals)")]:
    with con:
        con.execute("ALTER TABLE rentals ADD COLUMN canceled INTEGER DEFAULT 0")

if "archived" not in [c[1] for c in con.execute("PRAGMA table_info(cars)")]:
    with con:
        con.execute("ALTER TABLE cars ADD COLUMN archived INTEGER DEFAULT 0")


def query(sql, *args):
    return con.execute(sql, args).fetchall()


def run_sql(sql, *args):
    with con:
        return con.execute(sql, args).lastrowid


def stamp(moment=None):
    return (moment or datetime.now()).isoformat(sep=" ", timespec="minutes")


def parse(text):
    return datetime.fromisoformat(text if len(text) > 10 else text + " 23:59")


def money(value):
    return f"₱{value:,.2f}"


def number(text):
    value = float(text)
    if not 0 < value < 1e9:
        raise ValueError("Enter an amount greater than 0")
    return value


def iso(text):
    return date.fromisoformat(text.strip()).isoformat()


def required(*fields):
    values = [(f.value or "").strip() for f in fields]
    if not all(values):
        raise ValueError("Please fill in all fields")
    return values


def field(label, value="", numeric=False, prefix_text=None, dense=True):
    keyboard = ft.KeyboardType.NUMBER if numeric else ft.KeyboardType.TEXT
    prefix_ctrl = ft.Text(prefix_text) if prefix_text else None
    return ft.TextField(
        label=label,
        value=value,
        keyboard_type=keyboard,
        prefix=prefix_ctrl,
        dense=dense,
        border_radius=10,
    )


def picker(label, rows):
    return ft.Dropdown(
        label=label,
        border_radius=10,
        dense=True,
        options=[ft.DropdownOption(key=str(i), text=t) for i, t in rows],
    )


def badge(label, fg_color, bg_color, icon=None):
    controls = []
    if icon:
        controls.append(ft.Icon(icon, size=14, color=fg_color))
    controls.append(ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=fg_color))
    return ft.Container(
        content=ft.Row(controls, spacing=4, tight=True),
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        bgcolor=bg_color,
        border_radius=20,
    )


def kpi_card(title, value, icon, accent):
    return ft.Container(
        expand=True,
        padding=14,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=14,
        content=ft.Column([
            ft.Row([
                ft.Text(title, size=12, color=ft.Colors.ON_SURFACE_VARIANT, expand=True),
                ft.Icon(icon, size=18, color=accent),
            ]),
            ft.Text(value, size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
        ], spacing=6),
    )


def surface_box(content, padding=14):
    return ft.Container(
        padding=padding,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=14,
        content=content,
    )


def info_card(title, subtitle, trailing=None, *actions):
    header_right = [trailing] if trailing else []
    return surface_box(
        ft.Column([
            ft.Row([
                ft.Column([
                    ft.Text(title, weight=ft.FontWeight.BOLD, size=16),
                    ft.Text(subtitle, size=13, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=2, expand=True),
                *header_right,
            ], vertical_alignment=ft.CrossAxisAlignment.START),
            *([ft.Column(list(actions), spacing=8)] if actions else []),
        ], spacing=10)
    )


def build_simple_pdf(title, subtitle, summary_lines, table_headers, table_rows):
    def esc(text):
        clean = str(text).replace("₱", "PHP ")
        return clean.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    lines = [
        "0.05 0.45 0.42 rg",
        "50 742 512 34 re f",
        "1 1 1 rg",
        f"BT /F2 15 Tf 60 754 Td ({esc(title)}) Tj ET",
        "0 0 0 rg",
        f"BT /F1 10 Tf 50 724 Td ({esc(subtitle)}) Tj ET",
        "0.78 0.80 0.82 RG",
        "50 714 m 562 714 l S",
    ]

    y = 694
    for item in summary_lines:
        lines.append(f"BT /F1 11 Tf 50 {y} Td ({esc(item)}) Tj ET")
        y -= 17

    y -= 10
    lines.append("0.93 0.96 0.96 rg")
    lines.append(f"50 {y - 4} 512 20 re f")
    lines.append("0.05 0.35 0.32 rg")
    header_text = "   |   ".join(table_headers)
    lines.append(f"BT /F2 10 Tf 58 {y + 2} Td ({esc(header_text)}) Tj ET")
    y -= 18

    lines.append("0 0 0 rg")
    for idx, row in enumerate(table_rows):
        if y < 64:
            lines.append("0.4 0.4 0.4 rg")
            lines.append("BT /F1 9 Tf 50 42 Td (Additional rows truncated to fit single page.) Tj ET")
            break
        if idx % 2 == 1:
            lines.append("0.97 0.98 0.98 rg")
            lines.append(f"50 {y - 3} 512 16 re f")
            lines.append("0 0 0 rg")
        row_text = "   |   ".join(str(cell) for cell in row)
        lines.append(f"BT /F1 10 Tf 58 {y + 2} Td ({esc(row_text)}) Tj ET")
        y -= 16

    stream = "\n".join(lines).encode("latin-1", errors="replace")

    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        (
            b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >> endobj\n"
        ),
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj\n",
        f"6 0 obj << /Length {len(stream)} >> stream\n".encode("latin-1")
        + stream
        + b"\nendstream endobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_start = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF".encode("latin-1")
    )
    return bytes(pdf)


def compute_overtime(start_str, due_str, base_total, returned_str=None):
    """Calculate overtime hours and charge using hourly_fee * total_hours_overtime."""
    start_dt = parse(start_str)
    due_dt = parse(due_str)
    booked_hours = max((due_dt - start_dt).total_seconds() / 3600, 1.0)
    hourly_fee = base_total / booked_hours

    reference_dt = parse(returned_str) if returned_str else datetime.now()
    late_seconds = max((reference_dt - due_dt).total_seconds(), 0.0)
    overtime_hours = math.ceil(late_seconds / 3600) if late_seconds > 0 else 0
    overtime_charge = round(hourly_fee * overtime_hours, 2)

    return booked_hours, hourly_fee, overtime_hours, overtime_charge


def main(page: ft.Page):
    page.title = APP_NAME
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.TEAL,
        use_material3=True,
    )
    page.bgcolor = ft.Colors.SURFACE_CONTAINER_LOWEST

    selected_rental_id = {"value": None}

    header_title = ft.Text(APP_NAME, size=18, weight=ft.FontWeight.BOLD)
    header_subtitle = ft.Text("Fleet & Rental Operations", size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    body = ft.Column(
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
    )

    centered_body = ft.Container(
        expand=True,
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        content=ft.Container(
            width=960,
            content=body,
        ),
        alignment=ft.Alignment.TOP_CENTER,
    )

    def toast(message):
        page.show_dialog(ft.SnackBar(ft.Text(message)))

    def action(work, done="Saved"):
        def handler(e):
            try:
                work()
            except sqlite3.IntegrityError:
                toast("That plate or license number already exists")
            except ValueError as err:
                toast(str(err))
            else:
                show()
                toast(done)
        return handler

    def form(title, fields, save, button="Save", icon=ft.Icons.SAVE):
        return surface_box(
            padding=0,
            content=ft.ExpansionTile(
                title=ft.Text(title, weight=ft.FontWeight.W_600),
                leading=ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, color=ft.Colors.TEAL),
                shape=ft.RoundedRectangleBorder(radius=14),
                collapsed_shape=ft.RoundedRectangleBorder(radius=14),
                controls=[
                    ft.Container(
                        padding=ft.Padding.only(left=16, right=16, bottom=16, top=4),
                        content=ft.Column(
                            [
                                *fields,
                                ft.Button(
                                    button,
                                    icon=icon,
                                    on_click=action(save),
                                    height=42,
                                ),
                            ],
                            spacing=10,
                            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        ),
                    )
                ],
            ),
        )

    def popup(title, fields, save, button, dup_msg="That plate number already exists"):
        error = ft.Text(color=ft.Colors.ERROR, size=13)

        def confirm(e):
            try:
                save()
            except sqlite3.IntegrityError:
                error.value = dup_msg
            except ValueError as err:
                error.value = str(err)
            else:
                page.pop_dialog()
                show()
                toast("Saved")
                return
            page.update()

        page.show_dialog(ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Text(title, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=420,
                content=ft.Column(
                    [*fields, error],
                    spacing=10,
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()),
                ft.Button(button, on_click=confirm),
            ],
        ))

    # ---------- Cars ----------
    def has_ongoing_rental(car_id):
        return bool(query(
            """SELECT 1 FROM rentals
               WHERE car_id=? AND returned IS NULL AND canceled=0 AND start<=?""",
            car_id,
            stamp(),
        ))

    def add_car(e=None):
        plate = field("Plate number")
        model = field("Car model (e.g. Toyota Vios)")

        def save():
            p, m = required(plate, model)
            p_clean = p.upper()
            archived = query(
                "SELECT id FROM cars WHERE plate=? AND archived=1",
                p_clean,
            )
            if archived:
                run_sql(
                    "UPDATE cars SET model=?, archived=0 WHERE id=?",
                    m,
                    archived[0][0],
                )
            else:
                run_sql(
                    "INSERT INTO cars(plate,model,archived) VALUES(?,?,0)",
                    p_clean,
                    m,
                )

        popup("Add Car to Fleet", [plate, model], save, "Add Car")

    def remove_car(car_id, model, plate):
        def do_remove():
            if has_ongoing_rental(car_id):
                raise ValueError("Cannot remove a car while a rental is ongoing")
            run_sql("UPDATE cars SET archived=1 WHERE id=?", car_id)

        def confirm_remove(e):
            try:
                do_remove()
            except ValueError as err:
                page.pop_dialog()
                toast(str(err))
                return
            page.pop_dialog()
            show()
            toast(f"Removed {model} ({plate.upper()}) from active fleet")

        page.show_dialog(ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Text("Remove Car", weight=ft.FontWeight.BOLD),
            content=ft.Text(
                f"Remove {model} ({plate.upper()}) from the Cars list? Past rental and expense history will be kept."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()),
                ft.Button(
                    "Remove Car",
                    icon=ft.Icons.DELETE_OUTLINE,
                    on_click=confirm_remove,
                ),
            ],
        ))

    def rent_car(car_id, model):
        name = field("Customer name")
        days = field("Total hours", "24", True)
        price = field("Rental price", numeric=True, prefix_text="₱")

        def save():
            who, n, t = required(name, days, price)
            total = number(t)
            if not n.isdecimal() or not 1 <= int(n) <= 720:
                raise ValueError("Total hours must be a whole number from 1 to 720")
            now = datetime.now()
            due = stamp(now + timedelta(hours=int(n)))
            if query("""SELECT 1 FROM rentals WHERE car_id=?
                    AND returned IS NULL AND canceled=0 AND start<=?""", car_id, due):
                raise ValueError("That car is already booked on those dates")
            found = query("SELECT id FROM customers WHERE name=? COLLATE NOCASE", who)
            cust_id = found[0][0] if found else run_sql(
                "INSERT INTO customers(name,phone) VALUES(?,'')", who)
            run_sql("""INSERT INTO rentals(car_id,customer_id,start,due,total)
                    VALUES(?,?,?,?,?)""", car_id, cust_id, stamp(now),
                    due, total)

        popup(f"Rent {model}", [name, days, price], save, "Confirm Rental")

    def cars_view():
        rows = query("""SELECT id, model, plate, EXISTS(
            SELECT 1 FROM rentals WHERE car_id=cars.id AND returned IS NULL
            AND canceled=0 AND start<=?) FROM cars WHERE archived=0 ORDER BY model""", stamp())

        free_rows = [(i, m, p) for i, m, p, busy in rows if not busy]
        rented_rows = [(i, m, p) for i, m, p, busy in rows if busy]

        kpis = ft.ResponsiveRow([
            ft.Container(col={"xs": 12, "sm": 4}, content=kpi_card(
                "Total Fleet", str(len(rows)), ft.Icons.DIRECTIONS_CAR, ft.Colors.TEAL
            )),
            ft.Container(col={"xs": 12, "sm": 4}, content=kpi_card(
                "Available Now", str(len(free_rows)), ft.Icons.CHECK_CIRCLE_OUTLINE, ft.Colors.GREEN
            )),
            ft.Container(col={"xs": 12, "sm": 4}, content=kpi_card(
                "Currently Rented", str(len(rented_rows)), ft.Icons.KEY, ft.Colors.BLUE
            )),
        ], run_spacing=10)

        free = [
            info_card(
                f"{m}",
                f"Plate: {p.upper()}",
                badge("Available", ft.Colors.GREEN_900, ft.Colors.GREEN_100, ft.Icons.CHECK),
                ft.Button(
                    "Rent this car",
                    icon=ft.Icons.KEY,
                    on_click=lambda e, i=i, m=m: rent_car(i, m),
                ),
                ft.OutlinedButton(
                    "Remove car",
                    icon=ft.Icons.DELETE_OUTLINE,
                    on_click=lambda e, i=i, m=m, p=p: remove_car(i, m, p),
                ),
            )
            for i, m, p in free_rows
        ]

        rented = [
            info_card(
                f"{m}",
                f"Plate: {p.upper()} • Active rental in Rentals tab",
                badge("Rented", ft.Colors.BLUE_900, ft.Colors.BLUE_100, ft.Icons.SCHEDULE),
            )
            for i, m, p in rented_rows
        ]

        empty_free = ft.Container(
            padding=24,
            alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=14,
            content=ft.Column([
                ft.Icon(ft.Icons.DIRECTIONS_CAR_OUTLINED, size=32, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text("No available cars right now", weight=ft.FontWeight.W_600),
                ft.Text(
                    "Add a new car to AP Car Rentals or mark an active rental as returned.",
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
        )

        return [
            ft.Row([
                ft.Text("Fleet Overview", size=20, weight=ft.FontWeight.BOLD, expand=True),
                ft.Button("Add Car", icon=ft.Icons.ADD, on_click=add_car),
            ]),
            kpis,
            ft.Text("Available Cars", size=17, weight=ft.FontWeight.BOLD),
            ft.Column(free or [empty_free], spacing=10),
            *(
                [
                    ft.Text("Currently Rented", size=17, weight=ft.FontWeight.BOLD),
                    ft.Column(rented, spacing=10),
                ]
                if rented else []
            ),
        ]

    # ---------- Rentals ----------
    def edit_rental(rid, cust_id, current_customer, start_str, due_str, current_total):
        booked_init = max(round((parse(due_str) - parse(start_str)).total_seconds() / 3600), 1)

        customer_field = field("Customer name", current_customer)
        hours_field = field("Total hours", str(booked_init), True)
        price_field = field("Rental price", f"{current_total:.2f}", True, prefix_text="₱")
        confirm_box = ft.Checkbox(
            label="I confirm the updated renting details are correct",
            value=False,
        )

        def save():
            who, hrs_txt, price_txt = required(customer_field, hours_field, price_field)
            if not confirm_box.value:
                raise ValueError("Please confirm the updated renting details before saving")
            if not hrs_txt.isdecimal() or int(hrs_txt) < 1:
                raise ValueError("Total hours must be a whole number of at least 1")

            new_hours = int(hrs_txt)
            new_price = number(price_txt)
            new_due = stamp(parse(start_str) + timedelta(hours=new_hours))

            with con:
                con.execute("UPDATE customers SET name=? WHERE id=?", (who, cust_id))
                con.execute(
                    "UPDATE rentals SET due=?, total=? WHERE id=?",
                    (new_due, new_price, rid),
                )

        popup(
            "Edit Renting Details",
            [
                ft.Text(f"Start time: {start_str}", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                customer_field,
                hours_field,
                price_field,
                confirm_box,
            ],
            save,
            "Confirm & Save",
        )

    def rentals_view():
        rows = query("""
            SELECT r.id, c.model, c.plate, u.id, u.name, r.start, r.due,
                r.total, r.returned,
                COALESCE((SELECT SUM(amount) FROM payments WHERE rental_id=r.id),0),
                COALESCE((SELECT SUM(tip) FROM payments WHERE rental_id=r.id),0),
                r.canceled
            FROM rentals r
            JOIN cars c ON c.id=r.car_id
            JOIN customers u ON u.id=r.customer_id
            ORDER BY r.id DESC
        """)

        if not rows:
            return [
                ft.Text("Rentals", size=20, weight=ft.FontWeight.BOLD),
                ft.Container(
                    padding=24,
                    alignment=ft.Alignment.CENTER,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                    border_radius=14,
                    content=ft.Column([
                        ft.Icon(ft.Icons.KEY_OFF, size=32, color=ft.Colors.ON_SURFACE_VARIANT),
                        ft.Text("No rentals yet", weight=ft.FontWeight.W_600),
                        ft.Text(
                            "Rent an available car in the Cars tab to see it here.",
                            size=12,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                ),
            ]

        row_by_id = {r[0]: r for r in rows}
        active_id = selected_rental_id["value"]
        if active_id is not None and active_id not in row_by_id:
            active_id = None
            selected_rental_id["value"] = None

        def open_rental(rid):
            selected_rental_id["value"] = rid
            body.controls = rentals_view()
            page.update()

        def close_rental(e=None):
            selected_rental_id["value"] = None
            body.controls = rentals_view()
            page.update()

        if active_id is not None:
            rid, model, plate, cust_id, who, s, d, total, back, paid, tips, is_canceled = row_by_id[active_id]
            booked_hours, hourly_fee, ot_hours, ot_charge = compute_overtime(
                s, d, total, returned_str=back
            )
            effective_total = total + (ot_charge if not back and not is_canceled else 0.0)
            balance = effective_total - paid

            amount = field("Payment amount", f"{max(balance, 0):.2f}", True, prefix_text="₱")
            tip = field("Tip", "0", True, prefix_text="₱")

            def pay(rid=rid, amount=amount, tip=tip, balance=balance):
                value = float(amount.value or 0)
                extra = float(tip.value or 0)

                if not (0 <= value < 1e9 and 0 <= extra < 1e9
                        and value + extra > 0):
                    raise ValueError("Enter a payment or a tip")

                if value > max(balance, 0) + 0.005:
                    raise ValueError("Payment is more than the balance")

                run_sql("""
                    INSERT INTO payments(rental_id,paid_on,amount,tip)
                    VALUES(?,?,?,?)
                """, rid, date.today().isoformat(), value, extra)

            action_controls = []

            if not back and not is_canceled:
                action_controls.append(
                    ft.Container(
                        padding=12,
                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                        border_radius=10,
                        content=ft.Column([
                            ft.Text("Record Payment / Tip", size=12, weight=ft.FontWeight.W_600),
                            amount,
                            tip,
                            ft.Button(
                                "Save",
                                icon=ft.Icons.PAYMENTS,
                                on_click=action(pay, "Payment recorded"),
                                height=40,
                            ),
                        ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                    )
                )

                secondary_btns = [
                    ft.OutlinedButton(
                        "Edit Renting Details",
                        icon=ft.Icons.EDIT_OUTLINED,
                        on_click=lambda e, rid=rid, cid=cust_id, who=who, s=s, d=d, total=total: edit_rental(
                            rid, cid, who, s, d, total
                        ),
                    )
                ]

                if s <= stamp():
                    def give_back(rid=rid, ot_charge=ot_charge):
                        run_sql(
                            "UPDATE rentals SET returned=?, total=total+? WHERE id=?",
                            stamp(),
                            ot_charge,
                            rid,
                        )

                    secondary_btns.append(ft.OutlinedButton(
                        "Mark Returned",
                        icon=ft.Icons.ASSIGNMENT_RETURN,
                        on_click=action(give_back, "Car marked as returned"),
                    ))

                def cancel(rid=rid):
                    run_sql("UPDATE rentals SET canceled=1 WHERE id=?", rid)

                secondary_btns.append(ft.OutlinedButton(
                    "Cancel Rental",
                    icon=ft.Icons.CANCEL_OUTLINED,
                    on_click=action(cancel, "Rental canceled"),
                ))

                action_controls.append(ft.Column(secondary_btns, spacing=8))

            if is_canceled:
                status_chip = badge("Canceled", ft.Colors.ERROR, ft.Colors.ERROR_CONTAINER, ft.Icons.CANCEL)
            elif back:
                status_chip = badge("Completed", ft.Colors.GREEN_900, ft.Colors.GREEN_100, ft.Icons.CHECK_CIRCLE)
            else:
                status_chip = badge("Ongoing", ft.Colors.BLUE_900, ft.Colors.BLUE_100, ft.Icons.KEY)

            summary_col = ft.Column([
                ft.Text(
                    f"Booked Duration: {booked_hours:.0f} hr(s) • Rate: {money(hourly_fee)}/hr",
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                ft.Text(
                    f"Overtime: {money(ot_charge)} ({ot_hours} hr(s) × {money(hourly_fee)}/hr)",
                    size=13,
                    weight=ft.FontWeight.W_600 if ot_hours > 0 else ft.FontWeight.NORMAL,
                    color=ft.Colors.ERROR if ot_hours > 0 else ft.Colors.ON_SURFACE_VARIANT,
                ),
                ft.Text(f"Total: {money(effective_total)}", weight=ft.FontWeight.W_600),
                ft.Text(
                    f"Balance: {money(balance)}",
                    weight=ft.FontWeight.W_600,
                    color=ft.Colors.ERROR if balance > 0 else ft.Colors.GREEN_800,
                ),
                ft.Text(f"Paid: {money(paid)} | Tips: {money(tips)}", size=13),
            ], spacing=4)

            meta_col = ft.Column([
                ft.Text(f"Start: {s}", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(f"Due: {d}", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                *(
                    [ft.Text(f"Returned: {back}", size=12, color=ft.Colors.ON_SURFACE_VARIANT)]
                    if back else []
                ),
            ], spacing=2)

            return [
                ft.Row([
                    ft.OutlinedButton(
                        "Back to Rentals",
                        icon=ft.Icons.ARROW_BACK,
                        on_click=close_rental,
                    ),
                ]),
                surface_box(
                    ft.Column([
                        ft.Column([
                            ft.Text(who, weight=ft.FontWeight.BOLD, size=18),
                            ft.Text(f"{model} ({plate.upper()})", size=14, color=ft.Colors.ON_SURFACE_VARIANT),
                            status_chip,
                        ], spacing=4),
                        meta_col,
                        ft.Divider(height=1),
                        summary_col,
                        *action_controls,
                    ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
                ),
            ]

        ongoing_cards = []
        completed_cards = []
        canceled_cards = []

        for rid, model, plate, cust_id, who, s, d, total, back, paid, tips, is_canceled in rows:
            clickable_card = ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER_LEFT,
                padding=14,
                bgcolor=ft.Colors.SURFACE,
                border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                border_radius=14,
                ink=True,
                on_click=lambda e, r_id=rid: open_rental(r_id),
                content=ft.Column([
                    ft.Text(who, weight=ft.FontWeight.BOLD, size=16),
                    ft.Text(f"{model} ({plate.upper()})", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.START),
            )

            if is_canceled:
                canceled_cards.append(clickable_card)
            elif back:
                completed_cards.append(clickable_card)
            else:
                ongoing_cards.append(clickable_card)

        def section(title, cards_list, icon):
            empty_msg = ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER_LEFT,
                padding=16,
                bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                border_radius=12,
                content=ft.Text("No rentals in this category.", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
            )
            return ft.Column([
                ft.Row([
                    ft.Icon(icon, size=20, color=ft.Colors.TEAL),
                    ft.Text(title, size=18, weight=ft.FontWeight.BOLD),
                ], spacing=8),
                ft.Column(
                    cards_list or [empty_msg],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

        return [
            ft.Text("Rentals", size=20, weight=ft.FontWeight.BOLD),
            section("Ongoing Rentals", ongoing_cards, ft.Icons.KEY),
            section("Completed Rentals", completed_cards, ft.Icons.TASK_ALT),
            section("Canceled Rentals", canceled_cards, ft.Icons.BLOCK),
        ]

    # ---------- Expenses ----------
    def expenses_view():
        car = picker("Car", query(
            "SELECT id, model || ' (' || plate || ')' FROM cars WHERE archived=0 ORDER BY model"))
        when = field("Date (YYYY-MM-DD)", date.today().isoformat())
        note = field("Description (e.g. Oil change, tire replacement)")
        amount = field("Amount", numeric=True, prefix_text="₱")

        def save():
            c, w, n, a = required(car, when, note, amount)
            run_sql("""INSERT INTO expenses(car_id,spent_on,note,amount)
                    VALUES(?,?,?,?)""", c, iso(w), n, number(a))

        rows = query("""SELECT e.note, c.model, c.plate, e.spent_on, e.amount
            FROM expenses e JOIN cars c ON c.id=e.car_id
            ORDER BY e.spent_on DESC, e.id DESC""")

        total_expenses = sum(a for _, _, _, _, a in rows)

        expense_cards = [
            info_card(
                n,
                f"{m} ({p}) • {w}",
                badge(money(a), ft.Colors.ON_SURFACE, ft.Colors.SURFACE_CONTAINER_HIGHEST, ft.Icons.RECEIPT_LONG),
            )
            for n, m, p, w, a in rows
        ]

        return [
            ft.Row([
                ft.Text("Maintenance & Expenses", size=20, weight=ft.FontWeight.BOLD, expand=True),
                badge(f"Total: {money(total_expenses)}", ft.Colors.TEAL_900, ft.Colors.TEAL_100),
            ]),
            form("Add Expense Entry", [car, when, note, amount], save, "Save Expense", ft.Icons.ADD),
            ft.Text("Recorded Expenses", size=17, weight=ft.FontWeight.BOLD),
            ft.Column(
                expense_cards or [
                    ft.Container(
                        padding=18,
                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                        border_radius=12,
                        content=ft.Text("No expenses recorded yet.", color=ft.Colors.ON_SURFACE_VARIANT),
                    )
                ],
                spacing=10,
            ),
        ]

    # ---------- Reports ----------
    def reports_view():
        year = field("Year", str(date.today().year), True)
        month = picker("Period", [(0, "Whole year")] + [
            (m, date(2000, m, 1).strftime("%B")) for m in range(1, 13)])
        month.value = str(date.today().month)
        result = ft.Column(spacing=12)

        def total(table, column, prefix):
            return query(f"""SELECT COALESCE(SUM(amount),0) FROM {table}
                WHERE {column} LIKE ?""", prefix + "%")[0][0]

        def get_report_data():
            y = (year.value or "").strip()
            m = int(month.value or 0)
            if len(y) != 4 or not y.isdigit():
                toast("Enter a 4-digit year")
                return None

            period = f"{y}-{m:02d}" if m else y
            like = period + "%"
            income = total("payments", "paid_on", period)
            cost = total("expenses", "spent_on", period)
            tips = query("""SELECT COALESCE(SUM(tip),0) FROM payments
                WHERE paid_on LIKE ?""", like)[0][0]
            count = query("SELECT COUNT(*) FROM rentals WHERE start LIKE ?",
                          like)[0][0]
            unpaid = query("""SELECT COALESCE(SUM(total - COALESCE((SELECT
                SUM(amount) FROM payments WHERE rental_id=r.id),0)),0)
                FROM rentals r WHERE start LIKE ?""", like)[0][0]
            net = income - cost

            top = query("""SELECT c.model, c.plate, COUNT(*), SUM(r.total)
                FROM rentals r JOIN cars c ON c.id=r.car_id
                WHERE r.start LIKE ? GROUP BY c.id
                ORDER BY COUNT(*) DESC""", like)

            monthly = []
            if not m:
                for i in range(1, 13):
                    p = f"{y}-{i:02d}"
                    inc = total("payments", "paid_on", p)
                    exp = total("expenses", "spent_on", p)
                    monthly.append((
                        date(2000, i, 1).strftime("%B"),
                        inc,
                        exp,
                        inc - exp,
                    ))

            return {
                "year": y,
                "month": m,
                "period": period,
                "count": count,
                "income": income,
                "tips": tips,
                "cost": cost,
                "net": net,
                "unpaid": unpaid,
                "top": top,
                "monthly": monthly,
            }

        def build(e=None):
            data = get_report_data()
            if not data:
                return

            period = data["period"]
            net = data["net"]

            summary_kpi = ft.ResponsiveRow([
                ft.Container(col={"xs": 12, "sm": 6, "md": 3}, content=kpi_card(
                    "Rentals", str(data["count"]), ft.Icons.KEY, ft.Colors.TEAL
                )),
                ft.Container(col={"xs": 12, "sm": 6, "md": 3}, content=kpi_card(
                    "Income", money(data["income"]), ft.Icons.TRENDING_UP, ft.Colors.GREEN
                )),
                ft.Container(col={"xs": 12, "sm": 6, "md": 3}, content=kpi_card(
                    "Expenses", money(data["cost"]), ft.Icons.TRENDING_DOWN, ft.Colors.ERROR
                )),
                ft.Container(col={"xs": 12, "sm": 6, "md": 3}, content=kpi_card(
                    "Net Profit", money(net), ft.Icons.ACCOUNT_BALANCE_WALLET,
                    ft.Colors.GREEN if net >= 0 else ft.Colors.ERROR
                )),
            ], run_spacing=10)

            details_card = info_card(
                f"Summary for {period}",
                f"Tips Collected: {money(data['tips'])}  •  Unpaid Balance on Period Rentals: {money(data['unpaid'])}",
                badge(period, ft.Colors.TEAL_900, ft.Colors.TEAL_100, ft.Icons.CALENDAR_MONTH),
            )

            top = data["top"]
            top_section = [
                ft.Text("Vehicle Performance", size=17, weight=ft.FontWeight.BOLD),
                *(
                    [
                        info_card(
                            f"{model} ({plate})",
                            f"Billed total: {money(t)}",
                            badge(f"{n} rental(s)", ft.Colors.BLUE_900, ft.Colors.BLUE_100),
                        )
                        for model, plate, n, t in top
                    ]
                    if top else [
                        ft.Text("No rentals in this period.", size=13, color=ft.Colors.ON_SURFACE_VARIANT)
                    ]
                ),
            ]

            controls = [summary_kpi, details_card, *top_section]

            if data["monthly"]:
                rows = [
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text(m_name[:3])),
                        ft.DataCell(ft.Text(money(inc))),
                        ft.DataCell(ft.Text(money(exp))),
                        ft.DataCell(ft.Text(money(prof))),
                    ])
                    for m_name, inc, exp, prof in data["monthly"]
                ]

                table_card = surface_box(
                    ft.Column([
                        ft.Text(f"Monthly Breakdown ({data['year']})", size=16, weight=ft.FontWeight.BOLD),
                        ft.Row(
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.DataTable(
                                    column_spacing=24,
                                    columns=[
                                        ft.DataColumn(label=ft.Text(h, weight=ft.FontWeight.BOLD))
                                        for h in ("Month", "Income", "Expenses", "Profit")
                                    ],
                                    rows=rows,
                                )
                            ],
                        ),
                    ], spacing=8)
                )
                controls.append(table_card)

            result.controls = controls
            page.update()

        async def export_csv(e):
            data = get_report_data()
            if not data:
                return

            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["AP Car Rentals - Financial & Fleet Report"])
            writer.writerow(["Period", data["period"]])
            writer.writerow(["Generated On", stamp()])
            writer.writerow([])

            writer.writerow(["Summary Metric", "Value"])
            writer.writerow(["Total Rentals", data["count"]])
            writer.writerow(["Income", f"{data['income']:.2f}"])
            writer.writerow(["Tips Collected", f"{data['tips']:.2f}"])
            writer.writerow(["Expenses", f"{data['cost']:.2f}"])
            writer.writerow(["Net Profit", f"{data['net']:.2f}"])
            writer.writerow(["Unpaid Balance", f"{data['unpaid']:.2f}"])
            writer.writerow([])

            writer.writerow(["Vehicle Model", "Plate", "Rentals", "Billed Total"])
            for model, plate, n, t in data["top"]:
                writer.writerow([model, plate, n, f"{t:.2f}"])

            if data["monthly"]:
                writer.writerow([])
                writer.writerow(["Month", "Income", "Expenses", "Profit"])
                for m_name, inc, exp, prof in data["monthly"]:
                    writer.writerow([m_name, f"{inc:.2f}", f"{exp:.2f}", f"{prof:.2f}"])

            path = await ft.FilePicker().save_file(
                file_name=f"ap-car-rentals-report-{data['period']}.csv",
                src_bytes=buf.getvalue().encode("utf-8-sig"),
            )
            if path:
                toast("CSV report exported")

        async def export_pdf(e):
            data = get_report_data()
            if not data:
                return

            summary_lines = [
                f"Total Rentals: {data['count']}",
                f"Income: {money(data['income'])}",
                f"Tips Collected: {money(data['tips'])}",
                f"Expenses: {money(data['cost'])}",
                f"Net Profit: {money(data['net'])}",
                f"Unpaid Balance on Period Rentals: {money(data['unpaid'])}",
            ]

            if data["monthly"]:
                headers = ["Month", "Income", "Expenses", "Profit"]
                rows = [
                    [m_name, money(inc), money(exp), money(prof)]
                    for m_name, inc, exp, prof in data["monthly"]
                ]
            else:
                headers = ["Vehicle", "Plate", "Rentals", "Billed Total"]
                rows = [
                    [model, plate, str(n), money(t)]
                    for model, plate, n, t in data["top"]
                ] or [["No rentals recorded in this period", "-", "0", money(0)]]

            pdf_bytes = build_simple_pdf(
                title=f"{APP_NAME} - Financial & Fleet Report",
                subtitle=f"Period: {data['period']}   |   Generated: {stamp()}",
                summary_lines=summary_lines,
                table_headers=headers,
                table_rows=rows,
            )

            path = await ft.FilePicker().save_file(
                file_name=f"ap-car-rentals-report-{data['period']}.pdf",
                src_bytes=pdf_bytes,
            )
            if path:
                toast("PDF report exported")

        async def backup(e):
            with open(DB, "rb") as f:
                data = f.read()
            path = await ft.FilePicker().save_file(
                file_name=f"ap-car-rentals-{date.today()}.db", src_bytes=data
            )
            if path:
                toast("Database backup saved")

        export_box = ft.Container(
            padding=12,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=12,
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.FILE_DOWNLOAD_OUTLINED, size=18, color=ft.Colors.TEAL),
                    ft.Text("Export & Backup", size=13, weight=ft.FontWeight.W_600, expand=True),
                    badge("CSV • PDF • DB", ft.Colors.TEAL_900, ft.Colors.TEAL_50),
                ]),
                ft.Text(
                    "Download spreadsheets, printable report summaries, or a full SQLite backup for the selected period.",
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                ft.ResponsiveRow([
                    ft.Container(
                        col={"xs": 12, "sm": 6},
                        content=ft.OutlinedButton(
                            "Export CSV (.csv)",
                            icon=ft.Icons.TABLE_VIEW,
                            on_click=export_csv,
                        ),
                    ),
                    ft.Container(
                        col={"xs": 12, "sm": 6},
                        content=ft.OutlinedButton(
                            "Export PDF (.pdf)",
                            icon=ft.Icons.PICTURE_AS_PDF,
                            on_click=export_pdf,
                        ),
                    ),
                ], run_spacing=8),
                ft.OutlinedButton(
                    "Back Up Database (.db)",
                    icon=ft.Icons.BACKUP,
                    on_click=backup,
                ),
            ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )

        filter_card = surface_box(
            ft.Column([
                ft.ResponsiveRow([
                    ft.Container(col={"xs": 12, "sm": 4}, content=year),
                    ft.Container(col={"xs": 12, "sm": 8}, content=month),
                ], run_spacing=10),
                ft.Button(
                    "Show Report",
                    icon=ft.Icons.ANALYTICS,
                    on_click=build,
                    height=42,
                ),
                export_box,
            ], spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        )

        build()
        return [
            ft.Text("Financial & Fleet Reports", size=20, weight=ft.FontWeight.BOLD),
            filter_card,
            result,
        ]

    views = [
        ("Cars", "Fleet availability & booking", ft.Icons.DIRECTIONS_CAR, cars_view),
        ("Rentals", "Active, completed & canceled trips", ft.Icons.KEY, rentals_view),
        ("Expenses", "Car maintenance & operating costs", ft.Icons.BUILD, expenses_view),
        ("Reports", "Revenue, profit & database backup", ft.Icons.BAR_CHART, reports_view),
    ]

    def show(e=None):
        selected_rental_id["value"] = None
        idx = page.navigation_bar.selected_index
        title, subtitle, _, builder = views[idx]
        header_title.value = f"{APP_NAME} • {title}"
        header_subtitle.value = subtitle
        body.controls = builder()
        page.update()

    page.appbar = ft.AppBar(
        bgcolor=ft.Colors.SURFACE,
        title=ft.Column([header_title, header_subtitle], spacing=1),
        actions=[
            ft.Container(
                padding=ft.Padding.only(right=12),
                content=badge("PH / ₱", ft.Colors.TEAL_900, ft.Colors.TEAL_50, ft.Icons.VERIFIED),
            )
        ],
    )

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=show,
        destinations=[
            ft.NavigationBarDestination(icon=icon, label=label)
            for label, _, icon, _ in views
        ],
    )

    page.add(ft.SafeArea(expand=True, content=centered_body))
    show()


ft.run(main)