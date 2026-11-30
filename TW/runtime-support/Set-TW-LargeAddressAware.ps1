<# Inspect, enable, or restore TW's 32-bit Large Address Aware header flag.
   The game must be closed for Enable/Restore. No code or mod data is changed.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$ExePath,
    [ValidateSet('Inspect','Enable','Restore')][string]$Mode='Inspect',
    [string]$BackupDirectory=(Join-Path $PSScriptRoot '..\_Build\runtime-fixes\backups'),
    [string]$ReportPath=(Join-Path $PSScriptRoot '..\_Build\reports\tw-large-address-aware.json')
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
function Get-ByteHash([byte[]]$Bytes) {
    $algorithm=[System.Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($algorithm.ComputeHash($Bytes))).Replace('-','').ToLowerInvariant() }
    finally { $algorithm.Dispose() }
}
$target=(Resolve-Path -LiteralPath $ExePath).Path
$bytes=[IO.File]::ReadAllBytes($target)
if ($bytes.Length -lt 256 -or [BitConverter]::ToUInt16($bytes,0) -ne 0x5A4D) { throw 'Expected a Windows PE executable.' }
$pe=[BitConverter]::ToInt32($bytes,0x3c)
if ($pe -lt 64 -or $pe+26 -ge $bytes.Length -or [BitConverter]::ToUInt32($bytes,$pe) -ne 0x4550) { throw 'Invalid PE header.' }
if ([BitConverter]::ToUInt16($bytes,$pe+4) -ne 0x14c -or [BitConverter]::ToUInt16($bytes,$pe+24) -ne 0x10b) { throw 'Expected a 32-bit x86 PE32 image.' }
if ([IO.Path]::GetFileName($target) -ine 'cnc3game.dat') { throw 'Select the actual Tiberium Wars cnc3game.dat engine image.' }
$offset=$pe+22
$before=[BitConverter]::ToUInt16($bytes,$offset)
$originalHash=Get-ByteHash $bytes
$enabled=($before -band 0x20) -ne 0
$changed=$false
$backup=$null
$after=$before
if ($Mode -ne 'Inspect') {
    if (-not [Environment]::Is64BitOperatingSystem) { throw 'This support fix requires 64-bit Windows.' }
    $running=@(Get-CimInstance Win32_Process -Filter "Name='cnc3game.dat'" -ErrorAction Stop)
    if ($running.Count -gt 0) { throw 'Save and close Tiberium Wars before changing its header.' }
    $BackupDirectory=[IO.Path]::GetFullPath($BackupDirectory)
    if ($Mode -eq 'Enable' -and -not $enabled) {
        [IO.Directory]::CreateDirectory($BackupDirectory) | Out-Null
        $backup=Join-Path $BackupDirectory ('cnc3game.'+$originalHash+'.original.dat')
        if ([IO.File]::Exists($backup)) {
            if ((Get-ByteHash ([IO.File]::ReadAllBytes($backup))) -ne $originalHash) { throw 'Backup content does not match the original image.' }
        } else { [IO.File]::WriteAllBytes($backup,$bytes) }
        $after=$before -bor 0x20
        $changed=$true
    } elseif ($Mode -eq 'Restore' -and $enabled) {
        $candidate=[byte[]]$bytes.Clone()
        $after=$before -band 0xffdf
        [Array]::Copy([BitConverter]::GetBytes([uint16]$after),0,$candidate,$offset,2)
        $restoreHash=Get-ByteHash $candidate
        $backup=Join-Path $BackupDirectory ('cnc3game.'+$restoreHash+'.original.dat')
        if (-not [IO.File]::Exists($backup) -or (Get-ByteHash ([IO.File]::ReadAllBytes($backup))) -ne $restoreHash) { throw 'No verified original backup matches this executable. Restore was stopped.' }
        $changed=$true
    }
    if ($changed) {
        $expected=[byte[]]$bytes.Clone()
        [Array]::Copy([BitConverter]::GetBytes([uint16]$after),0,$expected,$offset,2)
        $expectedHash=Get-ByteHash $expected
        $stream=[IO.File]::Open($target,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
        try {
            if ($stream.Length -ne $bytes.Length) { throw 'Executable size changed during preparation.' }
            $current=New-Object byte[] $bytes.Length
            $read=0
            while ($read -lt $current.Length) {
                $n=$stream.Read($current,$read,$current.Length-$read)
                if ($n -eq 0) { throw 'Unexpected end of executable.' }
                $read+=$n
            }
            if ((Get-ByteHash $current) -ne $originalHash) { throw 'Executable changed during preparation.' }
            $stream.Position=$offset
            $word=[BitConverter]::GetBytes([uint16]$after)
            $stream.Write($word,0,2)
            $stream.Flush($true)
        } finally { $stream.Dispose() }
        $actual=[IO.File]::ReadAllBytes($target)
        if ((Get-ByteHash $actual) -ne $expectedHash) { throw 'Post-write hash does not match the one-bit change.' }
        $diff=@(for ($i=0;$i -lt $bytes.Length;$i++) { if ($bytes[$i] -ne $actual[$i]) { $i } })
        if ($diff.Count -ne 1 -or $diff[0] -ne $offset -or ($bytes[$offset] -bxor $actual[$offset]) -ne 0x20) { throw 'Unexpected executable changes.' }
        $bytes=$actual
    }
}
$result=[ordered]@{
    mode=$Mode; executable=$target; bytes=$bytes.Length; changed=$changed
    characteristics_before=('0x{0:x}' -f $before); characteristics_after=('0x{0:x}' -f $after)
    large_address_aware=(($after -band 0x20) -ne 0)
    address_space_limit_gib=$(if (($after -band 0x20) -ne 0) {4} else {2})
    header_offset=$offset; only_large_address_aware_bit_changed=$changed
    sha256_before=$originalHash; sha256_after=(Get-ByteHash $bytes)
    original_backup=$backup; recorded_at=(Get-Date).ToString('o')
    game_launched=$false; gameplay_verified=$false
}
if ($ReportPath) {
    $ReportPath=[IO.Path]::GetFullPath($ReportPath)
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($ReportPath)) | Out-Null
    $result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $ReportPath -Encoding UTF8
}
$result | ConvertTo-Json -Depth 6
