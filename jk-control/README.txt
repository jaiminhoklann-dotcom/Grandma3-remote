JK MA3 WORKSPACE v5
===================
Recommended for real show editing: enable Web Remote in grandMA3 Menu > Network, then use Connect > Open native MA3 Web Remote (port 8080). Connect both devices to the trusted private LAN. Native MA3 provides actual show data and permissions. Configure the Remote user's own screen configuration in MA3. See https://help.malighting.com/grandMA3/2.4/HTML/network_webremote.html

Custom workspace: no faders, encoders or virtual command wing. Setup > Add Window, choose pool / layout / fixture window, width and height. Reorder in Setup. Tap a tile in Setup to edit the local label or request Store/Label in MA3. Layout View > Setup adds and moves local elements; Assign to MA3 sends object assignment, not XY coordinates. Save View saves local browser settings; export/import JSON to share. Color names and default fixtures are examples, not read from MA3.

OSC setup:
1. Download index.html and bridge.py to the same folder on Windows. Install Python 3.9+.
2. MA3 Menu > In & Out > OSC: enable Input, Receive Command, select correct network interface and UDP port (e.g. 8000), blank prefix.
3. In Command Prompt run: py -3 bridge.py --target 192.168.0.20 --osc-port 8000
   Replace target with actual MA3 IP.
4. Allow Python only on trusted private Windows firewall network. From phone/tablet use Connect > Open OSC bridge or open http://PC-IP:8766/ with actual PC IP.
5. Enable OSC explicitly. Test on safe isolated show, verify object addresses and commands. Save Show sends SaveShow; check station for success. UDP has no acknowledgement; actual show data is not synchronized.
6. Never expose the bridge to the internet. Ctrl+C to stop.
Official command reference: https://help.malighting.com/grandMA3/2.4/HTML/remote_inputs_osc.html
