@echo off
color 0A
echo ================================================================
echo 🚀 STARTING ALL KYC VERIFICATION SERVICES
echo ================================================================
echo.

echo 📊 Starting SQL Web Interface on port 8095...
start "SQL Interface" cmd /k "python kyc_sql_web_interface.py"
timeout /t 3 /nobreak > nul

echo 🌐 Starting Web Viewer on port 8090...
start "Web Viewer" cmd /k "python kyc_web_viewer.py"
timeout /t 3 /nobreak > nul

echo 🎯 Starting Main KYC Application on port 9600...
start "KYC Main App" cmd /k "python main_wizard.py"
timeout /t 3 /nobreak > nul

echo.
echo ✅ ALL SERVICES STARTED SUCCESSFULLY!
echo ================================================================
echo 📋 ACCESS YOUR SERVICES:
echo ================================================================
echo 🎯 Main KYC Application:     http://localhost:9600
echo 📊 SQL Interface:            http://localhost:8095  
echo 🌐 Web Viewer:               http://localhost:8090
echo 📈 Enhanced Live Dashboard:  Open KYC_Live_Dashboard.html
echo.
echo ================================================================
echo 🎊 ENHANCED DASHBOARD FEATURES:
echo ================================================================
echo ✨ 5 Comprehensive Tabs:
echo    📊 Overview - Statistics and recent activity
echo    📈 Analytics - Advanced charts and trends  
echo    📄 Records - Searchable verification records
echo    📋 Reports - Executive summaries
echo    ⚙️ System Health - Complete system monitoring (NEW!)
echo.
echo 🔄 Auto-refresh every 30 seconds
echo 🎨 Modern responsive design
echo 🔍 Real-time search functionality
echo 📱 Mobile-friendly interface
echo.
echo ================================================================
echo 💡 QUICK START:
echo ================================================================
echo 1. Double-click KYC_Live_Dashboard.html to open dashboard
echo 2. Visit http://localhost:9600 to submit test verifications
echo 3. Watch the dashboard update automatically!
echo 4. Check System Health tab for service monitoring
echo.
echo Press any key to close this window...
pause > nul 