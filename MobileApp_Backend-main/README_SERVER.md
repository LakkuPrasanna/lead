# Backend Server Setup

## Important: Starting the Server for Mobile App Access

To allow your mobile app to connect to the backend, you **MUST** start the server with `0.0.0.0:8000` instead of `localhost:8000`.

### Why?
- `localhost:8000` or `127.0.0.1:8000` only allows connections from the same machine
- `0.0.0.0:8000` allows connections from any device on your network (including your phone)

### How to Start:

**Option 1: Use the provided script**
```powershell
cd Backend\Backend-M1-10112025
.venv\Scripts\Activate.ps1
.\start_server.bat
```

**Option 2: Manual command**
```powershell
cd Backend\Backend-M1-10112025
.venv\Scripts\Activate.ps1
python manage.py runserver 0.0.0.0:8000
```

### Verify it's working:
1. Check the console output - you should see: `Starting development server at http://0.0.0.0:8000/`
2. Test in browser: `http://192.168.29.167:8000/api/lead_view/` (replace with your IP)
3. Make sure Windows Firewall allows port 8000

### Troubleshooting:
- If connection fails, check Windows Firewall settings
- Ensure your phone and computer are on the same Wi-Fi network
- Verify your IP address hasn't changed: `ipconfig` in PowerShell

