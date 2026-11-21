# bbbb-display

Shows the birds a **BirdNET-Pi** hears on a **Pimoroni Inky Impression** e-ink screen (4" or 7.3"), on a Raspberry Pi 4. Each Pi runs one of two displays, chosen in its `settings.toml`:

- **full**: the latest bird with today's totals, plus browse pages (photo, facts, QR code to Wikipedia), using the buttons.
- **simple**: in portrait, the bird's everyday name (*Robin*, not *European Robin*), its photo and underneath a verse from a classic poem that mentions it, plus browse pages of the same for recent birds, using the buttons.
Both show the IP address and update time along the bottom, can play BirdNET-Pi's own recording of the bird through a USB speaker and can shut the Pi down from the buttons.

## Files

| | |
|---|---|
| `start.py` | Starts the display chosen in `settings.toml` |
| `settings.example.toml` | Example settings. `install.sh` copies it to `settings.toml` |
| `install.sh` | First-time setup on a new Pi: packages, screen, start at boot, nightly update |
| `update.sh` | Nightly update from GitHub |
| `requirements.txt` | Python packages |
| `full/` | The full display: `display.py` (live screen and buttons), `browse.py`, `info.py` (facts from `birdinfo.json`), `nophoto.jpg` |
| `simple/` | The simple display: `display.py`, `poems.py` (verses from [PoetryDB](https://poetrydb.org)) |
| `common/` | Shared by both: BirdNET-Pi's database, photos, birdsong, buttons, the screen |
| `photos_info/` | A photo of each bird, named by its Wikidata id (e.g. `Q25334.jpg`), and `birdinfo.json` (names, facts and photo credits for each bird) |

Made on the Pi and not in GitHub: `settings.toml`, `.venv/`, `cache/` (prepared songs and downloaded poems, safe to delete), `display.log`, `update.log`.

## Setting up a Pi

You need a new install of Raspberry Pi OS (Bookworm or later), a working [BirdNET-Pi](https://github.com/Nachtzuster/BirdNET-Pi), and the Inky fitted.

**1. Download:**
```
cd /home/pi
git clone https://github.com/kwmc-chris/bbbb-display.git
cd bbbb-display
```

**2. Install:**
```
bash install.sh
```
Run this once, on a new Pi. It installs everything, switches on the screen connection, and sets the display to start at boot and update itself at night.

**3. Choose the display** and the screen rotation, then reboot:
```
nano settings.toml
sudo reboot
```
After changing `settings.toml` later: `sudo systemctl restart bbbb-display`.

## Updates

Each Pi runs `update.sh` at 3am: it gets the latest version from GitHub and, if anything changed, updates the Python packages and restarts the display. To turn this off for a Pi, set `nightly_update = false` in its `settings.toml`. To update straight away:
```
bash update.sh --now
```
If the update log says a file was "edited on this Pi", put the file back with `git checkout <file>`. Keep changes for one Pi in `settings.toml`, which updates never touch.

## Settings

`settings.toml` has the settings for this Pi, with notes. `[full]` and `[simple]` can also change any other setting at the top of `full/display.py` or `simple/display.py`, written in lower case. Everything else is set at the top of its own file.

**Debug mode.** `debug = true` (near the top of `settings.toml`) is for testing: the display checks for birds every second and redraws for every new one. `DEBUG_SETTINGS` in `start.py` lists what it changes. Set it back to `false` afterwards.

**Sound.** The song button plays BirdNET-Pi's best recent recording of the bird on screen through the USB speaker, if it still has one on disk (BirdNET-Pi deletes old recordings, so some birds have none). A new speaker may start quiet: run `alsamixer`, press F6 to pick it, turn it up, then `sudo alsactl store`. Any playing error is in `display.log`.

**Updated and sleeping.** Both displays show the IP address and when the screen was last updated (e.g. "Updated Mon 18:22") along the bottom. The IP address is checked every 10 minutes, and if it changes (e.g. to "No network") the screen is redrawn. A Pi 4 has no clock that runs while it's off, so until it gets the time from the internet it shows "Time not known" instead, and redraws with the time once it has it. When the Pi shuts down or reboots (the shutdown buttons, or by `sudo shutdown`), the screen changes to "Sleeping since Mon 18:30" in red first (just "Sleeping" if it didn't know the time). If that's old, the Pi is off without being shutdown

**Buttons.** The Inky's own buttons: A = browse (*previous* on the simple display), B = live, D = song; hold C for 3 seconds to switch between the full and simple display (saved in `settings.toml`, so it stays after a reboot); the pins are in `common/buttons.py`. Small labels at the bottom of the screen show what each button does.
- Full display: the first press of browse shows the most recent bird, then each press goes one bird further back.
- Simple display: the live screen counts as 1 of 12. Each press of previous goes one species further back (2 of 12, 3 of 12…), and after the oldest it goes back to live. Previous only shows once a second species has been heard.
- Both go back to live after 5 minutes without a press.

Holding A and D together for 3 seconds shuts the Pi down safely. Unplug and replug the power to start it again.

**Birds.** Each bird's facts, Wikipedia text and photo credit are in `photos_info/birdinfo.json`, under BirdNET-Pi's name for the bird, with its photo in the same folder. `short_name` and `search` are the simple display's name and poem words. `habitat`, `diet`, `lifestyle` and `mass_g` (weight) come from AVONET, `uk_status` from Birds of Conservation Concern 5, and `migration` (Resident, Summer visitor…) from Wikipedia's List of birds of Great Britain. To use your own photo, replace it in `photos_info` and change its `photo_credit`.


## Useful commands

```
tail -f display.log                        # what the display is doing (Ctrl+C stops watching)
tail update.log                            # last night's update
sudo systemctl status bbbb-display         # is it running?
sudo systemctl restart bbbb-display        # restart, e.g. after changing settings.toml
```

## Credits

Photos: Wikimedia Commons (credit shown on screen, and in `birdinfo.json`). 
Habitat, diet, lifestyle and weight: AVONET, Tobias et al. (2022) Ecology Letters 25: 581–597 (CC BY 4.0). 
UK status: Birds of Conservation Concern 5, Stanbury et al. (2021) British Birds 114: 723–747. 
Descriptions and migration: Wikipedia (CC BY-SA). 
Poems: PoetryDB (public domain). 
Birdsong: BirdNET-Pi's own recordings. 
Detections: BirdNET-Pi.