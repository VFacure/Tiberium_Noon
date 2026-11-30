param([string]$BuildName = ('rebuild-' + (Get-Date -Format 'yyyyMMdd-HHmmss')))
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$env:PYTHONDONTWRITEBYTECODE = '1'
function Run-Tool([string]$Tool, [string[]]$ToolArgs = @()) {
    & python (Join-Path $root ('tools\' + $Tool)) @ToolArgs
    if ($LASTEXITCODE -ne 0) { throw "Failed: $Tool" }
}
if (-not (Test-Path -LiteralPath (Join-Path $root '_Build\tools\runner\KwBuild.exe'))) {
    throw 'Extract the prepared-source release archive into this repository first.'
}
$core = $BuildName + '-core'
$modes = $BuildName + '-modes'
Run-Tool 'compile_core.py' @($core, '--full')
Run-Tool 'make_compile_catalogue.py' @('--modes', '--core', $core)
Run-Tool 'compile_modes.py' @($modes)
Run-Tool 'assemble_candidate.py' @($core, '--modes', $modes, '--write')
Run-Tool 'finish_core_stream_files.py'
Run-Tool 'stage_candidate_media.py' @($core)
Run-Tool 'patch_kw_campaigns.py'
Run-Tool 'validate_kw_campaigns.py'
Run-Tool 'validate_command_queues.py'
Run-Tool 'validate_gameplay_source_parity.py'
Run-Tool 'validate_presentation.py'
Run-Tool 'package_candidate.py'
Write-Host 'Built the canonical BIG. Deployment and live testing are separate steps.'
