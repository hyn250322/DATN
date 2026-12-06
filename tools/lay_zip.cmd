@echo off
rem Lay tep zip MOI NHAT cua che do thu thap (app ban debug) tu dien thoai ve may tinh.
rem Chay bang cmd.exe, KHONG dung PowerShell: phep chuyen huong ">" cua PowerShell lam hong du lieu nhi phan.
rem Cach dung:  tools\lay_zip.cmd [thu_muc_dich]     (mac dinh: thu muc hien tai)
rem Can: dien thoai cam USB, bat Go loi USB, app da cai ban debug (run-as chi chay voi ban debug).
setlocal EnableDelayedExpansion
rem "call" truoc lenh trong for /f: tranh loi cmd bo dau ngoac kep dau/cuoi khi duong dan adb co ngoac kep.
set PKG=com.datn.rau_cu_qua
set ADB=adb
if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set ADB="%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
set DICH=%~1
if "%DICH%"=="" set DICH=.
if not exist "%DICH%" mkdir "%DICH%"

set TEN=
for /f "tokens=1" %%F in ('call %ADB% shell "run-as %PKG% ls -t files/xuat" 2^>nul ^| findstr /e /c:".zip"') do (
  if not defined TEN set TEN=%%F
)
if not defined TEN (
  echo Khong tim thay tep zip trong files/xuat cua app. Da bam "Xuat zip" chua? Dien thoai da ket noi adb chua?
  exit /b 1
)

set GOC=
for /f "tokens=1" %%S in ('call %ADB% shell "run-as %PKG% stat -c %%s files/xuat/!TEN!"') do set GOC=%%S
echo Lay files/xuat/!TEN! (!GOC! byte) ...
%ADB% exec-out run-as %PKG% cat files/xuat/!TEN! > "%DICH%\!TEN!"
if errorlevel 1 (
  echo Loi khi chep.
  exit /b 1
)
for %%A in ("%DICH%\!TEN!") do set NHAN=%%~zA
if not "!NHAN!"=="!GOC!" (
  echo SAI KICH THUOC: tren may !GOC! byte, nhan duoc !NHAN! byte.
  exit /b 1
)
echo Xong: %DICH%\!TEN! (!NHAN! byte, khop kich thuoc tren dien thoai).
echo Kiem tra: python src\check_app_export.py "%DICH%\!TEN!"
endlocal
