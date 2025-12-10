# 3DR Radio Configurator

This repository contains Python scripts for configuring 3DR radios in two different environments:

1. **OpenMV RT1062** - For configuring radios when connected to OpenMV board
2. **Laptop** - For configuring radios when connected via USB to UART converter

## Important: Configuration Requirements

**For Configuring 3DR Radio:**

- **USB Connection**: Communication can be achieved via USB, but **configuration cannot be achieved** through USB connection alone.
- **To Configure the Module**: You must connect the UART port of the 3DR radio to a USB to TTL converter and plug it into your system.

### Connection Diagram

```
3DR Radio (UART PORT) → USB-TTL Converter → USB Port of Your System
```

The configuration requires direct UART access, which is why a USB to TTL converter is necessary for laptop-based configuration.

## Files

- `3dr-configurator-laptop.py` - Script for laptop (Python 3 with pyserial)
- `openmv-reference/3dr-configurator.py` - Script for OpenMV RT1062 (MicroPython) - for reference

## Laptop Setup

### Prerequisites

1. **Python 3** (3.6 or higher)
2. **pyserial** library
3. **USB to UART converter** connected to your 3DR radio

### Installation

1. Install pyserial:
   ```bash
   pip3 install pyserial
   ```
   
   Or using pip:
   ```bash
   pip install pyserial
   ```

### Finding the Serial Port

#### Linux
```bash
# List all serial ports
ls /dev/ttyUSB* /dev/ttyACM*

# Or use dmesg to see recently connected devices
dmesg | grep tty
```

Common ports: `/dev/ttyUSB0`, `/dev/ttyUSB1`, `/dev/ttyACM0`

#### macOS
```bash
# List serial ports
ls /dev/cu.*

# Common ports: /dev/cu.usbserial-*, /dev/cu.usbmodem*
```

#### Windows
- Open Device Manager
- Look under "Ports (COM & LPT)"
- Common ports: `COM3`, `COM4`, `COM5`, etc.

### Usage

#### Basic Usage (with default port)
```bash
python3 3dr-configurator-laptop.py
```

#### Specify Port Explicitly
```bash
# Linux/Mac
python3 3dr-configurator-laptop.py /dev/ttyUSB0

# Windows
python3 3dr-configurator-laptop.py COM3
```

### What the Script Does

The script configures the 3DR radio with the following settings:

1. **NETID**: Set to 5 (`ATS3=5`)
2. **ECC**: Set to 0 (`ATS5=0`)
3. **MAVLINK**: Turned off (`ATS6=0`)
4. **OPPRESEND**: Set to 0 (`ATS7=0`)
5. **Max Channels**: Set to 10 (`ATS10=10`)
6. **RTSCTS**: Set to 0 (`ATS14=0`)

The script will:
- Enter configuration mode by sending `+++`
- Read current configuration (ATI5)
- Apply all settings
- Read updated configuration to verify
- Write settings to EEPROM (`AT&W`)
- Reboot the radio (`ATZ`)

### Troubleshooting

1. **Permission Denied (Linux)**
   ```bash
   # Add your user to the dialout group
   sudo usermod -a -G dialout $USER
   # Log out and log back in, or run:
   newgrp dialout
   ```

2. **Port Not Found**
   - Verify the USB to UART converter is connected
   - Check device manager (Windows) or `ls /dev/tty*` (Linux/Mac)
   - Try different port names

3. **Failed to Enter CONFIG Mode**
   - Ensure the radio is powered on
   - Check baud rate (should be 57600)
   - Try disconnecting and reconnecting the USB cable
   - Make sure no other program is using the serial port

4. **No Response from Radio**
   - Verify wiring connections
   - Check if the radio is powered
   - Try a different USB to UART converter
   - Verify baud rate settings

## OpenMV Setup

For OpenMV usage, the reference code is available in the `openmv-reference/` directory. Copy `openmv-reference/3dr-configurator.py` to your OpenMV board and run it using the OpenMV IDE.

