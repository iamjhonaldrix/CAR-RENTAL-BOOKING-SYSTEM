# AP Car Rentals

A local-first fleet and car rental management application built with Python and **Flet** (Material 3) using **SQLite** for offline data persistence.

[![Click Me to Download Android APK](https://img.shields.io/badge/📱_Click_Me_to_Download-Android_APK_(v1.0.0)-2ea44f?style=for-the-badge&logo=android&logoColor=white)](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/latest/download/app-release.apk)
[![View All Releases](https://img.shields.io/badge/📦_All_Releases-GitHub-181717?style=for-the-badge&logo=github)](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases)

> **Direct Download:** 👉 [**Click Me to Download `app-release.apk`**](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/latest/download/app-release.apk)

---

## Features

- **Fleet Management (`Cars` tab):** Track total, available, and currently rented vehicles; add new vehicles; archive/remove idle vehicles without losing historical records; and book rentals with automatic conflict detection.
- **Rental Operations & Overtime (`Rentals` tab):** View ongoing, completed, and canceled rentals; record partial/full payments and tips; edit active rental details; and automatically compute hourly overtime charges (`hourly_rate × ceil(overtime_hours)`).
- **Maintenance & Expenses (`Expenses` tab):** Log vehicle maintenance and operating expenses by date and car with running totals.
- **Financial & Fleet Reports (`Reports` tab):** Filter revenue, tips, expenses, unpaid balances, and net profit by year or month; inspect per-vehicle performance; and export reports to **CSV (`.csv`)**, **PDF (`.pdf`)**, or full **SQLite backup (`.db`)**.

---

## Android Installation & APK Build

### Option 1: Install Pre-Built APK (Recommended)
1. Tap [**Click Me to Download `app-release.apk`**](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/latest/download/app-release.apk) on your Android phone (or visit the [Releases page](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases)).
2. Open `app-release.apk` from your phone's **Files** or **Downloads** app.
3. If prompted, tap **Settings**, enable **Allow from this source** for your browser or file manager, go back, and tap **Install**.
4. Launch **AP Car Rentals** from your home screen or app drawer.

### Option 2: Build the Android APK From Source
Requires **Python 3.10+**, **Flet**, **Flutter**, **Android SDK 36**, **Android Build-Tools 28.0.3**, and Windows **Developer Mode** enabled (`start ms-settings:developers`):

```bash
python -m flet.cli build apk
```

The compiled Android installer is generated at:
```text
build/apk/app-release.apk
```

---

## Running on Desktop (Windows / macOS / Linux)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM.git
   cd CAR-RENTAL-BOOKING-SYSTEM
   ```

2. **Install Flet:**
   ```bash
   pip install flet
   ```

3. **Run the application:**
   ```bash
   python MAIN.PY
   ```
   A local SQLite database (`rental.db`) is automatically created on first launch.

---

## Usage Guide

### 1. Cars (Fleet & Booking)
- **Add a Vehicle:** Click **Add Car**, enter the plate number and car model, and save.
- **Book a Rental:** Click **Rent this car** on any available vehicle, enter the customer's name, contact number, pickup date/time, duration (`1`–`720` hours), hourly rate, and initial payment, then confirm.
- **Remove/Archive a Vehicle:** Click the delete/archive button on an unrented vehicle to hide it from active booking lists while preserving past rental and expense history.

### 2. Rentals (Tracking, Payments & Overtime)
- **Filter Rentals:** Switch between **Ongoing**, **Completed**, and **Canceled** views.
- **Inspect Details & Overtime:** Tap any rental card to see booked hours, expected return time, hourly rate, automatic overtime calculation (charged per started hour past due), amount paid, tips, and remaining balance.
- **Update & Complete:** Record additional payments or tips, edit customer/rental details anytime, mark the vehicle as returned, or cancel the booking.

### 3. Expenses (Maintenance & Operating Costs)
- Expand **Add Expense Entry**, select the vehicle, enter the date (`YYYY-MM-DD`), description, and cost, and click **Save Expense**.
- View chronological expense entries and the cumulative expense total below the form.

### 4. Reports & Exports
- Select a **Year** and **Period** (whole year or a specific month) and click **Show Report** to view gross rental revenue, tips, total expenses, unpaid balances, net profit, and per-vehicle breakdowns.
- **Export CSV (`.csv`):** Save a spreadsheet-ready report of rentals and expenses.
- **Export PDF (`.pdf`):** Generate a formatted multi-section financial and fleet summary report.
- **Back Up Database (`.db`):** Save a full copy of your SQLite database file for safekeeping.

---

## Data Storage

- **Android:** Stored inside the app's private storage directory (`FLET_APP_STORAGE_DATA/rental.db`), keeping your device records persistent across restarts.
- **Desktop:** Stored locally as `rental.db` in the project folder (ignored by Git via `.gitignore`).

---

## Project Structure

```text
CAR-RENTAL-BOOKING-SYSTEM/
├── MAIN.PY        # Complete Flet UI, SQLite schema, overtime & PDF/CSV export logic
├── README.md      # Android installation, desktop setup, and usage documentation
└── .gitignore     # Excludes local rental.db, build artifacts, and exported reports
```