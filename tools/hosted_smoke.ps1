# Requires PowerShell on Windows. This test writes only synthetic pilot data.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Origin,
    [switch]$WriteSynthetic,
    [switch]$UseSavedPilotLogins
)
$ErrorActionPreference = 'Stop'
if (!$WriteSynthetic -or $Origin -notmatch '^https://[a-zA-Z0-9-]+\.vercel\.app$') {
    throw 'Supply the verified production origin and -WriteSynthetic to create a test workspace.'
}
$root = Split-Path -Parent $PSScriptRoot
$web = Join-Path $root 'apps\web'
$envPath = Join-Path $web '.env.local'
if (!(Test-Path -LiteralPath $envPath)) { throw 'Missing apps/web/.env.local' }
$settings = Get-Content $envPath -Raw | ConvertFrom-StringData
if ($settings.NEXT_PUBLIC_SITE_URL -ne $Origin -or !$settings.NEXT_PUBLIC_SUPABASE_URL -or
    $settings.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY -notmatch '^sb_publishable_') {
    throw 'Verify the site, project origin and publishable key first.'
}
function Get-PilotLogin([string]$role) {
    if ($UseSavedPilotLogins) {
        # DPAPI-encrypted PSCredential on this Windows login only, outside Git.
        $path = Join-Path $root ".local\pilot-$role.xml"
        $login = Import-Clixml -LiteralPath $path
    } else {
        $email = Read-Host "Confirmed pilot email ($role)"
        $password = Read-Host "Pilot password ($role)" -AsSecureString
        $login = [PSCredential]::new($email,$password)
    }
    if ($login -isnot [PSCredential]) { throw 'Invalid pilot credential file' }
    return $login
}

# Only pass these short-lived values to the Node child. No secrets in arguments.
$start = New-Object System.Diagnostics.ProcessStartInfo
$start.FileName = (Get-Command node.exe).Source
$start.WorkingDirectory = $web
$start.UseShellExecute = $false
$start.Arguments = "scripts/hosted.mjs --write-synthetic $Origin"
foreach ($role in @('owner','outsider')) {
    $credential = Get-PilotLogin $role
    $prefix = 'AP_' + $role.ToUpperInvariant()
    $start.EnvironmentVariables[$prefix + '_EMAIL'] = $credential.UserName
    $start.EnvironmentVariables[$prefix + '_PASSWORD'] = $credential.GetNetworkCredential().Password
}
$process = [System.Diagnostics.Process]::Start($start)
$start.EnvironmentVariables.Clear()
$process.WaitForExit()
if ($process.ExitCode -ne 0) { throw 'Hosted test incomplete. Review the last redacted stage.' }
