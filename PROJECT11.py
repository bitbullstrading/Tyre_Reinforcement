import serial
from serial.tools import list_ports
import pandas as pd
from datetime import datetime
import os
import time
from pathlib import Path

# ---- CONFIG ----
port = 'COM6'
# port = '/dev/cu.usbmodem11101'
baud = 9600
AREA = 0.0016

RECORD_DURATION = 60      # seconds to record per weight
SAMPLE_INTERVAL = 10.0     # seconds between each sample


def resolve_serial_port(configured_port=None):
    """
    Resolve a usable serial port using the configured value first, then OS defaults.
    """
    available_ports = [p.device for p in list_ports.comports()]

    if not available_ports:
        raise RuntimeError("No serial ports detected. Connect device and try again.")

    if configured_port and configured_port in available_ports:
        return configured_port

    if os.name == "nt":
        com_ports = [p for p in available_ports if p.upper().startswith("COM")]
        if com_ports:
            return com_ports[0]
    else:
        cu_ports = [p for p in available_ports if p.startswith("/dev/cu.")]
        tty_ports = [p for p in available_ports if p.startswith("/dev/tty.")]
        if cu_ports:
            return cu_ports[0]
        if tty_ports:
            return tty_ports[0]

    return available_ports[0]

# ---- SETUP ----
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
# script_dir = Path(__file__).resolve().parent
# folder = script_dir / "outputs"
# try:
#     folder.mkdir(parents=True, exist_ok=True)
# except OSError:
#     folder = Path.home() / "Tyre_Reinforcement_outputs"
#     folder.mkdir(parents=True, exist_ok=True)
# filename = folder / f"fsr_data_{timestamp}.csv"
filename = rf"H:\ACADEMICS\RESEARCH\sensor\fsr_data_{timestamp}.csv"

# resolved_port = resolve_serial_port(port)
print(f"Using serial port: {port}")
ser = serial.Serial(port, baud, timeout=1)
all_data = []

def compute_force(voltage, Vcc=5.0, R0_kohm=10.0):
    """
    R0_kohm: your fixed resistor value in kΩ — adjust to match your circuit.
    Returns force in grams using datasheet power law R = 271 * F^(-0.69)
    """
    if voltage <= 0.01 or voltage >= Vcc:
        return 0.0

    Rs_kohm = R0_kohm * (Vcc - voltage) / voltage   # FSR resistance

    # Invert R = 271 * F^(-0.69)  →  F = (271 / R)^(1/0.69)
    force_g = (271.0 / Rs_kohm) ** (1.0 / 0.69)

    return force_g

def read_sensor(ser, n_avg=5):
    """
    Read one valid ADC line from serial. Returns parsed values or None.
    """

    ser.reset_input_buffer()      # discard everything accumulated during sleep
    readings = []
    while len(readings) < n_avg:
        line = ser.readline().decode(errors='ignore').strip()
        if not line:
            continue
        try:
            readings.append(int(line))
        except ValueError:
            continue

    adc_value = int(line)
    voltage = adc_value * (5.0 / 1023.0)
    force_g = compute_force(voltage)
    force_N = force_g * 9.81 / 1000
    pressure_pa = force_N / AREA
    return adc_value, voltage, force_N, pressure_pa
   

def record_for_duration(ser, weight_label, duration, interval):
    """
    Record sensor data for `duration` seconds, sampling every `interval` seconds.
    """
    session_data = []
    ser.reset_input_buffer() 
    end_time = time.time() + duration
    print(f"\n  Recording {duration}s for weight = {weight_label}kg ...")

    while time.time() < end_time:
        sample_start = time.time()

        result = read_sensor(ser)
        if result:
            adc, voltage, force_N, pressure_pa = result
            real_time = datetime.now()

            session_data.append([
                real_time,
                adc,
                voltage,
                weight_label,
                force_N,  
                pressure_pa
            ])

            remaining = end_time - time.time()
            print(f"  [{remaining:5.1f}s left]  ADC={adc}  V={voltage:.3f}  "
                  f"Force={force_N:.4f}N  Pressure={pressure_pa:.4f}Pa")

        # Sleep for the rest of the interval
        elapsed = time.time() - sample_start
        sleep_time = interval - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)

    print(f"  Done. Captured {len(session_data)} sample(s).")
    return session_data

# ---- MAIN LOOP ----
print("===  Calibration Recorder ===")
print(f"  Duration per weight : {RECORD_DURATION}s")
print(f"  Sample interval     : {SAMPLE_INTERVAL}s")
print("Press Ctrl+C at any prompt to stop and save.\n")

try:
    session_num = 1
    while True:
        print(f"--- Session {session_num} ---")
        weight_input = input("Enter the next weight (kg), or press Enter to finish: ").strip()

        if weight_input == "":
            print("No weight entered. Finishing up.")
            break

        try:
            weight_label = float(weight_input)
        except ValueError:
            print("  Invalid input, skipping.")
            continue

        session_data = record_for_duration(ser, weight_label, RECORD_DURATION, SAMPLE_INTERVAL)
        all_data.extend(session_data)
        session_num += 1

except KeyboardInterrupt:
    print("\nInterrupted by user.")

finally:
    ser.close()

    if all_data:
        df = pd.DataFrame(all_data, columns=[
            "Real_Time",
            "ADC_Value",
            "Voltage",
            "Weight_g",
            "Force_N",
            "Pressure_Pa"
        ])
        df.to_csv(filename, index=False)
        print(f"\nSaved {len(all_data)} total samples to: {filename}")
    else:
        print("No data recorded. File not saved.")