import serial
import pandas as pd
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = rf"H:\ACADEMICS\RESEARCH\sensor\fsr_data_{timestamp}.csv"
# ---- CONFIG ----
port = 'COM6'      # Windows example
# port = '/dev/ttyACM0'  # Linux example
baud = 9600

ser = serial.Serial(port, baud, timeout=1)

data = []

print("Recording... Press Ctrl+C to stop.\n")

try:
    while True:
        line = ser.readline().decode().strip()
        
        if line:
            try:
                adc_value = int(line)
                voltage = adc_value * (5.0 / 1023.0)
                
                real_time = datetime.now()

                print(real_time, adc_value, voltage)

                data.append([
                    real_time,
                    adc_value,
                    voltage
                ])

            except ValueError:
                pass

except KeyboardInterrupt:
    print("\nStopping and saving file...")

    df = pd.DataFrame(data, columns=[
        "Real_Time",
        "ADC_Value",
        "Voltage"
    ])
    # filename = r"H:\ACADEMICS\RESEARCH/fsr_data.csv"
    df.to_csv(filename, index=False)

    print("Saved as:", filename)