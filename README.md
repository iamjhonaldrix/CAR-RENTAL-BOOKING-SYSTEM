# AP Car Rentals

A local-first fleet and car rental management application built with Python and **Flet** (Material 3) using **SQLite** for offline data persistence. Designed for desktop (Windows, macOS, Linux) and Android.

[![Click Me to Download Android APK](https://img.shields.io/badge/Click_Me_to_Download-Car.Rental.apk_(v1.0.0)-2EA44F?style=for-the-badge&logo=android&logoColor=white)](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/download/v1.0.0/Car.Rental.apk)

- **Direct APK Download:** [Click here to download `Car.Rental.apk` (v1.0.0)](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/download/v1.0.0/Car.Rental.apk)
- **All Releases:** [View GitHub Releases](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases)

---

## Features

- **Fleet Management (`Cars` tab):** Track total, available, and currently rented vehicles; add new vehicles; archive/remove idle vehicles without losing historical records; and book rentals with automatic conflict detection.
- **Rental Operations & Overtime (`Rentals` tab):** View ongoing, completed, and canceled rentals; record partial/full payments and tips; edit active rental details; and automatically compute hourly overtime charges (`hourly_rate × ceil(overtime_hours)`).
- **Maintenance & Expenses (`Expenses` tab):** Log vehicle maintenance and operating expenses by date and car with running totals.
- **Financial & Fleet Reports (`Reports` tab):** Filter revenue, tips, expenses, unpaid balances, and net profit by year or month; inspect per-vehicle performance; and export reports to **CSV (`.csv`)**, **PDF (`.pdf`)**, or full **SQLite backup (`.db`)**.

---

## Android Installation

### Option 1: Install Pre-Built APK (Recommended)
1. **[Click here to download `Car.Rental.apk`](https://github.com/iamjhonaldrix/CAR-RENTAL-BOOKING-SYSTEM/releases/download/v1.0.0/Car.Rental.apk)** on your Android phone or tablet.
2. Open `Car.Rental.apk` from your **Files** or **Downloads** app.
3. If prompted, allow installation from unknown sources for your browser or file manager, then tap **Install**.
4. Open **AP Car Rentals** from your app drawer. A local SQLite database is created automatically on your device.

### Option 2: Build the Android APK Yourself
Requires **Flutter**, **Android SDK 36**, **Android Build-Tools 28.0.3**, and Windows **Developer Mode** enabled (`start ms-settings:developers`):

```bash
python -m flet.cli build apk
```

The compiled installer is generated at:
```text
build/apk/app-release.apk
```

---

## Running on Desktop

### Requirements
- **Python 3.10+**
- **Flet** (`pip install flet`)
- Uses Python's built-in `sqlite3`, `csv`, `io`, `math`, and `datetime` modules (no external database server required).

### Setup & Launch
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

1. **Cars:** Click **Add Car** to register a plate number and vehicle model. Click **Rent this car** on any available vehicle to create a booking (`1–720` hours).
2. **Rentals:** Tap any rental card to view booked duration, hourly rate, live overtime charges, and balance due. Record payments/tips, edit rental details, mark returned, or cancel.
3. **Expenses:** Expand **Add Expense Entry**, pick a car, date (`YYYY-MM-DD`), description, and amount, then click **Save Expense**.
4. **Reports:** Select a **Year** and **Period** (whole year or specific month) and click **Show Report**. Use **Export CSV (.csv)**, **Export PDF (.pdf)**, or **Back Up Database (.db)** to save files locally.

---

## Project Structure

```text
CAR-RENTAL-BOOKING-SYSTEM/
├── MAIN.PY        # Complete Flet UI, SQLite schema, overtime & PDF/CSV export logic
├── README.md      # Direct APK download, setup, build, and usage documentation
└── .gitignore     # Excludes local rental.db, build artifacts, and exported reports
```