## Notes

- The script uses a baud rate of **57600** which is standard for 3DR radios
- Guard times of 1.2 seconds are used before and after sending `+++` to enter config mode
- All settings are written to EEPROM and the radio reboots automatically after configuration

## 3DR Radio Configuration Parameters (ArduPilot Wiki Reference)

These parameters are defined in the ArduPilot SiK/3DR radio documentation and are useful when inspecting or tuning radios. Values are set via AT commands (e.g., `ATS3=5`), and the laptop script already applies the common defaults listed earlier.

- **FORMAT**: Firmware format version (read-only identifier)
- **SERIAL_SPEED**: Serial baud rate between host and radio
- **AIR_SPEED**: Over-the-air data rate
- **NETID**: Network ID separating different radio pairs
- **TXPOWER**: RF transmit power level
- **ECC**: Enable/disable forward error correction
- **MAVLINK**: Enable/disable MAVLink framing
- **OPPRESEND**: Opportunistic resend toggle
- **MIN_FREQ / MAX_FREQ**: Frequency hop range limits
- **NUM_CHANNELS**: Number of hopping channels
- **DUTY_CYCLE**: Max percentage of time the radio may transmit
- **LBT_RSSI**: Listen-Before-Talk RSSI threshold
- **MANCHESTER**: Enable/disable Manchester encoding
- **RTSCTS**: Hardware flow control toggle

Reference: ArduPilot “3DR Radio — Advanced Configuration and Technical Information” ([link](https://github.com/ArduPilot/ardupilot_wiki/blob/master/common/source/docs/common-3dr-radio-advanced-configuration-and-technical-information.rst)).

## Using the AT Command Set

The radios use a Hayes-style `AT` command set for configuration. Enter AT mode by typing `+++` with a 1s guard time of silence before and after. You should see `OK` when in command mode; use `ATO` to exit.

Common commands:
- `ATI` / `ATI2` / `ATI3` / `ATI4` / `ATI5` / `ATI6` / `ATI7` — show version, board, frequency, config, timing, RSSI
- `ATSn?` — read parameter `n` (e.g., `ATS3?`)
- `ATSn=X` — set parameter `n` (e.g., `ATS3=25`)
- `ATZ` — reboot radio
- `AT&W` — write current parameters to EEPROM
- `AT&F` — factory reset
- `AT&T=RSSI` / `AT&T=TDM` / `AT&T` — enable/disable debug reporting
- Prefix with `RT` instead of `AT` to act on the remote radio when linked (e.g., `RTS3=25`).

Example `ATI5` output:
```
S0: FORMAT=22
S1: SERIAL_SPEED=57
S2: AIR_SPEED=64
S3: NETID=25
S4: TXPOWER=20
S5: ECC=1
S6: MAVLINK=1
S7: OPPRESEND=1
S8: MIN_FREQ=915000
S9: MAX_FREQ=928000
S10: NUM_CHANNELS=50
S11: DUTY_CYCLE=100
S12: LBT_RSSI=0
S13: MANCHESTER=0
S14: RTSCTS=0
S15: MAX_WINDOW=131
```

Typical workflow: set parameters (e.g., `ATS4=10`), then `AT&W`, then `ATZ`. Most parameters take effect after reboot; TXPOWER changes immediately but persists only after `AT&W`.

Must-match settings for a link: firmware version, AIR_SPEED, MIN_FREQ, MAX_FREQ, NUM_CHANNELS, NETID, ECC, LBT_RSSI, MAX_WINDOW. Other settings can differ but are usually kept consistent. Source: [ArduPilot 3DR Radio Advanced Configuration](https://github.com/ArduPilot/ardupilot_wiki/blob/master/common/source/docs/common-3dr-radio-advanced-configuration-and-technical-information.rst).

## License

This project is provided as-is for configuring 3DR radios.

