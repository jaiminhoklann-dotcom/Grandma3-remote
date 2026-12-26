JK CONTROL MA3 v0.2 — independent prototype
==========================================
1. Online page is Demo only. It runs on Android / iOS browsers.
2. Save index.html, bridge.py and this README.txt into the same folder on the grandMA3 onPC Windows computer. Install Python 3.9+ from https://www.python.org/downloads/ if needed.
3. In grandMA3 2.4: Menu > In & Out > OSC. Choose the correct interface, enable Input, configure UDP port 8000 (or your chosen port), Receive Command = Yes, prefix blank. Enable Echo Input for testing. For a separate console target use its LAN address; for same PC try 127.0.0.1 if the selected MA3 interface accepts loopback, otherwise use the PC LAN IP.
4. Open Command Prompt in that folder and run:
   py -3 bridge.py --target 192.168.0.20 --osc-port 8000
   Replace 192.168.0.20 with the actual IP of grandMA3. For localhost use --target 127.0.0.1.
5. Allow Python through Windows Firewall only on private networks. Find the PC IPv4 address using ipconfig. Connect the tablet / iPhone to the same private Wi-Fi.
6. In the device browser open http://PC-IP:8766/ (replace PC-IP). Or use Connect > Open local bridge on the online app. Then Connect > Enable live control, explicitly confirm. No PIN is required; the bridge is for trusted networks only. Do not expose or port-forward it to the internet.
7. Test on an offline/empty show or with lighting output safely isolated. Check System Monitor and try a single mapped executor. Page and first executor can be changed. The default bank is 201–215 on Page 1. Commands are transmitted via UDP and are not acknowledged by the desk.
8. Flash is time-limited to five seconds as a failsafe; network failures can still affect control. Use the console for emergency control.
9. Four workspace modes: Layout, Control, Faders + Knobs, Faders. Jog and XFade are local previews only. Grand Master and rotary mapping require verification. Encoder/shaper attribute names and preset/group/fixture numbers must match your actual show. Layout uses manual fixture IDs, cues and fader values are local only; no synchronization, live fixture feedback, MIDI, automatic discovery or native app package is included. This prototype has not been tested with a physical grandMA3 console.
10. Stop the bridge with Ctrl+C when finished.
Official OSC reference: https://help.malighting.com/grandMA3/2.4/HTML/remote_inputs_osc.html
