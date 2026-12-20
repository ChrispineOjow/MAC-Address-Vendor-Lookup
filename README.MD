# MAC Address Vendor Lookup

This script reads a Wi-Fi scan CSV file and displays each detected access
point's BSSID (MAC address), network name (SSID), and the company associated
with that MAC address when the information is available.

## Input file

The script expects an Airodump-ng CSV file named `wifi_scan-01.csv` in the
directory where you run it. The file should contain the access point data
exported by your scan. Hidden network names are shown as `<Hidden SSID>`.

## Run

Use Python 3:

```bash
python3 parser.py "filename.csv"
```

The script prints the results in the terminal. It needs an internet connection
to query the public [macvendors.com](https://macvendors.com/) service for
vendor information. Locally administered or randomized MAC addresses are
identified as such instead of being looked up. If a vendor cannot be found or
the lookup fails, the script displays `Unknown / Not Found in Public Registry`.

## Notes

- If `wifi_scan-01.csv` is missing, the script prints an error.
- The CSV's access point section is used; station/client rows are not currently
  processed.
- Vendor lookup results depend on the public registry and network availability.
