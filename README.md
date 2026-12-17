# AP Car Rentals

A cross-platform desktop and Android fleet, rental, expense, and financial reporting application built with Python and [Flet](https://flet.dev/) using local SQLite storage (`rental.db`).

## Features

* **Fleet Management (`Cars` tab):** Add vehicles, monitor real-time availability, start new rentals, and archive retired vehicles without losing past financial or trip history.
* **Rental Ledger (`Rentals` tab):** View ongoing, completed, and canceled rentals as full-width clickable cards showing customer name and vehicle; tap any card to open full trip details, record partial/full payments and tips, edit renting details with confirmation, calculate automatic hourly overtime fees, and mark vehicles returned.
* **Expense Tracking (`Expenses` tab):** Log maintenance, repairs, fuel, and operating expenses per active vehicle.
* **Financial & Fleet Reports (`Reports` tab):** Filter revenue, tips, expenses, unpaid balances, net profit, and vehicle performance by year or month, and export reports to **CSV (`.csv`)**, **PDF (`.pdf`)**, or a full **SQLite (`.db`)** backup.

---

## Requirements & Installation

1. **Python 3.9+** installed on your system.
2. Install Flet:
   ```bash
   pip install flet
   ```

---

## Running on Desktop

Run the application from your project root folder:

```bash
python MAIN.PY
```

*(Or run via Flet CLI: `python -m flet.cli run MAIN.PY`)*

---

## Building & Installing on Android (`.apk`)

### Prerequisites (Windows)
* Enable **Developer Mode** in Windows (`start ms-settings:developers`).
* Install **Android SDK 36** and **Android SDK Build-Tools 28.0.3** via Android Studio's SDK Manager, and accept licenses with `flutter doctor --android-licenses`.

### Build the APK
From the project root directory, run:

```bash
python -m flet.cli build apk
```

Once complete, the compiled Android installer is generated at:

```text
build\apk\app-release.apk
```

### Install on Your Android Device
1. Copy `build\apk\app-release.apk` to your phone's **Downloads** folder (via USB cable, Google Drive, or messaging app).
2. Open the **Files** / **Downloads** app on your Android phone and tap `app-release.apk`.
3. If prompted, tap **Settings** and enable **Allow from this source**, then return and tap **Install**.

---

## Data Storage Location

* **Desktop:** Stored locally as `rental.db` in the project directory.
* **Android:** Stored inside the app's private storage directory (`FLET_APP_STORAGE_DATA/rental.db`), keeping device data isolated and persistent across app restarts.
* Schema updates (`tip`, `canceled`, and `archived` columns) migrate automatically on startup.

---

## Usage Guide

### 1. Cars Tab (Fleet Overview)
* **Add a Car:** Click **Add Car**, enter the **Plate number** and **Car model**, and click **Add Car**. *(Re-adding a previously removed plate number automatically restores that vehicle record.)*
* **Rent a Car:** On any **Available** vehicle card, click **Rent this car**, enter the **Customer name**, **Total hours** (`1`–`720`), and **Rental price** (`₱`), then click **Confirm Rental**.
* **Remove a Car:** Click **Remove car** on an available vehicle to archive it from the active fleet list while keeping all past rentals and expenses intact in **Rentals** and **Reports**. *(Vehicles with an ongoing rental cannot be removed until returned or canceled.)*

### 2. Rentals Tab (Trip Ledger & Overtime)
* **View Booking Details:** Rentals are grouped under **Ongoing Rentals**, **Completed Rentals**, and **Canceled Rentals** as clickable cards showing the customer's name and car. Tap a card to open the full rental details screen, or click **Back to Rentals** to return to the list.
* **Automatic Overtime Calculation:**
  * Hourly rate is derived from the booked duration:
    $$\text{Hourly Fee} = \frac{\text{Rental Price}}{\text{Booked Hours}}$$
  * Any time past the due timestamp is rounded up to whole hours and billed as:
    $$\text{Overtime Charge} = \text{Hourly Fee} \times \text{Overtime Hours}$$
* **Record Payments & Tips:** Enter a **Payment amount** (up to the remaining balance) and/or **Tip**, then click **Save**.
* **Edit Renting Details:** Click **Edit Renting Details** on an ongoing rental to update the **Customer name**, **Total hours** (any whole number $\ge 1$, recalculating the due timestamp from the start time), and **Rental price**. Check the confirmation box and click **Confirm & Save**.
* **Complete or Cancel:**
  * Click **Mark Returned** to complete an active rental and lock any accrued overtime charge into the final total.
  * Click **Cancel Rental** to cancel a booking and release the car back to **Available**.

### 3. Expenses Tab (Maintenance & Operating Costs)
* Expand **Add Expense Entry**, select an active **Car**, confirm the **Date (`YYYY-MM-DD`)**, enter a **Description** (e.g., *Oil change*, *Tire replacement*) and **Amount (`₱`)**, and click **Save Expense**.

### 4. Reports Tab (Analytics, Exports & Backup)
* **Filter Period:** Enter a 4-digit **Year** and select either a specific **Month** or **Whole year**, then click **Show Report**.
* **Export & Backup:**
  * **Export CSV (`.csv`):** Saves a UTF-8 spreadsheet containing summary metrics, vehicle performance, and monthly breakdowns (when viewing a whole year).
  * **Export PDF (`.pdf`):** Generates a styled, printable single-page summary report for the selected period.
  * **Back Up Database (`.db`):** Saves a full copy of `rental.db` for safekeeping.