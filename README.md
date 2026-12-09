## CSV example
Run this command in the file's terminal:
powershell
python wifi_client.py --csv sample_readings.csv
Expected output:
Line 2: Strongest Wi-Fi 1 (-45), weakest Wi-Fi 5 (-80)
Line 3: Wi-Fi 2 must be an integer. Got 'bad'.
Line 4: Strongest Wi-Fi 2 (-42), weakest Wi-Fi 5 (-81)
The sample file contains an invalid reading on line 3. The program reports the error and continues processing line 4.