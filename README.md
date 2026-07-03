# Duplicate File Sweeper 🚀

**Brought to you by [dylip.com](https://dylip.com)**  
*Discover more VIP Premium Projects such as the Dylip Automation Suite and Dylip Video Editor Pro coming soon to our community!*

---

Duplicate File Sweeper is a blazing fast, native-feeling application for macOS (and Windows) that finds and safely cleans up duplicate files. 

## Features
- **Smart Filtering**: Match files by minimum name length and/or size tolerance (Bytes, KB, MB).
- **Strict Content Match**: Enable deep hash checking (SHA-256) to guarantee files are exactly identical bit-for-bit before deletion.
- **Safe Delete**: Doesn't permanently delete your files immediately. Moves them to your system's Trash/Recycle Bin using `send2trash`.
- **Auto Delete Mode**: Scan and instantly clean up your drive with a single click, always keeping one original file safe per group.

## Installation & Downloads

You do not need to install Python to run this!
Go to the **[Releases](../../releases)** page of this repository to download the standalone executable for your operating system.
- **Windows**: Download `DuplicateFileSweeper-Windows.zip`, extract, and run the `.exe`.
- **macOS**: Download `DuplicateFileSweeper-macOS.zip`, extract, and run the `.app`. 

### Running from source
If you prefer running from source:
1. Clone the repository.
2. `python -m venv .venv`
3. `source .venv/bin/activate` (macOS/Linux) or `.venv\Scripts\activate` (Windows)
4. `pip install -r requirements.txt`
5. `python main.py`

## Usage
1. Open the application.
2. Adjust your filter settings (Name Match, Size Match, Hash Check).
3. Click **Select Folder** to choose the directory you want to clean.
4. Click **Scan** to review the files, or **Scan & Auto Delete** to clean instantly!

## License & Attribution
This project is released under the MIT License.
**Attribution Requirement**: Any modification, fork, or redistribution of this software MUST include a clear, clickable link back to this original GitHub repository and explicitly credit **dylip.com**. See the `LICENSE` file for details.
