import csv
import urllib.request
import argparse
from pathlib import Path

def lookup_vendor(mac):
    # Clean and extract the OUI 
    clean_mac = mac.strip().upper()
    if len(clean_mac) < 8:
        return "Invalid MAC"
    
    # Check if it's a locally administered / randomized MAC 
    first_byte = int(clean_mac[:2], 16)
    if (first_byte & 2):
        return "Randomized / Local Device MAC"

    url = f"https://api.macvendors.com/{clean_mac}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'PythonOUIlookup'})
        with urllib.request.urlopen(req, timeout=3) as response:
            return response.read().decode('utf-8')
    except Exception:
        return "Unknown / Not Found in Public Registry"

def parse_airodump_full(filename):
    print(f"[*] Parsing {filename} for networks, SSIDs, and vendors...\n")
    networks = {} # BSSID -> {"ssid": ..., "station_count": ...}
    
    try:
        with open(filename, mode='r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            section = "APs"
            for row in reader:
                if not row:
                    continue
                line = row[0].strip()
                if "Station MAC" in line:
                    section = "Stations"
                    continue
                
                if section == "APs" and len(row) >= 14:
                    bssid = row[0].strip()
                    if bssid != "BSSID" and count_col_colons(bssid) == 5:
                        ssid = row[13].strip()
                        networks[bssid] = {"ssid": ssid if ssid else "<Hidden SSID>"}
                
                elif section == "Stations" and len(row) >= 6:
                    # Stations map back to AP BSSIDs in column 5
                    station_mac = row[0].strip()
                    ap_bssid = row[5].strip() if len(row) > 5 else ""
                    # If it's probing or associated, we can track it or list clients
                    pass

    except FileNotFoundError:
        print(f"[!] Error: File '{filename}' not found.")
        return

    print(f"{'BSSID (MAC Address)':<20} | {'SSID (Network Name)':<22} | {'Manufacturer / Vendor'}")
    print("-" * 75)
    
    for bssid, info in sorted(networks.items()):
        vendor = lookup_vendor(bssid)
        ssid = info["ssid"]
        print(f"{bssid:<20} | {ssid:<22} | {vendor}")

def count_col_colons(s):
    return s.count(':')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Parse an airodump-ng CSV export and resolve MAC vendor OUIs."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        default="wifi_scan-01.csv",
        help="Path to the Wi-Fi scan CSV file (default: wifi_scan-01.csv)",
    )
    args = parser.parse_args()

    target = Path(args.csv_file).expanduser()
    parse_airodump_full(target)