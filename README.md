## CSV example
Run this command in the file's terminal:
powershell
python wifi_client.py --csv sample_readings.csv
Expected output:
Line 2: Strongest Wi-Fi 1 (-45), weakest Wi-Fi 5 (-80)
Line 3: Wi-Fi 2 must be an integer. Got 'bad'.
Line 4: Strongest Wi-Fi 2 (-42), weakest Wi-Fi 5 (-81)
The sample file contains an invalid reading on line 3. The program reports the error and continues processing line 4.
## Setup and tests
Use Python 3.13. No extra Python packages are needed.
Clone the repository and open the project folder:
powershell
git clone https://github.com/chagamjaswanthreddy2077-dot/wifi-zone-explorer.git
cd wifi-zone-explorer
Run the CSV example and the automated tests:
powershell
python wifi_client.py --csv sample_readings.csv
python -m unittest discover -s tests -v
The CSV example should print seven summary lines. The test command should report `Ran 9 tests` and `OK`.