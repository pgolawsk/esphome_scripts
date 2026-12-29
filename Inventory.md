# Inventory

The inventory contains list of boards, sensors, switches, displays, ... and it's **inventory stocks**. Most of them was bought on AliExpress.

Author: Pawel Golawski, <pawel.golawski@2com.pl>

## Stock inventories

### Boards inventory

- 10x **ESP12F**

  ![ESP-12F pinout image](pinouts/ESP_12F.png "ESP-12F pinout")
  ![ESP-12E pinout image](pinouts/ESP_12E_pinout.png "ESP-12E pinout")

  > Notes:
  >
  > - GPIO9 do not work (it hangs ESP)- reserved for flashing
  > - GPIO10 - use with caution, read [https://www.letscontrolit.com/forum/viewtopic.php?t=1462](https://www.letscontrolit.com/forum/viewtopic.php?t=1462)

- 6x **ESP32-WROOM-32D** (build-in antenna)

  ![ESP32-WROOM-32 pinout image](pinouts/ESP32_WROOM_32_pinout.jpg "ESP32-WROOM-32 pinout")

- 2x **ESP32-WROOM-32U** (IPEX, no built-in antenna)

  > Pinout is the same as ESP32-WROOM-32D

- 3x **ESP32-WROOM-32UE** (IPEX, no built-in antenna)

  > Pinout is the same as ESP32-WROOM-32D

- 1x **ESP32S** (IPEX or built-in antenna)

  ![ESP32S pinout image](pinouts/ESP32S_pinout.jpg "ESP32S pinout")

- 13x **ESP32-WROOM-32 expansion board** (to solder)

  ![ESP32 adapter image](pinouts/esp32_adapter_1.jpg "ESP32S adapter board")

  IMPORTANT: FLASHing soldered chip via USB ESP32-WROOM-32 adapter:

  - Connect the adapter to the board via 6-pin cable (Adapter - Board)
    - 3.3V to 3.3V
    - EN to EN
    - GND to GND
    - TXD to TXD
    - RXD to RXD
    - IO0 to IO0
  > See board pins location below

  ![ESP32 adapter image](pinouts/esp32_adapter_2.jpg "ESP32S adapter board")
  ![ESP32 adapter image](pinouts/esp32_adapter_3.jpg "ESP32S adapter board")

- 1x **ESP32-D1 mini**

  ![ESP32-D1 mini pinout image](pinouts/ESP32_D1_mini_pinout.png "ESP32-D1 mini pinout")

- (-1) 5x **ESP32-C3 super mini**

  ![ESP32-C3 super-mini pinout back image](pinouts/ESP32c3_pinout_back.jpeg "ESP32-C3 super-mini pinout back")
  ![ESP32-C3 super-mini pinout front image](pinouts/ESP32c3_pinout_front.jpeg "ESP32-C3 super-mini pinout front")

- 2x (-2) **ESP32-C3 super mini plus** (RGB led + IPEX option) (+2 on 2026-12-14; -1 for esp32-07 Sewage, -1 for esp32-39f test board)

  > Pinout is the same as ESP32-C3 super mini.
  >
  > Note: GPIO8 is connected to RGB LED.

- 1x **ESP32-C6-WROOM-1-N8** (dev board with 2x usb-c)

  ![nanoESP32-C6 pinout image](pinouts/ESP32c6_N8_2xTypeC_dev_board_pinout.png "nanoESP32-C6 pinout")

  > Note: GPIO8 is connected to RGB LED
  >
  > Full reference: [https://github.com/wuxx/nanoESP32-C6](https://github.com/wuxx/nanoESP32-C6)

- 1x **ESP32-C6 mini** (dev board with 1.27mm pins)

  ![ESP32-C6 mini image](pinouts/ESP32c6_mini.png "ESP32-C6 mini")

- 1x **ESP32-C5 N4 super mini v1.0** (19 x 24 mm, dual-band Wi-Fi 2.4/5 GHz) (+1 on 2026-12-14)

  ![ESP32-C5 super-mini pinout image](pinouts/ESP32c5_supermini_pinout.jpg "ESP32-C5 super-mini pinout")

  > Pins (USB-C at the bottom): left IO0, IO1, IO2, IO3, IO4, RST, 3V3, GND, VIN (5V); right IO15, IO14 (TX), IO12 (RX), IO10, IO9, IO8, IO7, IO6, IO5.
  >
  > Note: one red LED on board (GPIO not labelled on the pinout); RST and BOOT buttons; IPEX antenna connector.

- 1x **ESP32-C6 supermini**

  ![ESP32-C6 super-mini pinout image](pinouts/ESP32c6_supermini_pinout.jpeg "ESP32-C6 super-mini pinout")

  > Notes:
  >
  > - GPIO15 is connected to blue LED.
  > - GPIO8 is connected to RGB LED.
  > - Green LED (BAT) is not connected to any of GPIO, it shows when battery is charging. Fast blinks where battery is disconnected.
  >
  > WARNING: This board work only with esp-idf framework (no arduino) and throws some frequent warnings, like:
  >
  > - `[W][web_server_idf:070][httpd]: Only application/x-www-form-urlencoded supported for POST request`
  > - `[I][esp-idf:000][httpd]: W (59638) httpd_txrx: httpd_sock_err: error in recv : 104`

- 0x (+1) **ESP32-S3 supermini**

  ![ESP32-S3 supermini pinout image](pinouts/ESP32s3_supermini.jpg "ESP32-S3 supermini pinout")

  > Notes:
  >
  > - GPIO48 is connected to RGB LED and red LED.
  > - Blue LED (BAT) is not connected to any of GPIO, it shows when battery is charging. Fast blinks where battery is disconnected.
  > - PSRAM (may) require to include platformio_options as described in [https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto](https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto)
  >
  > WARNING: To flash this board for the first time need to:
  >
  > 1. Hold 0 (BOOT)
  > 1. Short press RST (RESET)
  > 1. Release 0 (BOOT) after a few seconds (to allow computer to recognize USB)

- 4x **ESP32-S3 N16R8 MINI Nano** (22 x 32 mm, usb-c, silkscreen `ESP32-S3_MINI_Nano`) (+4 on 2026-12-28)

  ![ESP32-S3 MINI Nano back with pin labels](pinouts/ESP32s3_mini_nano_back.jpg "ESP32-S3 MINI Nano, back with pin labels (labels read with the USB-C at the bottom)")

  ![ESP32-S3 MINI Nano front](pinouts/ESP32s3_mini_nano_front.jpg "ESP32-S3 MINI Nano, front with dimensions")

  > Double pin rows on both sides (2 x 11 each). Labels on the back, USB-C at the bottom, from top to bottom:
  >
  > - Left pair: IO3/IO1, IO2/IO4, IO5/IO6, IO45/TX, IO42/RX, IO41/IO46, IO40/IO39, IO38/IO36, IO37/IO35, IO34/IO33, IO47/IO48.
  > - Right pair: EN/IO0, IO8/IO7, IO10/IO9, IO12/IO11, IO14/IO13, IO16/IO15, IO18/IO17, IO26/IO21, 3V3/3V3, GND/GND, VIN/VIN.
  >
  > Notes:
  >
  > - 16 MB flash, 8 MB PSRAM (octal, `psram.yaml` mode `octal`), chip rev v0.2: read from the first board (esp32-41). [AliExpress 1005012880620266](https://www.aliexpress.com/item/1005012880620266.html)
  > - Do not use IO26 and IO33-IO37: taken by the PSRAM. IO0, IO3, IO45, IO46 are strapping pins.
  > - GPIO48 is connected to RGB LED (WS2812). BOOT and RST buttons.
  > - Two antennas: ceramic and IPEX connector. In the listing photo a 0 ohm resistor (R2/R3) seems to select the ceramic one: check before using an external antenna.
  > - Which label of a pair is the outer hole is not marked: check with a multimeter before soldering.
  > - Planned for esp32-35 (Pump), spring 2027.
  >
  > WARNING: To flash this board for the first time: hold BOOT, short press RST, release BOOT; after the flash press RST once.

- 1x **ESP32-S3 N16R8**

  ![ESP32-S3 WROOM-2 pinout image](pinouts/ESP32s3-WROOM-2_pinout.jpg "ESP32-S3 WROOM-2 pinout")

- 1x **ESP32-S3 N16R8** (dev board with 2x usb-c)

  ![ESP32-S3 N16R8 pinout image](pinouts/ESP32s3_N16R8_2xTypeC_dev_board_pinout.jpg "ESP32-S3 N16R8/N8R2 pinout")

  > Notes:
  >
  > - Connect pads next to RGB let to have 5V output on 5V pin
  > - GPIO43 is connected to green LED.
  > - GPIO44 is connected to blue LED.
  > - GPIO48 is connected to RGB LED.
  > - PSRAM (may) require to include platformio_options as described in [https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto](https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto)

- 0x **ESP32-S3 N8R2** (dev board with 2x usb-c)

  > Pinout the same as N16R8 above.
  > Notes:
  >
  > - Connect pads next to RGB let to have 5V output on 5V pin
  > - GPIO43 is connected to green LED.
  > - GPIO44 is connected to blue LED.
  > - GPIO48 is connected to RGB LED.
  > - PSRAM (may) require to include platformio_options as described in [https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto](https://community.home-assistant.io/t/esp32-s3-devkitc-1-n16r8-using-psram-howto)
  > - DO NOT use 5V pin, as it provides 3.3V only and od not deliver enough power for I2C devices (those are recognized during scan, but won't work)

- 2x **ESP32-S2FN4R2 mini** (dev board with usb-c)

  ![ESP32-S2 N4R2 pinout image](pinouts/ESP32s2mini_N4R2_TypeC_pinout.jpg "ESP32-S2 N4R2 pinout")

  > WARNING: GPIO19 and GPIO20 are connected to USB-C connector, do not use them for I2C or other purposes as board will have no web, but respond on ping
  >
  > WARNING: To flash this board for the first time need to:
  >
  > 1. Hold 0 (BOOT)
  > 1. Short press RST (RESET)
  > 1. Release 0 (BOOT) after a few seconds (to allow computer to recognize USB)

- 1x **T-Display ESP32** (dev board with usb-c and 1.14 LCD color display)

  ![ESP32 T-Display pinout image](pinouts/ESP32_T-display_dev_board_pinout.jpg "ESP32 T-Display pinout")

  > NOTE: Board has USB-C, battery connector (JST GH 2pin 1.25mm)
  >
  > NOTE: 1.14 ST87789 IPC LCD 135 x 240 px
  > Board Size: 51,49 x 25,09 mm

### Displays inventory

- 0x **WeAct Studio 2.90** inch ePaper module, 296 x 128 px (91.8 x 37.5 mm)

  ![WeAct 2.90 ePaper pinout image](pinouts/WeAct_2.90_ePaper_pinout.png "WeAct 2.90 ePaper pinout")

- 1x **WeAct Studio 2.13** inch ePaper module, 250 x 122 px (72 x 30 mm)

  ![WeAct 2.13 ePaper pinout image](pinouts/WeAct_2.13_ePaper_pinout.png "WeAct 2.90 ePaper pinout")

- 1x **LILYGO T5-4.7** ePaper with ESP32 full development board (ESP32-WROVER-E N16R8)

  ![LILYGO T5-4.7 ePaper image](pinouts/LILYGO_T5_4.7_ePaper.jpg "LILYGO T5-4.7 ePaper")

  > NOTE: Board version is ESP32-WROVER-E N16R8

- 1x **LILYGO TTGO LoRa32** (SX1276 for 433MHz) with LCD display (SSD1306) and ESP32-PICO-D4 full development board

  ![LILYGO TTGO LoRa32 image](pinouts/LILYGO_TTGO_LoRa32.jpg "LILYGO TTGO LoRa32")

  > NOTE: Board has TF card slot, sliding power switch, micro-USB, battery connector (JST GH 2pin)
  > NOTE: Board version is T3_v1.6.1
  > Full board description: [https://github.com/LilyGO/TTGO-LoRa32-V2.1](https://github.com/LilyGO/TTGO-LoRa32-V2.1)
  >
  > Other possible solutions:
  >
  > - [OpenMQTTGateway](https://docs.openmqttgateway.com)
  > - [Zephyr OS](https://docs.zephyrproject.org/latest/introduction/index.html)

- 1x **LCD PCF8574 2x16** (line x character) display via I2C

  ![LCD 2x16 PCF8574 i2c image](pinouts/LCD_2x16_PCF8574_i2c.png "PCF8574 LCD i2c")

- 1x **LCD SSD1306, 0.96** inch b-w I2C OLED, 128 x 64 px (22 x 10,9 mm) SSD1315?

  ![LCD 0.96 OLED image](pinouts/LCD_0.96_OLED_BW_i2c.jpg "LCD 0.96 OLED")
  ![LCD 0.96 OLED schema image](pinouts/LCD_0.96_OLED_BW_i2c_schema.jpg "LCD 0.96 OLED schema")

- 1x **LCD SSD1306, SH-S091, 0.91** inch b-w I2C OLED, 128 x 32 px (22 x 5,6 mm)

  ![LCD 0.91 OLED image](pinouts/LCD_0.91_OLED_BW_i2c.png "LCD 0.91 OLED")

  > Size of module: 38 x 12 mm

- 1x **LCD ST7735, GMT130-v1.0, 1.3inch** color SPI TFT, 240 x 240 px (23,4 x 23,4 mm) via I2C

  ![LCD GMT130 image](pinouts/LCD_1.3_TFT_GMT130.jpeg "LCD GMT130")
  ![LCD GMT130 schema image](pinouts/LCD_1.3_TFT_GMT130_schema.png "LCD GMT130 schema")

### Sensors inventory

- 5x `A` - **APDS9660** - Illuminance, Color(s), Gesture and Motion
- 9x `B` - **BH1750** - Illuminance
- 0x `C` - **SCD40** - CO2, Temperature, Humidity
- 6x 1m `D` - **DS18B20** (Dallas) - Temperature
- 1x 2m `D` - **DS18B20** (Dallas) - Temperature
- 2x `E` - **INA226** - DC Current, Power, Voltage (max. 30V DC)
- 2x `F` - **INA3221** - 3-channel DC Current, Power, Voltage (max. 26V DC)
- 3x `G` - **BME680** - Temperature, Humidity, Pressure, Gas Resistance
- 0x `H` - **AHTx21** - Temperature and Humidity
- 1x `I` - **IR Receiver 38KHz** (Open-Smart, 1pin with signal)
- 1x `J` - **KY-023** - Direction, Steps from small joystick
- 2x `K` - **KY-040** - Direction, Steps from rotary encoder
- 2x `L` - **LD2410B** - Radar sensor 24GHz
- 2x `L` - **LD2410C** - Radar sensor 24GHz
- 2x `L` - **LD2420** - Radar sensor 24GHz
- 9x `M` - **INMP441** - I2S microphone
- 2x `N` - **ENS160** - TVOC and eCO2
- 6x `O` - **SGP30** - TVOC and eCO2
- 0x `P` - **BME280** - Temperature, Humidity, Pressure
- 2x `R` - **RC522** - RFID tag sensor
- 10x (-1) `S` - **SHTx30** - Temperature and Humidity (-1 for esp32-07 Sewage box)
- 1x (-1) 1m `S` - **SHTx30** - Temperature and Humidity as waterproof probe
- 0x `T` - **TCS3472** - Illuminance and Color(s)
- 0x `U` - **LTR390** - UV and Illuminance
- 2x `V` - **VL53L0x** - Distance (laser)
- 4x `W` - **HC-SR04** - Distance (acoustic)
- 1x `Y` - **YF-B10 G1** - Water Pulse sensor
- 0x `Z` - reed sensor on GPIO

### Switches/Actuators inventory

- 1x `a` - **AVT5713** - Double Light Switch Board (mounted)
- 7x `a` - **AVT5713** - Double Light Switch Board (not mounted - bare board)
- 5x `x` - \***ESP01S Single Relay** Board (generic from Aliexpress)
- 0x `b` - **9032A/9025A** - Active Buzzer 9mm diameter x 3.2/2.5mm height
- 1x `i` - **IR Transmitter 38KHz** (Open-Smart, 1pin with signal)
- 6x `r` - **9032/9025** - Passive Buzzer 9mm diameter x 3.2/2.5mm height (soldered package)
- 15x `r` - **9032/9025** - Passive Buzzer 9mm diameter x 3.2/2.5mm height
- 1x `l8x8` - **5050 RGB matrix** WS2812 LED 5050 RGB 8x8
- 1x `l1` - **5050 RGB strip** WS2812 LED 5050 RGB strip (1m - 60leds per 1m)
- 11x (-1) `m` - **Max98357** - I2S mono amplifier
  > Note: Amp use cases ![Max98357 use case image](pinouts/MAX98357_use_cases.jpg "Max98357 use case")
- 4x `s4` - small speaker 4 Ohm (1 - 3 W)
- 6x `s8` - small speaker 8 Ohm (0.5 - 1 W)

### Other inventories

#### Other

- 1x **FRAM** 32KB
- 5x 2ch DC level converter 5V \<> 3.3V
- 5x DC level converter 5V \<> 3.3V (I2C, SPI, UART)
- 10x 4ch DC level converter 5V \<> 3.3V (I2C)
- 1x (-1) **RS485 to TTL** (3.3 - 5V) - **HW-519**, automatic direction control (no DE/RE pins), not isolated; TTL side VCC/GND/TXD/RXD, bus side A/B (transceiver chip to be verified on the board: MAX485 vs MAX13487)
- 2x **D4184** MOSFET (max 40V, 50A)
- 4x **LR7843** MOSFET (max 30V, 161A)

#### Development boards

- 1x ESP12 development board, fits ESP12E, ESP12F
- 1x ESP32 development board
- 6x (-2) ESP32C3 pin board (+2 on 2026-12-14; -1 for esp32-39f test board; require ESP32C3 supermini, ESP32C3 supermini plus, ESP32S6 supermini, ESP32S3 supermini)
  ![ESP32C3 expansion board](pinouts/esp32-c3-super-mini-breakout-expansion-board.jpg "ESP32C3 expansion board")
- 1x ESP32C6 pin board

#### USB modules

- 5x UCB-C (white) DC connector (for case)
- 5x UCB-C (black) DC connector (for case)
- 1x USB-A board (for inside case)
- 2x USB to RS485

#### Full configurations (bought as device)

- 1x DIY Smart Switch (on bk7231n) - 230V
- 1x ESP32-CAM

#### Power modules/boards and relays

- 1x AC 230V to DC x.xV board (with Hi-Link module to solder)
- 6x AC 230V to DC 3.3V Hi-Link module
- 9x AC 230V to DC 5V Hi-Link module
- 3x (-1) DC 30V to DC 3.3V board
- 8x DC 30V to DC 5V board
- 3x AC 230V to DC 5V (1A) board
- 14x single relay SRD-05DC-SL-C (5V)
- 4x (-1) single relay HFD4-3V-S (3.3V)
- 7x AVT5785 board (to put 230C to (5V or 3.3V) Hi-Link module)
- 2x AC 110-240V to DC 12V 1A module in white indoor case
- 1x AC 110-240V to DC 12V 1.5A module in white indoor case
- 1x AC 110-240V to DC 12V 2A module in black outdoor case
- 3x XL74610 ideal diode (1.5-30V, 15-30A max) - to protect against reversed polarity

#### Cases (width x hight x thickness)

- 1 + 3x (-1) white waterproof IP65 box (various sizes)
- 3x white plastic box 60mm x 30mm x 15mm
- 4x white plastic box 90mm x 40mm x 15mm
- 4x color buttons for a case
- 1x white plastic box 75mm x 75mm x 30mm
- 1x white plastic box 100mm x 100mm x 36mm
- 1x black fuse box (5x20mm)

#### Breadboards (X x Y pins)

- 7x 17x10 pins, 47x35 mm (multicolor, black, white)
- 7x 11x5 pins, 30x25 mm (multicolor)
- 6x 5x5 pins, 20x15 mm (multicolor)

## Device configurations

### Rooms

#### Entrance

- PRODUCTION since: ~ 2022
- Script `file://./2_PROD/esp12f-11_Entrance_Entry.yaml`

ESP12F board with Temperature, Humidity, Pressure, Gas and Illuminance sensors. Powered from intercom 12V bus. Board has a switch to open gate and sensor to check if intercom button is pressed. Whole device is put inside intercom.

Components:

- 1x ESP12F
- 1x `G` - BME680 - Temperature, Humidity, Pressure, Gas Resistance
- 1x `B` - BH1750 - Illuminance
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x `d` - status diode (red)
- 1x single relay HFD4-3V-S (3.3V)

#### Upstairs

- PRODUCTION since: ~ 2022
- Script `file:/.//2_PROD/esp12f-15_Upstairs.yaml`

ESP12F board with Temperature, Humidity, and Pressure sensors. Powered from intercom 12V bus.

Components:

- 1x ESP12F
- 1x `P` - BME280 - Temperature, Humidity, Pressure
- 1x white plastic box 60mm x 30mm x 15mm

#### Office

- PRODUCTION since: 2025 June
- Script `file:/.//2_PROD/esp12f-10_Office.yaml`

ESP12F board with Temperature, Humidity, CO2 via SCD40, TVOC via SGP30, Illuminance via BH1750 and Light Switch via AVT5713. Powered from AVT5713 itself.

Components:

- 1x ESP12F
- 1x `C` - **SCD40** - CO2, Temperature, Humidity
- 1x `B` - **BH1750** - Illuminance
- 1x `O` - **SGP30** - TVOC and eCO2
- 1x `a` - **AVT5713** - Double Light Switch Board (mounted)
- 1x `r` - **9032/9025** - Passive Buzzer 9mm diameter x 3.2/2.5mm height

#### Salon

- PRODUCTION since: 2025 Jan
- Script `file://./2_PROD/esp32-14_Salon.yaml`

ESP32 board with IR Receiver and IR Transmitter, Temperature, Humidity, Pressure and Illuminance sensors. Includes Voice Assistant as well (mic and speaker) Powered from 230V.

Components:

- 1x ESP32-S3 N8R2 (dev board with 2x usb-c)
- 1x `G` - BME680 - Temperature, Humidity, Pressure, Gas Resistance
- 1x `B` - BH1750 - Illuminance
- 1x `I` - IR Receiver 38KHz (Open-Smart, 1pin with signal)
- 1x `M` - INMP441 - I2S microphone
- 1x `i` - IR Transmitter 38KHz (Open-Smart, 1pin with signal)
- 0x (+1) `m` - Max98357 - I2S mono amplifier
- 0x (+1) `s4` - small speaker 4 Ohm
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x `d` - status diode (red)
- 1x white plastic box 75mm x 75mm x 30mm

### Outside

#### Shades, WinterGardenUpp

- PRODUCTION since: June 2024
- Script `file://./2_PROD/esp32-05_Shades_WinterGardenUpp.yaml`

ESP32 board with Temperature, Humidity, Pressure, Gas Resistance, UV and Illuminance sensors. Powered from alarm/security 12V bus.

Components:

- 1x ESP32-WROOM-32
- 1x ESP32-WROOM-32 expansion board (to solder)
- 1x `G` - BME680 - Temperature, Humidity, Pressure, Gas Resistance
- 1x `S` - SHTx41 - Temperature and Humidity
- 1x `U` - LTR390 - UV and Illuminance
- 1x `B` - BH1750 - Illuminance
- 2x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 4x `d` - status diode (red, green; red, blue)
- 1x DC 30V to DC 3.3V board
- 2x Transparent IP44 case (gray)
- 1x WeAct Studio 2.90 inch ePaper module, 296 x 128 px (91.8 x 37.5 mm)

#### Garden, Gateway

- PRODUCTION since: Feb 2026
- Script `file://./2_PROD/esp32-06_Garden_Gateway.yaml`

ESP32 board with Temperature, Humidity, Pressure sensors. Powered from TBD.

Components:

- 1x ESP32-WROOM-32, with antenna connector
- 1x ESP32-WROOM-32 expansion board (to solder)
- 1x `P` - BME280 - Temperature, Humidity, Pressure
- 2x `Z` - reed sensor on GPIO
- 1x single relay HFD4-3V-S (3.3V)
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x DC 30V to DC 3.3V board
- 1x XL74610 ideal diode (1.5-30V, 15-30A max) - to protect against reversed polarity

#### Sewage

- PRODUCTION since: Dec 2026 (first flash 2026-12-15, mounted at the final place 2026-12-21, promoted from UAT 2026-12-22)
- Script `file://./2_PROD/esp32-07_Sewage.yaml`

ESP32c3 (super mini plus) board at the sewage treatment plant: reads the Haba MULTI BIO controller status over RS485 (receive-only, `sensors/set_haba_rs485.yaml`, decoder from the esp32-32 sniffer), measures Temperature and Humidity inside the box. Stage 2 (when the RCWL-1670 arrives): one SHTx30 moves to the tank and the tank water level is added. Powered from 5V USB-C power supply.

Components:

- 1x ESP32-C3 super mini plus (RGB LED on GPIO8)
- 1x ESP32C3 pin board
- 1x 1m `S` - SHTx30 - Temperature and Humidity as waterproof probe (I2C GPIO21/GPIO20, 0x44) - in the box now, in the tank in stage 2
- 1x `S` - SHTx30 - Temperature and Humidity inside the box (I2C, 0x45, ADDR to 3.3V)
- 1x RCWL-1670 - Distance (acoustic, waterproof transducers) - tank water level (trigger GPIO5, echo GPIO6, 3.3V) - stage 2 (planned for spring 2027), not delivered yet
- 1x RS485 to TTL - HW-519 (not isolated; TXD to GPIO3, RXD tied to 3.3V - receive-only)
- 1x RS485 cable to the Haba controller A/B terminal: plain 2-core speaker cable, 2x 0.5 mm² (not twisted, not shielded)
- 1x white waterproof IP65 box

#### Attic

- PRODUCTION since: Feb 2025
- Script `file://./2_PROD/esp32-39_Attic.yaml`

ESP32 board with Temperature, Humidity, Pressure and Illuminance sensors. Powered from 230V.

> Taken down 2026-12-21. Replacement being prepared as esp32-39f (`file://./1_UAT/esp32-39f_Test39.yaml`, not flashed yet): 1x ESP32-C3 super mini plus on 1x ESP32C3 pin board, sensors and power supply taken over from this device.

Components:

- 1x ESP32-WROOM-32, with antenna connector
- 1x ESP32-WROOM-32 expansion board (to solder)
- 1x 1m `D` - DS18B20 (Dallas) - Temperature
- 1x `P` - BME280 - Temperature, Humidity, Pressure
- 1x `B` - BH1750 - Illuminance
- 1x `S` - SHTx30 - Temperature and Humidity as waterproof probe
- 1x gray plastic box 115mm x 125mm x 58mm
- 1x black fuse box (5x20mm)
- 1x AC 230V to DC 3.3V board (with Hi-Link module)

### Measures

#### Garage, Pump

- PRODUCTION since: Sep 2023
- Script `file://./2_PROD/esp32-35_Pump_Garage.yaml`

ESP32 board with Temperature, Humidity, and Illuminance sensors. Powered from micro USB-A. Saves total counters in FRAM.

Components:

- 1x ESP32-D1
- 1x 1m `S` - SHTx30 - Temperature and Humidity as waterproof probe
- 1x 1m `D` - DS18B20 (Dallas) - Temperature
- 1x `B` - BH1750 - Illuminance
- 1x `Y` - YF-B10 G1 - Water Pulse sensor
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x `d` - status diode (red)
- 1x FRAM 32KB
- 1x WeAct Studio 2.90 inch ePaper module, 296 x 128 px (91.8 x 37.5 mm)
- 1x Transparent IP44 case (gray)

#### Garage, Gate

- PRODUCTION since: March 2025
- Script `file://./2_PROD/esp32-36_Garage_Gate.yaml`

ESP32c3 board with Temperature, Humidity, Pressure, Gas Resistance, Illuminance and GATE switch.

Components:

- 1x ESP32c3 supermini
- 1x `G` - BME680 - Temperature, Humidity, Pressure, Gas Resistance
- 1x `B` - BH1750 - Illuminance
- 0x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x single relay HFD4-3V-S (3.3V)
- 1x AC 230V to DC 5V (1A) board
- 1x white plastic box 90mm x 40mm x 15mm (used inside the transformer case)

#### Aquarium Window

- PRODUCTION since: ~ 2022
- Script `file://./2_PROD/esp12f-25_AquariumWindow.yaml`

ESP12F board with Temperature, Humidity, Illuminance and Color sensors. Powered from alarm/security 12V bus.

Components:

- 1x ESP12F
- 1x `S` - SHTx30 - Temperature and Humidity
- 1x `T` - TCS3472 - Illuminance and Color(s)
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 1x `d` - status diode (blue)
- 1x `d` - measurement diode (white) on TCS3472
- 1x white plastic box 60mm x 30mm x 15mm

#### Under Floor

- PRODUCTION since: ~ 2022
- Script `file://./2_PROD/esp12f-21_Underfloor.yaml`

ESP12F board with Temperature, Humidity sensors. Powered from 12V DC (from 230V charger).

Components:

- 1x ESP12F
- 1x 30cm `S` - SHTx30 - Temperature and Humidity as waterproof probe
- 2x 1m `D` - DS18B20 (Dallas) - Temperature
- 1x `b/r` - 9032 - Passive Buzzer 9mm diameter x 3.2mm height
- 0x `d` - status diode (not connected, in script only for RTTTL to work)
- 2x white plastic box 60mm x 30mm x 15mm (1 for 12V->3V converter, 1 for ESP12F)
