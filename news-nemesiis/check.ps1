# NemesIIS (CVE-2026-142748) quick self-check for a Windows PC or server. Read-only: changes nothing, needs no admin.
# NemesIIS hits IIS web servers running ASP.NET on .NET Framework. Fixed in Microsoft's Dec 8 2026 updates.
#   powershell -ExecutionPolicy Bypass -File check.ps1
param([double]$Pause = 0)
function Hold { if ($Pause) { Start-Sleep -Milliseconds ($Pause * 1000) } }
function Say($t, $c = 'Gray') { Write-Host $t -ForegroundColor $c }

Say "`n1) Is IIS (Windows web server) on?" White; Hold
$iis = Get-Service W3SVC -ErrorAction SilentlyContinue
if ($iis) { Say "   YES: IIS is $($iis.Status)." Red }
else      { Say "   NO. This PC is not a web server." Green }
Hold

Say "`n2) .NET Framework version" White; Hold
$net = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full' -ErrorAction SilentlyContinue
if ($net) { Say "   $($net.Version)`n   (3.5 and 4.6.2-4.8.1 = at risk if unpatched)" Yellow } else { Say "   .NET Framework 4.x not found" Green }
Hold

Say "`n3) Updates since the Dec 8 fix" White; Hold
$fix = [datetime]'2026-12-08'
$new = Get-HotFix | Where-Object { $_.InstalledOn -ge $fix } | Sort-Object InstalledOn -Descending
if ($new) { $new | ForEach-Object { Say ("   {0}  {2:MMM dd}  {1}" -f $_.HotFixID, $_.Description, $_.InstalledOn) Green } }
else { Say "   NONE. Run Windows Update now." Red }
Hold

Say "`nVerdict:" White
if (-not $iis) { Say "   No IIS = not exposed to NemesIIS.`n   Keep Windows Update on." Green }
elseif ($new) { Say "   IIS + updated: restart, then`n   ROTATE your machine keys." Yellow }
else { Say "   IIS + NOT updated: patch NOW,`n   restart, rotate machine keys." Red }
