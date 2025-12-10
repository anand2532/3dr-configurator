#!/usr/bin/env python3
"""
3DR Radio Configurator for Laptop
Configures 3DR radio when connected via USB to UART converter
"""

import time
import serial
import sys

def get_serial_port():
    """Get serial port from user or use default"""
    if len(sys.argv) > 1:
        port = sys.argv[1]
    else:
        # Common port names on different OS
        import platform
        system = platform.system()
        if system == 'Linux':
            port = '/dev/ttyUSB0'
        elif system == 'Darwin':  # macOS
            port = '/dev/cu.usbserial-*'
        elif system == 'Windows':
            port = 'COM3'
        else:
            port = '/dev/ttyUSB0'
        
        print(f"No port specified. Using default: {port}")
        print("Usage: python3 3dr-configurator-laptop.py [PORT]")
        print("Example: python3 3dr-configurator-laptop.py /dev/ttyUSB0")
        print("\nAttempting to connect...")
    
    return port

def enter_config_mode(ser):
    """Enter configuration mode by sending +++"""
    print("Clearing serial buffer...")
    ser.reset_input_buffer()
    ser.reset_output_buffer()

    print("Waiting before sending +++...")
    time.sleep(1.2)  # guard time before sending +++

    ser.write(b"+++")
    time.sleep(1.2)  # guard time after sending +++

    response = ser.read(ser.in_waiting)
    if response and b'OK' in response:
        print("Entered CONFIG mode!\n")
    else:
        print("Failed to enter CONFIG mode.")
        print(f"Response received: {response}")
        return False
    return True

def send_command(ser, cmd):
    """Send AT command and read response"""
    ser.write(cmd + b'\r\n')
    time.sleep(0.5)
    response = ser.read(ser.in_waiting)
    return response

def parse_ati5_response(raw_response):
    """Parse and display ATI5 response"""
    if not raw_response:
        print("No response received.")
        return

    print("Parsed ATI5 Response:")
    try:
        lines = raw_response.decode('utf-8', errors='ignore').splitlines()
        for line in lines:
            if '=' in line:
                parts = line.split('=', 1)
                if len(parts) == 2:
                    key, value = parts
                    print(f"  {key.strip()} = {value.strip()}")
                else:
                    print(f"  {line.strip()}")
            else:
                print(f"  {line.strip()}")
    except Exception as e:
        print(f"Error parsing response: {e}")
        print(f"Raw response: {raw_response}")

def main():
    port = get_serial_port()
    
    try:
        # Open serial connection
        print(f"Connecting to {port} at 57600 baud...")
        ser = serial.Serial(
            port=port,
            baudrate=57600,
            timeout=1.0,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE
        )
        
        print("Serial port opened successfully!\n")
        
        # Enter config mode
        if enter_config_mode(ser):
            # Read current configuration
            print("Reading current configuration (ATI5)...")
            raw = send_command(ser, b'ATI5')
            parse_ati5_response(raw)
            print()

            # Configure radio settings
            print("Configuring radio settings...")
            
            # Set NETID to 5
            print("Setting NETID to 5 (ATS3=5)...")
            response = send_command(ser, b'ATS3=5')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            # Set ECC = 0
            print("Setting ECC to 0 (ATS5=0)...")
            response = send_command(ser, b'ATS5=0')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            # Turn off mavlink
            print("Turning off MAVLINK (ATS6=0)...")
            response = send_command(ser, b'ATS6=0')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            # Set OPPRESEND = 0
            print("Setting OPPRESEND to 0 (ATS7=0)...")
            response = send_command(ser, b'ATS7=0')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            # Using max channels = 10
            print("Setting max channels to 10 (ATS10=10)...")
            response = send_command(ser, b'ATS10=10')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            # Set RTSCTS
            print("Setting RTSCTS to 0 (ATS14=0)...")
            response = send_command(ser, b'ATS14=0')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")

            print("\nReading updated configuration (ATI5)...")
            raw = send_command(ser, b'ATI5')
            parse_ati5_response(raw)
            print()

            # Write to EEPROM and reboot
            print("Writing configuration to EEPROM (AT&W)...")
            response = send_command(ser, b'AT&W')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")
            
            print("Rebooting radio (ATZ)...")
            response = send_command(ser, b'ATZ')
            print(f"Response: {response.decode('utf-8', errors='ignore')}")
            
            print("\nConfiguration complete!")
        
        ser.close()
        
    except serial.SerialException as e:
        print(f"Serial port error: {e}")
        print("\nTroubleshooting:")
        print("1. Check if the USB to UART converter is connected")
        print("2. Verify the port name (use 'ls /dev/tty*' on Linux/Mac or Device Manager on Windows)")
        print("3. Make sure no other program is using the serial port")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        if 'ser' in locals():
            ser.close()
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}")
        if 'ser' in locals():
            ser.close()
        sys.exit(1)

if __name__ == "__main__":
    main()

