# THUTA Bike Computer

A DIY GPS bike computer built on an ESP32, with a button-first instrument UI
designed for a non-touch 240x320 display and three physical buttons.

![UI screens](docs/screenshots-strip.png)

> Screenshots above are mockup renders of the UI design. Photos of the real
> device will replace them.

## Features

- Live speed (hero number), trip distance, ride time, average speed, odometer
- GPS ride recording to SD card as CSV (`/RIDE001.CSV`, `/RIDE002.CSV`, ...)
- Ride history with date/time and distance, ride details, route map drawn
  from the recorded GPS track (SELECT on a ride opens its map)
- **Offline vector map** (v4.0+): roads and rivers around your riding area
  drawn from a `MAP.BIN` file on the SD card, position centred, zoom
  500 m - 16 km with PREV/NEXT. The included map covers a 50 km radius
  around Mu-se, Northern Shan State, Myanmar (OpenStreetMap data)
- BLE link to a phone for speed/distance fallback when GPS has no fix
- 3 themes (SPORT / MIDNIGHT / LIGHT), brightness, km/h or mph, 12/24h clock
- Settings and odometer saved in NVS, survive reflashing
- No-flicker UI: pages are composed off-screen and pushed in one transfer,
  values redraw only when they change
- GPS baud auto-detect (38400 / 9600) at boot

## Hardware

| Part | Notes |
|---|---|
| ESP32 dev board | 32-pin, Type-C |
| ST7789 display 240x320 | 2.4 inch GMT024 TN panel used here |
| BN-220 GPS module | UART |
| SD card module | SPI, shares bus with display |
| 3x tactile buttons | PREV / SELECT / NEXT, wired to GND |
| LiPo battery 402540 | 3.7V |

## Wiring

![Wiring diagram](docs/wiring.png)

| Signal | ESP32 GPIO |
|---|---|
| TFT CS / DC / RST | 5 / 21 / 22 |
| TFT MOSI / SCLK / MISO | 23 / 18 / 19 |
| TFT backlight | 27 |
| GPS RX / TX | 16 / 17 |
| SD CS | 13 |
| Buttons PREV / SELECT / NEXT | 32 / 33 / 25 |

Display and SD share the SPI bus (MOSI 23, SCLK 18, MISO 19).
Buttons use `INPUT_PULLUP`, no external resistors needed.

Panel note: the GMT024 is a TN (normally black) panel, so the code sets
`DISPLAY_INVERT false`. For an IPS ST7789 panel, set it to `true`.

## Build

1. Install Arduino IDE with the ESP32 board package
   (developed against ESP32 Arduino core 2.0.11, also builds on 3.x).
2. Install libraries: **Adafruit GFX**, **Adafruit ST7735/ST7789**,
   **TinyGPSPlus**. BLE, SD, SPI and Preferences come with the ESP32 core.
3. Open `THUTA_Bike_Computer.ino`, select your ESP32 dev board, upload.

## Offline map

![Offline map preview](docs/offline-map.svg)

The MAP page reads `MAP.BIN` from the SD card root. It is a compact
binary grid of road/river segments built from OpenStreetMap data
(© OpenStreetMap contributors, ODbL). To build a map for your own area,
use the scripts in `tools/`:

1. Download your country extract (`.osm.pbf`) from
   [Geofabrik](https://download.geofabrik.de/).
2. `tools/extract_osm.py` - extract roads/rivers around your centre point
   (edit the centre coordinates and radius at the top).
3. `tools/make_map_bin.py` - simplify and pack into `MAP.BIN`.
4. Copy `MAP.BIN` to the SD card root.

Fonts are embedded in the sketch, no extra font files needed.

## Buttons

- **Dashboard:** SELECT starts / pauses / resumes a ride (hold while paused
  to finish), PREV / NEXT change page
- **History:** PREV / NEXT move, SELECT opens details, hold SELECT to delete,
  hold PREV for Dashboard, hold NEXT for History Settings
- **Route:** PREV / NEXT change page, SELECT back to Dashboard
- **Settings:** PREV / NEXT move, SELECT changes the value

Every screen shows a PREV / SELECT / NEXT bar at the bottom with what each
button does on that screen.

## Ride data

Each ride is a CSV on the SD card:

```
date,time,lat,lon,speed_kmh,trip_km,elapsed_s
2026/12/19,16:42:10,16.840939,96.173526,24.60,0.123,45
```

## License

MIT - see [LICENSE](LICENSE).
