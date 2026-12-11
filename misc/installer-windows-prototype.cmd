@echo off

echo  ___       ___  ___  ________  ___  ___       ________
echo ^|\  \     ^|\  \^|\  \^|\   __  \^|\  \^|\  \  ___^|\   __  \
echo \ \  \    \ \  \\\  \ \  \^|\  \ \  \\\  \^|\__\ \  \^|\ /_
echo  \ \  \    \ \  \\\  \ \   __  \ \  \\\  \^|__^|\ \   __  \
echo   \ \  \____\ \  \\\  \ \  \ \  \ \  \\\  \  __\ \  \^|\  \
echo    \ \_______\ \_______\ \__\ \__\ \_______\^|\__\ \_______\
echo     \^|_______^|\^|_______^|\^|__^|\^|__^|\^|_______^|\^|__^|\^|_______^|
echo.
echo ________________________________________________________________


set luaubrelease=TBA

echo.
echo Welcome to the Luau:B installer.
echo You are installing Luau:B %luaubrelease%.
echo.

<nul set /p "=Proceed? (y/n) "
set /p proceed=
if "%proceed%"=="y" (
	echo.

	<nul set /p "=Install shik.writer? (y/n) "
	set /p writer=
	<nul set /p "=Install ushik? (y/n) "
	set /p ushik=

	echo.
)

echo PRESS ENTER TO CONTINUE
set /p nothinglmao=
