# 🎬 Cinema Management System

**A modern desktop cinema management system** with dual-role interface (Admin/User), web‑inspired UI, interactive seat selection, PDF ticket generation, and SQLite database.

![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-green.svg)
![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)

---

## 📌 Table of Contents
- [Features](#-features)
- [Technologies](#-technologies)
- [Installation & Setup](#-installation--setup)
- [Usage](#-usage)
  - [Login](#-login)
  - [Admin Role](#-admin-role)
  - [User Role](#-user-role)
- [Database Structure](#-database-structure)
- [Screenshots](#-screenshots)
- [License](#-license)

---

## 🚀 Features

### 👑 Administrator
- **User Management** – view all registered users, block/unblock any user (except self).
- **Theaters & Screens** – approve or reject new theater requests, add screens with custom rows and columns (seat layout).
- **Movies** – add new movies with title, genre, duration, rating, and description.
- **Showtimes** – assign movies to specific screens with date/time and ticket price.
- **Statistics** – view total bookings and total revenue.

### 🧑‍💻 User
- **Movie Catalog** – browse movies, view detailed information (duration, rating, description).
- **Favorites** – save favorite movies for quick access.
- **Seat Booking** – interactive seat map (grid of buttons) showing available (green), booked (red), and selected (yellow) seats.
- **My Tickets** – view all past and future bookings, download tickets as PDF files.
- **Theaters** – browse approved theaters and their screen configurations.

---

## 🛠 Technologies

- **Python 3.9+** – core programming language
- **PyQt5** – graphical user interface (GUI)
- **SQLite3** – embedded database (no separate server required)
- **ReportLab** – PDF ticket generation

---

## 📦 Installation & Setup

### 1. Clone or download the project
```bash
git clone https://github.com/yourusername/cinema-management-system.git
cd cinema-management-system