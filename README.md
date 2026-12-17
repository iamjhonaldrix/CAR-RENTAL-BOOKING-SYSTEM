# AP Car Rentals

A desktop and mobile fleet, rental, expense, and financial reporting application built with Python and [Flet](https://flet.dev/) using local SQLite storage (`rental.db`).

---

## Features

- **Fleet Management (`Cars` tab):** Add vehicles, monitor real-time availability, start new rentals, and archive retired vehicles without losing past financial or trip history.
- **Rental Ledger (`Rentals` tab):** View ongoing, completed, and canceled rentals as clean clickable cards; inspect full trip details, record partial/full payments and tips, edit renting details with confirmation, calculate automatic hourly overtime fees, and mark vehicles returned.
- **Expense Tracking (`Expenses` tab):** Log maintenance, repairs, fuel, and operating expenses per vehicle.
- **Financial & Fleet Reports (`Reports` tab):** Filter revenue, tips, expenses, unpaid balances, net profit, and vehicle performance by year or month, and export reports to **CSV**, **PDF**, or a full **SQLite (`.db`)** backup.

---

## Requirements & Installation

1. **Python 3.9+** installed on your system.
2. Install Flet:
   ```bash
   pip install flet
   ```

---

## Running the Application

Run the main script from your project folder:

```bash
python MAIN.PY
```

*(Or use `flet run MAIN.PY` if running with the Flet CLI.)*

### Data Storage Location
- By default, the SQLite database is saved as `rental.db` in the current working directory (or inside `FLET_APP_STORAGE_DATA` when packaged as a mobile/desktop app).
- Schema migrations (`tip`, `canceled`, and `archived` columns) run automatically on startup.

---

## Usage Guide

### 1. Cars Tab (Fleet Overview)
- **Add a Car:** Click **Add Car**, enter the **Plate number** and **Car model**, and click **Add Car**. *(If a previously removed plate number is re-added, its record is restored automatically.)*
- **Rent a Car:** On any **Available** vehicle card, click **Rent this car**, fill in the **Customer name**, **Total hours** (`1`–`720`), and **Rental price** (`₱`), then click **Confirm Rental**.
- **Remove a Car:** Click **Remove car** on an available vehicle to archive it from the active fleet list while keeping all past rentals and expenses intact in **Rentals** and **Reports**. *(Vehicles with an ongoing rental cannot be removed until returned or canceled.)*

### 2. Rentals Tab (Trip Ledger & Overtime)
- **View Booking Details:** Rentals are grouped under **Ongoing Rentals**, **Completed Rentals**, and **Canceled Rentals**. Click any customer/vehicle card to open the full rental view.
- **Automatic Overtime Calculation:**
  - Hourly rate is computed from the booked duration:
    $$\text{Hourly Fee} = \frac{\text{Rental Price}}{\text{Booked Hours}}$$
  - Any time past the due timestamp is rounded up to whole hours and billed as:
    $$\text{Overtime Charge} = \text{Hourly Fee} \times \text{Overtime Hours}$$
- **Record Payments & Tips:** Enter a **Payment amount** (up to the remaining balance) and/or **Tip**, then click **Save**.
- **Edit Renting Details:** Click **Edit Renting Details** on an ongoing rental to update the **Customer name**, **Total hours** (which recalculates the due date/time from the start time), and **Rental price**. Check the confirmation box and click **Confirm & Save**.
- **Complete or Cancel:**
  - Click **Mark Returned** to close an active rental and lock any accrued overtime charge into the final total.
  - Click **Cancel Rental** to cancel a booking and release the car back to **Available**.

### 3. Expenses Tab (Maintenance & Operating Costs)
- Expand **Add Expense Entry**, select an active **Car**, confirm the **Date (`YYYY-MM-DD`)**, enter a **Description** (e.g., *Oil change*, *Tire replacement*) and **Amount (`₱`)**, and click **Save Expense**.

### 4. Reports Tab (Analytics, Exports & Backup)
- **Filter Period:** Enter a 4-digit **Year** and select either a specific **Month** or **Whole year**, then click **Show Report**.
- **Export & Backup:**
  - **Export CSV (`.csv`):** Downloads a UTF-8 spreadsheet containing summary metrics, vehicle performance, and monthly breakdowns (when viewing a whole year).
  - **Export PDF (`.pdf`):** Generates a clean printable summary report for the selected period.
  - **Back Up Database (`.db`):** Saves a full copy of `rental.db` for safekeeping.