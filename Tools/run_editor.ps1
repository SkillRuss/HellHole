param([string]$Script)
$root = Split-Path $PSScriptRoot
& "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$root\HellHole.uproject" '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities' -run=pythonscript "-script=$PSScriptRoot\$Script.py" -unattended -nop4 -nullrhi -nosound -stdout -FullStdOutLogOutput "-abslog=$root\Saved\Logs\SummitBuild.log" 2>&1 | Select-String 'LogPython: Error:|LogBlueprint: Error|SUMMIT_|Fatal error' | Select-Object -First 14
exit $LASTEXITCODE
